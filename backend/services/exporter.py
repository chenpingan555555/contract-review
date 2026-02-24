import json
import re
import os
from io import BytesIO
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT_NAME = "Helvetica"
try:
    font_paths = [
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyh.ttc", 
        "C:/Windows/Fonts/simhei.ttf",
    ]
    for fp in font_paths:
        if os.path.exists(fp):
            pdfmetrics.registerFont(TTFont("ChineseFont", fp))
            FONT_NAME = "ChineseFont"
            break
except:
    pass

def parse_json_result(result_text: str) -> dict:
    json_match = re.search(r"```json\s*(.*?)\s*```", result_text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except:
            pass
    try:
        return json.loads(result_text)
    except:
        return {}

def export_md(result_text: str, filename: str) -> bytes:
    return result_text.encode("utf-8")

def export_docx(result_text: str, filename: str) -> bytes:
    data = parse_json_result(result_text)
    doc = Document()
    
    title = doc.add_heading("合同审查报告", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    if "合同概况" in data:
        doc.add_heading("一、合同概况", level=1)
        info = data["合同概况"]
        for key, value in info.items():
            doc.add_paragraph(f"{key}: {value}")
    
    if "风险点列表" in data:
        doc.add_heading("二、风险点列表", level=1)
        for item in data["风险点列表"]:
            doc.add_heading("风险点" + str(item.get("序号", "")), level=2)
            table = doc.add_table(rows=5, cols=2)
            table.style = "Light Grid Accent 1"
            
            rows_data = [
                ("风险类别", item.get("风险类别", "")),
                ("风险级别", item.get("风险级别", "")),
                ("条款内容", item.get("条款内容", "")),
                ("风险分析", item.get("风险分析", "")),
                ("整改建议", item.get("整改建议", ""))
            ]
            for i, (label, value) in enumerate(rows_data):
                table.rows[i].cells[0].text = label
                table.rows[i].cells[1].text = value
    
    if "总体风险评估" in data:
        doc.add_heading("三、总体风险评估", level=1)
        eval_data = data["总体风险评估"]
        table = doc.add_table(rows=3, cols=2)
        table.style = "Light Grid Accent 1"
        
        table.rows[0].cells[0].text = "风险等级"
        table.rows[0].cells[1].text = eval_data.get("风险等级", "")
        
        risk_counts = eval_data.get("风险数量", {})
        table.rows[1].cells[0].text = "风险数量"
        table.rows[1].cells[1].text = f"高:{risk_counts.get('高', 0)} 中:{risk_counts.get('中', 0)} 低:{risk_counts.get('低', 0)}"
        
        table.rows[2].cells[0].text = "审查结论"
        table.rows[2].cells[1].text = eval_data.get("审查结论", "")
    
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

def export_xlsx(result_text: str, filename: str) -> bytes:
    data = parse_json_result(result_text)
    wb = Workbook()
    
    ws_risk = wb.active
    ws_risk.title = "风险点列表"
    
    headers = ["序号", "风险类别", "风险级别", "条款内容", "风险分析", "整改建议"]
    ws_risk.append(headers)
    
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    
    for cell in ws_risk[1]:
        cell.font = header_font
        cell.fill = header_fill
    
    if "风险点列表" in data:
        for item in data["风险点列表"]:
            row = [
                item.get("序号", ""),
                item.get("风险类别", ""),
                item.get("风险级别", ""),
                item.get("条款内容", ""),
                item.get("风险分析", ""),
                item.get("整改建议", "")
            ]
            ws_risk.append(row)
    
    ws_eval = wb.create_sheet("总体风险评估")
    if "合同概况" in data:
        ws_eval.append(["合同概况"])
        for key, value in data["合同概况"].items():
            ws_eval.append([key, value])
    
    if "总体风险评估" in data:
        eval_data = data["总体风险评估"]
        ws_eval.append(["风险等级", eval_data.get("风险等级", "")])
        risk_counts = eval_data.get("风险数量", {})
        ws_eval.append(["高风险", risk_counts.get("高", 0)])
        ws_eval.append(["中风险", risk_counts.get("中", 0)])
        ws_eval.append(["低风险", risk_counts.get("低", 0)])
    
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

def export_pdf(result_text: str, filename: str) -> bytes:
    data = parse_json_result(result_text)
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=0.5*inch, rightMargin=0.5*inch)
    
    story = []
    
    # 创建自定义样式
    title_style = ParagraphStyle("Title", fontName=FONT_NAME, fontSize=18, alignment=1, spaceAfter=20)
    h2_style = ParagraphStyle("H2", fontName=FONT_NAME, fontSize=14, spaceBefore=15, spaceAfter=10)
    h3_style = ParagraphStyle("H3", fontName=FONT_NAME, fontSize=12, spaceBefore=10, spaceAfter=8)
    body_style = ParagraphStyle("Body", fontName=FONT_NAME, fontSize=10, spaceAfter=6)
    
    story.append(Paragraph("合同审查报告", title_style))
    
    if "合同概况" in data:
        story.append(Paragraph("一、合同概况", h2_style))
        for key, value in data["合同概况"].items():
            story.append(Paragraph(f"<b>{key}</b>: {value}", body_style))
    
    if "风险点列表" in data:
        story.append(Paragraph("二、风险点列表", h2_style))
        for item in data["风险点列表"]:
            story.append(Paragraph("风险点" + str(item.get("序号", "")), h3_style))
            table_data = [
                ["风险类别", item.get("风险类别", "")],
                ["风险级别", item.get("风险级别", "")],
                ["条款内容", item.get("条款内容", "")],
                ["风险分析", item.get("风险分析", "")],
                ["整改建议", item.get("整改建议", "")]
            ]
            table = Table(table_data, colWidths=[1*inch, 4.5*inch])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            story.append(table)
            story.append(Spacer(1, 10))
    
    if "总体风险评估" in data:
        story.append(Paragraph("三、总体风险评估", h2_style))
        eval_data = data["总体风险评估"]
        risk_counts = eval_data.get("风险数量", {})
        story.append(Paragraph(f"风险等级: {eval_data.get('风险等级', '')}", body_style))
        story.append(Paragraph(f"高: {risk_counts.get('高', 0)} | 中: {risk_counts.get('中', 0)} | 低: {risk_counts.get('低', 0)}", body_style))
        if eval_data.get("审查结论"):
            story.append(Paragraph(eval_data.get("审查结论"), body_style))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def export_report(result_text: str, filename: str, format: str) -> bytes:
    if format == "md":
        return export_md(result_text, filename)
    elif format == "docx":
        return export_docx(result_text, filename)
    elif format == "xlsx":
        return export_xlsx(result_text, filename)
    elif format == "pdf":
        return export_pdf(result_text, filename)
    else:
        raise ValueError("不支持的格式: " + format)

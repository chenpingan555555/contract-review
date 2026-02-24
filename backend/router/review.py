from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
import uuid
import json
import os
import base64

from services.parser import parse_contract
from services.analyzer import get_analyzer
from services.exporter import export_report

router = APIRouter()

@router.post("/upload")
async def upload_contract(file: UploadFile = File(...)):
    if file.size and file.size > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="文件大小不能超过10MB")
    
    allowed_extensions = {".pdf", ".docx", ".txt"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的文件格式，允许格式: {', '.join(allowed_extensions)}")
    
    content = await file.read()
    try:
        text = parse_contract(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件解析失败: {str(e)}")
    
    file_id = str(uuid.uuid4())
    return {
        "file_id": file_id,
        "filename": file.filename,
        "text_length": len(text),
        "message": "文件上传成功，请开始审查"
    }

@router.post("/review/{file_id}")
async def review_contract(file_id: str, contract_text: str, filename: str):
    async def generate():
        try:
            analyzer = get_analyzer()
            full_response = ""
            for chunk in analyzer.analyze(contract_text, filename):
                full_response += chunk
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"
            
            yield f"data: {json.dumps({'type': 'done', 'content': full_response})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")

@router.post("/review-simple")
async def review_contract_simple(file: UploadFile = File(...)):
    content = await file.read()
    try:
        text = parse_contract(content, file.filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件解析失败: {str(e)}")
    
    async def generate():
        try:
            analyzer = get_analyzer()
            full_response = ""
            for chunk in analyzer.analyze(text, file.filename):
                full_response += chunk
                yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"
            
            yield f"data: {json.dumps({'type': 'done', 'content': full_response, 'filename': file.filename})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")

@router.post("/export")
async def export_contract(result: dict):
    result_text = result.get("result", "")
    filename = result.get("filename", "contract")
    format_type = result.get("format", "md")
    
    if not result_text:
        raise HTTPException(status_code=400, detail="审查结果不能为空")
    
    allowed_formats = {"md", "docx", "xlsx", "pdf"}
    if format_type not in allowed_formats:
        raise HTTPException(status_code=400, detail=f"不支持的格式，允许格式: {', '.join(allowed_formats)}")
    
    try:
        content = export_report(result_text, filename, format_type)
        
        media_types = {
            "md": "text/markdown",
            "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "pdf": "application/pdf"
        }
        
        return {
            "content": base64.b64encode(content).decode("utf-8"),
            "filename": f"合同审查报告_{filename}.{format_type}",
            "media_type": media_types.get(format_type, "application/octet-stream")
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")

import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

SYSTEM_PROMPT = """你是一位专业的廉政风险审查专家，专门负责审查信息化项目合同中的廉政风险点。

请对合同进行全面的廉政风险审查，重点关注以下几个方面：

1. **倾向性条款**：独家代理、唯一供应商、排他性约定、量身定制的招标条件
2. **价格虚高**：单价异常、价差不合理、虚高预算、缺乏竞争性价格
3. **垄断捆绑**：捆绑销售、强制续约、技术锁定、独家技术依赖
4. **程序违规**：招标流程缺失、审批手续不完整、拆分规避招标
5. **权责失衡**：违约责任不对等、免责条款过多、付款条件不合理

请按以下JSON格式输出审查结果：
```json
{
  "合同概况": {
    "合同名称": "xxx",
    "合同类型": "xxx",
    "金额": "xxx"
  },
  "风险点列表": [
    {
      "序号": 1,
      "风险类别": "倾向性条款/价格虚高/垄断捆绑/程序违规/权责失衡",
      "风险级别": "高/中/低",
      "条款内容": "具体条款内容",
      "风险分析": "风险分析说明",
      "整改建议": "具体整改建议"
    }
  ],
  "总体风险评估": {
    "风险等级": "高/中/低",
    "风险数量": {"高": X, "中": X, "低": X},
    "审查结论": "总体审查结论"
  }
}
```

请严格按照JSON格式输出，不要输出其他内容。"""

class ContractAnalyzer:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        api_key = os.getenv("DEEPSEEK_API_KEY")
        base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        model = os.getenv("MODEL_NAME", "deepseek-chat")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model
        self._initialized = True
    
    def analyze(self, contract_text: str, file_name: str):
        user_prompt = f"请审查以下合同文件：\n\n文件名：{file_name}\n\n合同内容：\n{contract_text}"
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            stream=True
        )
        
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

def get_analyzer():
    return ContractAnalyzer()

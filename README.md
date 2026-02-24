# 合同审查智能体 (Contract Review Agent)

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Vue](https://img.shields.io/badge/Vue-3-green.svg)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 项目简介

信息化项目合同审查智能体是一款基于 AI 大模型的合同风险审查系统，主要用于帮助政府部门和企事业单位在信息化项目采购中识别和防范廉政风险。

### 核心价值

- **🔍 智能审查**：利用 DeepSeek 大模型对合同进行深度分析
- **⚠️ 风险识别**：重点排查五大类廉政风险隐患
- **📊 量化评估**：按高/中/低三级标注风险等级
- **📑 多维输出**：支持多种格式导出审查报告

---

## 🎯 检测的风险类别

| 风险类别 | 说明 |
|---------|------|
| **倾向性条款** | 独家代理、唯一供应商、排他性约定、量身定制的招标条件 |
| **价格虚高** | 单价异常、价差不合理、虚高预算、缺乏竞争性价格 |
| **垄断捆绑** | 捆绑销售、强制续约、技术锁定、独家技术依赖 |
| **程序违规** | 招标流程缺失、审批手续不完整、拆分规避招标 |
| **权责失衡** | 违约责任不对等、免责条款过多、付款条件不合理 |

---

## ✨ 功能特性

### 1. 合同上传与解析
- 支持 PDF、Word（.docx）、TXT 格式
- 自动提取合同文本内容
- 支持大文件处理（最大 10MB）

### 2. AI 智能审查
- 基于 DeepSeek 大模型深度分析
- Server-Sent Events (SSE) 流式输出
- 实时显示审查进度

### 3. 风险评估报告
- 合同概况（名称、类型、金额）
- 风险点列表（含条款内容、风险分析、整改建议）
- 总体风险评估（风险等级、数量统计、审查结论）

### 4. 多格式导出
- Markdown (.md) - 适合文档编辑
- Excel (.xlsx) - 适合数据统计
- PDF (.pdf) - 适合正式存档
- Word (.docx) - 适合打印修改

### 5. 审查历史记录
- 本地存储审查记录
- 支持查看历史审查结果
- 可重复导出历史报告

---

## 🛠 技术架构

### 技术栈

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 (Frontend)                        │
│   Vue 3 + TypeScript + Vite + Element Plus + Axios          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼ HTTP / SSE
┌─────────────────────────────────────────────────────────────┐
│                        后端 (Backend)                         │
│   Python FastAPI + Uvicorn                                   │
├─────────────────────────────────────────────────────────────┤
│  路由层 (Router)    │  服务层 (Services)   │  工具层 (Utils) │
│  - review.py       │  - parser.py          │  - .env        │
│                    │  - analyzer.py        │  - schemas/    │
│                    │  - exporter.py       │                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     AI 模型 (DeepSeek)                       │
│   deepseek-chat                                              │
└─────────────────────────────────────────────────────────────┘
```

### 项目结构

```
contract-review/
├── README.md                 # 项目说明文档
├── LICENSE                   # MIT 许可证
│
├── backend/                  # 后端服务
│   ├── main.py              # FastAPI 入口文件
│   ├── requirements.txt     # Python 依赖
│   ├── .env.example         # 环境变量模板
│   ├── .env                 # 环境变量 (本地配置)
│   │
│   ├── router/              # 路由层
│   │   └── review.py       # 合同审查 API
│   │
│   ├── services/           # 业务逻辑层
│   │   ├── parser.py       # 合同文件解析
│   │   ├── analyzer.py     # AI 合同分析
│   │   └── exporter.py     # 多格式导出
│   │
│   └── schemas/            # 数据模型
│       └── __init__.py
│
└── frontend/                 # 前端应用
    ├── package.json         # Node 依赖
    ├── vite.config.ts       # Vite 配置
    ├── tsconfig.json       # TypeScript 配置
    │
    ├── src/
    │   ├── main.ts         # 入口文件
    │   ├── App.vue         # 主组件
    │   ├── style.css       # 全局样式
    │   └── assets/         # 静态资源
    │
    ├── public/             # 公共资源
    └── .vscode/            # VSCode 配置
```

---

## 🚀 快速开始

### 环境要求

| 工具 | 版本要求 |
|-----|---------|
| Python | 3.9+ |
| Node.js | 18.0+ |
| npm | 8.0+ |

### 步骤 1：克隆项目

```bash
git clone <your-repo-url>
cd contract-review
```

### 步骤 2：配置环境变量

```bash
# 进入后端目录
cd backend

# 复制环境变量模板
copy .env.example .env    # Windows
# cp .env.example .env   # Linux/Mac
```

编辑 `backend/.env` 文件，配置以下内容：

```env
# DeepSeek API 配置
DEEPSEEK_API_KEY=your-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com/v1
MODEL_NAME=deepseek-chat
```

**获取 API Key：**
1. 访问 [DeepSeek 开放平台](https://platform.deepseek.com/)
2. 注册/登录账号
3. 在「API Keys」页面创建新的密钥
4. 将密钥复制到 `.env` 文件中

### 步骤 3：启动后端服务

```bash
# 进入后端目录
cd backend

# 安装 Python 依赖
pip install -r requirements.txt

# 启动服务
python main.py
```

后端服务启动成功后会显示：
```
INFO:     Uvicorn running on http://0.0.0.0:8001
```

### 步骤 4：启动前端服务

打开新的终端窗口：

```bash
# 进入前端目录
cd frontend

# 安装 Node 依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务启动成功后会显示：
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3001/
```

### 步骤 5：访问系统

打开浏览器访问 **http://localhost:3001** 即可使用合同审查系统。

---

## 📖 使用指南

### 1. 上传合同

1. 点击页面中间的「点击上传合同文件」按钮
2. 选择需要审查的合同文件（支持 PDF、DOCX、TXT 格式）
3. 文件上传后自动开始审查

### 2. 查看审查结果

审查过程中：
- 实时显示审查状态（审查中...）
- 流式输出审查报告内容

审查完成后：
- 显示合同概况信息
- 列出所有检测到的风险点
- 显示总体风险评估

### 3. 风险点解读

每个风险点包含：
- **风险类别**：倾向性条款/价格虚高/垄断捆绑/程序违规/权责失衡
- **风险级别**：🔴 高 / 🟡 中 / 🟢 低
- **条款内容**：合同中具体条款
- **风险分析**：风险说明
- **整改建议**：修改建议

### 4. 导出报告

点击「导出报告」按钮，选择导出格式：
- Markdown (.md)
- Excel (.xlsx)
- PDF (.pdf)
- Word (.docx)

### 5. 查看历史

- 审查记录自动保存
- 可在「审查历史」区域查看
- 点击历史记录可重新查看或导出

---

## 🔧 API 接口文档

### 基础信息

| 项目 | 说明 |
|-----|------|
| 基础URL | http://localhost:8001 |
| 协议 | HTTP |

### 接口列表

#### 1. 上传并审查合同

**POST** `/api/review`

| 参数 | 类型 | 说明 |
|-----|------|------|
| file | File | 合同文件 (PDF/DOCX/TXT) |

**响应**: `text/event-stream` (SSE 流式输出)

返回 JSON 格式的审查结果，详见 [输出格式](#输出格式)

---

#### 2. 导出审查报告

**POST** `/api/export`

**请求体 (JSON)**:

```json
{
  "data": {
    "合同概况": {
      "合同名称": "xxx",
      "合同类型": "xxx",
      "金额": "xxx"
    },
    "风险点列表": [...],
    "总体风险评估": {...}
  },
  "format": "md"  // md/xlsx/pdf/docx
}
```

**响应**: 文件下载 (Content-Type: application/octet-stream)

---

### 输出格式

审查结果 JSON 结构：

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
      "风险类别": "倾向性条款",
      "风险级别": "高",
      "条款内容": "具体条款内容",
      "风险分析": "风险分析说明",
      "整改建议": "具体整改建议"
    }
  ],
  "总体风险评估": {
    "风险等级": "中",
    "风险数量": {
      "高": 2,
      "中": 3,
      "低": 1
    },
    "审查结论": "总体审查结论"
  }
}
```

---

## ⚙️ 配置说明

### 后端配置 (backend/.env)

| 变量名 | 默认值 | 说明 |
|-------|--------|------|
| `DEEPSEEK_API_KEY` | - | DeepSeek API 密钥 (必填) |
| `DEEPSEEK_BASE_URL` | https://api.deepseek.com/v1 | API 端点地址 |
| `MODEL_NAME` | deepseek-chat | 使用的模型名称 |

### 前端配置 (frontend/vite.config.ts)

| 配置项 | 默认值 | 说明 |
|-------|--------|------|
| 代理端口 | 3001 | 前端开发服务器端口 |
| API代理 | localhost:8001 | 后端 API 地址 |

---

## 🔍 故障排查

### 常见问题

#### 1. 后端启动失败

**问题**: `ModuleNotFoundError: No module named 'xxx'`

**解决**: 
```bash
pip install -r requirements.txt
```

#### 2. API Key 无效

**问题**: `Error: Invalid API Key`

**解决**:
1. 检查 `.env` 文件中的 API Key 是否正确
2. 确认 API Key 已在 DeepSeek 平台激活
3. 访问 https://platform.deepseek.com/ 查看余额

#### 3. 前端无法连接后端

**问题**: `Network Error` 或 `CORS Error`

**解决**:
1. 确认后端服务正在运行 (http://localhost:8001)
2. 检查前端代理配置 (vite.config.ts)
3. 尝试清除浏览器缓存

#### 4. 文件上传失败

**问题**: 上传按钮无响应或提示文件过大

**解决**:
1. 确认文件格式正确 (PDF/DOCX/TXT)
2. 确认文件大小不超过 10MB
3. 检查网络连接

#### 5. PDF 导出中文乱码

**问题**: 导出的 PDF 中文显示为方块

**解决**:
系统已配置中文字体支持 (SimSun, Microsoft YaHei, SimHei)。如仍有问题，请确保系统已安装相应字体。

---

## 📝 开发指南

### 添加新的风险检测类别

1. 修改 `backend/services/analyzer.py` 中的 `SYSTEM_PROMPT`
2. 在风险类别列表中添加新类别
3. 重启后端服务

### 添加新的导出格式

1. 在 `backend/services/exporter.py` 中添加新函数
2. 在 `backend/router/review.py` 中添加新的导出路由
3. 在 `frontend/src/App.vue` 中添加新的导出按钮

### 修改前端样式

修改 `frontend/src/style.css` 或在 `App.vue` 中添加 scoped 样式。

---

## 📄 输出示例

### Markdown 格式

```markdown
# 合同审查报告

## 合同概况
- **合同名称**: xxx
- **合同类型**: xxx
- **金额**: xxx

## 风险点列表

### 1. [倾向性条款] 🔴 高风险
- **条款内容**: xxx
- **风险分析**: xxx
- **整改建议**: xxx

...

## 总体风险评估
- **风险等级**: 中
- **高风险**: 2 项
- **中风险**: 3 项
- **低风险**: 1 项
```

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/xxx`)
3. 提交更改 (`git commit -m 'Add xxx'`)
4. 推送分支 (`git push origin feature/xxx`)
5. 创建 Pull Request

---

## 📄 许可证

本项目基于 MIT 许可证开源，详见 [LICENSE](LICENSE) 文件。

---

## 📮 联系方式

- 问题反馈：https://github.com/your-repo/issues
- 功能建议：https://github.com/your-repo/discussions

---

## ⚠️ 注意事项

1. **API 密钥安全**：`.env` 文件包含敏感 API Key，已加入 `.gitignore`，请勿提交到版本库
2. **数据本地处理**：所有合同数据仅在本地处理，不会上传到任何第三方服务器
3. **AI 辅助决策**：本系统仅作为辅助工具，重要合同请咨询专业法律顾问
4. **定期更新**：请定期更新依赖包以获取最新安全修复

# Fact-Check Agent

AI 事实核查 Chrome 扩展 — 高亮文本一键验证真实性。

## 架构

```
extension/   Chrome Extension (Manifest V3, Vanilla JS)
backend/     Python FastAPI + LangGraph Agent Pipeline
```

- **前端**: Content Script（文本选择 + 浮动按钮）→ Background Service Worker（消息路由）→ Side Panel（结果展示）
- **后端**: FastAPI → LangGraph 状态图（Claim 提取 → Tavily 搜索 → Bedrock LLM 交叉验证）

## 技术栈

- Chrome Extension Manifest V3 (Vanilla JS + HTML/CSS)
- Python 3.12+, FastAPI, LangGraph, LangChain
- AWS Bedrock (可配置模型), Tavily Search API
- uv (包管理)

## 开发命令

```bash
# 后端
cd backend
uv sync                                                    # 安装依赖
uv run uvicorn src.fact_checker.main:app --reload --port 8000  # 启动开发服务器
uv run pytest                                               # 运行测试

# 前端
# 在 chrome://extensions 开启开发者模式，加载 extension/ 目录
```

## 环境变量

复制 `backend/.env.example` 为 `backend/.env`，填入实际值。前缀为 `FACTCHECK_`。

## API

- `POST /api/v1/verify` — 提交文本进行事实核查
- `GET /api/v1/health` — 健康检查

## 项目结构约定

- 后端入口: `backend/src/fact_checker/main.py`
- LangGraph 图定义: `backend/src/fact_checker/agent/graph.py`
- Pydantic 模型: `backend/src/fact_checker/models.py`
- 配置: `backend/src/fact_checker/config.py` (Pydantic Settings, 通过环境变量配置)
- Chrome 扩展入口: `extension/manifest.json`

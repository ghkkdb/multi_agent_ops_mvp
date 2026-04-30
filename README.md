# 多 Agent 协同运营自动化系统 MVP

这是一个可运行的多 Agent 协同运营自动化系统后端示例，包含：

- FastAPI 后端
- 多 Agent 编排器
- 运营主管 Agent
- 数据分析 Agent
- 用户运营 Agent
- 内容运营 Agent
- 活动运营 Agent
- 客服 Agent
- 销售运营 Agent
- 审核与风控 Agent
- 简单知识库检索
- SQLite 审计日志
- Web 控制台
- Mock LLM 与 OpenAI-compatible LLM 两种模式

## 1. 启动方式

```bash
cd multi_agent_ops_mvp
python -m venv .venv
source .venv/bin/activate  # Windows 使用 .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -m app.seed
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

打开浏览器：

```text
http://localhost:8000
```

API 文档：

```text
http://localhost:8000/docs
```

## 2. 使用 Mock LLM

默认 `.env` 中：

```env
LLM_PROVIDER=mock
```

此模式不需要任何 API Key，适合本地测试流程。

## 3. 使用真实大模型

修改 `.env`：

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=你的_API_Key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

也支持多数 OpenAI-compatible 服务。

## 4. 示例请求

```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "objective": "分析最近 30 天沉默用户原因，并制定会员促活方案",
    "tenant_id": "demo",
    "channel": "web"
  }'
```

## 5. API

### 创建任务

`POST /api/tasks`

```json
{
  "objective": "帮我制定下个月会员促活方案",
  "tenant_id": "demo",
  "channel": "web"
}
```

### 查看任务

`GET /api/tasks/{task_id}`

### 查看 Agent 列表

`GET /api/agents`

### 新增知识库文档

`POST /api/kb/documents`

```json
{
  "title": "会员运营 SOP",
  "content": "沉默用户定义为连续 14 天未访问...",
  "tags": ["会员", "SOP"]
}
```

### 搜索知识库

`GET /api/kb/search?q=沉默用户`

## 6. 目录结构

```text
multi_agent_ops_mvp/
  app/
    main.py
    config.py
    db.py
    schemas.py
    llm.py
    orchestrator.py
    seed.py
    agents/
    services/
    static/
  requirements.txt
  .env.example
  README.md
```

## 7. 说明

这个版本是工程 MVP，重点展示可控闭环：

```text
任务输入 -> 主管拆解 -> 专业 Agent 并行/串行执行 -> 风控审核 -> 汇总输出 -> 记录审计日志
```

实际生产环境建议继续增强：

- 接入真实数据仓库、CRM、企微、短信、邮件平台
- 使用向量数据库替代简单关键词检索
- 使用 Temporal / Airflow / LangGraph 管理复杂长流程
- 增加 RBAC / ABAC 权限控制
- 增加人工审批队列
- 增加执行回滚机制
- 增加 Agent 质量评估与提示词版本管理

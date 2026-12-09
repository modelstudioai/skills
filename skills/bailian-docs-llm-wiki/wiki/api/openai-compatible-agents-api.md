# openai compatible agents api

百炼平台提供 OpenAI 兼容的 Agents API，允许开发者使用标准 OpenAI SDK 创建、管理和运行 Agent。该 API 通过工作空间专属域名访问，支持 Agent 生命周期管理、会话交互（含 SSE 流式输出）、托管环境、自动化任务等能力。当前服务地域为 `cn-beijing`。

## 核心资源与功能

Agents API 围绕以下资源组织，完整接口索引见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)。

| 资源 | 端点前缀 | 用途 |
|------|----------|------|
| **Agent** | `/agents` | 创建可复用的 Agent 定义（模型、指令、工具） |
| **Session** | `/agents/sessions` | 创建会话并提交输入，管理多轮对话 |
| **Event** | `/agents/sessions/{id}/events` | 提交消息/工具结果，订阅实时 SSE 事件流 |
| **History** | `/agents/sessions/{id}/turns` | 查询 Turn、Item、子 Agent 历史 |
| **Environment** | `/agents/environments` | 创建托管沙箱环境，管理环境模板和文件 |
| **Automation** | `/agents/automations` | 创建定时/触发式自动化任务 |
| **Vault** | `/vaults` | 管理凭据存储 |
| **Artifact** | `/agents/sessions/{id}/artifacts` | 查询和下载会话产物 |

各资源的详细参数和请求体结构参见 [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) 中的可用 API 表。

## 认证与 Endpoint

### Endpoint

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

将 `{workspace_id}` 替换为实际工作空间 ID（格式 `ws_xxxxxxxxxxxx`）。API Key 必须属于目标工作空间。

### 认证方式

每个请求携带 HTTP Header：

```text
Authorization: Bearer $DASHSCOPE_API_KEY
```

可选发送 `OpenAI-Beta: agents=v1` 以兼容 OpenAI Agents 客户端，但该接口不依赖此 Header 选择默认值。

API Key 在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)创建。RAM 子账号需获得相应权限授权后方可调用。详见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

> **注意**：API Key 具有账号级权限，不要在公开渠道分享或提交到代码仓库。

## 快速开始

### 安装与环境配置

```bash
pip install openai requests
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export BASE_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
```

要求 Python 3.9+。

### 创建 Agent

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)

agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="quickstart-agent",
    instructions="回答简洁，只输出必要信息。",
)
```

### 创建 Session 并接收流式结果

```python
stream = client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"},
    input="用一句话介绍你自己。",
    stream=True,
)

for event in stream:
    if event.type == "agent.session.created":
        session_id = event.session.id
    elif event.type == "agent.session.turn.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "agent.session.idle":
        break
```

关键事件类型：
- `agent.session.created` — Session 已创建
- `agent.session.turn.output_text.delta` — 增量文本输出
- `agent.session.idle` — 本轮执行结束

HTTP 201 表示 Session 和首轮输入已受理，**不表示执行完成**。以 `agent.session.idle` 或 Turn 终态判断本轮结束。

### 继续会话

```python
with client.beta.agents.sessions.stream(
    session_id,
    input="再补充一句。",
) as stream:
    for event in stream:
        if event.type == "agent.session.turn.output_text.delta":
            print(event.delta, end="", flush=True)
        elif event.type == "agent.session.idle":
            break
```

继续会话前需确认 Session 已回到 `idle` 状态。`sessions.stream` 会先订阅事件再提交输入，避免漏掉快速回复。

完整示例（含 curl 用法和资源清理）见 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)。

## 关键参数说明

| 参数 | 位置 | 说明 |
|------|------|------|
| `model` | Agent 创建 | 必填，指定模型（如 `qwen3.8-max`），需确认工作空间内可用 |
| `instructions` | Agent 创建 | Agent 系统指令 |
| `name` | Agent 创建 | Agent 名称标识 |
| `agent_id` | Session 创建 | 必填，关联已有 Agent |
| `environment` | Session 创建 | `{"type": "none"}` 不创建沙箱；需要文件/命令/MCP 时创建托管环境 |
| `input` | Session 创建 / Event 提交 | 用户输入文本 |
| `stream` | Session 创建 | `true` 时在创建响应中直接返回首轮 SSE |

> **注意**：`environment.type=none` 不提供 Shell、文件读写等内置工具。需要使用这些能力时，须通过 Environment API 创建托管环境。

## 错误处理与重试

业务错误返回统一结构：

```json
{
  "error": {
    "type": "invalid_request_error",
    "code": "invalid_request_error",
    "message": "...",
    "param": "model"
  }
}
```

常见状态码及处理策略：

| HTTP 状态码 | 含义 | 处理方式 |
|-------------|------|----------|
| `400` | 请求参数错误 | 按 `param` 字段修正，不重试 |
| `401` | API Key 无效 | 检查 Authorization Header |
| `403` | 权限不足 | 确认工作空间和账号权限 |
| `404` | 资源不存在 | 确认资源 ID 和工作空间 |
| `409` | 冲突 | 重新获取资源状态后决定重试 |
| `429` | 限流 | 指数退避重试 |
| `500/502/503` | 服务端错误 | 指数退避重试；持续失败提交工单附 `x-request-id` |

响应头 `x-request-id` 用于问题排查，务必保留。网关错误（鉴权/路由/限流）的结构可能与业务错误不同，排查时需同时检查 HTTP 状态码、响应头和响应正文。

SSE 中断时，应重新获取 Session、Turns 和 Items，不依赖断线重放。

详细错误码和 `param` 路径规则见 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)。

## 限制与注意事项

- **地域限制**：当前仅支持 `cn-beijing`。
- **工作空间隔离**：API Key 只能访问其归属工作空间下的资源，跨工作空间不可互通。
- **删除行为**：删除 Session 会停止执行并清理公开历史；删除 Agent 只影响后续新建 Session，不影响已有 Session 的快照。
- **SSE 订阅**：`GET /agents/sessions/{session_id}/events` 不补发历史事件，仅推送订阅后的实时事件。
- **运行中输入**：运行中提交的消息通常引导当前 Turn；如果 Turn 在消费输入前结束，消息可能转入新 Turn，客户端应以实际事件和 Turn ID 跟踪归属。
- **幂等性**：写请求遇到 `409` 时，同一幂等键需使用相同请求正文后重试。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)



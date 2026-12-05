# openai compatible agents api

百炼平台的 OpenAI 兼容 Agents API 提供了一套与 OpenAI Agents SDK 协议兼容的接口，支持创建可复用的 Agent、管理多轮会话（Session）、托管执行环境以及密钥保险库（Vault）等资源。开发者可以直接使用 OpenAI Python SDK 或标准 HTTP 请求接入，通过 SSE 流式接收 Agent 执行结果。当前服务部署在 `cn-beijing` 地域，通过工作空间专属域名访问。

## 支持的资源与功能

根据 [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md)，Agents API 覆盖以下核心资源：

| 资源 | 主要端点 | 用途 |
|------|---------|------|
| **Agent** | `POST /agents`、`GET /agents/{agent_id}` | 创建和管理可复用 Agent，指定模型、指令和工具 |
| **Session** | `POST /agents/sessions`、`GET /agents/sessions/{session_id}` | 创建会话并提交输入，支持多轮对话 |
| **Event** | `POST /agents/sessions/{session_id}/events`、`GET .../events` | 提交消息/工具结果，订阅实时 SSE 事件流 |
| **History** | `GET .../turns`、`GET .../items`、`GET .../subagents` | 查询 Turn、Item 和子 Agent 历史 |
| **Environment** | `POST /agents/environments`、模板 CRUD | 创建托管沙箱环境，提供 Shell、文件读写等内置工具 |
| **File** | `POST /agents/file`、`POST .../environments/{id}/files` | 上传源文件并写入环境 |
| **Artifact** | `GET .../artifacts`、`GET .../artifacts/{id}/content` | 查询和下载 Agent 产物 |
| **Vault** | `POST /vaults`、`POST /vaults/{vault_id}/credentials` | 管理密钥和凭据 |

> **注意**：上表为常用接口示例，完整接口清单请参考 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) 索引页及左侧导航。

## 关键参数

### Endpoint 与认证

所有请求的 Base URL 格式为：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

将 `{workspace_id}` 替换为实际工作空间 ID（形如 `ws_xxxxxxxxxxxx`）。每个请求必须携带以下 Header：

```
Authorization: Bearer $DASHSCOPE_API_KEY
```

可选发送 `OpenAI-Beta: agents=v1` 以兼容 OpenAI Agents 客户端，但服务端不依赖该 Header 选择默认行为。详细鉴权与权限配置见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

### Agent 创建参数

| 参数 | 说明 |
|------|------|
| `model` | **必填**。当前工作空间可用的模型标识，例如 `qwen3.8-max` |
| `name` | Agent 名称 |
| `instructions` | 系统指令，控制 Agent 行为 |

### Session 创建参数

| 参数 | 说明 |
|------|------|
| `agent_id` | **必填**。关联的 Agent ID |
| `environment` | 执行环境配置。`{"type": "none"}` 表示无沙箱；需要文件/命令能力时创建托管环境 |
| `input` | 首轮用户输入 |
| `stream` | 设为 `true` 时在创建响应中直接返回首轮 SSE 流 |

### SSE 事件类型

流式响应中的关键事件：

- `agent.session.created` — Session 已创建，包含 `session.id`
- `agent.session.turn.output_text.delta` — 增量文本输出，通过 `event.delta` 获取
- `agent.session.idle` — 本轮执行结束，Session 回到空闲状态

HTTP 201 仅表示 Session 和首轮输入已受理，**不代表执行完成**。应以 `agent.session.idle` 或 Turn 终态判断本轮结束。

## 使用方式

### 环境准备

```bash
pip install openai requests
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export BASE_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
```

要求 Python 3.9 及以上版本。

### OpenAI SDK 调用流程

完整的调用流程包括创建 Agent → 创建 Session 并流式接收 → 查询历史 → 继续会话 → 清理资源，详见 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)。核心代码示例：

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)

# 1. 创建 Agent
agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="my-agent",
    instructions="回答简洁，只输出必要信息。",
)

# 2. 创建 Session 并流式接收
stream = client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"},
    input="你好",
    stream=True,
)
for event in stream:
    if event.type == "agent.session.turn.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "agent.session.idle":
        break

# 3. 继续会话（需确认 Session 已回到 idle）
with client.beta.agents.sessions.stream(session_id, input="继续") as stream:
    for event in stream:
        if event.type == "agent.session.turn.output_text.delta":
            print(event.delta, end="", flush=True)
        elif event.type == "agent.session.idle":
            break

# 4. 清理
client.beta.agents.sessions.delete(session_id)
client.beta.agents.delete(agent.id)
```

### curl 调用

```bash
curl -N -sS -X POST "$BASE_URL/agents/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "agent_xxx",
    "environment": {"type": "none"},
    "input": "你好",
    "stream": true
  }'
```

`stream: true` 在创建响应中直接返回首轮 SSE，避免创建后再订阅而漏掉快速回复。如需订阅已有 Session 的实时事件，使用 `GET /agents/sessions/{session_id}/events`，该订阅不补发历史事件。

## 错误处理

业务错误返回统一的 JSON 结构，包含 `error.type`、`error.code`、`error.message` 和 `error.param` 四个字段。常见状态码及处理方式：

| HTTP 状态码 | 含义 | 处理方式 |
|------------|------|---------|
| `400` | 请求参数错误 | 按 `error.param` 修正参数 |
| `401` | API Key 无效 | 检查 Authorization Header |
| `403` | 权限不足 | 确认工作空间和账号权限 |
| `404` | 资源不存在 | 确认资源 ID 和工作空间 |
| `409` | 冲突 | 确认资源状态，幂等重试 |
| `429` | 限流 | 指数退避重试 |
| `500/502/503` | 服务端错误 | 指数退避重试，持续失败提交工单 |

响应头中的 `x-request-id` 用于问题排查，务必保留。网关层错误（鉴权、路由、限流）的响应结构可能与业务错误不同，排查时需同时检查 HTTP 状态码、响应头和响应正文。

## 限制和注意事项

- **地域限制**：当前仅支持 `cn-beijing` 地域，通过工作空间专属域名访问。
- **API Key 作用域**：API Key 只能访问其归属工作空间下的资源，具有账号级权限，切勿公开分享或提交到代码仓库。
- **RAM 子账号**：需获得相应权限授权后才能调用，主账号可直接调用全部接口。
- **环境类型**：`environment.type=none` 不提供沙箱、Shell 和文件读写能力；需要这些能力时必须创建托管环境。
- **会话并发**：继续会话前必须确认 Session 已回到 `idle` 状态。运行中发送的消息通常引导当前 Turn，但如果 Turn 在消费输入前结束，消息可能转入新 Turn，客户端应以实际事件和 Turn ID 跟踪归属。
- **SSE 断线**：SSE 中断后应重新获取 Session、Turns 和 Items 状态，不依赖断线重放机制。
- **资源删除**：删除 Session 会停止执行并清理公开历史；删除 Agent 只影响后续新建 Session，不影响已有 Session 的快照。
- **错误字段顺序**：error 对象的 JSON 字段顺序不固定，读取时按字段名取值，不要依赖顺序。

## 来源文档

- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



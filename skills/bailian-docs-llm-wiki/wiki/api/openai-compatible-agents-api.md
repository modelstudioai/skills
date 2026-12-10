# openai compatible agents api

百炼提供的 OpenAI 兼容 Agents API，可用 OpenAI SDK 或 HTTP 直接创建 Agent、开启 Session、提交任务并以 SSE 接收执行过程与结果。接口以工作空间专属域名接入，资源模型包括 Agents、Sessions、Environments、Vaults，语义与 OpenAI Agents API 对齐（`client.beta.agents.*`）。本文汇总接入方式、关键参数、调用流程与错误处理约定，完整接口索引见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)。

## 资源与能力

| 资源 | 用途 |
| --- | --- |
| Agents | 定义模型、名称、指令（instructions）、工具等，作为可复用的执行模板 |
| Sessions | 一次会话实例，承载多轮 Turn 与 Items（输入/输出/工具调用记录） |
| Environments | 执行环境；`type=none` 表示不创建沙箱，需要文件、Shell、环境侧 MCP 时创建托管环境 |
| Vaults | 凭据托管资源 |
| 错误码 | 统一的业务错误结构与网关错误说明 |

> **注意**：`environment.type=none` 时不提供 Shell、文件读写等内置工具，也不支持 `environment` 侧 MCP。若示例代码跑通但工具调用无效，先检查环境类型。

## 接入准备

### Endpoint

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

- `{workspace_id}` 替换为实际工作空间 ID（形如 `ws_xxxxxxxxxxxx`）。
- 当前地域为 `cn-beijing`。
- 请求路径拼接在 Base URL 之后，例如 `POST {Base URL}/agents`。
- API Key 必须属于目标工作空间，只能访问该工作空间下的资源。

### 认证

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export BASE_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
```

所有请求通过 Header 携带：`Authorization: Bearer $DASHSCOPE_API_KEY`。

`OpenAI-Beta: agents=v1` 仅用于兼容 OpenAI Agents 客户端，服务端不依赖该 Header 选择默认值，可省略。权限与 SDK 配置细节见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)：主账号可直接调用全部接口，RAM 子账号需先授权。

### SDK

```bash
pip install openai requests   # Python 3.9+
```

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)
```

## 关键参数

**创建 Agent（`POST /agents`）**

| 参数 | 说明 |
| --- | --- |
| `model` | 必填，模型名；缺失时返回 `400`，`error.param=model` |
| `name` | Agent 名称 |
| `instructions` | 系统指令 |
| `tools` | 工具列表，MCP 工具需指定 `transport.type` |

**创建 Session（`POST /agents/sessions`）**

| 参数 | 说明 |
| --- | --- |
| `agent_id` | 必填，目标 Agent ID |
| `environment` | 执行环境，如 `{"type": "none"}` |
| `input` | 首轮输入 |
| `stream` | `true` 时在创建响应中直接返回首轮 SSE |

**历史查询**：`sessions.turns.list(session_id, limit, order)`、`sessions.turns.items.list(turn_id, session_id=..., limit, order)`，`order` 取 `asc`/`desc`。

> **注意**：[快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) 中的示例模型写作 `qwen3.8-max`，与百炼常见模型命名不一致，疑为示例占位或过时值。实际调用请以当前工作空间可用模型列表为准，不要直接复制该模型名。

## 使用方式

### 1. 创建 Agent

```python
agent = client.beta.agents.create(
    model="<workspace 可用模型>",
    name="quickstart-agent",
    instructions="回答简洁，只输出必要信息。",
)
```

### 2. 创建 Session 并消费流式事件

```python
session_id = None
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

关键事件：`agent.session.created`（拿到 Session ID）、`agent.session.turn.output_text.delta`（增量文本）、`agent.session.idle`（本轮结束）。

### 3. 继续会话

```python
with client.beta.agents.sessions.stream(session_id, input="再补充一句。") as stream:
    for event in stream:
        ...
```

`sessions.stream` 先订阅事件再提交输入，避免漏掉快速回复。提交前确认 Session 已回到 `idle`。

### 4. curl 调用

```bash
curl -N -sS -X POST "$BASE_URL/agents/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "agent_xxx",
    "environment": {"type": "none"},
    "input": "用一句话介绍你自己。",
    "stream": true
  }'
```

订阅已有 Session 的实时事件用 `GET /agents/sessions/{session_id}/events`，该订阅**不补发历史事件**。

### 5. 清理

```python
client.beta.agents.sessions.delete(session_id)
client.beta.agents.delete(agent.id)
```

删除 Session 会停止执行并清理公开历史；删除 Agent 只影响后续新建 Session，不影响已有 Session 的快照。

## 错误处理

业务错误结构（字段顺序不固定，按字段名取值）：

```json
{
  "error": {
    "type": "invalid_request_error",
    "code": "invalid_request_error",
    "message": "$: required property 'model' not found",
    "param": "model"
  }
}
```

`param` 为字段路径，如 `environment.type`、`agent.tools[0].transport.type`、`events[0].output`；跨字段约束或系统错误可能为 `null`。`message` 不是稳定枚举，判断逻辑请用 `code`。

| HTTP | 类型 / 错误码 | 处理 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 修正参数，不重试 |
| 401 | `authentication_error` / `invalid_api_key` | 检查 API Key |
| 403 | 网关错误码 | 确认工作空间与账号权限 |
| 404 | `not_found_error` | 使用当前工作空间内未删除的资源 |
| 409 | `conflict_error` | 重新获取资源状态；同一幂等键需用相同请求正文 |
| 429 | 网关错误码 | 降频后指数退避重试 |
| 500 / 502 / 503 | `server_error`（502 可为 `agents_api_upstream_unavailable`） | 指数退避重试，持续失败提交工单 |

完整列表见 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)。

## 限制和注意事项

- **地域与域名**：目前仅 `cn-beijing`，必须使用工作空间专属域名，通用 DashScope 域名不适用。
- **HTTP 201 不代表执行完成**：仅表示 Session 与首轮输入已受理，须以 `agent.session.idle` 或 Turn 终态判断本轮结束。
- **运行中追加输入**：消息通常引导当前 Turn；若 Turn 在消费输入前结束，消息可能转入新 Turn，客户端应按实际事件与 Turn ID 跟踪归属。
- **SSE 无断线重放**：连接中断后重新拉取 Session、Turns、Items 恢复状态，不要依赖事件重放。
- **网关错误结构可能不同**：鉴权、路由、限流类错误由网关直接返回，排查时同时看 HTTP 状态、`x-request-id` 和响应正文，不要只匹配 `message`。
- **请求标识**：响应头 `x-request-id` 用于排障，成功正文没有统一 `request_id` 字段。
- **密钥安全**：API Key 为账号级权限，勿提交到代码仓库或公开分享。

接入路径与 Endpoint 说明另见 [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md)。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



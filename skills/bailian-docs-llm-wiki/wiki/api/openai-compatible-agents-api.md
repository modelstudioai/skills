# openai compatible agents api

百炼提供 OpenAI 兼容的 Agents API，可直接使用 OpenAI Python SDK（`client.beta.agents.*`）或 HTTP 请求创建 Agent、开启 Session、以 SSE 流式接收执行结果并查询历史。接口通过工作空间专属域名访问，使用百炼 API Key 认证，资源模型围绕 Agents、Sessions、Environments、Vaults 组织。本文汇总接入方式、关键参数与错误处理要点，详细字段定义见各资源接口文档。

## 接口组成

接口索引见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)，包含以下部分：

| 模块 | 用途 |
| --- | --- |
| 概览 / 认证 | Endpoint、API Key、SDK 配置 |
| 快速开始 | 创建 Agent → Session → 流式接收 → 查询历史 → 清理 |
| Agents | Agent 资源的创建与管理 |
| Sessions | 会话、Turn、Items、事件订阅 |
| Environments | 托管执行环境（沙箱、文件、命令、环境侧 MCP） |
| Vaults | 凭据保管 |
| 错误码 | 错误结构与重试策略 |

## 前提条件与 Endpoint

1. 开通阿里云百炼，在控制台创建 API Key。
2. 获取工作空间 ID（形如 `ws_xxxxxxxxxxxx`）。
3. Python SDK 方式需 Python 3.9 及以上版本。

Base URL（当前仅 `cn-beijing` 地域）：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

请求路径直接拼接在 Base URL 之后，例如 `POST {Base URL}/agents`。认证与权限细节见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)：

```text
Authorization: Bearer $DASHSCOPE_API_KEY
```

- API Key 必须属于目标工作空间，只能访问该工作空间下的资源。
- 主账号可调用全部接口；RAM 子账号需先获得授权。
- `OpenAI-Beta: agents=v1` 仅为兼容 OpenAI Agents 客户端，可发送但服务端不依赖该 Header 选择默认行为。
- 响应头返回 `x-request-id`，排查问题时务必保留；成功响应正文没有统一的 `request_id` 字段。

## 关键参数

创建 Agent（`POST /agents`）：

| 参数 | 说明 |
| --- | --- |
| `model` | 必填，工作空间可用的模型名，例如 `qwen3.8-max` |
| `name` | Agent 名称 |
| `instructions` | 系统指令，约束回答风格与行为 |

创建 Session（`POST /agents/sessions`）：

| 参数 | 说明 |
| --- | --- |
| `agent_id` | 已创建的 Agent ID |
| `environment` | 执行环境，`{"type": "none"}` 表示不创建沙箱 |
| `input` | 首轮用户输入 |
| `stream` | `true` 时在创建响应中直接返回首轮 SSE |

查询历史（`turns.list` / `turns.items.list`）：`limit`、`order`（`asc` / `desc`），Items 查询需同时传 `session_id`。

> **注意**：示例中的模型名 `qwen3.8-max` 来自 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)，仅为占位示例，实际取值必须以当前工作空间可用模型列表为准，不要硬编码。

## 使用方式

### OpenAI SDK

```bash
pip install openai requests
export DASHSCOPE_API_KEY="sk-xxxxxxxx"
export BASE_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
```

```python
import os
from openai import OpenAI

client = OpenAI(api_key=os.environ["DASHSCOPE_API_KEY"],
                base_url=os.environ["BASE_URL"])

agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="quickstart-agent",
    instructions="回答简洁，只输出必要信息。",
)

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

继续会话使用 `client.beta.agents.sessions.stream(session_id, input=...)`：该方法先订阅事件再提交输入，避免漏掉快速回复。调用前确认 Session 已回到 `idle`。

### HTTP / curl

```bash
curl -N -sS -X POST "$BASE_URL/agents/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"agent_xxx","environment":{"type":"none"},
       "input":"用一句话介绍你自己。","stream":true}'
```

订阅已有 Session 的实时事件用 `GET /agents/sessions/{session_id}/events`，该订阅**不补发历史事件**，历史需通过 Turns / Items 查询。

### 清理

```python
client.beta.agents.sessions.delete(session_id)
client.beta.agents.delete(agent.id)
```

删除 Session 会停止执行并清理公开历史；删除 Agent 只影响后续新建 Session，不影响已有 Session 的快照。

## 错误处理

业务错误结构（详见 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)）：

```json
{"error": {"type": "invalid_request_error", "code": "invalid_request_error",
           "message": "$: required property 'model' not found", "param": "model"}}
```

- 按字段名取值，`error` 对象字段顺序不固定；`message` 不是稳定枚举，判断逻辑应基于 `type` / `code`。
- `param` 为字段路径，如 `environment.type`、`agent.tools[0].transport.type`；跨字段约束或系统错误可能为 `null`。

| 状态码 | 类型 / 错误码 | 处理 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 修正参数，不重试 |
| 401 | `authentication_error` / `invalid_api_key` | 检查 API Key |
| 403 | 网关错误码 | 确认工作空间与账号权限 |
| 404 | `not_found_error` | 使用本工作空间内未删除的资源 |
| 409 | `conflict_error` | 重新获取资源状态；同一幂等键需用相同请求正文 |
| 429 | 网关错误码 | 降频 + 指数退避 |
| 500 / 502 / 503 | `server_error`（502 可为 `agents_api_upstream_unavailable`） | 指数退避重试，持续失败提交工单并附 `x-request-id` |

> **注意**：403、429 等由网关直接返回的错误，正文结构可能与上述业务错误结构不同。排查时同时检查 HTTP 状态码、`x-request-id` 和响应正文，不要只匹配 `message` 文本。

## 限制与注意事项

- **地域限制**：当前 Endpoint 仅 `cn-beijing`，且必须使用工作空间专属域名，不能用通用 DashScope 域名替代。
- **异步语义**：创建 Session 返回 HTTP 201 仅表示 Session 与首轮输入已受理，不代表执行完成；以 `agent.session.idle` 或 Turn 终态判断本轮结束。
- **消息归属**：向运行中的 Session 提交输入通常引导当前 Turn；若 Turn 在消费输入前结束，消息可能转入新 Turn，客户端需按实际事件与 Turn ID 跟踪归属。
- **环境能力**：`environment.type=none` 不提供 Shell、文件读写等内置工具；需要文件、命令或环境侧 MCP 时，须按 Environments 文档创建托管环境。
- **SSE 断线**：中断后不依赖断线重放，应重新拉取 Session、Turns、Items 对齐状态。
- **写请求重试**：429/5xx 重试前先确认幂等键或资源状态，避免重复创建。
- **密钥安全**：API Key 具有账号级权限，不要提交到代码仓库或公开分享。

> **注意**：[概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) 的 SDK 安装章节未标注 Python 版本要求，版本下限（3.9+）仅在快速开始中给出；另外索引中列出的 Environments、Vaults 及各资源接口的完整参数表未包含在本页汇总范围内，涉及 `tools`、`environment` 具体字段时请以对应资源文档为准。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



# openai compatible agents api

百炼提供的 OpenAI 兼容 Agents API，允许开发者用 OpenAI SDK 或标准 HTTP 请求创建 Agent、开启 Session、提交任务并通过 SSE 接收执行过程与结果。接口以工作空间专属域名接入，资源模型围绕 Agents / Sessions / Environments / Vaults 组织。本文汇总接入方式、关键参数、调用流程与错误处理要点，完整接口索引见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)。

## 资源与功能组成

| 资源 | 作用 |
| --- | --- |
| Agents | 定义模型、名称、指令（instructions）与工具，作为可复用的执行模板 |
| Sessions | 一次会话实例，承载多轮 Turn 与 Items（执行历史） |
| Environments | 托管执行环境（沙箱），提供 Shell、文件读写、环境侧 MCP 等能力 |
| Vaults | 凭据存储资源 |

核心能力：创建/删除 Agent、创建 Session 并流式执行、订阅实时事件、查询 Turns 与 Items、在已有 Session 上继续对话。

## 接入准备

### Endpoint

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

- `{workspace_id}` 替换为实际工作空间 ID（形如 `ws_xxxxxxxxxxxx`）。
- 当前地域为 `cn-beijing`。
- 请求路径拼接在 Base URL 之后，例如 `POST {Base URL}/agents`。

详见 [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md)。

### 认证

在百炼控制台创建 API Key，配置为环境变量后通过 HTTP Header 携带：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export BASE_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
```

```text
Authorization: Bearer $DASHSCOPE_API_KEY
```

- API Key 必须属于目标工作空间，只能访问该工作空间下的资源。
- 主账号可直接调用全部接口；RAM 子账号需先获得授权。
- 可选发送 `OpenAI-Beta: agents=v1` 以兼容 OpenAI Agents 客户端；服务端**不依赖**该 Header 选择默认值。
- API Key 具有账号级权限，不要提交到代码仓库或公开分享。

权限与请求标识说明见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

### SDK 安装

```bash
pip install openai requests
```

要求 Python 3.9 及以上。客户端初始化：

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)
```

## 关键参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `model` | 创建 Agent | 必填，缺失时返回 400（`param=model`）；需使用当前工作空间可用的模型 |
| `name` | 创建 Agent | Agent 名称 |
| `instructions` | 创建 Agent | 系统指令，控制回答风格与行为 |
| `agent_id` | 创建 Session | 必填，指定使用的 Agent |
| `environment` | 创建 Session | 执行环境；`{"type": "none"}` 表示不创建沙箱 |
| `input` | 创建 Session / 继续会话 | 本轮用户输入 |
| `stream` | 创建 Session | `true` 时在创建响应中直接返回首轮 SSE |
| `limit` / `order` | Turns / Items 列表 | 分页与排序，`order="asc"` 按时间正序 |

> **注意**：快速开始示例中的模型名 `qwen3.8-max` 与百炼常见模型命名不一致，疑为文档笔误或过时值。请以控制台“当前工作空间可用模型”列表为准，不要直接复制该字符串。

## 使用方式

### 1. 创建 Agent

```python
agent = client.beta.agents.create(
    model="<workspace 可用模型>",
    name="quickstart-agent",
    instructions="回答简洁，只输出必要信息。",
)
```

### 2. 创建 Session 并接收流式结果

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

关键事件：`agent.session.created`（获取 Session ID）、`agent.session.turn.output_text.delta`（增量文本）、`agent.session.idle`（本轮结束）。

### 3. 查询历史

```python
turns = client.beta.agents.sessions.turns.list(session_id, limit=20, order="asc")
items = client.beta.agents.sessions.turns.items.list(
    turn.id, session_id=session_id, limit=100, order="asc"
)
```

### 4. 继续会话

```python
with client.beta.agents.sessions.stream(session_id, input="再补充一句。") as stream:
    ...
```

`sessions.stream` 先订阅事件再提交输入，避免漏掉快速回复。调用前确认 Session 已回到 `idle`。

### 5. HTTP / curl 调用

```bash
curl -N -sS -X POST "$BASE_URL/agents/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"agent_id":"agent_xxx","environment":{"type":"none"},"input":"你好","stream":true}'
```

订阅已有 Session 的实时事件：`GET /agents/sessions/{session_id}/events`（不补发历史事件）。

### 6. 清理资源

```python
client.beta.agents.sessions.delete(session_id)
client.beta.agents.delete(agent.id)
```

完整可运行示例见 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)。

## 错误处理与重试

业务错误正文结构：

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

- 按 `error.code` 做程序判断，`message` 不是稳定枚举。
- `param` 为字段路径（如 `environment.type`、`agent.tools[0].transport.type`），跨字段约束或系统错误可能为 `null`。
- error 对象字段顺序不固定，按字段名取值。
- 响应头 `x-request-id` 用于排查；成功响应正文没有统一的 `request_id` 字段。

| HTTP | 处理方式 |
| --- | --- |
| 400 / 401 / 403 / 404 | 修正参数、鉴权或权限，不直接重试 |
| 409 | 重新获取资源状态；同一幂等键需使用相同请求正文 |
| 429 / 500 / 502 / 503 | 指数退避重试；写请求先确认幂等键或资源状态 |

鉴权、工作空间路由、限流类错误可能由网关直接返回，正文结构与业务错误不同，排查时同时看 HTTP 状态、`x-request-id` 与正文。详见 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)。

## 限制与注意事项

- **地域限制**：当前仅 `cn-beijing`，且必须使用工作空间专属域名。
- **`environment.type=none` 无内置工具**：不提供 Shell、文件读写等能力；需要文件、命令或环境侧 MCP 时须创建托管环境。
- **HTTP 201 ≠ 执行完成**：仅表示 Session 与首轮输入已受理，须以 `agent.session.idle` 或 Turn 终态判断本轮结束。
- **SSE 不补发历史**：`GET .../events` 只推送订阅后的事件；断线后应重新拉取 Session、Turns、Items，不要依赖断线重放。
- **运行中追加输入的归属不确定**：消息通常引导当前 Turn，但若 Turn 在消费输入前结束，可能转入新 Turn，客户端需按实际事件与 Turn ID 跟踪。
- **删除语义不同**：删除 Session 会停止执行并清理公开历史；删除 Agent 只影响后续新建 Session，已有 Session 使用快照不受影响。
- **`OpenAI-Beta` Header 非必需**：仅为客户端兼容，不影响服务端默认行为。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



# openai compatible agents api

百炼平台提供与 OpenAI Agents API 兼容的接口，开发者可以使用标准 OpenAI SDK 创建 Agent、管理 Session，并通过 SSE 流式接收执行结果。该 API 通过工作空间专属域名访问，支持 Agent 生命周期管理、多轮会话、托管环境等能力。

## 核心资源

Agents API 包含以下资源类型（详见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)）：

| 资源 | 说明 |
|------|------|
| **Agents** | 定义模型、指令和工具配置的智能体 |
| **Sessions** | Agent 的执行会话，承载多轮对话和任务状态 |
| **Environments** | 托管运行环境，提供沙箱、Shell、文件读写及 MCP 工具能力 |
| **Vaults** | 密钥与凭据管理 |

## Endpoint 与认证

### Base URL

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

- `workspace_id` 为工作空间 ID（格式 `ws_xxxxxxxxxxxx`），需替换为实际值。
- 当前仅支持 `cn-beijing` 地域。
- 请求路径拼接在 Base URL 之后，例如 `POST {Base URL}/agents`。

### 认证方式

所有请求通过 HTTP Header 携带 API Key（详见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)）：

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

```text
Authorization: Bearer $DASHSCOPE_API_KEY
```

可选发送 `OpenAI-Beta: agents=v1` 以兼容 OpenAI Agents 客户端，但服务端不依赖该 Header 选择默认行为。

### 权限要求

- **主账号**：可直接调用全部接口。
- **RAM 子账号**：需获得相应权限授权。
- API Key 只能访问其归属工作空间下的资源。

> **注意**：API Key 具有账号级权限，不要在公开渠道分享或提交到代码仓库。

## SDK 配置与快速开始

### 安装

```bash
pip install openai requests
```

要求 Python 3.9 及以上版本。

### 初始化客户端

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
```

### 典型调用流程

完整示例见 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)，核心步骤如下：

**1. 创建 Agent**

```python
agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="my-agent",
    instructions="回答简洁，只输出必要信息。",
)
```

关键参数：
- `model`（必填）：工作空间内可用的模型标识，如 `qwen3.8-max`。
- `name`：Agent 名称。
- `instructions`：系统指令。

**2. 创建 Session 并流式接收结果**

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

关键参数：
- `agent_id`（必填）：已创建的 Agent ID。
- `environment`：运行环境配置。`{"type": "none"}` 表示无沙箱，不提供 Shell/文件工具；需要这些能力时须创建托管环境。
- `input`：首轮用户输入。
- `stream`：设为 `true` 时在创建响应中直接返回首轮 SSE 事件流。

> **注意**：HTTP 201 仅表示 Session 和首轮输入已受理，不代表执行完成。应以 `agent.session.idle` 事件或 Turn 终态判断本轮结束。

**3. 继续会话**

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

继续会话前需确认 Session 已回到 `idle` 状态。`sessions.stream` 会先订阅事件再提交输入。

**4. 查询历史**

```python
turns = client.beta.agents.sessions.turns.list(session_id, limit=20, order="asc")
items = client.beta.agents.sessions.turns.items.list(turn_id, session_id=session_id, limit=100, order="asc")
```

**5. 清理资源**

```python
client.beta.agents.sessions.delete(session_id)
client.beta.agents.delete(agent.id)
```

删除 Session 会停止执行并清理历史；删除 Agent 仅影响后续新建 Session，不影响已有 Session 的快照。

## 错误处理

业务错误返回统一的 JSON 结构（详见 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)）：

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

### 常见状态码与处理策略

| HTTP 状态码 | 含义 | 处理方式 |
|-------------|------|----------|
| `400` | 请求参数错误 | 按 `error.param` 修正参数，不重试 |
| `401` | API Key 无效 | 检查 Authorization Header |
| `403` | 权限不足 | 确认工作空间和账号权限 |
| `404` | 资源不存在 | 确认资源 ID 属于当前工作空间且未删除 |
| `409` | 状态冲突 | 重新获取资源状态后决定重试 |
| `429` | 限流 | 指数退避重试 |
| `500/502/503` | 服务端错误 | 指数退避重试；持续失败时提交工单并提供 `x-request-id` |

### 重试要点

- `429`、`5xx`：使用指数退避；写请求先确认幂等键或资源状态。
- `400`、`401`、`403`、`404`：修正请求或权限后再发起，不直接重试。
- SSE 中断：重新获取 Session、Turns 和 Items 恢复状态，不依赖断线重放。

## 限制与注意事项

1. **地域限制**：当前仅支持 `cn-beijing`。
2. **工作空间隔离**：API Key 只能访问归属工作空间的资源，跨工作空间调用会返回 `403` 或 `404`。
3. **环境类型**：`environment.type=none` 不提供沙箱能力（Shell、文件读写、MCP 工具）。需要这些能力时必须创建托管环境。
4. **SSE 订阅不补发历史**：`GET /agents/sessions/{session_id}/events` 仅推送实时事件，断线后需通过 Turns/Items API 补齐。
5. **请求追踪**：响应头 `x-request-id` 用于问题排查，成功响应正文中没有统一的 `request_id` 字段。
6. **网关错误格式差异**：鉴权、路由、限流等错误可能由网关直接返回，JSON 结构可能与业务错误不同，排查时需同时检查 HTTP 状态码、响应头和响应正文。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



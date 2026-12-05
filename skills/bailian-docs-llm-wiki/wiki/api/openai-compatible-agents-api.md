# openai compatible agents api

百炼平台提供的 OpenAI 兼容 Agents API，允许开发者使用标准 OpenAI SDK 创建和管理 Agent、Session，并通过 SSE 流式接收执行结果。该 API 通过工作空间专属域名访问，支持 Agent 生命周期管理、多轮会话、托管环境、文件操作和密钥保险库等能力。当前服务地域为 `cn-beijing`。

## 支持的资源与接口

根据 [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md)，API 覆盖以下核心资源：

| 资源 | 主要端点 | 用途 |
|------|---------|------|
| **Agent** | `POST /agents`、`GET /agents/{agent_id}`、`DELETE /agents/{agent_id}` | 创建、查询、更新、删除可复用 Agent |
| **Session** | `POST /agents/sessions`、`GET /agents/sessions/{session_id}` | 创建会话并提交输入，管理会话生命周期 |
| **Event** | `POST /agents/sessions/{session_id}/events`、`GET .../events`（SSE） | 提交消息/工具结果，订阅实时事件流 |
| **History** | `GET .../turns`、`GET .../items`、`GET .../subagents` | 查询 Turn、Item 和子 Agent 历史 |
| **Environment** | `POST /agents/environments`、模板 CRUD | 创建托管沙箱环境及环境模板 |
| **File** | `POST /agents/file`、`POST .../environments/{id}/files` | 上传源文件并写入环境 |
| **Artifact** | `GET .../artifacts`、`GET .../artifacts/{id}/content` | 查询和下载会话产物 |
| **Vault** | `POST /vaults`、`POST /vaults/{id}/credentials` | 创建密钥保险库和凭据 |

完整接口清单见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) 索引页。

## 认证与 Endpoint

### Endpoint 格式

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

将 `{workspace_id}` 替换为实际工作空间 ID（形如 `ws_xxxxxxxxxxxx`）。API Key 必须属于目标工作空间。

### 认证方式

每个请求通过 HTTP Header 携带 API Key：

```bash
Authorization: Bearer $DASHSCOPE_API_KEY
```

可选发送 `OpenAI-Beta: agents=v1` 以兼容 OpenAI Agents 客户端，但服务端不依赖该 Header 选择默认行为。详细鉴权流程见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

### 权限说明

- **主账号**：可直接调用全部接口。
- **RAM 子账号**：需获得相应权限授权。
- API Key 只能访问其归属工作空间下的资源。

## 关键参数

### 创建 Agent

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | 模型标识，如 `qwen3.8-max` |
| `name` | string | 否 | Agent 名称 |
| `instructions` | string | 否 | 系统指令 |

### 创建 Session

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `agent_id` | string | 是 | 已创建的 Agent ID |
| `environment` | object | 是 | 环境配置，`{"type": "none"}` 表示无沙箱 |
| `input` | string | 是 | 首轮用户输入 |
| `stream` | boolean | 否 | 设为 `true` 时响应直接返回 SSE 流 |

> **注意**：`environment.type=none` 不提供 Shell、文件读写等内置工具。需要这些能力时，须先通过 Environment API 创建托管环境。

## 使用方式

### SDK 安装与初始化

```bash
pip install openai requests
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
```

### 典型调用流程

参考 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)：

**1. 创建 Agent**

```python
agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="my-agent",
    instructions="回答简洁，只输出必要信息。",
)
```

**2. 创建 Session 并流式接收结果**

```python
stream = client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"},
    input="用一句话介绍你自己。",
    stream=True,
)
for event in stream:
    if event.type == "agent.session.turn.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "agent.session.idle":
        break
```

HTTP 201 仅表示 Session 和首轮输入已受理，**不代表执行完成**。以 `agent.session.idle` 事件或 Turn 终态判断本轮结束。

**3. 继续会话**

```python
with client.beta.agents.sessions.stream(session_id, input="再补充一句。") as stream:
    for event in stream:
        if event.type == "agent.session.turn.output_text.delta":
            print(event.delta, end="", flush=True)
        elif event.type == "agent.session.idle":
            break
```

继续会话前须确认 Session 已回到 `idle` 状态。

**4. 清理资源**

```python
client.beta.agents.sessions.delete(session_id)
client.beta.agents.delete(agent.id)
```

删除 Session 会停止执行并清理历史；删除 Agent 只影响后续新建 Session，不影响已有 Session 快照。

### curl 示例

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

根据 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)，业务错误统一返回以下结构：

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

常见状态码与处理方式：

| HTTP 状态码 | 含义 | 建议 |
|------------|------|------|
| `400` | 参数错误 | 按 `param` 字段修正请求 |
| `401` | API Key 无效 | 检查 Authorization Header |
| `403` | 权限不足 | 确认工作空间和账号权限 |
| `404` | 资源不存在 | 确认资源 ID 和工作空间 |
| `409` | 冲突 | 重新获取资源状态后决定重试 |
| `429` | 限流 | 指数退避重试 |
| `500/502/503` | 服务端错误 | 指数退避重试，持续失败提交工单附 `x-request-id` |

## 限制与注意事项

1. **地域限制**：当前仅支持 `cn-beijing`，Endpoint 中的地域不可替换。
2. **工作空间隔离**：API Key 只能访问归属工作空间的资源，跨空间调用会返回 403/404。
3. **SSE 断线不重放**：SSE 中断后需重新查询 Session、Turns 和 Items 获取状态，不能依赖断线重放。
4. **网关错误格式差异**：鉴权、路由、限流等错误可能由网关直接返回，结构与业务错误不同，排查时需同时检查 HTTP 状态码、`x-request-id` 和响应正文。
5. **幂等性**：写请求重试前先确认幂等键或资源状态，避免重复创建。
6. **Python 版本**：SDK 要求 Python 3.9 及以上。
7. **API Key 安全**：API Key 具有账号级权限，不要提交到代码仓库或公开渠道。

## 来源文档

- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



# openai compatible agents api

百炼平台提供 OpenAI 兼容的 Agents API，允许开发者使用标准 OpenAI SDK 创建和管理 Agent、Session，并通过 SSE 流式接收执行结果。该接口通过工作空间专属域名访问，支持多轮会话、历史查询和托管环境配置。

## 支持的模型与功能

Agents API 当前支持百炼平台上的通义千问系列模型（如 `qwen3.8-max`），具体可用模型以工作空间配置为准。核心资源包括：

- **Agents**：定义模型、指令和工具配置
- **Sessions**：管理会话生命周期，支持多轮对话
- **Environments**：配置沙箱环境（Shell、文件读写、MCP 等）
- **Vaults**：密钥管理

详细接口说明参见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) 索引页。

## Endpoint 与认证

### Base URL

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

将 `{workspace_id}` 替换为实际工作空间 ID（格式 `ws_xxxxxxxxxxxx`）。当前地域为 `cn-beijing`。

### 认证方式

所有请求通过 HTTP Header 携带 API Key：

```text
Authorization: Bearer $DASHSCOPE_API_KEY
```

API Key 在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)创建，具有账号级权限，只能访问其归属工作空间下的资源。RAM 子账号需获得相应权限授权后方可调用。详见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

> **注意**：可附加 `OpenAI-Beta: agents=v1` Header 以兼容 OpenAI Agents API 客户端，但该接口不依赖此 Header 选择默认值。

## 快速开始

### 安装 SDK

```bash
pip install openai requests
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
export BASE_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
```

要求 Python 3.9 及以上版本。

### 创建 Agent

```python
from openai import OpenAI
import os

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
- `agent.session.created`：Session 创建完成
- `agent.session.turn.output_text.delta`：增量文本输出
- `agent.session.idle`：本轮执行结束

HTTP 201 表示 Session 和首轮输入已受理，**不表示执行完成**。以 `agent.session.idle` 或 Turn 终态判断本轮结束。完整流程参见 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)。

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

## 关键参数

| 参数 | 说明 |
|------|------|
| `model` | 必填，指定使用的模型名称 |
| `name` | Agent 名称 |
| `instructions` | Agent 系统指令 |
| `environment.type` | 环境类型，`none` 表示无沙箱；需要文件/命令能力时配置托管环境 |
| `stream` | 设为 `true` 时在创建响应中直接返回首轮 SSE |
| `input` | 用户输入文本 |

## 错误处理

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

常见状态码及处理方式：

| HTTP 状态码 | 含义 | 建议 |
|-------------|------|------|
| `400` | 请求参数错误 | 按 `param` 字段修正参数 |
| `401` | API Key 无效 | 检查 Authorization Header |
| `403` | 权限不足 | 确认工作空间和账号权限 |
| `404` | 资源不存在 | 确认资源 ID 正确且未删除 |
| `409` | 冲突 | 确认资源状态后重试 |
| `429` | 限流 | 指数退避重试 |
| `500/502/503` | 服务端错误 | 稍后重试，持续失败提交工单并提供 `x-request-id` |

响应头 `x-request-id` 用于问题排查，务必保留。网关错误（鉴权、路由、限流）的结构可能与业务错误不同，排查时需同时检查 HTTP 状态码、响应头和正文。详见 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)。

## 限制与注意事项

- **SSE 中断恢复**：断线后需重新获取 Session、Turns 和 Items，不支持断线重放历史事件。`GET /agents/sessions/{session_id}/events` 订阅不补发历史。
- **资源清理**：删除 Session 会停止执行并清理公开历史；删除 Agent 只影响后续新建 Session，不影响已有 Session 的快照。
- **幂等性**：写请求遇到 `409` 时，使用相同幂等键和请求正文重试。
- **运行中输入**：运行中发送的消息通常引导当前 Turn；如果 Turn 在消费输入前结束，消息可能转入新 Turn，客户端应以实际事件和 Turn ID 跟踪归属。
- **环境配置**：`environment.type=none` 不提供 Shell、文件读写等内置工具，需要这些能力时须创建托管环境。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



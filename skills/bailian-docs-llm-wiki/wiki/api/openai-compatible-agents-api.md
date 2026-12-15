# openai compatible agents api

百炼平台提供的 OpenAI 兼容 Agents API 允许开发者通过标准的 OpenAI SDK 或 HTTP 请求创建、管理和运行智能体（Agent）。该接口支持会话管理、流式输出及环境配置，旨在简化基于大模型的复杂任务编排与交互流程。

## 核心概念与资源

Agents API 主要围绕以下四个核心资源进行组织：
*   **Agents**：定义模型、指令和工具的智能体配置。
*   **Sessions**：用户与 Agent 之间的对话上下文容器。
*   **Environments**：为 Agent 提供执行沙箱或工具调用的运行时环境。
*   **Vaults**：用于安全存储和管理敏感信息（如 API Key）的密钥库。

详细的接口索引和资源定义可参考 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)。

## 认证与 Endpoint 配置

### Endpoint
所有请求需指向工作空间专属域名，当前地域固定为 `cn-beijing`：
```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```
请将 `{workspace_id}` 替换为实际的工作空间 ID。

### 认证方式
使用 Bearer Token 进行身份验证，API Key 需从百炼控制台获取并配置为环境变量：
```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```
在 HTTP Header 中携带：
```text
Authorization: Bearer $DASHSCOPE_API_KEY
```
> **注意**：虽然部分 OpenAI 客户端可能发送 `OpenAI-Beta: agents=v1` Header，但百炼的 Agents API **不依赖**该 Header 来选择默认行为或版本，鉴权完全由 `Authorization` Header 和工作空间路由决定。详见 [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) 和 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

### SDK 配置
推荐使用 Python 3.9+ 及官方 `openai` SDK。初始化示例如下：
```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
```

## 快速开始：创建 Agent 与会话

以下流程演示如何创建一个简单的 Agent 并通过 SSE（Server-Sent Events）接收流式响应。完整代码示例见 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)。

### 1. 创建 Agent
指定模型（如 `qwen3.8-max`）、名称和系统指令：
```python
agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="quickstart-agent",
    instructions="回答简洁，只输出必要信息。",
)
print(agent.id)
```

### 2. 创建 Session 并流式接收结果
创建会话时直接提交输入并开启流式传输。HTTP 201 仅表示请求受理，需监听 `agent.session.idle` 事件判断本轮结束：
```python
stream = client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"}, # 无沙箱环境
    input="用一句话介绍你自己。",
    stream=True,
)

for event in stream:
    if event.type == "agent.session.turn.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "agent.session.idle":
        break
```

### 3. 继续会话
若需在同一 Session 中追加消息，使用 `sessions.stream` 方法。注意先确认 Session 状态已回到 `idle`：
```python
with client.beta.agents.sessions.stream(
    session_id,
    input="再补充一句。",
) as stream:
    for event in stream:
        # 处理事件...
        pass
```

## 错误处理与调试

当 API 调用失败时，响应体包含标准化的错误结构。排查问题时务必保留响应头中的 `x-request-id`。

### 常见错误码
| HTTP 状态码 | 错误类型 | 建议操作 |
| :--- | :--- | :--- |
| 400 | `invalid_request_error` | 检查参数格式，如 `model` 是否存在 |
| 401 | `authentication_error` | 确认 API Key 有效且属于当前工作空间 |
| 404 | `not_found_error` | 确认资源 ID 存在且未被删除 |
| 429 | 网关限流 | 降低请求频率，使用指数退避重试 |
| 5xx | `server_error` | 稍后重试，持续失败请提交工单并提供 `x-request-id` |

详细错误字段说明及重试策略请参考 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)。

## 限制与注意事项

1.  **权限隔离**：API Key 只能访问其归属工作空间下的资源。RAM 子账号需获得相应授权后方可调用。
2.  **SSE 断线重连**：SSE 连接中断后，**不支持**自动补发历史事件。客户端应重新获取 Session、Turns 和 Items 的状态来恢复上下文。
3.  **资源清理**：删除 Session 会停止执行并清理公开历史；删除 Agent 仅影响后续新建的 Session，不影响已有 Session 的快照。
4.  **环境依赖**：若需要使用文件读写、Shell 命令或 MCP 工具，必须创建托管环境（Environment），默认的 `{"type": "none"}` 不提供这些能力。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



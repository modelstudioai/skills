# openai compatible agents api

百炼平台提供的 OpenAI 兼容 Agents API 允许开发者通过标准的 OpenAI SDK 或 HTTP 请求，创建和管理具备自主执行能力的智能体（Agent）。该接口支持会话管理、[流式输出](../concepts/streaming-output.md)及环境配置，旨在简化从模型调用到复杂任务编排的开发流程。

## 核心概念与资源

Agents API 主要围绕以下四个核心资源进行组织：
*   **Agents**：定义智能体的行为逻辑，包括使用的模型、系统指令（instructions）和工具配置。
*   **Sessions**：代表一次具体的对话或任务执行上下文，负责维护状态和历史记录。
*   **Environments**：为 Agent 提供运行沙箱，支持文件读写、Shell 命令执行等能力（可选）。
*   **Vaults**：用于安全存储敏感信息（如 API Key），供 Agent 在运行时调用。

详细的接口索引和资源定义请参考 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)。

## 认证与 Endpoint 配置

### Endpoint
所有请求需指向工作空间专属域名，当前地域固定为 `cn-beijing`：
```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```
其中 `{workspace_id}` 需替换为实际的工作空间 ID（格式如 `ws_xxxxxxxxxxxx`）。

### 认证方式
使用 Bearer Token 进行身份验证，API Key 需在百炼控制台获取并妥善保管。
```bash
Authorization: Bearer $DASHSCOPE_API_KEY
```
> **注意**：虽然部分 OpenAI 客户端可能发送 `OpenAI-Beta: agents=v1` Header，但百炼的 Agents API **不依赖**该 Header 来选择默认值或启用功能，鉴权仅依靠 `Authorization` Header。具体权限说明见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

### SDK 配置
推荐使用 Python 3.9+ 环境，安装 `openai` 库后按如下方式初始化客户端：
```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
```

## 快速开始：创建 Agent 与会话

以下是创建一个简单 Agent 并通过 SSE（Server-Sent Events）接收流式响应的标准流程。完整示例代码参见 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md)。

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
创建会话时提交初始输入，并开启 `stream=True` 以实时获取生成内容：
```python
session_id = None
stream = client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"}, # 若不涉及工具执行，可设为 none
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
HTTP 201 状态码仅表示请求已受理，不代表执行完成。应以 `agent.session.idle` 事件作为本轮结束的标志。

### 3. 继续会话
若需在同一上下文中追加输入，可使用 `sessions.stream` 方法。注意确认前一轮 Session 已处于 `idle` 状态。

## 错误处理与重试策略

当 API 调用失败时，响应体将包含结构化的错误信息。排查问题时务必保留响应头中的 `x-request-id`。详细错误码对照表见 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)。

### 常见错误类型
| HTTP 状态码 | 错误类型 | 建议操作 |
| :--- | :--- | :--- |
| 400 | `invalid_request_error` | 检查参数格式，如 `model` 是否存在、必填项是否缺失。 |
| 401 | `authentication_error` | 确认 API Key 有效且未过期。 |
| 403 | 网关错误 | 确认账号对目标工作空间有访问权限。 |
| 404 | `not_found_error` | 确认资源 ID 存在且属于当前工作空间。 |
| 429 | 限流错误 | 降低请求频率，采用指数退避策略重试。 |
| 5xx | 服务端错误 | 稍后重试；若持续失败，携带 `x-request-id` 提交工单。 |

### 重试建议
*   **幂等性**：对于写操作（如创建 Agent），若遇到网络超时或 5xx 错误，建议使用相同的幂等键重试，以避免重复创建资源。
*   **SSE 中断**：若流式连接意外断开，不要依赖自动重放。应重新查询 Session 的历史 Turns 和 Items 以恢复状态。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api)
- [概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview)
- [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-authentication)
- [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-quickstart)
- [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-errors)



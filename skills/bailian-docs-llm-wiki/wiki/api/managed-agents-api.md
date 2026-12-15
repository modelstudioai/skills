# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，由平台全权托管会话管理、沙箱环境、工具执行及事件流处理。开发者可通过 REST 接口或 SDK 快速构建具备代码执行、文件操作及长期记忆能力的复杂智能体应用。本文档汇总了该 API 的核心架构、接入方式、关键参数及常见错误处理机制。

## 核心概念与资源模型

Managed Agents API 采用分层资源模型，主要包含以下核心对象：

*   **Agent**：定义智能体的行为逻辑，包括绑定的模型（如 `qwen-plus`）、系统提示词（System Prompt）及可用工具配置。
*   **Environment**：提供隔离的执行沙箱，支持云端托管（`cloud`）。若配置了预装包（apt/pip/npm），需等待预热完成后方可创建 Session。
*   **Session**：绑定特定 Agent 和 Environment 的交互实例，支持多轮对话并保留上下文状态。
*   **Event**：会话中的原子交互单元，包括用户输入消息、工具调用请求、执行结果及状态变更通知。

详细的功能模块划分可参考 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 中的目录结构，涵盖从基础 CRUD 到高级动态工作流（Dynamic Workflow）的全链路能力。

## 认证与 Endpoint 配置

### 鉴权方式
所有请求必须通过 HTTP Header 携带 API Key 进行身份验证。API Key 具有账号级权限，请妥善保管。

```text
Authorization: Bearer <your-api-key>
```

获取方式及权限说明详见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)。注意，RAM 子账号需获得相应授权后方可调用。

### Endpoint 基地址
API 基地址需根据工作空间 ID 和地域动态拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

*   `workspace_id`：形如 `ws_xxxxxxxxxxxx`，可在百炼控制台右上角查看。
*   `region`：当前仅支持 `cn-beijing`。

## 使用方式与 SDK 集成

### 直接调用 REST API
适用于对网络库无特殊依赖的场景。请求体为 JSON 格式，响应头中始终包含 `x-request-id` 用于问题排查。列表接口支持分页，默认 `limit=20`，最大 `100`（Session 资源例外，最大 `1000`）。

### SDK 集成
推荐使用官方 SDK 以简化流式连接管理和类型定义。

| SDK 语言 | 最低版本要求 | 高级功能版本要求 |
| :--- | :--- | :--- |
| Python | v1.26.2+ | v1.27.7+ (支持会话级 Agent 覆盖、MCP 请求头) |
| Java | v2.22.24+ | v2.23.2+ (支持会话级 Agent 覆盖、MCP 请求头) |

> **注意**：
> 在 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) 和 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) 中均提到，若需使用“会话级智能体配置覆盖”或“会话级 MCP 请求头”，必须升级至上述高级版本。直接调用 REST 接口不受此限制。

### 典型交互流程
1.  **创建资源**：依次创建 Agent、Environment，获取对应 ID。
2.  **建立 Session**：绑定 Agent 和 Environment ID 创建会话。
3.  **订阅事件流**：通过 `GET /sessions/{id}/events/stream` 建立 SSE 连接。**务必确认 HTTP 连接就绪后**再提交任务，因为 SSE 不回放历史事件。
4.  **发送任务**：向 `POST /sessions/{id}/events` 提交用户消息。
5.  **接收结果**：解析 SSE 推送的事件，根据 `session_status` 判断执行结果。

## 关键参数与会话状态

### 会话状态机
理解 Session 的状态流转对于正确处理异步任务至关重要。以下是常见的状态组合及其含义：

| Session 状态 | Stop Reason | 含义与后续动作 |
| :--- | :--- | :--- |
| `running` | `null` | 正在执行中，继续接收事件。 |
| `idle` | `end_turn` | 本轮正常完成，可复用同一 Session 发起下一轮。 |
| `idle` | `requires_action` | 等待工具审批（Human-in-the-loop），需处理审批或中断。 |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败，需检查错误详情。 |
| `terminated` | - | 会话已终止，不可继续使用。 |

> **注意**：
> Message 顶层的 `status=completed` 仅表示单条消息传输完整，**不代表** Session 整体执行结束。请以 `session_status` 事件为准。

### 环境预热
创建 Environment 时若指定了预装包，平台会异步安装依赖。在预热完成前创建 Session 会返回 `invalid_parameter` 错误。建议在生产环境中预先创建并复用 Environment，或在代码中加入轮询检查机制。

## 错误处理

当调用出错时，服务返回标准 JSON 错误结构。业务错误与网关层错误的响应格式略有不同，需注意区分。

```json
{
  "type": "error",
  "error": {
    "code": "AGENT_001",
    "message": "智能体不存在"
  },
  "request_id": "35feaacc-7914-948f-a38e-010bf8095bc1"
}
```

常见错误码及 HTTP 状态码对照表请参考 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)。

*   **401 InvalidApiKey**：API Key 无效或未携带。
*   **403 Endpoint.AccessDenied**：工作空间不存在或无权限。
*   **404 AGENT_001**：指定的 Agent ID 不存在。
*   **429 Too Many Requests**：触发限流，请实施指数退避重试策略。

排查问题时，请务必记录响应头中的 `x-request-id`，以便联系技术支持定位具体请求日志。

## 来源文档

- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)



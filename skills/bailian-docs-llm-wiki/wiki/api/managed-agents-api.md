# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，由平台全权管理会话状态、沙箱环境、工具执行及事件流。开发者通过 REST 接口或 SDK 创建 Agent 与 Environment，开启 Session 后即可提交任务并实时接收执行结果。该 API 采用工作空间隔离机制，支持多轮交互与上下文保留，适用于构建复杂的自动化智能体应用。

## 核心概念与资源模型

Managed Agents API 围绕以下核心资源构建：
*   **Agent**：定义智能体的行为逻辑，包括使用的模型（如 `qwen-plus`）、系统提示词等。通常创建一次后长期复用。
*   **Environment**：智能体运行的沙箱环境，支持云端托管（`cloud`）。若配置了预装包（apt/pip/npm），需等待预热完成后方可使用。
*   **Session**：绑定特定 Agent 和 Environment 的会话实例。同一 Session 支持多轮交互并保留上下文，状态在 `idle` 时不会自动删除。
*   **Event**：用户输入与智能体输出的载体。通过 SSE（Server-Sent Events）流式传输，包含消息内容、状态变更及工具调用详情。

详细的功能模块列表可参考 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 中的目录结构，涵盖从基础 CRUD 到高级部署的所有接口。

## 认证与接入方式

所有请求必须通过 HTTP Header 携带 API Key 进行鉴权。API Key 具有账号级权限，请妥善保管。

```bash
Authorization: Bearer <your-api-key>
```

获取 API Key 及权限配置的详细说明，请参阅 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)。注意，RAM 子账号需获得相应授权后才能调用接口。

### Endpoint 格式

API 基地址根据工作空间 ID 和地域动态拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

*   `workspace_id`：形如 `ws_xxxxxxxxxxxx`，可在百炼控制台右上角查看。
*   `region`：当前仅支持 `cn-beijing`。

## 关键参数与请求规范

### 通用请求约定
*   **Content-Type**：请求体必须为 JSON，Header 设置为 `application/json`。
*   **分页参数**：列表端点支持 `limit`（默认 20，最大 100）和 `page`。响应中若不含 `next_page` 字段，表示已到达末页。
    > **注意**：会话资源列表的分页参数例外，其 `limit` 取值范围为 1～1000，默认值为 100。此差异详见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)。
*   **追踪标识**：每次响应均携带 `x-request-id` 头，用于定位具体请求日志。

### SDK 版本要求
除直接调用 REST 接口外，推荐使用 Python 或 Java SDK。不同功能对 SDK 版本有严格要求：
*   **基础功能**：Python SDK ≥ v1.26.2，Java SDK ≥ v2.22.24。
*   **高级功能**（会话级 Agent 配置覆盖、MCP 请求头）：Python SDK ≥ v1.27.7，Java SDK ≥ v2.23.2。
    > **注意**：若使用旧版 SDK 调用高级功能可能会失败，建议始终升级至最新版本。直接调用 REST 接口不受此版本限制。

## 典型使用流程

完整的智能体交互流程如下，具体代码示例可参考 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md)：

1.  **创建 Agent**：指定 `name`、`model` 和 `system` 提示词。
2.  **创建 Environment**：指定 `config.type=cloud`。若配置了依赖包，需轮询状态直至 `ready`，否则创建 Session 会报错 `invalid_parameter`。
3.  **创建 Session**：绑定 `agent_id` 和 `environment_id`。
4.  **建立 SSE 连接**：订阅 `/sessions/{id}/events/stream`。**务必确认 HTTP 连接就绪后**再提交任务，因为 SSE 不回放历史事件。
5.  **发送 Event**：向 `/sessions/{id}/events` POST 用户消息。HTTP 200 仅表示入队成功，实际执行结果通过 SSE 异步返回。
6.  **解析状态**：监听 `session_status` 事件。
    *   `idle` + `end_turn`：本轮正常完成。
    *   `idle` + `requires_action`：等待工具审批。
    *   `terminated`：会话终止，不可继续。

## 错误处理与注意事项

当调用出错时，服务返回标准错误结构。业务错误码（如 `AGENT_001`）位于 `error.code` 字段，而网关层错误（如鉴权失败）则直接返回扁平结构。

常见错误场景包括：
*   **401 InvalidApiKey**：未携带或 API Key 无效。
*   **403 Endpoint.AccessDenied**：工作空间不存在或无权限。
*   **409 Conflict**：当前资源状态不允许执行操作（如在 Environment 未就绪时创建 Session）。
*   **429 Too Many Requests**：请求频率超限。

更多错误码对照表及排查建议，请参考 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)。

> **注意**：在 Java SDK 中，`Message` 和 `ClientEvents` 类位于 `.message` 包，而非 `.model` 包；SDK 流类位于 `.resource` 包。导入路径错误会导致编译失败。

## 来源文档

- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)



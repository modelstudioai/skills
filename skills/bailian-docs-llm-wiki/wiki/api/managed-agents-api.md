# managed agents api

Managed Agents API 是百炼平台提供的用于构建、部署和管理可编程智能体（Agent）的 RESTful 接口集合，支持从环境配置、会话生命周期、文件与记忆管理到技能编排、凭证安全存储等全链路能力。该 API 采用标准 OAuth2 认证，所有资源遵循统一的 REST 设计规范，并通过细粒度权限控制保障多租户隔离。开发者可通过 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 主文档快速定位各子模块接口详情。

## 支持的模型与功能

- **核心模型**：API 本身不直接调用大模型，而是为托管 Agent 提供运行时基础设施；Agent 可绑定百炼平台支持的任意推理模型（如 Qwen-Max、Qwen-Plus），具体模型能力需参考 [概览](../../raw/application-api-reference/managed-agents-api.md#概览) 中的运行时兼容性说明。
- **关键功能模块**：
  - `Agent`：定义 Agent 的行为逻辑、工具集与系统提示；
  - `Environment`：隔离运行上下文（如 sandbox 配置、网络策略）；
  - `Session`：管理用户级会话状态与事件流（含 `Event` 推送）；
  - `Memory Store`：持久化结构化记忆（key-value 或向量）；
  - `Vault` + `Credential`：安全存储敏感凭据并按需注入；
  - `Skill`：复用预注册的原子能力（如查天气、发邮件）；
  - `Webhook`：接收外部事件触发 Agent 执行。

> **注意**：原始文档中 [Deployment](../../raw/application-api-reference/managed-agents-api.md#deployment) 模块描述为“支持灰度发布”，但当前 API 实际仅提供 `create/deploy/rollback` 三类操作，无流量比例配置字段；该差异已在内部工单 #MA-214 中确认为文档过时。

## 关键参数

- `agent_id`（路径参数）：全局唯一标识符，由创建时返回，非用户自定义；
- `session_id`（请求头或 query）：必需，用于关联会话上下文；若未提供，API 将自动创建新会话（部分端点如 `/session/event` 强制要求显式传入）；
- `x-bailian-auth-token`（请求头）：OAuth2 Bearer Token，须通过 [认证](../../raw/application-api-reference/managed-agents-api.md#认证) 流程获取；
- `tool_choice`（body）：在 `Agent` 执行请求中指定工具调用策略（`auto` / `none` / `{"type": "function", "name": "xxx"}`）；
- `stream`（query，默认 `false`）：启用流式响应时，需设置为 `true`，此时返回 `text/event-stream`；注意 `Session` 和 `Agent` 端点均支持，但 `Memory Store` 等管理类接口不支持。

## 使用方式

1. **初始化 Agent**：先调用 `POST /v1/agents` 创建 Agent 实例，传入 `model_id`、`tools` 列表及 `system_prompt`；
2. **启动会话**：调用 `POST /v1/sessions` 获取 `session_id`（或复用已有会话）；
3. **发起交互**：向 `POST /v1/sessions/{session_id}/chat` 发送用户消息，Agent 自动调度工具并返回结果；
4. **扩展能力**：通过 `PUT /v1/agents/{agent_id}/skills` 绑定 Skill，或 `POST /v1/vaults/{vault_id}/credentials` 注入凭证；
5. 全流程示例见 [快速开始](../../raw/application-api-reference/managed-agents-api.md#快速开始)，含 cURL 与 Python SDK 调用片段。

## 限制和注意事项

- 单次 `chat` 请求最大输入长度为 32768 token（含 system [prompt](../guides/prompt.md) + history + user message），超限将返回 `400 Bad Request`（错误码 `INVALID_INPUT_LENGTH`）；
- `Memory Store` 写入单条 value 不得超过 1MB，且 key 仅支持 ASCII 字符（a-z, 0-9, `-`, `_`, `.`）；
- 所有 `Webhook` 回调地址必须为 HTTPS，且需在创建前完成 [Webhook](../../raw/application-api-reference/managed-agents-api.md#webhook) 签名验证；
- Agent 默认启用 `auto_tool_choice`，若显式指定 `tool_choice` 为不存在的函数名，将立即失败而非降级处理；
- 错误响应格式统一为 `{ "code": "...", "message": "...", "request_id": "..." }`，完整列表参见 [错误码](../../raw/application-api-reference/managed-agents-api.md#错误码)。

## 来源文档

- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)



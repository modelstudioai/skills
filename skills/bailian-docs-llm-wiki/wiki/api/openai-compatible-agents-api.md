# openai compatible agents api

百炼平台提供的 OpenAI 兼容 Agents API 是一套遵循 OpenAI API 协议规范的智能体服务接口，支持通过标准 REST 调用创建、管理及运行具备工具调用、多步推理和状态保持能力的 AI Agent。该 API 与 OpenAI 的 `chat.completions` 接口高度对齐，同时扩展了 Agent 生命周期管理（如 Session、Environment、Vault）等关键能力。详细设计目标和协议兼容性说明见 [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)。

## 支持的模型与功能

- **模型支持**：当前仅支持百炼专属 Agent 模型（如 `qwen-plus-agents`、`qwen-max-agents`），不兼容通用文本生成模型（如 `qwen-turbo`）。模型需显式启用 Agent 模式，且必须通过 `tools` + `tool_choice` 参数触发[函数调用](../concepts/function-calling.md)流程。
- **核心功能**：
  - 多轮会话状态持久化（Session 级别上下文管理）
  - 工具注册与动态调用（支持 HTTP Webhook、内置插件、自定义函数）
  - 安全凭证隔离（Vault）与执行环境沙箱（Environment）
  - 异步流式响应（`stream: true`）与同步阻塞响应双模式

> **注意**：[概览](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-overview.md) 中提及的“支持任意 OpenAI 兼容模型”为过时描述；实际仅限百炼标注为 `-agents` 后缀的专用模型，该差异已在 [错误码](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md) 文档的 `400 BAD_MODEL` 错误说明中明确修正。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | ✓ | 必须为 `-agents` 后缀模型名，例如 `qwen-max-agents` |
| `messages` | array | ✓ | 首条消息必须为 `role: "user"`，系统消息（`role: "system"`）可声明 agent 行为约束 |
| `tools` | array | ✗（但启用 tool call 必填） | OpenAI 格式工具定义列表，含 `type`, `function.name`, `function.description`, `function.parameters` |
| `tool_choice` | string / object | ✗（默认 `auto`） | 可设为 `"none"`, `"auto"` 或 `{"type": "function", "function": {"name": "xxx"}}` |
| `session_id` | string | ✗（推荐） | 显式指定 Session ID 以复用上下文；未提供则由服务端生成新 session |
| `environment_id` | string | ✗ | 指定执行环境（如 `prod-v1`），影响工具可用性与网络策略 |

## 使用方式

1. **认证**：使用 Bearer Token，Header 中携带 `Authorization: Bearer <api_key>`，密钥需在百炼控制台「API 密钥」中申请，并确保已开通 Agents 权限 —— 具体流程参见 [认证](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。
2. **创建 Agent 会话**：向 `POST /v1/agents/sessions` 发送请求初始化 session（可选），或直接在 `/v1/chat/completions` 请求中传入 `session_id`。
3. **发起调用**：向 `POST /v1/chat/completions` 提交标准 OpenAI 格式 payload，服务端自动识别并路由至 Agents 执行引擎。
4. **处理响应**：响应结构与 OpenAI 一致，含 `choices[].message` 和 `choices[].delta`（流式），当触发工具调用时，`message.tool_calls` 字段返回结构化调用指令。

## 限制和注意事项

- 单次请求最大 `messages` 数量为 50 条；单个 `tool_call` 的 `function.arguments` JSON 字符串长度上限为 16KB。
- Session 默认 TTL 为 24 小时，超时后上下文自动清理；长期运行任务需主动调用 `/v1/agents/sessions/{id}/extend` 延期。
- Vault 中存储的敏感凭证（如 API Key）仅在绑定的 Environment 内部可访问，不可跨 environment 泄露。
- 不支持 `response_format`（如 `{"type": "json_object"}`）参数，该字段将被忽略 —— 此行为与 [快速开始](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-quickstart.md) 示例一致，但与部分旧版 SDK 文档存在表述冲突，请以实际 API 响应为准。

## 来源文档

- [Agents API](../../raw/application-api-reference/openai-compatible-agents-api.md)



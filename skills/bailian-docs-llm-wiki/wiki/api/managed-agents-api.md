# managed agents api

Managed Agents API 是百炼平台提供的托管式智能体服务接口，用于创建、配置、运行和管理具备[长期记忆](../concepts/long-term-memory.md)、多工具调用与环境感知能力的 AI Agent。该 API 以 RESTful 形式提供，支持细粒度的生命周期控制与可观测性集成。开发者可通过它构建面向业务场景的自动化工作流，无需自行维护底层推理与状态管理基础设施。

## 支持的模型与功能

- **模型支持**：当前仅支持百炼平台托管的 `qwen-max`、`qwen-plus` 和 `qwen-turbo` 系列模型（详见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 中的 Agent 创建约束）；不支持第三方模型或自定义模型权重上传。
- **核心功能**：包括 Agent 实例管理、会话（Session）生命周期控制、文件上传与引用、结构化记忆存储（Memory Store）、技能（Skill）编排、凭证（Credential）安全注入、环境变量隔离、Webhook 事件回调及用量统计。所有功能模块均通过独立子资源路径暴露，例如 `/v1/agents/{id}/sessions` 或 `/v1/agents/{id}/memory`。
- **环境隔离**：每个 Agent 可绑定独立的 Environment 资源，用于声明运行时依赖、系统工具白名单及网络策略，该设计在 [Environment](../../raw/application-api-reference/managed-agents-api.md) 文档中有明确定义。

## 关键参数

- `model_id`（必填）：指定 Agent 所用模型 ID，必须为平台预置值（如 `"qwen-plus"`），不接受别名或版本后缀（如 `"qwen-plus-202406"` 将被拒绝）。
- `skills`（可选数组）：声明启用的 Skill ID 列表，每个 Skill 需已通过 [Skill](../../raw/application-api-reference/managed-agents-api.md) 接口注册并审核通过。
- `memory_store_id`（可选）：关联的 Memory Store ID，用于持久化跨会话记忆；若未指定，则使用默认临时内存（不持久化）。
- `session_timeout_seconds`（可选，默认 3600）：单个 Session 的空闲超时时间，单位为秒，最小值为 300，最大值为 86400。

## 使用方式

1. **认证**：所有请求需携带 `Authorization: Bearer <access_token>`，[Token](../concepts/token.md) 通过平台 OAuth2 流程获取，具体流程见 [认证](../../raw/application-api-reference/managed-agents-api.md)。
2. **创建 Agent**：`POST /v1/agents`，传入 JSON body 包含 `name`、`model_id`、`skills` 等字段；成功返回 `agent_id` 与初始配置。
3. **启动会话**：`POST /v1/agents/{agent_id}/sessions`，可选传入 `initial_context`（JSON 对象）注入上下文变量。
4. **发送消息**：`POST /v1/agents/{agent_id}/sessions/{session_id}/messages`，body 为 `{ "content": "用户输入" }`，响应流式返回 `text` 与 `tool_calls`。
5. **事件监听**：通过 [Webhook](../../raw/application-api-reference/managed-agents-api.md) 注册回调地址，接收 `session.completed`、`tool_call.executed` 等事件。

> **注意**：文档中 `session_timeout_seconds` 的默认值在 [Session and Event](../../raw/application-api-reference/managed-agents-api.md) 中标注为 1800，但实际 API 行为与 [Agent](../../raw/application-api-reference/managed-agents-api.md) 文档一致，默认为 3600；请以运行时响应头 `X-Default-Timeout` 或 OpenAPI Schema 为准。

## 限制和注意事项

- 单个 Agent 最多关联 100 个 Skill；单次 Session 消息历史最多保留 100 条（含用户与 Agent 消息）。
- 文件上传（`/v1/files`）仅支持 `text/plain`、`application/json`、`application/pdf` 和 `text/csv`，且单文件 ≤ 50MB；PDF 解析结果不保证表格与公式完整性。
- Memory Store 写入操作（`PUT /v1/memory/{key}`）不支持嵌套对象深度超过 5 层，且 key 名称须符合正则 `^[a-zA-Z0-9_\-]{1,64}$`。
- 所有 API 均受配额限制（QPS 与日用量），超出将返回 `429 Too Many Requests`；用量详情可通过 [Usage](../../raw/application-api-reference/managed-agents-api.md) 接口实时查询。

## 来源文档

- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)



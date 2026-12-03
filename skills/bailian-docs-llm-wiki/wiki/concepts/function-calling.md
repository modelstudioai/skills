# 函数调用

函数调用（Function Calling）是百炼平台中让大模型具备**主动识别用户意图、生成结构化工具调用请求、并交由外部系统执行**的关键能力。它不是模型的被动文本生成，而是模型在推理过程中自主决策“需要调用哪个函数、传入哪些参数”，从而实现搜索、计算、数据库查询、API 集成等真实世界操作。

## 在百炼平台的不同场景中，这个概念如何使用

函数调用能力在百炼中并非全局统一支持，其可用性、实现方式和控制粒度因调用路径而异：

- **OpenAI 兼容 Chat Completions 接口（`/v1/chat/completions`）**：  
  不原生支持函数调用。模型仅输出自然语言响应；若需工具能力，开发者必须自行解析响应中的语义（如识别“查天气”意图），构造函数参数，并同步调用对应服务。**适用于完全自主控制调用逻辑的场景**。

- **OpenAI 兼容-Responses 接口（`/v1/responses`）**：  
  原生支持函数调用，且为**推荐首选路径**。模型直接返回标准 `tool_calls` 字段（含 `function.name` 和 `function.arguments`），平台自动维护对话状态与工具执行上下文。内置联网搜索、代码解释器等工具链即基于此机制。**适合快速构建智能助手，无需手写解析逻辑**。

- **Agent 开发（Managed / Flow / Harness）**：  
  函数调用是 Agent 的核心行为范式。开发者通过 `tools` 参数声明可用函数列表（格式符合 OpenAI 工具规范），Agent 运行时自动规划、调用、观察结果并继续推理。Harness Agent 还支持在沙箱中定义任意 Python 函数作为工具。**适用于复杂任务编排与自主决策系统**。

- **Agent Governance（治理模式）**：  
  在启用 `governance_enabled: true` 时，函数调用受严格管控：必须显式配置 `tool_whitelist`，未授权的工具调用将被拦截并返回 `403`；同时支持熔断、审计与安全过滤。**适用于对工具调用安全性、合规性有强要求的企业级应用**。

- **不支持场景**：  
  `qwen-turbo` 等轻量模型、Embedding 模型、多模态 VL 模型（如 `qwen3-vl-plus`）及所有异步任务类接口（如文生图、语音合成）**均不支持函数调用**。实时流式模型（AOQ）也暂未开放该能力。

## 关键参数和配置

| 参数 | 作用域 | 说明 |
|------|--------|------|
| `tools` | `responses`, `agent` 调用 | 必填（启用函数调用时）。数组格式，每个元素为 `{ "type": "function", "function": { "name": "...", "description": "...", "parameters": { ... } } }`。参数 schema 需符合 JSON Schema 规范。 |
| `tool_choice` | `responses`, `agent` 调用 | 可选。控制调用策略：<br>• `"auto"`（默认）：模型自主决定是否及调用哪个工具；<br>• `"none"`：禁止调用任何工具；<br>• `{"type": "function", "function": {"name": "xxx"}}`：强制调用指定函数。 |
| `tool_whitelist` | `agent governance` | 可选但关键。字符串数组，如 `["search_web", "get_weather"]`。仅当 `governance_enabled: true` 时生效，用于白名单管控。空数组表示禁止所有调用。 |
| `max_execution_steps` | `agent governance` | 可选，默认 `15`。限制单次 Agent 执行中函数调用+思考的总步数，防死循环。 |
| `model` | 全局 | 必填。**仅 `qwen-max`、`qwen-plus`、`qwen3`、`qwen2.5-72B-Instruct` 等指定模型支持函数调用**；`qwen-turbo` 明确不支持。 |

> ⚠️ 注意：  
> - `tools` 列表中的 `function.name` 必须与后端实际注册或实现的工具名**完全一致（大小写敏感）**；  
> - `responses` 接口会自动处理 `tool_calls` → 执行 → `tool_result` → 模型续写全流程；而 `chat/completions` 接口返回的 `tool_calls`（如有）仅为模拟字段，**不会触发真实调用**；  
> - 使用 `responses` 或 Agent 时，务必通过百炼控制台确认所选模型已开通函数调用权限。

## 面向开发者，简洁实用

- ✅ **快速上手**：优先选用 `/v1/responses` 接口 + `qwen-plus` 模型，传入 `tools` 和 `messages`，直接获取 `tool_calls` 响应，无需解析文本。  
- ✅ **安全上线**：生产环境务必启用 `agent governance`，配置 `tool_whitelist` 并监控 `x-governance-audit-id` 审计日志。  
- ❌ **避免踩坑**：不要在 `qwen-turbo` 上尝试 `tools` 参数；不要在 `chat/completions` 接口中依赖 `tool_calls` 字段做真实调度；不要跨地域混用 `api_key` 与 `base_url`。  
- 🔧 **调试建议**：使用 Playground 测试工具声明与响应格式；开启 `stream: false` 获取完整 JSON 响应；检查响应中 `finish_reason` 是否为 `"tool_calls"` 以确认调用触发成功。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [more about models](../api/more-about-models.md)
- [agent development](../guides/agent-development.md)
- [agent governance](../guides/agent-governance.md)



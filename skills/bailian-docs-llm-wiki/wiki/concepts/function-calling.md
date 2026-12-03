# 函数调用

函数调用（Function Calling）是百炼平台支持的一种结构化工具协同能力，指大模型在理解用户意图后，主动生成符合预定义 Schema 的函数调用请求（而非自由文本），交由外部系统执行并返回结果，从而实现 AI 与业务系统的安全、可控、可验证集成。

## 在百炼平台的不同场景中，这个概念如何使用

函数调用在百炼平台中并非单一接口能力，而是贯穿多个服务层级的横切能力，具体使用方式依场景而异：

- **标准文本生成接口（`text-generation/generation`）**：  
  通过在 `input.messages` 中提供带 `function` 描述的 system prompt，并设置 `parameters.response_format = {"type": "json_object"}`，配合明确指令（如“请以 JSON 格式输出函数调用”），可触发模型生成类函数调用的结构化 JSON。但该方式**无自动解析与执行机制**，需开发者自行提取、校验、调用并拼回响应。

- **Agent 服务（`/v3/agents/{agent_id}/chat`）**：  
  这是函数调用的**原生、完整支持场景**。开发者通过 `tools` 字段声明工具列表（含 `function.name`、`description` 和严格 JSON Schema 的 `parameters`），并可选设置 `parameters.tool_choice`（`"auto"`/`"none"`/指定名称）。模型将自动选择工具、填充参数，平台按 SSE 流式返回 `event: tool_call` 事件；开发者执行工具后，须将结果以 `tool_response` 形式再次提交，由 Agent 自动续写推理。整个过程支持最多 5 层嵌套调用。

- **意图理解专用模型（`tongyi-intent-detect-v3`）**：  
  专为轻量级路由与编排设计。需在 `system` 消息中显式声明 `Response in INTENT_MODE.`，并提供工具定义；模型返回 `<intent>...</intent>` 或 `<function>...</function>` 包裹的结构化内容，需开发者正则解析后调用。不依赖 SSE，响应为普通 JSON，适合低延迟决策场景。

- **其他专用模型（如 `gui-plus`、`qwen-deep-research`）**：  
  当前**不原生支持函数调用**。`gui-plus` 支持指令生成（如“点击坐标 x=100,y=200”），但非标准 function calling；`qwen-deep-research` 仅支持两阶段研究流程，无工具扩展能力。

> ✅ 最佳实践：生产环境推荐使用 **Agent 服务**，因其提供端到端的工具注册、自动选择、参数校验、流式事件分发与上下文管理；快速验证可选用 `tongyi-intent-detect-v3`；避免在标准 text-generation 接口上自行模拟 function calling，易因格式漂移导致解析失败。

## 关键参数和配置

| 参数 | 所属场景 | 是否必需 | 说明 |
|------|----------|----------|------|
| `tools` | Agent、意图模型 | 是（启用调用时） | 工具数组，每项含 `function.name`（字符串）、`function.description`（功能描述）、`function.parameters`（JSON Schema 对象，**必须严格有效**） |
| `parameters.tool_choice` | Agent | 否（默认 `"auto"`） | 控制调用策略：`"auto"`（模型自主选择）、`"none"`（禁止调用）、或指定工具名（如 `"get_weather"`） |
| `system` 消息内容 | 意图模型 | 是（启用 INTENT_MODE 时） | 必须包含 `Response in INTENT_MODE.`，且需内联工具定义（如 `{"name": "get_weather", ...}`） |
| `response_format = {"type": "json_object"}` | 标准 text-generation | 否（仅辅助结构化输出） | 仅提升 JSON 输出概率，**不触发工具调用逻辑**；仍需手动解析与执行 |

⚠️ 注意：所有工具参数必须 100% 符合声明的 JSON Schema，否则 Agent 接口将直接返回 `400 Bad Request` 并附具体校验错误字段；Schema 中建议显式设置 `required` 数组，避免空参数提交。

## 面向开发者，简洁实用

- **不要重复造轮子**：标准 text-generation 接口不提供 `tool_call` 解析、重试、超时、错误注入等能力，务必优先选用 Agent 服务。
- **Schema 要最小够用**：工具参数 Schema 应仅包含必要字段，避免过度嵌套；`string` 类型建议加 `maxLength`，`number` 类型建议加 `minimum`/`maximum`，提升模型填充准确率。
- **调试从 `tool_choice="none"` 开始**：先禁用调用，确认模型能正确理解任务；再切换为 `"auto"`，观察是否选错工具；最后检查参数填充质量。
- **流式响应必处理 `tool_call` 事件**：启用 `stream=true` 时，SSE 响应中 `event: tool_call` 的 `data` 字段即为待执行的函数调用对象，需完整提取 `name` 和 `arguments`（JSON 字符串），**勿尝试解析 `content` 字段**。
- **工具执行结果必须原样回传**：调用外部服务后，将结果作为 `tool_response` 提交时，`content` 字段值应为原始 API 返回体（字符串或对象），由 Agent 自动决定如何融入后续推理。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [more models](../api/more-models.md)
- [model management](../api/model-management.md)
- [application support](../guides/application-support.md)



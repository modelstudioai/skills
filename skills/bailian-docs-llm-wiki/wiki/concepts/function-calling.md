# 函数调用

函数调用（Function Calling）是百炼平台支持的核心能力之一，指大模型在生成响应过程中，根据用户意图自动识别并结构化输出需调用的外部工具（如搜索、数据库查询、计算器、业务 API 等）及其参数，而非直接生成自然语言答案。该机制将 LLM 的语义理解能力与确定性系统操作解耦，是构建可靠 AI Agent 的基础支撑。

## 在百炼平台的不同场景中，这个概念如何使用

- **标准同步调用（`/chat/completions` 或原生 generation 接口）**：  
  模型（如 `qwen-max`、`qwen-plus`）在 `messages` 中收到含工具描述（`tools` 数组）的请求后，若判断需调用工具，会返回 `finish_reason: "tool_calls"`，并在 `message.tool_calls` 字段中以 JSON 格式输出一个或多个工具调用指令（含 `function.name` 和 `function.arguments`）。开发者需自行解析、执行工具，并将结果作为 `tool` 角色消息回传，继续下一轮推理。

- **OpenAI 兼容-Responses 接口（推荐用于快速构建助手）**：  
  该接口内置工具链（如联网搜索、代码解释器），**自动完成工具调用、结果注入与多轮上下文管理**。开发者只需声明 `tools` 并启用 `enable_tool_use: true`（部分文档中隐式默认），无需手动处理 `tool_calls` 响应和结果回填——平台代为执行并返回最终自然语言答案。

- **LangChain 集成场景**：  
  使用 `BailianChatModel` 时，通过 `bind_tools(tools)` 方法传入工具定义，LangChain 自动处理 `tool_calls` 解析、调用调度与消息组装，开发者仅需关注工具实现逻辑，无需感知底层协议细节。

- **不支持函数调用的路径**：  
  - OpenAI 兼容 Chat Completions 接口（`/compatible-mode/v1/chat/completions`）**不原生支持工具调用**：模型可能返回类似工具调用的文本，但不会输出标准 `tool_calls` 结构，需自行正则/LLM 解析，可靠性低；  
  - 异步任务（如文生图）、实时音视频流（AOQ SDK）、Embedding/Vector 等非聊天类接口，不涉及函数调用能力。

## 关键参数和配置

- `tools`: 必填数组，定义可用工具的 JSON Schema（OpenAI 格式），每个元素包含 `type: "function"`、`function.name`、`function.description` 和 `function.parameters`（JSON Schema 对象）。百炼严格校验 schema 合法性，非法定义将导致 400 错误。  
- `tool_choice`: 可选，控制调用策略：  
  - `"auto"`（默认）：模型自主决定是否及调用哪个工具；  
  - `"none"`：禁用工具调用，强制模型生成自然语言；  
  - `{"type": "function", "function": {"name": "xxx"}}`：强制调用指定工具（适用于确定性流程）。  
- `enable_tool_use`: 仅 OpenAI 兼容-Responses 接口支持，布尔值，设为 `true` 启用平台托管的自动工具执行（需配合 `tools` 使用）。  
- 注意：`tools` 中的 `function.name` 必须为 ASCII 字符，且不能包含空格或特殊符号；`function.parameters` 必须是有效的 JSON Schema（支持 `string`/`number`/`boolean`/`object`/`array`/`null` 类型及嵌套，不支持 `anyOf`/`oneOf` 等高级关键字）。

## 面向开发者，简洁实用

- ✅ **最佳实践**：优先选用 OpenAI 兼容-Responses 接口 + `enable_tool_use: true` 快速验证工具链；生产环境需高可控性时，用标准 `/chat/completions` 接口自行编排工具调用流程。  
- ⚠️ **必处理容错**：流式响应中，`delta.tool_calls` 可能分块返回（尤其长参数），客户端需累积拼接 `index` 对应的 `function.arguments` 字符串，再做 JSON 解析；`delta.content` 在 `tool_calls` 场景下恒为空，勿依赖。  
- 🔧 **调试技巧**：设置 `temperature=0` 可提升 `tool_calls` 输出稳定性；若模型始终不触发调用，检查 `tools` 描述是否清晰、`messages` 中 user 输入是否明确暗示工具需求（如“查一下今天北京天气”比“天气怎么样”更易触发）。  
- 📦 **工具实现建议**：工具函数应幂等、低延迟（建议 <2s），错误时返回结构化 error message（如 `{"error": "API timeout"}`），便于模型重试或降级。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [more about models](../api/more-about-models.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)



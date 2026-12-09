# 函数调用（Function Calling）

函数调用是让大模型在对话过程中输出结构化的工具调用请求（函数名 + JSON 参数），由开发者执行实际逻辑后将结果回传模型、再生成最终回复的机制。模型本身不执行任何代码或网络请求，它只负责判断"是否该调用""调用哪个函数""传什么参数"。

## 基本交互流程

无论使用哪种接口协议，函数调用都遵循同一套四步循环：

1. **声明工具**：在请求中通过 `tools` 传入函数的名称、描述和参数 JSON Schema。
2. **模型决策**：模型返回 `tool_calls`（OpenAI 兼容）或对应的工具调用块，包含 `id`、`function.name`、`function.arguments`（JSON 字符串）。
3. **本地执行**：应用侧解析参数、调用真实 API 或业务逻辑。
4. **回传结果**：将执行结果以 `role: "tool"` 消息（携带原 `tool_call_id`）追加到 `messages`，再次请求模型生成自然语言回复。

多轮工具调用需重复步骤 2–4，直到模型不再产生 `tool_calls`。API 是无状态的，每次请求都要携带完整历史（含此前的 `tool_calls` 与 tool 结果消息），否则模型无法正确续接。

## 百炼平台中的使用场景

### 文本生成：Chat Completions / DashScope

最常规的入口。在 `/compatible-mode/v1/chat/completions` 请求中传 `tools` 数组即可对接自定义 API 和业务接口。Qwen 商业版/开源版及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型均支持，具体覆盖范围以控制台模型市场为准。DashScope 原生接口提供最完整的参数集，适合需要精细控制的场景。

函数调用可与联网搜索（`enable_search`）、代码解释器等内置工具并存，但内置工具由平台执行，自定义函数由你执行，两者的结果回传路径不同，不要混淆。

### Responses 接口

Responses 是 Chat Completions 的演进版本，除自定义函数外还内置了联网搜索、网页抓取、代码解释器、文搜图、图搜图等工具，并支持通过 `previous_response_id` 托管上下文——多轮工具调用时不必自行拼接历史消息。注意非阿里云直供模型在 Responses 下仅具备基础兼容能力，Agent 能力受限。

### Anthropic 兼容 Messages

`/apps/anthropic/v1/messages` 同样支持工具调用与思考块，便于迁移已有 Anthropic SDK 应用。参数命名与前两者不同，迁移时需按对应协议改写工具声明与结果回传结构。

### 实时语音对话（Qwen-Audio Realtime / Live）

`qwen-audio-3.1-realtime-plus` / `flash` 与 `qwen-audio-3.1-live` 均支持 Function Calling，且可与 `enable_search` 同时启用。差异在于传输层是 WebSocket 事件而非 HTTP 请求：

- 在 `session.update` 的 `session.tools` 中声明函数；
- 收到服务端函数调用事件后本地执行；
- 通过 `session.item.create` 提交 `function_call_output` 回传结果。

`qwen-audio-3.1-live` 的 Client 模式与 Responses 模式都支持函数调用接入业务工具。需注意其**系统指令 + 函数配置文本合计上限为 65,536 Token**，工具数量多、Schema 复杂时应精简描述。

### 智能体应用与插件

在 Agent 1.0 中，插件即平台封装好的工具集合：模型根据用户输入、工具名称和工具描述自主判断是否调用，调用结果与用户内容合并后再次输入模型生成回复——本质上是平台代管的函数调用循环。工作流应用中的插件则按编排顺序执行，不由模型规划。Assistant API 通过 `tools` 字段传入工具 ID 调用。

自定义插件的关键在于参数传参方式：标记为「大模型识别」的参数由模型从用户输入中提取（等价于函数调用的 arguments），标记为「业务透传」的参数经 `biz_params` / `user_defined_params` 由外部直接传入，模型不参与填充。

### Managed Agents

托管运行时由服务端维护会话状态、沙箱环境和工具执行，函数调用循环无需应用侧手动驱动。内置工具（`bash`、`read`/`write`/`edit`、`web_search` 等）与 MCP 服务在 Agent 定义中配置，对该 Agent 的全部会话生效。纯分类型 Agent（无工具调用）可不绑定 Environment。

## 关键参数与配置

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `tools` | 请求体 / `session.tools` | 工具声明数组，每项含 `type: "function"` 与 `function` 对象 |
| `function.name` | tools 项内 | 函数名，建议语义清晰、与业务动作一一对应 |
| `function.description` | tools 项内 | 功能描述，直接影响模型的召回准确率 |
| `function.parameters` | tools 项内 | 标准 JSON Schema，定义入参类型、必填项与枚举 |
| `tool_choice` | 请求体 | 控制调用策略：自动选择、强制调用指定函数或禁用 |
| `parallel_tool_calls` | 请求体 | 是否允许一次返回多个工具调用 |
| `tool_calls` | 响应中 | 模型输出的调用请求，含 `id` 与 `arguments` |
| `role: "tool"` + `tool_call_id` | 后续请求 messages | 回传执行结果，`id` 必须与 `tool_calls` 中一致 |

流式场景下设 `stream=True`，`tool_calls` 的 `arguments` 会分片增量下发，需按 `index` 拼接完整 JSON 后再解析执行；配合 `stream_options={"include_usage": true}` 可在末块获取 Token 消耗。

## 实践要点

- **描述质量决定召回率**。函数名和 description 是模型唯一的判断依据，含糊的描述会导致漏调用或误调用。入参复杂时，可参考自定义插件的「高级配置」思路，补充 Query → 入参的示例。
- **参数校验不可省**。模型生成的 `arguments` 是概率输出，可能缺字段、类型错误或臆造值，执行前务必按 Schema 校验并做好异常兜底。
- **控制工具数量与 Schema 体积**。工具声明会占用输入 Token 并计入上下文；实时语音场景更有 65,536 Token 的硬上限。
- **结构化输出与函数调用是两回事**。`response_format` 约束的是最终回复的格式，`tools` 约束的是调用请求；部分标注「非思考模式」的模型需关闭 `enable_thinking` 才能使用结构化输出，混合思考模型则可按请求切换。
- **协议间不可直接套用**。Chat Completions、Responses、Anthropic Messages、DashScope 的工具字段命名与结果回传结构各不相同，跨协议迁移时须逐项对照，不要照搬写法。

## 关联主题页

- [more about models](../api/more-about-models.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [model experience text generation model](../guides/model-experience-text-generation-model.md)
- [get started with models model list speech to speech](../guides/get-started-with-models-model-list-speech-to-speech.md)
- [plug in](../guides/plug-in.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [realtime api directory qwen audio live api directory](../api/realtime-api-directory-qwen-audio-live-api-directory.md)



# 流式输出

流式输出（Streaming Output）是百炼平台提供的一种实时响应机制，允许模型在生成过程中逐 token（或逐 chunk）向客户端推送结果，而非等待全部内容生成完毕后一次性返回。该机制显著降低用户感知延迟，提升交互自然度，是构建低延迟 AI 应用（如聊天界面、实时翻译、代码补全）的关键能力。

## 在百炼平台的不同场景中如何使用

- **文本生成（LLM）**：所有支持流式的文本模型（如 `qwen-max`、`qwen-plus`、`qwen-turbo`）均通过 `stream=true` 启用。响应格式为 Server-Sent Events（SSE），每个 event 包含 `delta.content` 字段，客户端需按序拼接以还原完整输出。注意：`qwen2.5-7b` 等部分轻量模型在特定地域暂不支持，应以 [模型列表](../../raw/get-started-with-models/model-studio-model-list.md) 中的 `stream_support` 字段为准。
- **Agent 与工具调用**：在[函数调用](function-calling.md)（function calling）场景下，流式响应中 `delta.content` 可能为空（表示模型正在规划工具调用），而 `delta.tool_calls` 字段携带工具参数；客户端需同时监听两类字段并做状态合并。
- **增量式渲染（高级用法）**：除基础流式外，`application support` 场景支持 `incremental_output=true`（需配合 `stream=true`）。该模式下服务端仅返回本次新增 token，避免前端重复渲染历史内容，适用于长上下文对话或带格式（如 Markdown）的渐进式输出。
- **多模态与语音模型**：图像理解（`qwen-vl`）、语音转文字（ASR）等模型普遍支持流式；但语音合成（TTS）模型当前暂不支持，具体兼容性请查阅对应子文档（如 [语音](../../raw/model-experience/speech-and-audio.md)）。

## 关键参数和配置

- `stream`: 布尔值，必需显式设置为 `true` 才启用流式。默认为 `false`。  
- `incremental_output`: 布尔值，**仅在 `stream=true` 时生效**，用于启用增量式流式（即每次只返回新生成内容，不重复历史）。前端需自行维护完整上下文状态。  
- 客户端超时建议：流式请求建议设置客户端超时 ≥ 120 秒（非流式默认 60 秒），避免因网络波动或长思考过程导致连接中断。  
- 响应解析要点：  
  - 检查 HTTP 状态码为 `200 OK` 且 `Content-Type: text/event-stream`；  
  - 按行解析 SSE 格式（`data: {...}\n\n`），忽略空行和注释行（`:` 开头）；  
  - 提取 `data` 字段中的 JSON，关注 `delta.content`（文本）、`delta.tool_calls`（工具调用）、`finish_reason`（结束原因）等字段；  
  - `finish_reason` 为 `"stop"` 表示正常结束，`"length"` 表示达到 `max_tokens` 限制，`"tool_calls"` 表示触发工具调用。

## 面向开发者：简洁实用提示

- ✅ **必做**：始终检查 `stream_support` 字段再启用流式，避免调用不支持的模型导致 `400 Bad Request`。  
- ✅ **推荐**：前端使用 `EventSource`（浏览器）或 `SSE` 客户端库（Node.js/Python）处理流，避免手动解析 SSE 协议。  
- ⚠️ **容错**：`delta.content` 可能为空（尤其在 tool calling 或思考阶段），请勿假设每帧都含文本。  
- ⚠️ **安全**：流式响应不包含完整 `usage` 统计，如需 token 计费审计，请在最终 `finish_reason` 为 `"stop"` 或 `"length"` 的帧中提取 `usage` 字段（若存在），或改用非流式请求获取完整统计。  
- 🚀 **性能优化**：对高并发流式服务，建议复用 HTTP 连接池，并启用 TCP keep-alive；百炼平台对流式请求的 QPS 限流策略与非流式一致，但单连接生命周期更长，请合理控制并发连接数。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [get started with models](../guides/get-started-with-models.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [model experience](../guides/model-experience.md)
- [application support](../guides/application-support.md)



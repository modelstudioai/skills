# 流式输出（SSE）

流式输出是百炼平台通过 Server-Sent Events（SSE）协议将模型生成结果分块实时推送给客户端的机制，使开发者无需等待完整响应即可逐步展示内容。启用后，服务端以 `text/event-stream` 格式持续发送数据帧，客户端按事件逐条处理，显著降低首字延迟并提升交互体验。

## 各场景中的使用方式

### 文本生成模型调用

Qwen 系列模型的四种接口协议均支持流式输出：

- **OpenAI 兼容 Chat Completions / Responses**：请求体设置 `stream: true`，响应以标准 SSE 格式返回增量 token。
- **Anthropic 兼容 Messages**：同样通过 `stream: true` 开启，事件类型遵循 Anthropic SSE 规范。
- **DashScope 原生接口**：通过请求头 `X-DashScope-SSE: enable` 启用，配合 `parameters.incremental_output: true` 获取增量内容（否则每次推送累积全文）。

### 智能体与工作流应用调用

- **DashScope 应用 API**：请求头添加 `X-DashScope-SSE: enable`，推荐同时开启 `incremental_output`。工作流应用额外支持 `flow_stream_mode` 参数控制节点级流式粒度。
- **Responses API（应用）**：设置 `stream: true`；异步模式（`background: true`）下不支持流式，需轮询获取结果。

### Managed Agents 会话

Session 的 Event API 通过 SSE 实时推送会话内所有事件，包括模型输出、工具调用、状态变更（`session_status`）等。创建 Session 时设置 `stream: true`，响应即为 `201 text/event-stream`，后续通过 Event 订阅端点持续接收事件流。

### OpenAI 兼容 Agents API

Events 子资源提供 SSE 订阅能力，驱动 Turn 执行并实时返回模型输出与工具交互事件。创建 Session 或提交消息时指定 `stream: true` 即可开启。

### 语音合成（TTS）

Qwen-Audio-TTS、CosyVoice 等非实时语音合成接口通过请求头 `X-DashScope-SSE: enable` 启用流式音频块推送，客户端可边接收边播放，无需等待完整音频文件生成。SDK 层面使用 `streamCall(param, callback)` 方法，通过 `onEvent` 回调逐块处理音频数据。

### 知识问答（RAG）

知识问答接口（`/api/v2/apps/knowledge/chat`）**强制要求** `stream: true`，当前仅支持流式响应。SSE 事件按规划→工具调用→生成三阶段依次推送，开发者可据此展示检索进度和中间结果。

### 全妙解决方案（妙笔 / 轻应用）

妙笔创作文章的所有生成类接口（RunWritingV2、润色、续写、扩写等）以及影视剧本创作接口（RunScriptPlanning、RunScriptChat 等）均采用 SSE 流式响应，返回统一的 `header` + `payload` 结构，无需额外配置即默认流式输出。

## 关键参数速查

| 参数 / 请求头 | 适用协议 | 说明 |
|---|---|---|
| `stream: true`（请求体） | OpenAI 兼容、Anthropic 兼容、Responses API、知识问答 | 标准开关，响应 Content-Type 变为 `text/event-stream` |
| `X-DashScope-SSE: enable`（请求头） | DashScope 原生接口、应用调用、语音合成 | DashScope 体系的流式开关 |
| `incremental_output: true`（parameters） | DashScope 原生 / 应用调用 | 增量模式：每帧仅含新增内容；关闭则每帧为累积全文 |
| `flow_stream_mode`（parameters） | DashScope 工作流应用 | 控制工作流节点的流式输出粒度 |
| `has_thoughts: true`（parameters） | DashScope 新版智能体 | 流式中同时推送思考过程事件 |

## 开发注意事项

1. **客户端解析**：SSE 帧以 `data:` 开头、双换行分隔。建议使用各语言 SSE 客户端库（如 Python `httpx-sse`、JS `EventSource`）而非手动拆分字符串，以正确处理多行 data 和重连逻辑。
2. **超时与断连**：长时间生成的任务可能触发网关超时，建议客户端实现自动重连或心跳检测；对于耗时任务可考虑异步模式替代流式。
3. **增量 vs 累积**：DashScope 体系默认累积输出，忘记开启 `incremental_output` 会导致前端重复渲染，务必显式设置为 `true`。
4. **地域限制**：应用调用 API 当前仅支持华北2（北京）地域；语音合成的流式能力同样限于该地域，跨地域部署前请确认支持范围。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [application call](../api/application-call.md)
- [managed agents api session api](../api/managed-agents-api-session-api.md)
- [openai compatible agents api openai compatible agents api session](../api/openai-compatible-agents-api-openai-compatible-agents-api-session.md)
- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles.md)
- [agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241](../guides/agent-development-api-quanmiaolightapp-2024-08-01-dir-film-and-7d35478c5002c241.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [flow agent api](../api/flow-agent-api.md)



# 流式输出（SSE / Streaming）

流式输出指服务端在生成过程中通过 Server-Sent Events（SSE）协议持续向客户端推送增量结果，而非等待全部生成完毕后一次性返回。百炼平台的文本生成、应用调用、语音合成、智能体托管运行时及行业应用 API 均支持该模式，可显著降低首字延迟并改善交互体验。

## 各场景中的使用方式

### 文本生成模型（Chat Completions / DashScope）

在 OpenAI 兼容 Chat Completions 接口中，请求体设置 `stream: true` 即可开启流式输出，响应以 `text/event-stream` 格式逐 chunk 返回 delta 内容。DashScope 原生接口同样通过 `stream` 参数控制，并额外提供 `incremental_output` 参数决定是否仅返回增量片段（推荐设为 `true`）。OpenAI 兼容 Responses 接口也支持流式，适用于需要内置工具与上下文托管的场景。

### 应用调用（智能体 / 工作流）

- **DashScope 应用 API**：`stream`（默认 `false`，推荐 `true`）控制是否流式；`incremental_output`（放入 `parameters` 对象，默认 `false`，推荐 `true`）控制增量输出。旧版智能体与工作流还支持 `flow_stream_mode` 参数，用于精细控制工作流节点的流式行为。
- **Responses API（OpenAI 兼容）**：支持同步与异步两种模式，流式通过标准 SSE 返回。

> **注意**：新版智能体 API 不支持 `flow_stream_mode`；旧版智能体/工作流 API 不支持 `enable_thinking` 等新版参数。请根据应用类型选择对应文档。

### Managed Agents（智能体托管运行时）

Managed Agents 以会话级 SSE 事件流作为核心交互通道。创建 Session 时设置 `stream=true`，服务端返回 `201 text/event-stream`，后续所有用户消息、工具调用结果和状态变更均通过 Events 子资源的 SSE 订阅实时推送。事件历史由服务端持久化，支持中断与续接。

> **注意**：`201` 仅表示 Session 与首轮输入已受理，不代表 Turn 执行完成。执行结果需通过 SSE 事件流、Turn 终态或 Item 历史确认。

### 语音合成（TTS）

Qwen-Audio-TTS 与 CosyVoice 系列通过请求头 `X-DashScope-SSE: enable` 启用流式，服务端逐片返回音频字节块；省略该头则合成结束后一次返回完整音频 URL。Python SDK 中对应 `stream()` 方法（逐片返回音频字节），Java SDK 提供相应的流式回调接口。Qwen-TTS 与 MiniMax 的流式机制请以各自文档为准。

### 通义法睿（法律行业应用）

法律咨询（`RunLegalAdviceConsultation`）、合同审查规则生成与结论生成等接口默认以 SSE 流式返回。公共参数 `stream` 为布尔值，咨询与合同审查类接口默认走 SSE。开启深度思考时，流式事件按 `contentType` 区分 `deepThink`（思考过程）、`text`（回答）、`referenceList`（引用来源），客户端需据此分段渲染。

### 妙笔（AiMiaoBi 创作文章）

所有写作类接口（RunWritingV2、RunTextPolishing、RunTranslateGeneration、RunContinueContent 等）均通过 SSE 流式协议返回结果，无独立的非流式模式。开发者按 SSE 标准解析事件即可逐步获取生成文本。

## 关键参数速查

| 参数 / 请求头 | 适用场景 | 说明 |
|---|---|---|
| `stream: true`（请求体） | Chat Completions、Responses、应用调用、法睿 | 开启 SSE 流式输出 |
| `incremental_output: true`（`parameters` 内） | DashScope 应用 API | 仅返回增量片段，避免重复拼接全量文本 |
| `X-DashScope-SSE: enable`（请求头） | Qwen-Audio-TTS、CosyVoice | 启用音频流式分片返回 |
| `flow_stream_mode` | 旧版智能体 / 工作流应用 | 控制工作流节点级别的流式行为 |
| `stream=true`（Session 创建） | Managed Agents | 创建时即建立 SSE 连接，后续通过 Events 订阅 |

## 开发者注意事项

1. **推荐默认开启流式 + 增量输出**：应用调用场景下 `stream=true` 配合 `incremental_output=true` 可获得最低首字延迟和最简客户端拼接逻辑。
2. **SSE 解析**：响应 Content-Type 为 `text/event-stream`，每条事件以 `data:` 前缀开头，事件间以空行分隔；流结束标志因协议而异（OpenAI 兼容为 `data: [DONE]`，DashScope 原生以最终事件的 `finish_reason` 标识）。
3. **超时与断连**：长文本生成或 Managed Agents 多步任务可能持续数分钟，客户端应设置合理的读超时并实现断线重连或事件回放逻辑。
4. **端点一致性**：流式与非流式共用同一端点，仅通过参数/请求头切换；不要混用不同模型系列的域名（如 TTS 专属域名与多模态生成端点）。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [application call](../api/application-call.md)
- [flow agent api](../api/flow-agent-api.md)
- [openai compatible agents api openai compatible agents api session](../api/openai-compatible-agents-api-openai-compatible-agents-api-session.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [agent development tongyi farui](../guides/agent-development-tongyi-farui.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles.md)



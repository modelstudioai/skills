# 流式输出（SSE）

流式输出是百炼平台通过 Server-Sent Events（SSE）协议将模型生成结果分片推送给客户端的响应模式，使调用方无需等待完整结果即可逐步获取内容。该机制广泛应用于文本生成、智能体交互、语音合成、知识问答及行业应用等场景，是构建实时交互体验的基础能力。

## 协议基础

SSE 基于 HTTP 长连接，服务端以 `Content-Type: text/event-stream` 响应，逐条推送事件帧。每帧包含 `event`（事件类型）、`data`（JSON 载荷）等字段，客户端按行解析即可。与 WebSocket 不同，SSE 为单向推送，天然兼容 HTTP 基础设施（负载均衡、CDN、代理），适合"请求-流式响应"的 AI 推理场景。

百炼各接口在启用流式后，HTTP 状态码通常为 `200`，响应头标记 `text/event-stream`；部分接口（如 OpenAI 兼容 Agents API 创建 Session）在 `stream=true` 时直接返回 SSE 流而非 JSON。

## 各场景使用方式

### 文本生成模型（Qwen API）

四种接口协议均支持流式输出：

| 接口 | 启用方式 | 流式行为 |
|------|----------|----------|
| OpenAI 兼容 Chat Completions | `stream: true` | 逐 token 推送 `choices[].delta`，末尾发送 `[DONE]` |
| OpenAI 兼容 Responses | `stream: true` | 推送结构化事件（含内置工具调用过程） |
| Anthropic 兼容 Messages | `stream: true` | 推送 `content_block_delta` 等事件，支持思考块回传 |
| DashScope 原生 | `parameters.incremental_output: true` 或 SDK `stream=True` | 增量推送 `output.choices[].message.content` |

Chat Completions 可通过 `stream_options.include_usage: true` 在流末尾获取 token 用量统计。

### 智能体应用（Flow Agent / Managed Agents / OpenAI 兼容 Agents）

- **DashScope 应用调用**：请求中设置流式参数后，SSE 逐段返回智能体回复，支持 `session_id` 维持多轮上下文。
- **Responses API（同步）**：`stream=true` 启用流式；**异步任务（`background=true`）不支持流式**。
- **Managed Agents Session API**：通过 `GET /sessions/{session_id}/events/stream` 订阅事件流，服务端持续推送智能体执行过程中的原子事件（消息、工具调用、状态变更等）。Session 状态机 `idle → running → terminated` 的变化也通过 SSE 通知客户端。
- **OpenAI 兼容 Agents API**：创建 Session 时 `stream=true` 直接返回 SSE；也可通过 `GET /agents/sessions/{session_id}/events` 订阅后续事件流。提交 Event（`POST .../events`）返回 `202` 空 Body，实际结果通过 SSE 通道异步送达。

### 知识问答（RAG API）

知识问答接口 `POST /api/v2/apps/knowledge/chat` **强制要求 `stream: true`**，当前仅支持流式响应。SSE 流依次输出三个阶段：

1. **规划阶段**：检索意图分析与知识库路由
2. **工具调用阶段**：知识检索执行与切片召回
3. **生成阶段**：基于召回内容的回答生成

客户端需按阶段解析事件，不可假设一次性返回完整答案。

### 语音合成（TTS）

Qwen-Audio-TTS 和 CosyVoice 系列支持 SSE 流式接收音频分片，适用于边合成边播放的低延迟场景：

- 流式模式下可获取**字级时间戳**（`word_timestamp_enabled: true`），非流式不支持。
- MiniMax 系列文本超过 3000 字符时建议使用流式，避免超时。
- 音频格式（mp3/pcm/wav/opus）、采样率等参数在流式与非流式间一致。

### 行业应用

| 应用 | SSE 接口 | 说明 |
|------|----------|------|
| 通义法睿 | 法律咨询、合同审查规则/结果生成、法规检索 | 多数接口默认 SSE；深度思考链路通过 `contentType` 区分思考过程与最终回答 |
| 拍照解题辅导 | AnswerSSE | 流式输出考点分析→方法思路→详细解析→答案，通过 `finish_reason=stop` 判断结束 |
| 妙搜-智能搜索 | RunSearchGeneration、RunSearchSimilarArticles | 搜索+多 Agent 后处理全程 SSE 推送 |
| 妙读-生成类 | 摘要、导读、脑图、改写、客户之声等 8 个接口 | 全部 SSE 流式返回 |

## 关键参数速查

| 参数 | 适用接口 | 说明 |
|------|----------|------|
| `stream` | Chat Completions / Responses / Messages / 知识问答 / 法睿 | `true` 启用 SSE；知识问答必须为 `true` |
| `stream_options.include_usage` | Chat Completions | 流末尾附带 token 用量 |
| `parameters.incremental_output` | DashScope 原生 | `true` 为增量输出，`false` 为每次推送累积全文 |
| `background` | Flow Agent Responses API | `true` 时异步执行，**不可同时 `stream=true`** |
| `word_timestamp_enabled` | TTS（Qwen-Audio-TTS / CosyVoice） | 仅流式生效，返回字级时间戳 |
| `finish_reason` | 解题辅导 / Chat Completions | `stop` 表示生成完成，客户端据此关闭连接 |

## 开发者注意事项

1. **连接管理**：SSE 为长连接，需设置合理的读超时（建议 ≥120s），并处理网络中断后的重连逻辑。Managed Agents 的 Event SSE 支持断线续订。
2. **增量 vs 全量**：DashScope 原生接口默认累积输出（每次推送包含此前全部内容），设置 `incremental_output=true` 切换为纯增量；[OpenAI 兼容接口](openai-compatible-api.md)默认增量（`delta`）。拼接逻辑务必匹配。
3. **结束信号**：Chat Completions 以 `data: [DONE]` 标记结束；Agents 事件流以 Session 状态变为 `idle`/`terminated` 为终态；行业应用多以 `finish_reason` 或特定事件类型标识。不要仅依赖连接关闭判断完成。
4. **异步与流式互斥**：Flow Agent Responses API 的 `background=true` 与 `stream=true` 不可同时使用，异步任务需通过 `retrieve` 轮询结果。
5. **错误处理**：流式响应中错误可能以事件帧形式推送（而非 HTTP 错误码），客户端需解析每帧 `data` 中的错误字段，不能仅检查初始 HTTP 状态码。
6. **鉴权不变**：流式与非流式使用相同的 API Key / AccessKey 鉴权方式，无需额外配置。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [managed agents api session api](../api/managed-agents-api-session-api.md)
- [openai compatible agents api openai compatible agents api session](../api/openai-compatible-agents-api-openai-compatible-agents-api-session.md)
- [flow agent api](../api/flow-agent-api.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [audio api directory speech synthesis api reference](../api/audio-api-directory-speech-synthesis-api-reference.md)
- [agent development tongyi farui](../guides/agent-development-tongyi-farui.md)
- [agent development edu tutor](../guides/agent-development-edu-tutor.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful search smart search](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-search-smart-search.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful reading generate class](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class.md)



# 流式输出

流式输出（Streaming Output）是指模型推理服务在生成结果过程中，将响应内容按 token、chunk 或语义单元分块、实时、渐进式地返回给客户端，而非等待全部结果生成完毕后一次性返回。该机制显著降低端到端延迟，提升用户体验，是构建实时对话、语音合成、长文本生成等交互式 AI 应用的关键能力。

## 在百炼平台的不同场景中如何使用

- **文本生成（Chat Completions）**：调用 `text-generation/generation` 接口时，设置 `"stream": true`，服务以 SSE（Server-Sent Events）格式逐条推送 `data: {...}` 消息，每条包含一个 token 或 partial content；CLI 工具（如 `bl text chat --stream`）默认启用流式并自动渲染逐字效果。
- **语音合成（TTS）**：`bl speech synthesize --stream` 或实时 API 中 `response_format=wav` 配合 WebSocket，服务持续推送 PCM/WAV 音频帧，支持低延迟播放与边生成边传输。
- **语音识别（ASR）**：实时 ASR 接口（如 `qwen2-asr-realtime-zh`）强制要求 `stream=true`，客户端按帧发送音频，服务实时返回带标点、说话人标签的中间转写结果和最终确认结果。
- **多模态与 Omni 交互**：`bl omni` 命令及对应实时 API 支持文本+语音+图像混合输入下的流式响应，输出可同时包含文本片段、结构化事件（如 `tool_call`）、音频流或状态更新。
- **Agent 工作流与 Knowledge 问答**：当底层模型启用流式时，`bl knowledge chat --stream` 或 Flow Agent 调用可实现思考过程、检索步骤、答案生成的分阶段可视化输出。

> ⚠️ 注意：流式是非默认行为。除实时 API（如 `/realtime` 系列）外，所有同步接口均需**显式传入 `stream=true`**，否则返回完整 JSON 响应体。

## 关键参数和配置

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `stream` | boolean | 是（流式场景下） | 设为 `true` 启用流式；文本类 API 默认为 `false`，实时 API 强制为 `true` |
| `response_format` | string | 可选 | 控制流式输出格式：`json`（SSE 中的 JSON 对象）、`wav`/`mp3`（二进制音频流）、`text/event-stream`（SSE 协议头必需） |
| `--stream`（CLI） | flag | 可选 | CLI 命令级开关，启用后自动设置请求体 `stream=true` 并适配终端渲染逻辑（如禁用换行缓冲） |

- **协议要求**：  
  - HTTP 接口：必须设置 `Accept: text/event-stream` 请求头，响应头含 `Content-Type: text/event-stream`；  
  - 实时 API：**仅支持 WebSocket 或 HTTP/2 SSE**，HTTP/1.1 不可用；  
- **错误处理**：流式请求失败时，服务可能在任意 chunk 后终止连接，客户端需监听 `event: error` 或连接关闭，并实现重连与会话恢复逻辑（注意：服务端不保存流式会话状态）。

面向开发者：优先使用官方 SDK（如 Python `dashscope`）或 CLI 工具封装的流式方法（如 `Generation.call(..., stream=True)`），避免手动解析 SSE；对自定义 HTTP 客户端，请严格遵循 [SSE 规范](https://html.spec.whatwg.org/multipage/server-sent-events.html)，正确处理 `data:`、`event:`、`id:` 字段及重连机制。

## 关联主题页

- [getting started](../guides/getting-started.md)
- [application support](../guides/application-support.md)
- [capabilities](../guides/capabilities.md)
- [realtime api directory](../api/realtime-api-directory.md)



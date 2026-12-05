# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 是百炼平台的实时多模态对话 API，支持文本、流式音频和视觉输入，返回文本与音频。开发者可通过 WebSocket、WebRTC 或 AOQ（AI over QUIC）三种协议接入，适用于语音助手、视频客服、实时翻译等场景。本页汇总模型列表、协议选型、关键参数、交互流程及使用限制，帮助快速完成集成。

---

## 支持的模型

| 模型名称 | 说明 |
|---|---|
| `qwen3.8-omni-flash-realtime` | 最新型号，支持 MCP 工具调用、多通道音频输入、`semantic_vad_ec`；**必须使用业务空间专属域名** |
| `qwen3.5-omni-plus-realtime` | 支持联网搜索、`idle_timeout_ms`、多种音频采样率 |
| `qwen3.5-omni-flash-realtime` | 同上，轻量版本 |
| `qwen3-omni-flash-realtime-2025-09-15` | 历史型号，默认音色为 `Cherry`，支持 `smooth_output`；可继续使用旧域名 |

三个新型号均支持 WebSocket、WebRTC 和 AOQ 协议。各型号的输入输出能力和事件字段差异详见 [实时多模态概述](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)。

---

## 协议选型

### WebSocket

通过 JSON 事件收发所有数据（音频、图像、文本、控制指令）。浏览器原生支持，适合服务端集成和需要精细控制的场景。发送图片或视频帧时，需先发送至少一次音频输入事件。提供 Python / Java / C# SDK。

- **接入地址格式**：`wss://{WorkspaceId}.<region>.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型名>`
- **鉴权**：握手请求头 `Authorization: Bearer <API_KEY>`

详细流程见 [WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。

### WebRTC

音频通过媒体轨道收发，视频通过视频轨道发送，模型事件走 DataChannel。仅支持 VAD 自动划分轮次（不支持 Manual 模式）。百炼不提供专用 WebRTC SDK，Web 端使用浏览器原生 API。

- **SDP 交换地址**：`POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<模型名>`
- **鉴权**：在 SDP 交换时完成，由业务 AppServer 携带 API Key 转发，无需先获取 AOQ Token。

详细流程见 [WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md)。

### AOQ（AI over QUIC）

SDK 负责媒体采集、编解码、传输和播放，模型事件走独立 Data 轨。Client SDK 支持 Android、iOS、HarmonyOS、Windows、macOS、Electron 和 Linux。

- **凭证获取地址**：与 WebRTC 相同的 POST 端点，但需添加请求头 `x-dashscope-rtc-transport: moq`，Content-Type 为 `application/json`。
- **响应**包含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints` 等字段，传给 SDK 建连。

详细流程见 [AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md)。

> **注意**：WebRTC 和 AOQ 共用同一个 HTTP 端点路径 `/api/v1/webrtc/realtime`，区分方式是请求头 `x-dashscope-rtc-transport` 和 Content-Type。WebRTC 使用 `application/sdp`，AOQ 使用 `application/json` + `moq` 头。

---

## 接入地址与地域

| 地域 | WebSocket 域名 | HTTP 域名（WebRTC/AOQ） |
|---|---|---|
| 华北2（北京） | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` | 同左 |
| 新加坡 | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` | 同左 |

`{WorkspaceId}` 替换为业务空间 ID。使用 Token Plan 时，WorkspaceId 固定为 `token-plan`。

> **注意**：`qwen3.8-omni-flash-realtime` 必须使用业务空间专属域名。历史型号 `qwen3-omni-flash-realtime-2025-09-15` 可继续使用旧域名 `dashscope.aliyuncs.com`（北京）或 `dashscope-intl.aliyuncs.com`（新加坡），但建议迁移。

---

## 关键会话参数

连接建立并收到 `session.created` 后，通过 `session.update` 配置会话。以下为核心参数摘要，完整字段定义见 [客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) 和 [服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md)。

### 输出模态与音色

| 参数 | 说明 |
|---|---|
| `modalities` | `["text"]` 仅文本；`["text","audio"]`（默认）同时输出文本和音频 |
| `voice` | 输出音色。新型号默认 `Tina`，历史型号默认 `Cherry`。Qwen3.8 建议使用 `session.audio.output.voice` |

### 音频格式

| 参数 | Qwen3.8 | Qwen3.5 系列 |
|---|---|---|
| 输入格式 | `pcm`（单声道/多通道） | `pcm` 或 `wav` |
| 输入采样率 | 16000 Hz（固定） | 8000 / 16000 / 24000 / 48000 Hz |
| 输出格式 | `pcm` | `pcm` 或 `wav` |
| 输出采样率 | 24000 Hz | 8000 / 16000 / 24000 / 48000 Hz |
| 多通道输入 | 支持 1/2/4 声道，`s16le`，`interleaved` | 不支持 |

> **注意**：Java SDK 文档中 `inputAudioFormat` 和 `outputAudioFormat` 仍标注"当前仅支持 PCM"且不支持自定义采样率，这与客户端事件参考中 Qwen3.5 系列已支持 `wav` 和多采样率的描述存在差异。以客户端事件参考为准，Java SDK 可能尚未更新对应枚举值。

### VAD（轮次检测）

| 参数 | 说明 |
|---|---|
| `turn_detection.type` | `server_vad`（默认）、`semantic_vad`（语义检测，过滤背景音）、`semantic_vad_ec`（仅 Qwen3.8，更易打断） |
| `turn_detection.threshold` | 灵敏度，范围 [-1.0, 1.0]，默认 0.5 |
| `turn_detection.silence_duration_ms` | 静音触发时长，范围 [200, 6000]，默认 800 ms |
| `turn_detection.idle_timeout_ms` | 静默超时主动引导，范围 [5000, 30000]，仅 Qwen3.5 + `server_vad` |
| 设为 `null` | 禁用 VAD，进入 Manual 模式 |

### 其他参数

| 参数 | 说明 |
|---|---|
| `instructions` | 系统消息，设定角色。更新时完整替换，不追加 |
| `enable_search` | 启用联网搜索（Qwen3.8 和 Qwen3.5 支持），与 `tools` 互斥 |
| `tools` | Function Calling 和/或 MCP 工具定义（MCP 仅 Qwen3.8） |
| `input_audio_transcription` | 输入转录，模型固定为 `qwen3-asr-flash-realtime` |
| `video.input.representation_compact` | 视频聚合：`none`（默认，完整表征）或 `normal`（Token 数降为 1/4），仅 Qwen3.8 |
| `smooth_output` | 口语化/书面化风格，仅历史型号 `qwen3-omni-flash-realtime-2025-09-15` |

---

## 交互流程

### VAD 模式（默认）

服务端自动检测语音起止，检测到语音结束后自动生成响应。客户端持续发送 `input_audio_buffer.append`，服务端依次返回 `speech_started` → `speech_stopped` → `committed` → `conversation.item.created` → 响应事件。

### Manual 模式

将 `turn_detection` 设为 `null`。客户端显式发送 `input_audio_buffer.commit` 提交音频，再发送 `response.create` 触发响应。适用于按下即说场景。

### Function Calling

两种模式下均支持。服务端识别到需要调用工具时，发送 `response.function_call_arguments.delta/done`，客户端执行工具后通过 `conversation.item.create` 回传结果，再发送 `response.create` 续答。

### MCP 工具调用（仅 Qwen3.8）

MCP 由服务端执行工具，与 Function Calling（客户端执行）不同。配置后异步发现工具，`session.updated` 仅表示配置已接受，不代表工具可用。需要审批时客户端回复审批结果；拒绝或超时直接触发 `response.mcp_call.failed`。全部 MCP item 终态后收到 `response.done`，客户端再发一次 `response.create` 让模型基于结果续答。

Function Calling 与 MCP 可在同一会话共存，但不能同时启用 `enable_search`。

---

## SDK 支持

| 语言 | 最低版本 | 备注 |
|---|---|---|
| Python | DashScope SDK ≥ 2.0.1 | 通过 `client.audio.realtime.connect` 建连，迭代 `events()` 处理事件 |
| Java | DashScope SDK ≥ 2.22.15 | 通过 `OmniRealtimeParam` + `OmniRealtimeConversation` 建连 |
| C# | Bailian.DashScope 1.1.0 | .NET 10，本地 NuGet 源安装 |

示例代码仓库：[GitHub - alibabacloud-bailian-speech-demo/omni](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/omni)，提供音频对话、音视频对话和本地文件调用三种示例。

Python SDK 详细参数见 [Python SDK 参考](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md)，Java SDK 见 [Java SDK 参考](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md)。

---

## 限制与注意事项

1. **API Key 安全**：长期 API Key 只保存在服务端，不放入浏览器或移动端。前端场景使用临时 API Key 或由 AppServer 代理鉴权。
2. **Token 上限**：Qwen3.8 全部输入 Token 总数上限为 196608。多通道（2/4 声道）音频的 Token 数为普通音频的 2 倍。
3. **音频配置时机**：输入音频格式和采样率应在首段音频发送前配置，音频输入开始后不可修改。视频 `representation_compact` 同理。
4. **tools 与 enable_search 互斥**：不可同时开启。
5. **MCP 更新约束**：每次更新必须同时提供 `server_label` 和 `server_url`；仅在没有活动 Response 时更新。
6. **WebRTC 仅 VAD**：不支持 Manual 模式。
7. **连接 ≠ 就绪**：WebSocket/WebRTC/AOQ 连接建立后，必须发送 `session.update` 并收到 `session.updated` 确认后，再开始发送媒体数据。
8. **回声问题**：使用麦克风 + 扬声器时推荐佩戴耳机，避免回声触发语音打断。

## 来源文档

- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api-directory)
- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api)
- [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-access)
- [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-webrtc-access)
- [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-aoq-access)
- [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/server-events)
- [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/client-events)
- [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-omni-realtime)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-sdk-reference)
- [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-java-sdk)
- [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-csharp-sdk)



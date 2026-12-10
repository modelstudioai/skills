# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 是百炼平台的实时音视频翻译模型系列，可实时翻译语音并结合画面辅助理解，输出目标语种的译文，部分语种还支持译音。本页汇总该系列的模型清单、接入协议、关键参数与 SDK 用法，作为开发者快速查阅的索引页。完整字段定义以各接入文档和事件参考为准，详见 [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md)。

## 支持的模型

| 模型 ID | 说明 |
| --- | --- |
| `qwen3.8-livetranslate-flash-realtime` | 支持音频 + 图片输入；ASR 始终开启且识别结果免费；配置使用 `input_modalities` / `output_modalities` |
| `qwen3.5-livetranslate-flash-realtime` | 仅音频输入；ASR 可关闭；配置使用顶层 `modalities` / `voice` |
| `qwen3.5-livetranslate-flash-realtime-2026-05-19` | 快照版，当前能力与 `qwen3.5-livetranslate-flash-realtime` 相同 |

> **注意**：3.8 与 3.5 的配置结构和事件字段不同（如原文增量事件分别为 `conversation.item.input_audio_transcription.delta` 与 `.text`），不可混用示例代码，须按所选型号查阅 [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)。

## 接入协议

三种协议均可用于 Token Plan（此时接入域名中的 `WorkspaceId` 固定为 `token-plan`）：

- **WebSocket**：通过音频事件发送语音，可添加图像辅助翻译。地址为 `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型ID>`（新加坡为 `ap-southeast-1`），握手头设置 `Authorization: Bearer <API_KEY>`。详见 [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。
- **WebRTC**：媒体轨道传输音频，DataChannel 收发模型事件。鉴权在 SDP 交换时完成：业务 AppServer 以 `Content-Type: application/sdp` POST Offer SDP 到 `/api/v1/webrtc/realtime?model=...`，将 Answer SDP 原样返回浏览器。百炼不提供专用 WebRTC SDK。详见 [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md)。
- **AOQ（AI over QUIC）**：Client SDK 分轨传输媒体与事件，支持 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。AppServer 请求同一 `/api/v1/webrtc/realtime` 端点，但需带 `x-dashscope-rtc-transport: moq` 头，响应返回 `aoqTokenForClient`、`clientRelayEndpoints` 等连接凭证传给 SDK。详见 [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md)。

## 关键参数（session.update）

连接建立并收到 `session.created` 后发送 `session.update`，收到 `session.updated` 确认后再发送输入。核心字段：

| 字段 | 适用型号 | 说明 |
| --- | --- | --- |
| `input_modalities` | 3.8 | `["audio"]`（默认）或 `["audio", "video"]`；含 `video` 才处理图片帧 |
| `output_modalities` / `modalities` | 3.8 / 3.5 | `["text"]` 或 `["text", "audio"]`（默认） |
| `audio.input.format` | 3.8 | `pcm`（默认）或 `opus`；采样率默认 16000 Hz |
| `audio.input.turn_detection` | 3.8 | `speaker_detection`（默认，threshold 固定 0.5）或 `server_vad` |
| `turn_detection` | 3.5 | `server_vad`（threshold 默认 0.2，范围 [-1.0, 1.0]；silence_duration_ms 默认 1000，范围 [200, 6000]）；设为 `null` 进入 Manual 模式，由客户端 `input_audio_buffer.commit` 提交 |
| `input_audio_transcription.model` | 3.5 | 默认 `qwen3-asr-flash-realtime`；显式设 `null` 关闭 ASR。3.8 的 ASR 不可关闭 |
| `translation.language` | 通用 | 目标语种，默认 `en` |
| `translation.corpus.phrases` | 通用 | 热词映射表，如 `{"人工智能": "Artificial Intelligence"}` |
| `translation.same_language_skip_options` | 仅 3.5 | 同语种时跳过文本/音频输出，仅目标语种为 `zh`/`en` 时生效；3.8 不支持 |
| `enable_voice_clone` + `voice_clone_options.frequency` + `voice` | 通用 | 声音复刻，见下节 |

### 音色与声音复刻

按 [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md)：

| 方式 | `frequency` | `voice` |
| --- | --- | --- |
| 实时复刻一次（单人演讲） | `once` | `default` |
| 持续实时复刻（多人对话） | `always` | `default` |
| 使用预建音色 | `never` | 预建音色 ID |

未启用复刻时默认音色为 `Tina`。预建音色通过预建音色 API 创建，`target_model` 须与会话模型一致。实时复刻不额外收费，预建音色另行计费；模型调用按 Token 用量计费。

> **注意**：服务端事件参考中 3.5 的 `session.created` 示例显示 `"voice": "Cherry"`，而客户端事件文档声明两个型号默认音色均为 `Tina`，以实际返回为准。另外 C# SDK 的 `VadThreshold` 默认值为 0.5，与 3.5 服务端默认值 0.2 不一致，使用 3.5 时建议显式设置。

## 使用方式

### 交互流程

1. 建立连接，接收 `session.created`。
2. 发送 `session.update`，等待 `session.updated`（WebRTC 场景在此之后才挂载上行媒体轨道）。
3. 通过 `input_audio_buffer.append` 持续发送音频（3.8 可用 `input_image_buffer.append` 发送图片）。
4. 处理服务端事件：原文识别、译文增量（3.8 为 `response.text.delta` / `response.audio_transcript.delta`，3.5 为 `.text`）、译音 `response.audio.delta`（Base64 PCM）。
5. 输入结束后发送 `session.finish`，保持连接接收剩余结果，收到 `session.finished` 并播放完译音后再关闭连接。

音频规格：输入 16 kHz、16 bit、单声道裸 PCM（或 opus）；译音输出为 **PCM 24 kHz**，播放端须按此采样率初始化。

### SDK

WebSocket SDK 覆盖多语言，入口见 [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md)：

- **Python**：DashScope SDK ≥ 2.0.1，`client.audio.realtime.connect()` 建连，迭代 `session.events()` 收事件，`append_audio` / `end_session` 收发与收尾。参见 [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md)。
- **Java**：DashScope SDK ≥ 2.22.5，`OmniRealtimeConversation` + `OmniRealtimeCallback` 回调模式。
- **C#**：`QwenLiveTranslator` + `QwenLiveTranslateOptions`，事件驱动（`TranslatedAudioChunk`、`ResponseCompleted` 等），未封装字段可用 `SendRawEventAsync` 发送原始事件；随包 CLI 示例需 .NET 10。
- **Ruby**：`DashScope::Qwen::Translator`，`connect` 后用 `pump` 读取事件，`finish` 等待末段译文。
- **Flutter**：本地依赖 `aliyun_neonui`，Dart ≥ 3.4；`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio` → `dialogStop` → `nuiRelease`，事件从 `eventStream` 读取，译音从 `ttsAudioStream` 获取。

## 限制和注意事项

- **API Key 安全**：长期 API Key 只保存在服务端，不放入浏览器或移动端；前端场景由 AppServer 转发鉴权（WebRTC SDP / AOQ Token），或使用临时 API Key。
- **域名迁移**：建议使用业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` / `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`；旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用。API Key、地域、业务空间须匹配。
- **不要套用 Omni 对话流程**：实时翻译使用本模型的翻译配置和事件，不使用 `response.create`；连接建立不代表模型初始化完成，也不代表业务请求已完成。
- **收尾顺序**：`session.finish` 后须继续接收剩余结果直至 `session.finished`，提前断开可能丢失未返回的翻译或未播放的译音。
- **浏览器约束**：采集音频需安全上下文（HTTPS/localhost）和麦克风权限；接收译音需处理自动播放限制。Flutter iOS 上先启动麦克风再启动播放器，否则回复语音可能无声。
- **错误处理**：握手失败核对域名、地域、业务空间、API Key、模型名与开通状态；连接后依据 `error` 事件的 `code` / `param` 定位，保留 `event_id` 便于排查。

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)



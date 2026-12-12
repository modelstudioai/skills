# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 系列用于实时语音/音视频翻译：接收流式音频（可选图像辅助理解），输出目标语种译文，部分语种还可输出译音。该系列支持 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入协议，事件协议以 WebSocket 定义为基础，WebRTC/AOQ 通过各自的数据通道收发同样的模型事件。本页汇总模型清单、关键会话参数、接入方式与常见限制，细节以各接入文档和事件参考为准（见 [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)）。

## 支持的模型与功能

| 模型 | 说明 |
| --- | --- |
| `qwen3.8-livetranslate-flash-realtime` | 支持音频 + 图像输入（`input_modalities: ["audio","video"]`）；ASR 始终开启且不可关闭，识别结果免费；译音按 PCM 24 kHz 播放 |
| `qwen3.5-livetranslate-flash-realtime` | 仅音频输入；可配置/关闭 ASR、指定源语种；支持 `same_language_skip_options` |
| `qwen3.5-livetranslate-flash-realtime-2026-05-19` | 3.5 的快照版，当前能力与 `qwen3.5-livetranslate-flash-realtime` 相同 |

功能要点：

- 输出模态：`["text"]`（仅译文）或 `["text","audio"]`（译文 + 译音，默认）。
- 声音复刻：会话内实时提取输入音色（`once`/`always`），或使用预建音色（`never`）。实时复刻不额外收取复刻费用，预建音色另行计费，模型调用按 Token 计费。
- 翻译热词：`translation.corpus.phrases`，源词 → 目标词映射。
- 三种协议均可用于 Token Plan（此时接入域名中的 `WorkspaceId` 固定为 `token-plan`），可用模型与地域以 Token Plan 文档为准。

> **注意**：3.8 与 3.5 的会话字段和事件名不同，不能混用。3.8 用 `input_modalities`/`output_modalities` 与 `audio.input`/`audio.output`；3.5 用顶层 `modalities`、`voice`、`input_audio_format`、`sample_rate`、`turn_detection`。增量事件也不同：原文识别 3.8 为 `conversation.item.input_audio_transcription.delta`，3.5 为 `.text`；译文增量 3.8 为 `response.text.delta` / `response.audio_transcript.delta`，3.5 为 `response.text.text` / `response.audio_transcript.text`。

## 关键参数（session.update）

完整字段见 [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) 与 [服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md)。

### 通用

| 参数 | 适用型号 | 说明 |
| --- | --- | --- |
| `translation.language` | 全部 | 目标语种，默认 `en` |
| `translation.corpus.phrases` | 全部 | 热词映射表 |
| `enable_voice_clone` | 全部 | 默认 `false` |
| `voice_clone_options.frequency` | 全部 | `once` / `always` / `never` |
| `voice` | 全部 | 未启用复刻时为系统音色（默认 `Tina`）；`once`/`always` 必须为 `default`；`never` 为预建音色 ID |

### 3.8 专有

- `input_modalities`：`["audio"]`（默认）或 `["audio","video"]`；只有包含 `video` 时才处理 `input_image_buffer.append` 的图片。
- `output_modalities`：`["text"]` 或 `["text","audio"]`（默认）。
- `audio.input.format`：`type` 为 `pcm`（默认）或 `opus`，`sample_rate` 默认 16000 Hz。
- `audio.input.turn_detection.type`：`speaker_detection`（默认，实时说话人分离）或 `server_vad`；`speaker_detection` 的 `threshold` 取值固定为 `0.5`。
- `audio.output.voice`：译音音色（也可用顶层 `voice`）。
- 不支持 `translation.same_language_skip_options`。

### 3.5 专有

- `modalities`、顶层 `voice`。
- `sample_rate`：8000 或 16000（默认）；`input_audio_format`：`pcm`（默认）/`opus`；`output_audio_format` 当前仅 `pcm`。
- `input_audio_transcription.model`：默认 `qwen3-asr-flash-realtime`，显式设为 `null` 关闭 ASR；`language` 指定源语种，省略则自动识别。
- `turn_detection`：对象为 VAD 模式（`server_vad`，`threshold` 范围 [-1.0, 1.0] 默认 0.2，`silence_duration_ms` 范围 [200, 6000] 默认 1000）；设为 `null` 为 Manual 模式，需客户端发送 `input_audio_buffer.commit`。
- `translation.same_language_skip_options.skip_text` / `skip_audio`：仅目标语种为 `zh` 或 `en` 时生效。

### 声音复刻配置组合

| 方式 | `frequency` | `voice` |
| --- | --- | --- |
| 会话开始复刻一次（单人演讲） | `once` | `default` |
| 每次输出前复刻（多人对话） | `always` | `default` |
| 使用预建音色 | `never` | 预建音色 ID |

预建音色通过预建音色 API 创建，`target_model` 必须与后续翻译会话使用的模型一致，详见 [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md)。

> **注意**：服务端事件文档中 3.5 的 `session.created` 示例返回 `"voice": "Cherry"`，而客户端事件文档说明 3.5/3.8 默认音色为 `Tina`。以实际 `session.created`/`session.updated` 返回值为准，需要确定音色时显式设置 `voice`。

## 使用方式

### 域名与鉴权

- 北京：`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`；新加坡：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。API Key 必须与地域、业务空间匹配。
- 长期 API Key 只保存在服务端；浏览器/移动端使用由 AppServer 下发的临时 API Key。

| 协议 | 地址 / 鉴权 | 媒体与事件通道 |
| --- | --- | --- |
| WebSocket | `wss://<Host>/api-ws/v1/realtime?model=<model>`，握手头 `Authorization: Bearer <API_KEY>` | 音频/图片通过客户端事件发送 |
| WebRTC | `POST https://<Host>/api/v1/webrtc/realtime?model=<model>`，`Content-Type: application/sdp`，请求体为 Offer SDP，响应体为 Answer SDP | 音频走媒体轨道，事件走 DataChannel（示例通道名 `oai-events`） |
| AOQ | 同上 URL，`Content-Type: application/json` + `x-dashscope-rtc-transport: moq`，返回 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint` 等 | Client SDK 分轨传输媒体与 Data 事件 |

WebRTC 在 SDP 交换时完成鉴权，无需先申请 AOQ Token；浏览器需通过自建 AppServer 转发 SDP（示例中的 `/api/realtime/sdp` 是业务自建接口，不是百炼 URL）。AOQ 请求体可选 `clientIp`，用于分配最佳 Relay 接入点；`route_index` 缺省时按数组下标兜底。详见 [WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) 与 [AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md)。

### 会话生命周期

1. 建立连接，等待 `session.created`。
2. 发送 `session.update`，等待 `session.updated`（参数非法时返回 `error`）。WebRTC/AOQ 在收到确认后再挂载上行媒体轨道。
3. 通过 `input_audio_buffer.append` 发送音频（3.8 可另发 `input_image_buffer.append`）；3.5 Manual 模式下用 `input_audio_buffer.commit` 提交。
4. 处理服务端结果事件（原文识别、译文增量/定稿、`response.audio.delta` 译音分片）与 `error`。
5. 输入结束发送 `session.finish`，保持连接接收剩余结果，收到 `session.finished` 且本地译音播放完毕后再关闭连接。

> **注意**：实时翻译使用本系列的翻译配置与事件，不要套用 Omni 的 `response.create` 对话流程。连接建立仅代表传输通道就绪，不代表模型初始化完成或业务请求已完成。

### SDK

- WebSocket SDK：Python、Java、C#、Ruby、Flutter，清单见 [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md)。
  - Python：DashScope SDK ≥ 2.0.1，`client.audio.realtime.connect(...)`，在接收线程迭代 `session.events()`（不再用回调），`append_audio` / `update_session` / `end_session`。
  - Java：DashScope SDK ≥ 2.22.5，`OmniRealtimeParam` + `OmniRealtimeCallback` + `OmniRealtimeConversation`。
  - C#：`DashScope.Qwen.QwenLiveTranslator` + `QwenLiveTranslateOptions`，`AppendAudioAsync` / `AppendImageAsync` / `FinishAsync`，未封装字段用 `SendRawEventAsync`；随包 CLI 示例需 .NET 10 SDK。
  - Ruby：`DashScope::Qwen::Translator`，`connect` → `pump` 等待 `session.updated` → `append_audio` → `finish`。
  - Flutter：`aliyun_neonui` 本地依赖，`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio` → `dialogStop` → `nuiRelease`，事件读 `eventStream`、音频读 `ttsAudioStream`。
- AOQ Client SDK：Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。
- WebRTC：百炼不提供专用 SDK，Web 端用浏览器原生 API，其他端用标准 WebRTC 库。

> **注意**：[WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) 的“可用的 SDK”仅列 Python/Java/C#，而 SDK 目录页还包含 Ruby 与 Flutter；以目录页为准。另外 [Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) 示例对 3.5 使用了 `output_modalities` 参数名，与事件参考中 3.5 使用 `modalities` 的说明不一致，属于 SDK 封装层的参数映射，构造原始 JSON 时请按事件参考填写。

## 限制和注意事项

- **音频格式**：输入默认 PCM 16 kHz、单声道、16 bit 小端（3.5 可选 8000 Hz，可选 `opus`）；输出仅 `pcm`，3.8 译音为 24 kHz，播放端采样率需匹配。文件输入须为裸 PCM，WAV 需先去掉头部。
- **断句阈值**：3.8 `speaker_detection` 的 `threshold` 固定 `0.5`；3.5 `server_vad` 的 `threshold` 默认 0.2、范围 [-1.0, 1.0]。C# SDK 的 `VadThreshold` 默认 0.5，用于 3.5 时需按模型语义确认。
- **同语种跳过**：`same_language_skip_options` 仅 3.5 支持，且目标语种为 `zh`/`en` 时生效；3.8 不支持。
- **ASR**：3.8 源语音识别始终开启、不可关闭且免费；3.5 可通过 `input_audio_transcription.model = null` 关闭。
- **域名迁移**：旧域名 `wss://dashscope.aliyuncs.com` / `wss://dashscope-intl.aliyuncs.com` 仍可用，但推荐迁移到业务空间专属域名。C# SDK 的 `Url` 默认值仍是旧域名，使用专属域名时需显式传入完整地址（`WorkspaceId` 选项走 `X-DashScope-WorkSpace` 头，与专属域名是两种方式）。
- **安全**：长期 API Key 不得进入浏览器或移动端；WebRTC 页面与自建 SDP 接口需同源（协议、主机、端口一致），采集音频需安全上下文与麦克风权限。
- **播放与收尾**：浏览器需处理自动播放限制（保留手动播放入口）；提前断开会丢失未返回的译文和未播放的译音。iOS（Flutter）先启动麦克风再启动播放器，若播放器已启动需在麦克风启动后重启，否则译音可能无声。
- **错误排查**：握手失败先核对域名、地域、业务空间、API Key、模型名与开通状态；连接后依据 `error` 事件的 `code`/`param` 定位，保留 `event_id`，不要以“无响应”判定协议不支持。

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)



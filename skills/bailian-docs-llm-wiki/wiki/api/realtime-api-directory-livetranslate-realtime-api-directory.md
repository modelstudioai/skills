# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 是百炼平台的实时语音/音视频翻译模型系列，接收流式音频（可选图像辅助理解），输出目标语种的译文，部分目标语种还支持输出译音。该系列支持 WebSocket、WebRTC、AOQ（AI over QUIC）三种接入协议，并提供多语言 SDK。本页汇总模型清单、协议选型、关键会话参数、调用流程与已知限制，便于开发者快速定位对应的接入与事件参考文档。

## 支持的模型与功能

模型清单见 [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)：

| 模型 ID | 说明 |
| --- | --- |
| `qwen3.8-livetranslate-flash-realtime` | 支持音频 + 图像输入；ASR 始终开启且不可关闭（识别结果免费） |
| `qwen3.5-livetranslate-flash-realtime` | 当前能力与快照版 `qwen3.5-livetranslate-flash-realtime-2026-05-19` 相同 |
| `qwen3.5-livetranslate-flash-realtime-2026-05-19` | 快照版 |

核心能力：

- 实时语音翻译，输出译文文本；可选同时输出译音（PCM）。
- 图像辅助理解（3.8，`input_modalities` 含 `video` 时生效）。
- 热词（`translation.corpus.phrases`）提升专有名词翻译准确率。
- 声音复刻：实时提取输入音色，或使用预先创建的固定音色。
- 说话人分离 / 服务端 VAD 断句。

> **注意**：3.8 与 3.5 的会话配置字段和事件字段**不兼容**（如 `output_modalities` vs `modalities`、增量事件名不同），切换型号时必须同步修改配置与事件解析逻辑，详见 [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)。

## 接入协议选型

| 协议 | 媒体传输 | 事件传输 | 鉴权时机 | 适用端 |
| --- | --- | --- | --- | --- |
| WebSocket | `input_audio_buffer.append` / `input_image_buffer.append` 事件 | 同一连接 | 握手请求头 `Authorization` | 服务端、浏览器、移动端（有 SDK） |
| WebRTC | 音频媒体轨道 | DataChannel（示例名 `oai-events`） | SDP 交换请求 | Web（浏览器原生 API），其他端用标准 WebRTC 库；百炼不提供专用 WebRTC SDK |
| AOQ | SDK 媒体轨 | SDK Data 轨 | 先向服务端申请建连凭证 | Android / iOS / HarmonyOS / Windows / macOS / Electron / Linux |

三种协议均可用于 Token Plan；使用 Token Plan 时接入域名中的 `WorkspaceId` 固定为 `token-plan`。

### 地址与鉴权

- 北京：`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

WebSocket（[Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)）：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-livetranslate-flash-realtime
```

握手头设置 `Authorization: Bearer <API_KEY>`；可选 `user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`。

WebRTC / AOQ 共用同一分配接口，区别在请求头与请求体：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model>
```

- WebRTC：`Content-Type: application/sdp`，请求体为 Offer SDP，响应正文为 Answer SDP（原样回传浏览器）。
- AOQ：`Content-Type: application/json` + `x-dashscope-rtc-transport: moq`，请求体可带 `clientIp`（选填，用于分配最佳 Relay 接入点）。响应含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash`，传给 Client SDK。详见 [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md)。

**长期 API Key 只能保存在业务 AppServer**，浏览器/移动端使用临时 API Key 或由服务端转发 SDP / 下发 AOQ Token。

## 关键参数（session.update）

完整字段见 [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)。

### 3.8 专有结构

| 参数 | 取值 / 默认 | 说明 |
| --- | --- | --- |
| `input_modalities` | `["audio"]`（默认）/ `["audio","video"]` | 含 `video` 才处理 `input_image_buffer.append` |
| `output_modalities` | `["text"]` / `["text","audio"]`（默认） | 输出模态 |
| `audio.input.format.type` | `pcm`（默认）/ `opus` | 输入编码 |
| `audio.input.format.sample_rate` | 16000（默认） | 输入采样率（Hz） |
| `audio.input.turn_detection.type` | `speaker_detection`（默认）/ `server_vad` | 说话人分离或 VAD |
| `audio.input.turn_detection.threshold` | `speaker_detection` 时固定 `0.5` | 低于阈值的声音被过滤 |
| `audio.output.voice` | 未启用复刻时默认 `Tina` | 也可用顶层 `session.voice` |
| `translation.language` | 默认 `en` | 目标语种 |
| `translation.corpus.phrases` | map | 热词：源词 → 目标词 |

3.8 示例：

```json
{
  "type": "session.update",
  "session": {
    "input_modalities": ["audio", "video"],
    "output_modalities": ["text", "audio"],
    "audio": {
      "input": { "turn_detection": { "type": "speaker_detection", "threshold": 0.5 } },
      "output": { "voice": "default" }
    },
    "enable_voice_clone": true,
    "voice_clone_options": { "frequency": "once" },
    "translation": {
      "language": "en",
      "corpus": { "phrases": { "人工智能": "Artificial Intelligence" } }
    }
  }
}
```

### 3.5 专有结构

| 参数 | 取值 / 默认 | 说明 |
| --- | --- | --- |
| `modalities` | `["text"]` / `["text","audio"]`（默认） | 替代 3.8 的 `output_modalities` |
| `voice` | 默认 `Tina` | 顶层设置音色 |
| `input_audio_format` | `pcm`（默认）/ `opus` | 输入编码 |
| `sample_rate` | 8000 / 16000（默认） | 输入采样率 |
| `output_audio_format` | 仅 `pcm` | 输出编码 |
| `input_audio_transcription.model` | `qwen3-asr-flash-realtime`（默认）/ `null` | 设为 `null` 关闭 ASR |
| `input_audio_transcription.language` | 省略则自动识别 | 源语种 |
| `turn_detection` | 对象（默认 `server_vad`）/ `null` | `null` 为 Manual 模式，需客户端 `input_audio_buffer.commit` |
| `turn_detection.threshold` | 默认 0.2，范围 [-1.0, 1.0] | VAD 灵敏度 |
| `turn_detection.silence_duration_ms` | 默认 1000，范围 [200, 6000] | 判定语音结束的静音时长 |
| `translation.same_language_skip_options` | `skip_text` / `skip_audio` | 仅目标语种为 `zh`/`en` 时生效；**3.8 不支持** |

### 3.8 / 3.5 事件字段差异

| 内容 | 3.5 | 3.8 |
| --- | --- | --- |
| 原文识别增量 | `conversation.item.input_audio_transcription.text` | `conversation.item.input_audio_transcription.delta` |
| 译文增量（仅文本） | `response.text.text` | `response.text.delta` |
| 译文增量（文本+音频） | `response.audio_transcript.text` | `response.audio_transcript.delta` |

## 音色与声音复刻

在 `session.update` 中组合 `enable_voice_clone`、`voice_clone_options.frequency`、`voice`（见 [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md)）：

| 方式 | `frequency` | `voice` | 场景 |
| --- | --- | --- | --- |
| 实时复刻一次 | `once` | `default` | 单人演讲，会话开始提取一次并复用 |
| 持续实时复刻 | `always` | `default` | 多人对话，音色跟随输入变化 |
| 使用预建音色 | `never` | 预建音色 ID | 使用事先创建的固定音色 |

- `enable_voice_clone` 默认 `false`；启用后不可再使用系统预设音色，否则服务端报错。
- 预建音色通过预建音色 API 创建，`target_model` 必须与后续翻译会话的模型一致。
- 实时复刻不额外收取复刻费用；提前创建音色另行计费；模型调用按 Token 用量计费。

> **注意**：默认音色为 `Tina`，但 [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) 中 3.5 的 `session.created` 示例返回 `"voice": "Cherry"`，该值为示例而非默认值；实际默认值以 `session.created`/`session.updated` 返回为准。

> **注意**：C# SDK 的 `VadThreshold` 默认值为 `0.5`，而 3.5 服务端 `server_vad.threshold` 默认为 `0.2`；3.8 的 `speaker_detection.threshold` 固定为 `0.5`。跨型号迁移时不要直接沿用 SDK 默认阈值。

## 使用方式

### 标准会话流程（以 WebSocket 为基准）

1. 建立连接（握手时鉴权），接收 `session.created`。
2. 发送 `session.update`，等待 `session.updated`；参数非法则返回 `error`。
3. 发送输入：`input_audio_buffer.append`（音频）、`input_image_buffer.append`（图像，需 `input_modalities` 含 `video`）。VAD/说话人检测模式下服务端自动断句；3.5 Manual 模式需 `input_audio_buffer.commit`。
4. 处理服务端事件：原文识别、译文增量/定稿、`response.audio.delta`（Base64 PCM）、状态与 `error`。
5. 输入结束发送 `session.finish`，**保持连接**继续接收剩余结果，收到 `session.finished` 并完成本地译音播放后再关闭连接。

WebRTC 差异：连接建立仅代表传输通道就绪，需先发 `session.update` 并收到 `session.updated`，再挂载上行媒体轨道；浏览器需安全上下文、麦克风权限，并处理自动播放限制。AOQ 差异：SDK 负责采集/编解码/播放，应用通过 Data 轨收发上述模型事件。

### SDK

目录见 [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md)。

| 语言 | 入口类 / 关键 API | 前提 |
| --- | --- | --- |
| Python | `client.audio.realtime.connect(...)`、`session.update_session()`、`append_audio()`、`events()` 迭代、`end_session()` | DashScope SDK ≥ 2.0.1 |
| Java | `OmniRealtimeParam` / `OmniRealtimeConversation` / `OmniRealtimeCallback` | DashScope SDK ≥ 2.22.5 |
| C# | `DashScope.Qwen.QwenLiveTranslator` + `QwenLiveTranslateOptions`；`AppendAudioAsync`、`AppendImageAsync`、`SendRawEventAsync`、`FinishAsync` | 随包示例需 .NET 10 SDK |
| Ruby | `DashScope::Qwen::Translator`；`connect`、`pump`、`append_audio`、`finish` | 按 Ruby SDK 安装说明配置 |
| Flutter | `NativeNui()`；`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio` → `dialogStop` → `nuiRelease` | Dart ≥ 3.4 且 < 4.0，本地依赖 `aliyun_neonui` |

Python 示例要点（[Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md)）：`dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")`，麦克风 16 kHz 采集、扬声器 24 kHz 播放，接收线程迭代 `session.events()`（不再使用回调）。

C# 未封装的字段可用 `SendRawEventAsync` 直接发送完整客户端事件；音视频翻译需先将 `session.input_modalities` 设为 `["audio","video"]`。

> **注意**：WebSocket 接入文档的"SDK 与参考"仅列 Python/Java，"可用的 SDK"列 Python/Java/C#，而 SDK 目录页实际包含 Python、Java、C#、Ruby、Flutter 五种，以目录页为准。

> **注意**：C# SDK 的 `Url` 默认值仍为旧域名 `wss://dashscope.aliyuncs.com/api-ws/v1/realtime`。Python/Java SDK 文档建议迁移至业务空间专属域名 `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（新加坡 `ap-southeast-1`）；旧域名仍可用，但新接入建议直接使用专属域名并显式设置 `Url`。

## 限制与注意事项

- **音频格式**：输入默认裸 PCM 16 kHz、16 bit、单声道（3.5 可选 8000；可选 `opus`）；译音输出为 PCM **24 kHz**，播放端采样率必须匹配，否则音调异常。3.5 的 `output_audio_format` 当前仅支持 `pcm`。
- **不要套用 Omni 对话流程**：实时翻译使用本模型的翻译配置与事件，不使用 Omni 的 `response.create`。
- **连接建立 ≠ 请求完成**：必须等到 `session.updated` 再发送输入，等到 `session.finished` 再断开；提前取消会丢失未返回的译文和未播放的译音。
- **ASR 差异**：3.8 的 ASR 始终开启、不可关闭且识别结果免费；3.5 可通过 `input_audio_transcription.model = null` 关闭。
- **同语种跳过**：`same_language_skip_options` 仅 3.5 支持，且目标语种为 `zh`/`en` 时生效。
- **画面输入**：WebRTC 与 AOQ 的图像输入能力取决于型号与场景，需按对应接入文档确认。
- **凭证安全**：长期 API Key 不进入浏览器/移动端；WebRTC 由 AppServer 转发 SDP，AOQ 由 AppServer 申请 Token 后下发。示例中的 `/api/realtime/sdp` 是业务自建接口，不是百炼提供的 URL。
- **Flutter/iOS 音频顺序**：先启动麦克风再启动播放器；若播放器已启动，需在麦克风启动后重启播放器，否则译音无声。
- **错误排查**：握手失败先核对域名、地域、业务空间、API Key、模型名与开通权限；连接后依据 `error` 事件的 `code`/`message`/`param` 定位，保留 `event_id` 便于排查，不要以"无响应"判定协议不支持。

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)



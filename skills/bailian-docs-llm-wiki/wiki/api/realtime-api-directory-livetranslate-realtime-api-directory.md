# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 是百炼平台的实时音视频翻译模型系列，可实时翻译语音并结合画面辅助理解，输出目标语种的译文文本，部分语种还支持译音输出。该系列支持 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入协议，并提供 Python、Java、C#、Ruby、Flutter 五种语言的 WebSocket SDK。本页汇总模型清单、关键参数差异、接入方式与常见限制，便于开发者快速选型和集成。

## 支持的模型

| 模型 ID | 说明 |
| --- | --- |
| `qwen3.8-livetranslate-flash-realtime` | 最新版本，支持音频+图片输入，ASR 始终开启且免费 |
| `qwen3.5-livetranslate-flash-realtime` | 稳定版本，当前能力与快照版一致 |
| `qwen3.5-livetranslate-flash-realtime-2026-05-19` | 3.5 的快照版 |

> **注意**：3.8 与 3.5 的会话配置字段和事件名称存在显著差异（详见下文"关键参数"），不可混用。选择模型后务必按对应版本查阅 [客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) 和 [服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md)。

完整概述参见 [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)。

## 接入协议选型

### WebSocket

通过音频事件发送语音，可添加图像辅助翻译。浏览器原生支持 WebSocket，但长期 API Key 必须保存在服务端。提供 Python / Java / C# / Ruby / Flutter SDK。

- 地址格式：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<MODEL_ID>`
- 鉴权：握手请求头 `Authorization: Bearer <API_KEY>`

详细流程见 [WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。

### WebRTC

通过媒体轨道传输音频，DataChannel 收发模型事件。Web 端使用浏览器原生 API，百炼不提供专用 WebRTC SDK。鉴权在 SDP 交换时完成，由业务 AppServer 转发 Offer/Answer SDP。

- SDP 交换地址：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<MODEL_ID>`
- 请求头：`Authorization: Bearer <API_KEY>`、`Content-Type: application/sdp`

详细流程见 [WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md)。

### AOQ（AI over QUIC）

SDK 负责媒体采集、编解码、传输和播放，应用通过 Data 轨发送模型事件。Client SDK 支持 Android、iOS、HarmonyOS、Windows、macOS、Electron 和 Linux。

- 连接凭证获取：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<MODEL_ID>`
- 额外请求头：`x-dashscope-rtc-transport: moq`、`Content-Type: application/json`
- 响应包含 `aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint` 等字段，传给 Client SDK 建连。

详细流程见 [AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md)。

三种协议均可用于 Token Plan，可用模型和地域以 Token Plan 个人版及团队版说明为准。

## 关键参数与版本差异

### 会话配置（session.update）

连接建立并收到 `session.created` 后，发送 `session.update` 配置会话，收到 `session.updated` 确认后再发送输入。

#### 3.8 与 3.5 核心字段对照

| 配置项 | qwen3.8 | qwen3.5 |
| --- | --- | --- |
| 输出模态 | `session.output_modalities` | `session.modalities` |
| 输入模态 | `session.input_modalities`（`["audio"]` 或 `["audio","video"]`） | 不支持图片输入 |
| 音色设置 | `session.audio.output.voice` | `session.voice` |
| 断句检测类型 | `speaker_detection`（默认，阈值固定 0.5） | `server_vad`（默认，阈值 0.2，范围 [-1.0, 1.0]） |
| ASR 控制 | 始终开启，不可关闭，识别结果免费 | 通过 `input_audio_transcription.model` 控制，设为 `null` 可关闭 |
| 源语种指定 | 自动识别 | `input_audio_transcription.language`，省略时自动识别 |
| 同语种跳过 | 不支持 `same_language_skip_options` | 支持（仅目标语种为 zh/en 时生效） |

#### 增量事件名称差异

| 事件用途 | qwen3.8 | qwen3.5 |
| --- | --- | --- |
| 原文识别增量 | `conversation.item.input_audio_transcription.delta` | `conversation.item.input_audio_transcription.text` |
| 纯文本译文增量 | `response.text.delta` | `response.text.text` |
| 文本+音频译文增量 | `response.audio_transcript.delta` | `response.audio_transcript.text` |

### 音频格式

- **输入**：PCM（默认）或 Opus；采样率 16000 Hz（3.5 还支持 8000 Hz）
- **输出**：PCM，24000 Hz（3.8 播放译音时须按此采样率）
- 输入文件要求：16 kHz、单声道、16 bit 小端裸 PCM

### 翻译配置

```json
{
  "translation": {
    "language": "en",
    "corpus": {
      "phrases": {
        "人工智能": "Artificial Intelligence",
        "机器学习": "Machine Learning"
      }
    }
  }
}
```

- `language`：目标语种，默认 `en`
- `corpus.phrases`：热词映射表，提升特定词汇翻译准确性

### 声音复刻

通过 `enable_voice_clone` 和 `voice_clone_options.frequency` 控制，详见 [音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md)。

| frequency | voice 取值 | 适用场景 |
| --- | --- | --- |
| `once` | `default` | 单人演讲，会话开始时提取一次音色 |
| `always` | `default` | 多人对话，每次输出前实时复刻 |
| `never` | 预建音色 ID | 使用事先创建的固定音色 |

> **注意**：`frequency` 为 `once` 或 `always` 时，`voice` 必须设为 `default`，不可使用系统预设音色，否则服务端返回错误。预建音色的 `target_model` 须与会话模型一致。实时复刻不额外收费，预建音色另行计费。

## 使用方式

### 基本交互流程

1. 建立连接（WebSocket 握手 / WebRTC SDP 交换 / AOQ Token 获取）
2. 收到 `session.created` → 发送 `session.update` → 收到 `session.updated`
3. 通过 `input_audio_buffer.append` 持续发送音频（WebRTC/AOQ 通过媒体轨道）
4. 处理服务端事件：原文识别、译文增量、译音数据、错误等
5. 输入结束后发送 `session.finish`，保持连接接收剩余结果
6. 收到 `session.finished` 且本地译音播放完毕后，关闭连接

> **注意**：实时翻译使用本模型的翻译配置和事件，不套用 Omni 的 `response.create` 对话流程。连接建立不代表模型已完成初始化，必须等到 `session.updated` 后再发送输入。

### SDK 一览

| 语言 | 最低版本要求 | 参考文档 |
| --- | --- | --- |
| Python | DashScope SDK ≥ 2.0.1 | [Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) |
| Java | DashScope SDK ≥ 2.22.5 | [Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) |
| C# | .NET 10 SDK | [C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) |
| Ruby | — | [Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) |
| Flutter | Dart ≥ 3.4, < 4.0 | [Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) |

SDK 目录页：[WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md)。

### 域名与地域

| 地域 | WebSocket 域名 | HTTP 域名 |
| --- | --- | --- |
| 华北2（北京） | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` | 同左 |
| 新加坡 | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` | 同左 |

旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，建议迁移至业务空间专属域名以获得更好的性能和稳定性。使用 Token Plan 时，`WorkspaceId` 固定为 `token-plan`。

## 限制和注意事项

1. **API Key 安全**：长期 API Key 只保存在服务端，不放入浏览器或移动端。移动端应使用临时 API Key。
2. **输出模态组合**：仅支持 `["text"]` 或 `["text", "audio"]`，不支持仅输出音频。
3. **3.8 图片输入**：须在 `input_modalities` 中包含 `"video"` 后，模型才会处理 `input_image_buffer.append` 发送的图片。WebRTC 和 AOQ 的画面输入取决于所用型号和场景。
4. **3.8 断句阈值**：`speaker_detection` 的 `threshold` 固定为 0.5，不可自定义；3.5 的 `server_vad` 阈值范围为 [-1.0, 1.0]。
5. **收尾顺序**：发送 `session.finish` 后不要立即断开连接，需等待 `session.finished` 并完成本地译音播放后再关闭。提前断开可能丢失未返回的翻译或未播放的译音。
6. **错误处理**：握手失败时核对域名、地域、业务空间、API Key、模型名称及开通状态；连接建立后根据 `error` 事件定位问题，保留 `event_id` 便于排查。
7. **浏览器限制**：WebRTC 采集音频需安全上下文（HTTPS）和麦克风权限；接收音频时需处理浏览器自动播放限制。

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)



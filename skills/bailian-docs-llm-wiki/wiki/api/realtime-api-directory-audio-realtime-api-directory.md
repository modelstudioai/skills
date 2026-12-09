# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是百炼平台的实时语音对话 API，支持文本和流式音频输入，返回文本与音频。当前提供 `qwen-audio-3.1-realtime-plus`、`qwen-audio-3.1-realtime-flash`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash` 四个模型，均支持 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入协议。本页汇总模型能力、关键参数、接入方式与限制，便于开发者快速选型和集成。

## 支持的模型与功能

| 模型 | 说明 |
| --- | --- |
| `qwen-audio-3.1-realtime-plus` / `flash` | 3.1 系列，默认音色 `longanqian_v3.1`，支持多语种转写/合成语言指定、`output_audio` 配置 |
| `qwen-audio-3.0-realtime-plus` / `flash` | 3.0 系列，默认音色 `longanqian`，系统音色范围较小 |

核心功能：

- **实时语音对话**：流式 ASR 转写 + 模型推理 + 流式 TTS 输出，支持用户打断。
- **轮次检测**：`server_vad`（服务端 VAD）、`smart_turn` / `smart_turn_v2`（语义轮次，推荐 v2）、push-to-talk（手动提交）。
- **Function Calling**：通过 `tools` 定义工具，模型自主决定调用；客户端执行后回写结果并触发下一轮推理。
- **联网搜索**：`enable_search` 开启后模型可自主判断是否搜索，可与 Function Calling 同时使用。
- **声音复刻**：通过音色复刻 API 创建自定义音色，在会话中使用。
- **即时热词**：提升特定词汇的 ASR 识别准确率。

详见 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) 概述页。

## 接入协议选型

| 协议 | 传输方式 | 适用场景 |
| --- | --- | --- |
| WebSocket | 事件收发音频和文本 | 浏览器原生支持；服务端集成；有各语言 SDK |
| WebRTC | 音频轨道传媒体，DataChannel 传事件 | Web 端低延迟音频；百炼不提供专用 WebRTC SDK |
| AOQ | Client SDK 传音频，独立 Data 轨传事件 | 移动端/桌面端（Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux） |

三种协议均可用于 Token Plan。事件定义以 WebSocket 为基础，AOQ/WebRTC 通过各自数据通道收发相同的模型事件。

### WebSocket 接入

接口地址（必须使用 `wss://`）：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

请求头：

- `Authorization: Bearer <your_api_key>`（必选，握手阶段验证，失败返回 HTTP 401/403）
- `X-DashScope-WorkSpace`（可选，业务空间 ID）
- `user-agent`（可选）

典型交互流程（server_vad 模式）：连接建立 → `session.created` → 发送 `session.update` → `session.updated` → 持续 `input_audio_buffer.append` → 服务端检测语音起止 → 自动流式返回文本/音频增量 → `response.done`。完整时序见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

### WebRTC 接入

由业务 AppServer 转发 SDP 交换完成鉴权：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model_name>
Content-Type: application/sdp
Authorization: Bearer <API_KEY>
请求体: Offer SDP；响应体: Answer SDP
```

注意：连接成功仅表示传输通道建立，需发送 `session.update` 并收到 `session.updated` 后再挂载上行媒体轨道。浏览器端需处理麦克风权限和自动播放限制。

### AOQ 接入

AppServer 请求建连凭证（请求头加 `x-dashscope-rtc-transport: moq`），响应包含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint`，传给 Client SDK 建连。可选传 `clientIp` 以获得最佳 Relay 接入点。详见 [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md)。

## 关键参数（session.update）

通过 `session.update` 事件配置会话，仅传需要变更的字段。完整字段见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)。

| 参数 | 说明 |
| --- | --- |
| `modalities` | `["text"]` 仅文本；`["audio","text"]`（默认）文本+音频 |
| `voice` | 音色名称或复刻 `voice_id`。**仅首次 session.update 可设置**，后续传入被忽略 |
| `turn_detection` | `server_vad` / `smart_turn` / `smart_turn_v2`（推荐）对象；`null` 为 push-to-talk。**仅在 IDLE 状态（首次发送音频前）可修改** |
| `instructions` | 系统指令，设定角色、风格，对整个会话生效 |
| `input_audio_format` | 仅支持 `pcm`（16kHz 16bit 单声道），IDLE 状态可改 |
| `output_audio_format` | 仅支持 `pcm`（24kHz 16bit 单声道） |
| `speech_rate` | 语速 `[0.5, 2.0]`，默认 `1.0` |
| `enable_speech_emotion` | 情绪增强，默认 `true` |
| `max_history_turns` | 历史 QA 轮数 1–50，默认 20 |
| `input_audio_transcription.language` | 源语种（zh/en/ja/ko 等 14 种），仅 3.1 系列 |
| `input_audio_transcription.corpus.vocabulary` | 即时热词，权重 1–5；权重 50 为超级热词（最多 50 个）；每次最多 2000 词，新词表整体覆盖旧词表，传 `{}` 清空 |
| `output_audio.language` | TTS 目标语种（仅 3.1 系列），不保证生效，也不改变回复文本语种；文本语种需通过 `instructions` 指定 |
| `enable_search` / `search_options` | 联网搜索开关及来源返回配置 |
| `tools` | Function Calling 工具定义（`type: function` + name/description/parameters） |

服务端事件（`session.created`、`input_audio_buffer.speech_started/stopped`、`response.audio.delta`、`response.done`、`error` 等）见 [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。`smart_turn` 模式下无效轮次通过 `speech_stopped` 的 `reason: turn_invalid` 标识，无语义声音经 `conversation.item.ambient_audio_transcription.delta` 透传。

## SDK 支持

WebSocket SDK 覆盖以下平台/语言：

- **服务端**：Node.js（≥18，`RealtimeClient`）、C#（示例需 .NET 10）、Ruby
- **移动端**：Android（AAR）、iOS（xcframework）、HarmonyOS（HAR）、Flutter（Dart ≥3.4，本地包依赖）

移动端 SDK 通用流程：`initialize`（连接 JSON）→ `setParams`（会话 JSON）→ `startDialog` → 回调中采集/推送 PCM → 接收音频与事件 → `stopDialog` → `release`。注意 URL 中的 `model` 与 `nls_config.model` 必须一致；Flutter SDK 中 `modalities`、`turn_detection` 需以 JSON 字符串形式传入。

Node.js 快速示例（push-to-talk 模式）：

```javascript
const client = new RealtimeClient({
  apiKey: process.env.DASHSCOPE_API_KEY,
  model: 'qwen-audio-3.1-realtime-plus',
  voice: 'longanqian_v3.1',
  turnDetection: null,
})
client.once('sessionUpdated', () => { /* appendAudio → commit → createResponse */ })
await client.connect()
```

## 音色配置与声音复刻

- 3.1 系列默认 `longanqian_v3.1`，可用 3.1 TTS Plus/Flash 全部音色；3.0 系列可选 `longanqian`、`longanlingxin`、`longanlingxi`、`longanxiaoxin`、`longanlufeng`。
- 复刻音色：创建时 `target_model` 必须与对话使用的模型一致，音色状态为 `OK` 后可用；在首次 `session.update` 中将 `voice` 设为 `voice_id`。
- 创建音色免费，使用复刻音色对话按目标模型计费。详见 [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md)。

## 限制和注意事项

1. **API Key 安全**：长期 API Key 只能保存在服务端，不得放入浏览器或移动端代码；客户端应使用服务端下发的临时 API Key。
2. **域名迁移**：建议从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（北京）或 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`（新加坡）。旧域名仍可用。使用 Token Plan 时 AOQ 接入域名中的 `WorkspaceId` 固定为 `token-plan`。
3. **音频格式固定**：输入 16kHz/16bit/单声道 PCM，输出 24kHz/16bit/单声道 PCM，不支持其他格式。
4. **参数修改时机**：`voice` 仅首次 `session.update` 生效；`turn_detection` 和 `input_audio_format` 仅在 IDLE 状态可改。
5. **错误处理**：`invalid_request_error` 不中断连接；`server_error` 会终止连接。同一时间只能有一个 response 在进行中。
6. **地域一致性**：API Key、Workspace ID 与服务域名须属于同一地域。

> **注意**：部分 SDK 文档（如 Node.js、C#、Android/iOS/HarmonyOS 示例）仍以旧域名 `dashscope.aliyuncs.com` 作为默认地址，而 WebSocket 接入文档已推荐使用业务空间专属域名。两者均可用，但新接入建议直接采用专属域名以获得更好的性能和稳定性。

> **注意**：服务端事件文档中 `session.updated` 的示例出现了内部模型名 `pre-fun-realtime-audiochat-beta-3`，该名称不在公开模型列表中，实际调用请使用 `qwen-audio-3.x-realtime-plus/flash` 系列模型 ID。

## 来源文档

- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-conversation-api-references)
- [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-websocket-access)
- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-api-directory)
- [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-aoq-access)
- [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-audiochat-client-events)
- [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-webrtc-access)
- [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-voice-cloning-api)
- [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-websocket-sdk)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)



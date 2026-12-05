# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是百炼平台的实时语音对话 API，支持文本和流式音频输入，返回文本与音频输出。本页汇总该 API 的模型列表、接入协议、关键参数和使用限制，帮助开发者快速定位所需文档。完整概述见 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)。

## 支持的模型

| 模型 ID | 说明 |
| --- | --- |
| `qwen-audio-3.1-realtime-plus` | 3.1 Plus，功能最全（多语种转写、输出语种控制等） |
| `qwen-audio-3.1-realtime-flash` | 3.1 Flash，低延迟版本 |
| `qwen-audio-3.0-realtime-plus` | 3.0 Plus |
| `qwen-audio-3.0-realtime-flash` | 3.0 Flash |

四个模型均支持 WebSocket、WebRTC 和 AOQ 三种接入协议，均可用于 Token Plan。

## 接入协议

### WebSocket

通过事件收发音频和文本，浏览器原生支持。接口地址：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

鉴权在握手阶段完成，请求头设置 `Authorization: Bearer <API_KEY>`。详细流程见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

> **注意**：旧域名 `dashscope.aliyuncs.com` 仍可使用，但官方建议迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，以获得更好的性能和稳定性。部分 SDK 示例（如 Node.js SDK、C# SDK）默认仍使用旧域名，实际部署时请按需替换。

### WebRTC

音频通过媒体轨道传输，模型事件和文本通过 DataChannel 传输。浏览器端使用原生 API，百炼不提供专用 WebRTC SDK。鉴权在 SDP 交换时完成，无需先获取 AOQ Token。详见 [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md)。

SDP 交换接口：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model_name>
Content-Type: application/sdp
Authorization: Bearer <API_KEY>
```

请求体为 Offer SDP 字符串，成功响应返回 Answer SDP。长期 API Key 必须由业务 AppServer 保管，不放入前端。

### AOQ（AI over QUIC）

SDK 负责音频采集、编解码、传输和播放，应用通过独立 Data 轨收发模型事件。Client SDK 支持 Android、iOS、HarmonyOS、Windows、macOS、Electron 和 Linux。详见 [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md)。

AOQ 需先由 AppServer 请求连接凭证（请求头加 `x-dashscope-rtc-transport: moq`），获取 `aoqTokenForClient`、Relay 接入点等信息后传给客户端 SDK。

## 交互模式

通过 `session.update` 中的 `turn_detection` 配置：

| 模式 | `turn_detection` 值 | 说明 |
| --- | --- | --- |
| server_vad | `{ "type": "server_vad" }` | 服务端 VAD 检测语音起止，自动触发推理 |
| smart_turn / smart_turn_v2 | `{ "type": "smart_turn_v2" }`（推荐） | 融合声学与语义判断轮次边界，过滤无语义声音 |
| push-to-talk | `null` | 客户端手动提交音频并触发推理 |

`smart_turn_v2` 在 `smart_turn` 基础上增强上下文理解，减少多人场景中的误回复和误打断。`turn_detection` 仅在首次发送音频之前（IDLE 状态）允许修改。

## 关键会话参数

以下参数通过 `session.update` 事件的 `session` 对象设置，完整字段定义见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `modalities` | array | 输出模态：`["text"]` 或 `["audio", "text"]`（默认） |
| `voice` | string | TTS 音色，仅首次 `session.update` 可设置。3.1 默认 `longanqian_v3.1`，3.0 默认 `longanqian` |
| `instructions` | string | 系统指令，设定角色和行为偏好 |
| `input_audio_format` | string | 输入格式，当前仅 `pcm`（16kHz 16bit 单声道） |
| `output_audio_format` | string | 输出格式，当前仅 `pcm`（24kHz 16bit 单声道） |
| `speech_rate` | float | 语速，范围 `[0.5, 2.0]`，默认 `1.0` |
| `enable_speech_emotion` | boolean | 情绪增强，默认 `true` |
| `max_history_turns` | integer | 最大历史轮数，范围 1–50，默认 20 |
| `enable_search` | boolean | 联网搜索，默认 `false` |
| `tools` | array | Function Calling 工具定义 |
| `input_audio_transcription.language` | string | 输入语种（仅 3.1），支持 zh/en/ja/ko 等 14 种语言 |
| `input_audio_transcription.corpus.vocabulary` | object | 即时热词，权重 1–5（普通）或 50（超级热词，最多 50 个），每次最多 2000 个 |
| `output_audio.language` | string | 输出语种（仅 3.1），作用于 TTS，不改变回复文本语种 |

## 核心事件流程

以 server_vad 模式为例：

1. 建立连接 → 服务端返回 `session.created`
2. 发送 `session.update` → 收到 `session.updated`
3. 持续发送 `input_audio_buffer.append` 追加音频
4. 服务端检测到语音开始 → `input_audio_buffer.speech_started`
5. 语音结束 → `input_audio_buffer.speech_stopped` → `input_audio_buffer.committed`
6. 自动生成响应 → 流式返回 `response.audio_transcript.delta`、`response.audio.delta` → `response.done`

用户打断时，服务端取消当前响应（`response.done` 状态为 `cancelled`），开始新一轮。服务端事件完整定义见 [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。

## 音色配置

支持系统音色和声音复刻音色。复刻音色通过声音复刻 HTTP API 创建，创建时 `target_model` 必须与使用音色的模型一致。音色状态为 `OK` 后，在首次 `session.update` 中将 `voice` 设为返回的 `voice_id`。创建音色免费，使用时按目标模型计费。详见 [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md)。

## SDK 一览

### WebSocket SDK

| 平台 | 说明 |
| --- | --- |
| Node.js | npm 安装，Node.js 18+，提供 `RealtimeClient` 类 |
| C# | NuGet 本地包，.NET 10，提供 `QwenRealtimeConversation` 类 |
| Ruby | gem 安装，提供 `DashScope::Qwen::Conversation` 类 |
| Android | AAR 格式，通过 NUI 回调驱动 |
| iOS | xcframework 格式，通过 NUI C 接口驱动 |
| HarmonyOS | HAR 格式，通过 NUI 回调驱动 |
| Flutter | 本地 package 依赖，Dart 3.4+，封装 NUI 接口 |

WebSocket SDK 目录页见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md)。

### AOQ Client SDK

支持 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux，从 SDK 下载页获取对应平台包。

## 限制和注意事项

- **音频格式固定**：输入仅支持 PCM 16kHz 16bit 单声道，输出仅支持 PCM 24kHz 16bit 单声道。
- **音色不可中途切换**：`voice` 仅在首次 `session.update` 中生效，后续传入被忽略。
- **turn_detection 修改时机**：仅在 IDLE 状态（首次发送音频前）允许修改。
- **API Key 安全**：长期 API Key 必须保存在服务端。移动端和浏览器应使用临时 API Key。
- **WebRTC 无专用 SDK**：百炼不提供 WebRTC SDK，需使用浏览器原生 API 或标准 WebRTC 库。
- **地域与域名**：北京和新加坡两个地域，API Key 须与所选地域匹配。使用 Token Plan 时，AOQ 接入域名中 `WorkspaceId` 固定为 `token-plan`。
- **错误处理**：客户端错误（`invalid_request_error`）不中断连接；服务端错误（`server_error`）将终止连接。

## 来源文档

- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-api-directory)
- [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-webrtc-access)
- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-conversation-api-references)
- [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-websocket-access)
- [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-server-events)
- [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-audiochat-client-events)
- [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-aoq-access)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-websocket-sdk)
- [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-voice-cloning-api)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)



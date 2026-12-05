# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是百炼平台的实时语音对话 API，支持流式音频输入并同时返回文本和音频输出。本页汇总该系列模型的接入协议、核心参数、SDK 选型及关键限制，帮助开发者快速完成集成。

## 支持的模型

当前可用的模型包括：

| 模型 ID | 说明 |
|---|---|
| `qwen-audio-3.1-realtime-plus` | 3.1 版本高质量模型 |
| `qwen-audio-3.1-realtime-flash` | 3.1 版本低延迟模型 |
| `qwen-audio-3.0-realtime-plus` | 3.0 版本高质量模型 |
| `qwen-audio-3.0-realtime-flash` | 3.0 版本低延迟模型 |

四个模型均支持 WebSocket、WebRTC 和 AOQ 三种接入协议。详见 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)。

## 接入协议

### WebSocket

通过事件消息收发音频和文本，浏览器原生支持。接口地址格式：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

鉴权在握手阶段完成，请求头设置 `Authorization: Bearer <API_KEY>`。详细流程参见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

> **注意**：旧域名 `dashscope.aliyuncs.com` 仍可使用，但官方建议迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（北京）或 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`（新加坡），以获得更好的性能和稳定性。部分 SDK 示例中仍使用旧域名，实际部署时应替换为新域名。

### WebRTC

音频通过媒体轨道传输，模型事件和文本通过 DataChannel 传输。鉴权在 SDP 交换时完成，无需先获取 AOQ Token。浏览器端需通过业务 AppServer 转发 SDP，长期 API Key 不进入前端。百炼不提供专用 WebRTC SDK，Web 端使用浏览器原生 API。详见 [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md)。

### AOQ（AI over QUIC）

将音频媒体与模型事件分轨传输。Client SDK 负责音频采集、编解码、传输和播放，应用通过 Data 轨发送模型事件。支持 Android、iOS、HarmonyOS、Windows、macOS、Electron 和 Linux。连接前需由服务端请求获取 `aoqTokenForClient` 和 Relay 接入点信息，再传给客户端 SDK。

## 交互模式（轮次检测）

通过 `session.update` 中的 `turn_detection` 字段配置：

| 模式 | `turn_detection` 值 | 适用场景 |
|---|---|---|
| **server_vad** | `{ "type": "server_vad" }` | 免提对话、语音助手；服务端 VAD 自动检测语音起止 |
| **smart_turn / smart_turn_v2** | `{ "type": "smart_turn_v2" }`（推荐） | 融合声学与语义判断轮次边界，过滤无语义声音（如"嗯""啊"），减少误打断 |
| **push-to-talk** | `null` | 客户端手动提交音频并触发推理，适合按键说话场景 |

`smart_turn_v2` 在 `smart_turn` 基础上增强上下文理解，更好地处理多人场景中的交互意图。`turn_detection` 仅在首次发送音频之前（IDLE 状态）允许修改。

## 关键会话参数

以下参数通过 `session.update` 事件设置，完整定义见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)：

| 参数 | 类型 | 说明 |
|---|---|---|
| `modalities` | array | 输出模态：`["text"]` 仅文本，`["audio", "text"]`（默认）同时输出 |
| `voice` | string | TTS 音色，仅首次 `session.update` 可设置。3.1 默认 `longanqian_v3.1`，3.0 默认 `longanqian` |
| `instructions` | string | 系统指令，设定角色和行为偏好 |
| `speech_rate` | float | 语速，范围 `[0.5, 2.0]`，默认 `1.0` |
| `input_audio_format` | string | 输入格式，当前仅 `pcm`（16kHz 16bit 单声道） |
| `output_audio_format` | string | 输出格式，当前仅 `pcm`（24kHz 16bit 单声道） |
| `max_history_turns` | int | 最大历史轮数，范围 1–50，默认 20 |
| `enable_search` | bool | 联网搜索开关，默认 `false` |
| `tools` | array | Function Calling 工具定义列表 |
| `input_audio_transcription.language` | string | 输入语种（仅 3.1），支持 zh/en/ja/ko 等 14 种语言 |
| `input_audio_transcription.corpus.vocabulary` | object | 即时热词，键为词语、值为权重（1–5 普通，50 超级热词），每次最多 2000 个 |

## 典型交互流程（server_vad 模式）

1. 建立连接 → 服务端返回 `session.created`
2. 发送 `session.update` → 收到 `session.updated`
3. 持续发送 `input_audio_buffer.append` 追加音频
4. 服务端检测到语音开始 → `input_audio_buffer.speech_started`，流式返回 ASR 转写
5. 检测到语音结束 → `input_audio_buffer.speech_stopped` + `committed`
6. 自动生成响应 → 流式返回 `response.audio.delta` / `response.audio_transcript.delta` → `response.done`

用户打断时，服务端取消当前响应（`response.done` 状态为 `cancelled`），随后开始新一轮。服务端事件的完整字段参见 [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。

## SDK 选型

### WebSocket SDK

| 平台 | 说明 |
|---|---|
| Node.js | npm 安装，`RealtimeClient` 类封装连接、音频收发和事件回调 |
| C# | NuGet 本地包，`QwenRealtimeConversation` 类，需 .NET 10 |
| Ruby | `DashScope::Qwen::Conversation` 类，手动 pump 事件循环 |
| Android | AAR 格式，NUI 回调风格（`onNuiNeedAudioData` / `onNuiEventCallback`） |
| iOS | xcframework，C 接口风格（`nui_initialize` / `nui_dialog_start`） |
| HarmonyOS | HAR 格式，接口与 Android SDK 对齐 |
| Flutter | 本地 Dart 包 `aliyun_neonui`，通过 `NativeNui()` 调用，Dart ≥ 3.4 |

完整 SDK 目录见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md)。

### AOQ Client SDK

覆盖 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux，从官方 SDK 下载页获取。

## 音色配置

支持系统预置音色和声音复刻音色。复刻音色通过声音复刻 HTTP API 创建，创建时 `target_model` 必须与使用时的模型一致。音色状态为 `OK` 后，在首次 `session.update` 中将 `voice` 设为返回的 `voice_id` 即可使用。创建音色免费，使用时按目标模型计费。详见 [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md)。

## 限制与注意事项

- **音频格式固定**：输入仅支持 PCM 16kHz/16bit/单声道，输出仅支持 PCM 24kHz/16bit/单声道，不支持其他编码格式。
- **音色不可中途切换**：`voice` 仅在首次 `session.update` 中生效，后续传入将被忽略。
- **轮次检测不可热更新**：`turn_detection` 仅在 IDLE 状态（首次发送音频前）允许修改。
- **API Key 安全**：长期 API Key 必须保存在服务端，移动端和浏览器应使用临时 API Key。
- **Function Calling**：模型产生函数调用后，客户端执行并通过 `function_call_output` 写回结果，再用 `response.create` 触发下一轮推理。可与 `enable_search` 同时启用。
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



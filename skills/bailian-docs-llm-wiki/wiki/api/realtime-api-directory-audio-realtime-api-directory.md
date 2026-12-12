# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是百炼提供的实时语音对话 API，支持文本与流式音频输入，返回文本与音频。本页汇总该目录下的模型支持范围、三种接入协议（WebSocket / WebRTC / AOQ）、会话关键参数、各语言 SDK 以及使用限制，便于开发者快速定位所需参考文档。事件定义以 WebSocket 接入为基础，WebRTC 与 AOQ 仅改变媒体与事件的传输通道。

## 支持的模型与能力

适用模型（四个型号均支持 WebSocket、WebRTC、AOQ）：

- `qwen-audio-3.1-realtime-plus`
- `qwen-audio-3.1-realtime-flash`
- `qwen-audio-3.0-realtime-plus`
- `qwen-audio-3.0-realtime-flash`

核心能力：流式 ASR 转写、TTS 语音回复、系统指令（`instructions`）、Function Calling、联网搜索、即时热词、音色复刻、多语种输入/输出控制。详见 [Qwen-Audio-Realtime 概述](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)。

核心概念：Session（一条连接一个会话）、Conversation Item（对话项链表）、Response（一次推理输出）、Function Call、Turn Detection（轮次检测）。

## 接入方式

| 协议 | 媒体传输 | 事件传输 | 鉴权时机 |
| --- | --- | --- | --- |
| WebSocket | 事件内 base64 音频 | 同一连接 | 握手请求头 `Authorization` |
| WebRTC | 媒体轨道 | DataChannel（`oai-events`） | SDP 交换（HTTP POST） |
| AOQ（AI over QUIC） | SDK 音频轨 | 独立 Data 轨 | AppServer 申请连接凭证 |

### WebSocket

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

- 必须使用 `wss://`；模型通过查询参数 `model` 指定。
- 请求头：`Authorization: Bearer <api_key>`（必选）、`user-agent`（可选）、`X-DashScope-WorkSpace`（可选）、`X-DashScope-DataInspection`（数据合规检查，按模型要求）。
- 鉴权失败在握手阶段返回 HTTP 401/403。
- 详见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

> **注意**：WebSocket 接入文档建议迁移到业务空间专属域名（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com` / `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`），但 Node.js、C#、iOS、Android、HarmonyOS SDK 文档中的默认地址仍为 `dashscope.aliyuncs.com`。旧域名仍可用，新接入建议显式配置专属域名，并保证 API Key 与地域一致。

### WebRTC

由业务 AppServer 转发 SDP：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model_name>
Authorization: Bearer <API_KEY>
Content-Type: application/sdp
Body: Offer SDP
```

成功返回 HTTP 200 + Answer SDP。浏览器需安全上下文与麦克风权限，并处理自动播放限制。百炼不提供专用 WebRTC SDK，Web 端使用原生 API。流程要点：先建立连接与 DataChannel → 发送 `session.update` → 收到 `session.updated` 后再挂载上行音频轨道（连接建立 ≠ 模型初始化完成）。参见 [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md)。

### AOQ

AppServer 请求同一 `/api/v1/webrtc/realtime` 路径，但使用 JSON 并附加协议头：

- `Content-Type: application/json`
- `x-dashscope-rtc-transport: moq`
- 请求体可选 `clientIp`（客户端真实公网 IP，用于分配最优 Relay 接入点）

响应关键字段：`sid`、`aoqTokenForClient`（传给 SDK 的 `token`）、`clientRelayEndpoints`（`endpoint`/`port`/`route_index`）、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash`、`sidExpiresInSecs`（仅当请求设置 `tokenExpiresInSecs` 时返回）。

Client SDK 覆盖 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。使用 Token Plan 时，域名中的 `WorkspaceId` 固定为 `token-plan`。参见 [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md)。

## 关键会话参数（session.update）

仅传需要变更的字段，未传字段保持原值；服务端校验后返回 `session.updated`（完整配置）或 `error`。

| 参数 | 说明 |
| --- | --- |
| `modalities` | `["text"]` 或 `["audio","text"]`（默认） |
| `voice` | 音色名或复刻 `voice_id`；3.1 默认 `longanqian_v3.1`，3.0 默认 `longanqian`。**仅首次 `session.update` 生效** |
| `speech_rate` | 语速 `[0.5, 2.0]`，默认 `1.0` |
| `enable_speech_emotion` | 情绪增强，默认 `true` |
| `instructions` | 系统指令，全会话生效 |
| `input_audio_format` | 仅 `pcm`（16 kHz / 16 bit / 单声道），IDLE 状态下才可改 |
| `output_audio_format` | 仅 `pcm`（24 kHz / 16 bit / 单声道） |
| `input_audio_transcription.language` | 输入语种，仅 3.1 Plus/Flash；支持 zh/en/ja/ko/vi/th/id/ar/fr/de/es/pt/ru/it |
| `input_audio_transcription.corpus.vocabulary` | 即时热词，权重 1–5；权重 50 为超级热词（≤50 个）；单次 ≤2000 词；再次传入整体覆盖，`{}` 清空 |
| `output_audio.language` | TTS 目标语种，仅 3.1 Plus/Flash；不改变回复文本语种 |
| `max_history_turns` | 1–50，默认 20 |
| `enable_search` / `search_options.enable_source` | 联网搜索，默认 `false`；可与 `tools` 同时使用 |
| `tools` | Function Calling 定义（`type: "function"` + `name`/`description`/`parameters`） |
| `turn_detection` | 轮次检测，见下表；**仅首次发送音频前（IDLE）可改** |

字段完整定义见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)。

### 轮次检测模式

| 模式 | `session.turn_detection` | 场景 |
| --- | --- | --- |
| `server_vad` | 对象，`type: "server_vad"` | 服务端 VAD 自动断句，免提对话 |
| 智能语义轮次 | 对象，`type: "smart_turn"` 或 `"smart_turn_v2"`（推荐） | 声学 + 语义判断轮次，过滤"嗯/啊"等无语义声音与旁人插话 |
| push-to-talk | 整个字段设为 `null` | 客户端手动 commit 并 `response.create` |

`smart_turn` 模式下无语义声音通过 `conversation.item.ambient_audio_transcription.delta` 透传，不触发对话轮。

## 典型交互流程（server_vad）

1. 建连 → 服务端 `session.created`
2. `session.update` → `session.updated`
3. 持续 `input_audio_buffer.append`
4. `input_audio_buffer.speech_started` + `conversation.item.input_audio_transcription.delta`
5. `input_audio_buffer.speech_stopped` → `input_audio_buffer.committed` → `conversation.item.created`
6. `response.audio_transcript.delta` / `response.audio.delta` → `response.done`

打断：播报期间检测到用户说话，服务端取消当前响应（`response.done`，status 为 `cancelled`）。
Function Calling：模型输出函数调用项 → 客户端执行 → `function_call_output` 写回 → `response.create` 触发下一轮。

服务端事件均含 `event_id` 与 `type`。`error` 中 `invalid_request_error` 不中断连接，`server_error` 终止连接。`input_audio_buffer.speech_stopped` 在 smart_turn 模式下可能返回 `reason: "turn_invalid"`，表示该轮不触发推理。完整列表见 [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。

> **注意**：服务端事件文档中 `session.updated` 的示例 `model` 为 `pre-fun-realtime-audiochat-beta-3`、`voice` 为 `longanqian`，与当前公开的四个模型型号及 3.1 默认音色 `longanqian_v3.1` 不一致，属遗留示例，实际取值以 `session.created` / `session.updated` 返回为准。

## SDK

WebSocket SDK 覆盖 Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter，入口见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md)。

- **Node.js**：Node ≥ 18，`npm install ./dashscope-sdk-nodejs-0.1.0.tgz`；`RealtimeClient` 提供 `connect/updateSession/appendAudio/commit/createResponse/cancelResponse/submitFunctionCallOutput/sendEvent/close`，事件回调 `audio`、`inputTranscript`、`outputTranscript`、`sessionUpdated`、`responseDone`。扩展参数走 `sessionExtras`。参见 [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md)。
- **C#**：`QwenRealtimeConversation` + `QwenRealtimeConversationOptions`（`Url`、`Model`、`Voice`、`TurnDetectionMode`、`VadThreshold` -1.0~1.0、`VadSilenceMs` 200~6000、`ToolsJson`）。随包 CLI 示例需 .NET 10 SDK。参见 [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md)。
- **Ruby**：`DashScope::Qwen::Conversation`，`connect` 后用 `pump` 读取事件，收到 `session.updated` 再 `append_audio`，`on_response_completed` 后 `finish`。
- **Android / iOS / HarmonyOS**：NUI 风格接口，`initialize`（连接 JSON：`url`、`apikey`、`service_mode: "1"`、`device_id`）→ `setParams`（`nls_config`）→ `startDialog` → 音频回调 → `stopDialog`（等待 `EVENT_TRANSCRIBER_COMPLETE`）→ `release`。`audio_update_manually: "true"` 时启用主动推流与端侧 AEC/VAD，此时必须设置 `workspace` 资源路径。
- **Flutter**：本地依赖 `aliyun_neonui`，Dart 3.4 ≤ 版本 < 4.0；`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio` → `dialogStop` → `nuiRelease`；事件从 `eventStream`、音频从 `ttsAudioStream` 读取。注意 `modalities` 与 `turn_detection` 在该 SDK 中是 **JSON 字符串**。参见 [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md)。

> **注意**：Flutter 包内示例仅列出 `qwen-audio-3.1-realtime-plus`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash`，缺少 `qwen-audio-3.1-realtime-flash`；这是示例覆盖范围，不代表模型不支持，可自行修改 `url` 中的 `model` 与 `nls_config.model`（两者必须一致）。

## 音色配置

1. 通过声音复刻 HTTP API 创建音色，`target_model` 必须与后续对话使用的模型一致。
2. 音色状态为 `OK` 后可用；连接同一模型，在**首次** `session.update` 中把 `voice` 设为返回的 `voice_id`。
3. 创建音色免费，使用复刻音色对话按目标模型计费；音色数量有配额限制。

3.0 Plus/Flash 系统音色：`longanqian`、`longanlingxin`、`longanlingxi`、`longanxiaoxin`、`longanlufeng`；3.1 Plus/Flash 支持 `longanqian_v3.1` 及 3.1 TTS Plus/Flash 的全部音色。增删改查接口参见 [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md)。

> **注意**：C#、Ruby SDK 示例使用 `longanfengyue_v3.1`，而客户端事件文档给出的 3.1 默认音色为 `longanqian_v3.1`。示例音色仅为演示，实际可用音色以音色配置文档与 TTS 音色列表为准。

## 限制与注意事项

- **鉴权安全**：长期 API Key 只保存在服务端，禁止硬编码进浏览器或移动端；客户端使用服务端下发的临时 API Key。
- **地域一致性**：API Key、Workspace ID 与接入域名必须同地域（北京 / 新加坡）。
- **音频格式固定**：输入 16 kHz、16 bit、单声道裸 PCM；输出 24 kHz、16 bit、单声道 PCM。WAV/MP3 需先转换（如 `ffmpeg -i input.mp3 -f s16le -ac 1 -ar 16000 input.pcm`）。
- **不可中途修改的字段**：`voice` 仅首次 `session.update` 生效，后续传入被忽略；`turn_detection` 与 `input_audio_format` 仅在 IDLE（首次发送音频前）可改。
- **响应并发**：已有响应进行中时再次 `response.create` 会返回 `invalid_request_error`（`Cannot create response while another response is in progress.`）。
- **模型能力差异**：`input_audio_transcription.language`、`output_audio.language` 仅 3.1 Plus/Flash 支持；热词与联网搜索四个型号均支持。
- **输出语种**：`output_audio.language` 只作用于 TTS 且不保证生效，回复文本语种需通过 `instructions` 约束。
- **WebRTC/AOQ 时序**：传输通道建立不代表模型就绪，务必等到 `session.updated` 再开启上行媒体。
- **Token Plan**：三种协议均可用，可用模型与地域以 Token Plan 个人版/团队版说明为准；AOQ 域名中 `WorkspaceId` 固定为 `token-plan`。

## 来源文档

- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-api-directory)
- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-conversation-api-references)
- [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-websocket-access)
- [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-webrtc-access)
- [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-aoq-access)
- [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-audiochat-client-events)
- [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-server-events)
- [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-voice-cloning-api)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-websocket-sdk)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)



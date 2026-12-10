# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是百炼平台的实时语音对话 API，支持文本和流式音频输入，返回文本与音频。本页汇总该目录下的接入协议、事件参考、关键会话参数和各语言 SDK 入口，便于开发者快速定位所需文档。完整目录索引见 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md)。

## 支持的模型

以下四个模型均支持 WebSocket、WebRTC 和 AOQ 三种接入协议（见 [Qwen-Audio-Realtime 概述](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)）：

| 模型 | 说明 |
| --- | --- |
| `qwen-audio-3.1-realtime-plus` | 3.1 系列，默认音色 `longanqian_v3.1`，支持多语种转写/合成配置 |
| `qwen-audio-3.1-realtime-flash` | 3.1 系列轻量版，能力同上 |
| `qwen-audio-3.0-realtime-plus` | 3.0 系列，默认音色 `longanqian` |
| `qwen-audio-3.0-realtime-flash` | 3.0 系列轻量版 |

三种协议均可用于 Token Plan；可用模型和地域以 Token Plan 个人版/团队版说明为准。使用 Token Plan 时，AOQ 接入域名中的 `WorkspaceId` 固定为 `token-plan`。

## 接入协议选型

| 协议 | 传输方式 | 适用端 | 鉴权时机 |
| --- | --- | --- | --- |
| WebSocket | 事件收发音频和文本 | 浏览器原生支持；各语言 SDK | 握手阶段验证 `Authorization` 头 |
| WebRTC | 媒体轨道传音频，DataChannel 传事件/文本 | Web 原生 API 或标准 WebRTC 库（无专用 SDK） | SDP 交换时鉴权，无需 AOQ Token |
| AOQ（AI over QUIC） | Client SDK 传音频，独立 Data 轨传事件 | Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux | AppServer 先申请连接凭证（`aoqTokenForClient`），再传给 SDK |

### WebSocket

接口地址（必须使用 `wss://`，模型通过查询参数 `model` 指定）：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

请求头：`Authorization: Bearer <your_api_key>`（必选）、`user-agent`（可选）、`X-DashScope-WorkSpace`（可选）。API Key 无效或缺失时握手失败，返回 HTTP 401/403。详见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

> **注意**：WebSocket 接入文档建议迁移至业务空间专属域名（北京 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`、新加坡 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`），旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用。但 C#、Node.js、Android/iOS/HarmonyOS SDK 的示例仍以旧域名为默认值，实际开发时请显式配置新域名。

### WebRTC

由业务 AppServer 转发 Offer SDP 到以下接口，将 Answer SDP 原样返回浏览器：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model_name>
Content-Type: application/sdp
Authorization: Bearer <API_KEY>
```

连接建立仅表示传输通道就绪；需发送 `session.update` 并收到 `session.updated` 后再挂载上行媒体轨道。浏览器采集音频需安全上下文和麦克风权限，接收音频需处理自动播放限制。详见 [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md)。

### AOQ

AppServer 向与 WebRTC 相同的 URL 发起 JSON 请求，额外携带请求头 `x-dashscope-rtc-transport: moq`；请求体可选填 `clientIp`（客户端真实公网 IP，用于分配最佳 Relay 接入点）。响应包含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint` 等字段，传给 Client SDK 建连。SDK 负责音频采集、编解码、传输和播放，应用通过 Data 轨收发模型事件。详见 [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md)。

## 核心概念与交互模式

- **Session**：一次连接对应一个会话，维护配置和对话上下文。
- **Conversation Item**：对话中的每条消息，按链表顺序组织。
- **Response**：一次推理产生的输出，可含助手消息或函数调用。
- **Function Call**：客户端执行工具后通过 `function_call_output` 写回结果，再用 `response.create` 触发下一轮推理。

轮次检测通过 `session.update` 的 `session.turn_detection` 配置：

| 模式 | 配置值 | 说明 |
| --- | --- | --- |
| server_vad | `{ "type": "server_vad" }` | 服务端 VAD 检测语音起止，自动触发推理 |
| 智能语义轮次 | `{ "type": "smart_turn" }` 或 `smart_turn_v2`（推荐） | 声学 + 语义判断轮次边界，无语义声音（"嗯""啊"）不触发对话轮或打断；v2 增强多人场景意图判断 |
| push-to-talk | `null` | 客户端手动提交音频、手动触发推理 |

典型时序（server_vad）：连接 → `session.created` → `session.update`/`session.updated` → `input_audio_buffer.append` 持续送音频 → `speech_started`/ASR 增量转写 → `speech_stopped`/`committed` → 流式返回 `response.audio_transcript.delta`、`response.audio.delta` → `response.done`。用户打断时当前响应以 `cancelled` 状态结束。smart_turn 模式下无效轮通过 `speech_stopped` 的 `reason: turn_invalid` 标识，环境音经 `conversation.item.ambient_audio_transcription.delta` 透传。

## 关键会话参数（session.update）

完整字段见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)，服务端事件见 [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。

| 参数 | 取值/默认 | 说明 |
| --- | --- | --- |
| `modalities` | `["audio","text"]`（默认）或 `["text"]` | 输出模态 |
| `voice` | 3.1 默认 `longanqian_v3.1`；3.0 默认 `longanqian` | **仅首次 `session.update` 可设置**，后续传入被忽略；支持系统音色和复刻音色 `voice_id` |
| `speech_rate` | `[0.5, 2.0]`，默认 `1.0` | 输出语速 |
| `enable_speech_emotion` | 默认 `true` | 情绪增强 |
| `instructions` | string | 系统指令，全会话生效 |
| `input_audio_format` | 仅 `pcm`（16kHz 16bit 单声道） | 仅 IDLE 状态可改 |
| `output_audio_format` | 仅 `pcm`（24kHz 16bit 单声道） | — |
| `input_audio_transcription.language` | zh/en/ja/ko 等 14 种 | 仅 3.1 系列 |
| `input_audio_transcription.corpus.vocabulary` | 热词权重 1–5；权重 50 为超级热词（≤50 个）；单次 ≤2000 词 | 新词表整体覆盖旧词表，传 `{}` 清空 |
| `output_audio.language` | 14 种语种 | 仅 3.1 系列；作用于 TTS，不改变回复文本语种（文本语种需用 `instructions` 指定） |
| `max_history_turns` | 1–50，默认 20 | 历史 QA 轮数 |
| `enable_search` / `search_options` | 默认 `false` | 联网搜索，可与 Function Calling 同时启用 |
| `tools` | function 定义数组 | Function Calling |
| `turn_detection` | 见上表 | **仅首次发送音频前（IDLE）可修改** |

服务端错误处理：`error` 事件中 `invalid_request_error`（客户端错误）不中断连接，`server_error` 将终止连接。

> **注意**：服务端事件文档中 `session.updated` 的示例出现了内部模型名 `pre-fun-realtime-audiochat-beta-3`，与正式模型列表不一致，应视为过时示例；请以 `qwen-audio-3.x-realtime-*` 系列为准。

## 音色配置

通过声音复刻 HTTP API 创建、查询、更新、删除音色，创建时 `target_model` 必须与使用音色的模型一致。音色状态为 `OK` 后，在首次 `session.update` 中将 `voice` 设为返回的 `voice_id`：

```json
{ "type": "session.update", "session": { "voice": "VOICE_ID" } }
```

创建音色免费，使用复刻音色对话按目标模型计费。详见 [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md)。

## SDK 一览

WebSocket SDK 目录见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md)：

| 语言/平台 | 要点 |
| --- | --- |
| Node.js | Node ≥18，本地 tgz 安装；`RealtimeClient` 提供 `appendAudio`/`commit`/`createResponse`/`submitFunctionCallOutput` 等方法，`sessionExtras` 传扩展参数 |
| C# | .NET 10 运行随包示例；`QwenRealtimeConversation`，默认 URL 为旧域名，可通过 `Url` 切换专属域名 |
| Ruby | `DashScope::Qwen::Conversation`，`connect` 后用 `pump` 读取事件，收到 `session.updated` 再送音频 |
| Android | AAR 集成；`initialize` → `setParams` → `startDialog`，回调提供录音数据/接收 AI 音频；支持 `audio_update_manually` 主动推送模式和端侧 AEC/VAD |
| iOS | nuisdk.xcframework（Embed & Sign）；流程同 Android，停止用 `nui_dialog_cancel` |
| HarmonyOS | HAR 集成（DevEco Studio）；流程同 Android |
| Flutter | Dart ≥3.4 <4.0，本地包 `aliyun_neonui`；`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio`；`modalities`/`turn_detection` 需传 JSON 字符串 |

移动端通用要求：不要硬编码长期 API Key，由服务端生成临时 API Key 下发；`service_mode` 固定 `"1"`；URL 中 `model` 与 `nls_config.model` 须一致。

> **注意**：Flutter SDK 包内示例仅列出 `qwen-audio-3.1-realtime-plus`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash`，未含 `qwen-audio-3.1-realtime-flash`；这仅是示例覆盖范围差异，协议层面四个模型均受支持。另外 iOS 上需先启动麦克风再启动播放器，否则回复语音可能无声。

## 限制与注意事项

- **鉴权安全**：长期 API Key 只保存在服务端，不放入浏览器或移动端；WebRTC/AOQ 均需经业务 AppServer 完成鉴权转发。
- **音频格式**：输入固定 16kHz/16bit/单声道 PCM，输出 24kHz/16bit/单声道 PCM；WAV/MP3 需先转裸 PCM（如 `ffmpeg -f s16le -ac 1 -ar 16000`）。
- **参数修改时机**：`voice` 仅首次 `session.update` 生效；`turn_detection` 和 `input_audio_format` 仅在 IDLE 状态可改。
- **并发响应**：已有响应进行中时再次 `response.create` 会返回 `invalid_request_error`。
- **地域一致性**：API Key、Workspace ID 与接入域名须同地域（北京或新加坡）。
- **数据合规**：可按模型要求配置 `X-DashScope-DataInspection` 请求头。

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
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)



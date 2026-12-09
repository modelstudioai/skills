# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是百炼平台的实时语音对话 API，支持流式音频输入并同时返回文本与音频输出。本页汇总该 API 的模型列表、接入协议（WebSocket / WebRTC / AOQ）、会话参数、事件模型、音色配置以及各平台 SDK 入口，供开发者快速定位所需文档。完整目录结构见 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md)。

## 支持的模型与功能

当前支持四个模型，均支持 WebSocket、WebRTC 和 AOQ 三种接入方式（详见 [Qwen-Audio-Realtime 概述](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)）：

| 模型 | 说明 |
| --- | --- |
| `qwen-audio-3.1-realtime-plus` | 3.1 系列，默认音色 `longanqian_v3.1`，支持多语种转写/合成、语速调节等扩展参数 |
| `qwen-audio-3.1-realtime-flash` | 3.1 系列轻量版 |
| `qwen-audio-3.0-realtime-plus` | 3.0 系列，默认音色 `longanqian` |
| `qwen-audio-3.0-realtime-flash` | 3.0 系列轻量版 |

核心能力：

- **双向流式语音对话**：文本 + 流式音频输入，文本 + 音频输出（可配置仅输出文本）。
- **轮次检测**：服务端 VAD、智能语义轮次（smart_turn / smart_turn_v2）、push-to-talk 手动模式。
- **用户打断**：模型播报期间检测到用户说话时自动取消当前响应。
- **Function Calling**：通过 `tools` 定义工具函数，模型自主决定调用。
- **联网搜索**：`enable_search` 开启后模型可自主判断是否搜索，可与 Function Calling 同时使用。
- **即时热词**：提升 ASR 对特定词汇的识别率。
- **声音复刻音色**：将复刻 API 返回的 `voice_id` 用于会话。

## 接入协议选型

| 协议 | 传输方式 | 适用场景 |
| --- | --- | --- |
| WebSocket | 事件收发音频和文本 | 通用接入，浏览器原生支持；有官方多语言 SDK |
| WebRTC | 媒体轨道传音频，DataChannel 传事件/文本 | Web 端低延迟音频；无专用 SDK，用浏览器原生 API |
| AOQ（AI over QUIC） | Client SDK 传音频，独立 Data 轨传事件 | 移动端/桌面端弱网优化；SDK 覆盖 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux |

三种协议的事件定义均以 WebSocket 为基础，AOQ/WebRTC 只是把事件放到各自的数据通道传输。

### WebSocket 接入

接口地址（必须使用 `wss://`，模型通过查询参数 `model` 指定）：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

请求头：

- `Authorization: Bearer <API_KEY>`（必选，握手阶段验证，失败返回 HTTP 401/403）
- `X-DashScope-WorkSpace`（可选，业务空间 ID）
- `user-agent`（可选）

详细流程见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

> **注意**：官方建议从旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移至上述业务空间专属域名（旧域名仍可用）。但部分 SDK 文档（Node.js、C#、Android/iOS/HarmonyOS 示例）的默认地址仍是 `dashscope.aliyuncs.com`，实际开发时请以专属域名为准并显式配置 URL。

### WebRTC 接入

由业务 AppServer 转发 SDP 完成鉴权（长期 API Key 不进入前端）：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model_name>
Content-Type: application/sdp
Authorization: Bearer <API_KEY>
请求体：Offer SDP；成功响应正文为 Answer SDP
```

连接建立不代表模型初始化完成：需发送 `session.update` 并收到 `session.updated` 后再挂载上行音频轨道。完整浏览器示例见 [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md)。

### AOQ 接入

AppServer 请求同一 `/api/v1/webrtc/realtime` 端点，但使用 `Content-Type: application/json` 并添加请求头 `x-dashscope-rtc-transport: moq`。响应包含 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint` 等字段，传给 Client SDK 建连。可选传 `clientIp` 以获得最佳 Relay 接入点。使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`。详见 [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md)。

## 关键会话参数（session.update）

连接建立后通过 `session.update` 事件配置会话，仅传需要变更的字段。主要参数（完整定义见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)）：

| 参数 | 说明 |
| --- | --- |
| `modalities` | `["text"]` 或 `["audio","text"]`（默认） |
| `voice` | TTS 音色，**仅首次 `session.update` 可设置**，后续传入被忽略 |
| `instructions` | 系统指令，设定角色/风格，对整个会话生效 |
| `turn_detection` | 轮次检测配置，仅在 IDLE 状态（首次发音频前）可修改 |
| `input_audio_format` | 仅支持 `pcm`（16kHz 16bit 单声道），IDLE 状态可改 |
| `output_audio_format` | 仅支持 `pcm`（24kHz 16bit 单声道） |
| `speech_rate` | 语速 `[0.5, 2.0]`，默认 `1.0` |
| `enable_speech_emotion` | 情绪增强，默认 `true` |
| `max_history_turns` | 历史 QA 轮数 1–50，默认 20 |
| `enable_search` / `search_options` | 联网搜索开关及来源返回配置 |
| `tools` | Function Calling 工具定义（`type: "function"` + name/description/parameters） |
| `input_audio_transcription.language` | 输入语种（zh/en/ja/ko 等 14 种），仅 3.1 系列 |
| `input_audio_transcription.corpus.vocabulary` | 即时热词，权重 1–5；权重 50 为超级热词（最多 50 个）；单次最多 2000 词，新词表整体覆盖旧词表 |
| `output_audio.language` | 输出 TTS 目标语种（仅 3.1 系列），不改变回复文本语种，文本语种需用 `instructions` 指定 |

### 交互模式

| 模式 | `turn_detection` 值 | 说明 |
| --- | --- | --- |
| server_vad | `{ "type": "server_vad" }` | 服务端 VAD 检测语音起止，自动触发推理 |
| 智能语义轮次 | `{ "type": "smart_turn_v2" }`（推荐）或 `smart_turn` | 声学 + 语义融合判断轮次，过滤"嗯""啊"等无语义声音；v2 增强多人场景上下文理解，减少误打断 |
| push-to-talk | `null` | 客户端手动 `commit` 音频并 `response.create` 触发推理 |

## 典型交互流程（server_vad 模式）

1. 建立连接 → 服务端返回 `session.created`
2. 发送 `session.update` → 返回 `session.updated`
3. 持续发送 `input_audio_buffer.append` 追加音频
4. 检测到语音开始 → `input_audio_buffer.speech_started`，同时流式返回 ASR 增量 `conversation.item.input_audio_transcription.delta`
5. 检测到语音结束 → `speech_stopped`、`committed`、`conversation.item.created`
6. 自动推理，流式返回 `response.audio_transcript.delta` / `response.audio.delta`，最终 `response.done`

打断时服务端返回状态为 `cancelled` 的 `response.done`。smart_turn 模式下无效轮通过 `speech_stopped` 的 `reason: "turn_invalid"` 标识，不触发推理；环境音通过 `conversation.item.ambient_audio_transcription.delta` 透传。

错误处理：`error` 事件中 `invalid_request_error`（客户端错误）不中断连接，`server_error` 会终止连接。完整事件列表见 [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。

> **注意**：服务端事件文档中 `session.updated` 的 JSON 示例出现了内部模型名 `pre-fun-realtime-audiochat-beta-3`，与正式模型列表不一致，疑为过时示例，实际请以 `qwen-audio-3.x-realtime-*` 系列模型 ID 为准。

## 音色配置

- **系统音色**：3.1 系列默认 `longanqian_v3.1`，可用 3.1 TTS Plus/Flash 全部音色；3.0 系列可选 `longanqian`、`longanlingxin`、`longanlingxi`、`longanxiaoxin`、`longanlufeng`。
- **复刻音色**：通过声音复刻 API 创建（`target_model` 必须与对话使用的模型一致），状态为 `OK` 后在首次 `session.update` 中将 `voice` 设为返回的 `voice_id`。创建音色免费，使用时按目标模型计费。

详见 [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md)。

## SDK 一览

WebSocket SDK 覆盖以下平台（入口见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md)）：

| 平台 | 要点 |
| --- | --- |
| Node.js | Node 18+，`RealtimeClient` 类，事件回调风格（`audio`、`inputTranscript`、`responseDone` 等），支持 `submitFunctionCallOutput` |
| C# | .NET，`QwenRealtimeConversation`，随包 CLI 示例需 .NET 10 SDK |
| Ruby | `DashScope::Qwen::Conversation`，`pump` 驱动事件循环 |
| Android | AAR 集成，NUI 回调风格（`onNuiNeedAudioData` 供音频、`onNuiAssistEventCallback` 收音频），支持端侧 AEC/VAD |
| iOS | `nuisdk.xcframework`（Embed & Sign），流程与 Android 对应 |
| HarmonyOS | HAR 集成，DevEco Studio 工程，流程与 Android 对应 |
| Flutter | 本地依赖 `aliyun_neonui`，Dart 3.4+，`eventStream` / `ttsAudioStream` 订阅事件与音频 |

移动端 SDK（Android/iOS/HarmonyOS/Flutter）共用一套 JSON 参数结构：连接参数含 `url`、`apikey`、`device_id`、`service_mode: "1"`；任务参数在 `nls_config` 中配置 `model`、`voice`、`turn_detection` 等。注意 URL 查询参数中的 `model` 与 `nls_config.model` 必须一致；Flutter SDK 中 `modalities` 和 `turn_detection` 需以 JSON 字符串形式传入。

## 限制与注意事项

- **音频格式固定**：输入 16kHz/16bit/单声道 PCM，输出 24kHz/16bit/单声道 PCM，不支持其他格式。
- **不可中途修改的参数**：`voice` 仅首次 `session.update` 生效；`turn_detection` 和 `input_audio_format` 仅在首次发送音频前（IDLE 状态）可改。
- **API Key 安全**：长期 API Key 只保存在服务端；浏览器/移动端应使用服务端下发的临时 API Key。
- **地域匹配**：API Key、Workspace ID 与服务域名必须同地域（北京 / 新加坡）。
- **WebRTC 浏览器限制**：采集音频需 HTTPS 安全上下文和麦克风权限；播放需处理自动播放限制；SDP 交换接口须与页面同源。
- **模型差异**：`input_audio_transcription.language`、`output_audio.language` 仅 3.1 系列支持；热词四个模型均支持。
- **Token Plan**：三种协议均可用于 Token Plan，可用模型和地域以 Token Plan 文档为准。

## 来源文档

- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-api-directory)
- [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-websocket-access)
- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-conversation-api-references)
- [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-webrtc-access)
- [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-audiochat-client-events)
- [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-aoq-access)
- [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-server-events)
- [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-voice-cloning-api)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-websocket-sdk)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)



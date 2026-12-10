# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是百炼提供的实时语音对话 API：输入支持文本与流式音频，输出可同时返回文本和音频（PCM）。本页汇总该 API 目录下的模型范围、三种接入协议（WebSocket / WebRTC / AOQ）、会话关键参数、各语言 SDK 以及使用限制，便于开发者快速定位所需参考文档。完整目录索引见 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md)。

## 支持的模型与能力

适用模型（四个型号均支持 WebSocket、WebRTC、AOQ 三种协议）：

| 模型 ID | 默认音色 | 说明 |
| --- | --- | --- |
| `qwen-audio-3.1-realtime-plus` | `longanqian_v3.1` | 支持 3.1 TTS Plus/Flash 全部系统音色；支持 `input_audio_transcription.language`、`output_audio.language` |
| `qwen-audio-3.1-realtime-flash` | `longanqian_v3.1` | 同上，低延迟版本 |
| `qwen-audio-3.0-realtime-plus` | `longanqian` | 系统音色：`longanqian`、`longanlingxin`、`longanlingxi`、`longanxiaoxin`、`longanlufeng` |
| `qwen-audio-3.0-realtime-flash` | `longanqian` | 同上 |

核心能力：流式 ASR 转写（`fun-asr`）、即时热词、系统指令（角色/风格）、音色复刻、Function Calling、联网搜索（`enable_search`）、情绪增强、语速调节、服务端 VAD / 智能语义轮次 / 手动提交三种轮次检测、用户打断。协议选型与型号支持见 [Qwen-Audio-Realtime 概述](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)。

## 接入方式

### 域名与鉴权

- 华北2（北京）：`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- `{WorkspaceId}` 替换为真实业务空间 ID；使用 Token Plan 时固定为 `token-plan`。
- 长期 API Key 只保存在服务端；浏览器/移动端使用服务端下发的临时 API Key。

> **注意**：接入文档建议迁移到业务空间专属域名，但多数 SDK 示例（Node.js `baseUrl`、C# `Url`、Android/iOS/HarmonyOS `url`）仍默认 `dashscope.aliyuncs.com`。旧域名仍可用，新接入建议直接使用专属域名，并保证 API Key、Workspace ID 与域名同地域。

### WebSocket

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

- 必须使用 `wss://`；模型通过查询参数 `model` 指定。
- 请求头：`Authorization: Bearer <api_key>`（必选）、`user-agent`（可选）、`X-DashScope-WorkSpace`（可选）。鉴权在握手阶段完成，失败返回 HTTP 401/403。
- 一条连接对应一个 Session，会话内维护配置与上下文；对话项按链表组织，一次 Response 可包含助手消息或函数调用。

详见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

### WebRTC

- 音频走媒体轨道，模型事件与文本走 DataChannel（示例通道名 `oai-events`）；百炼不提供专用 WebRTC SDK。
- SDP 交换：由业务 AppServer 携带 API Key 转发 `POST https://{域名}/api/v1/webrtc/realtime?model=<model>`，请求头 `Content-Type: application/sdp`，请求体为 Offer SDP，成功返回 Answer SDP（HTTP 200）。
- 无需先申请 AOQ Token；示例中的 `/api/realtime/sdp` 是自建接口，不是百炼 URL。
- 连接建立 ≠ 模型就绪：需发送 `session.update` 并收到 `session.updated` 后再挂载上行音频轨道。浏览器需安全上下文、麦克风权限，并处理自动播放限制。

详见 [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md)。

### AOQ（AI over QUIC）

- 由 AppServer 请求同一 `/api/v1/webrtc/realtime` 路径，但使用 `Content-Type: application/json` 与 `x-dashscope-rtc-transport: moq`；请求体可选 `clientIp`（客户端真实公网 IP，用于分配最佳 Relay）。
- 响应关键字段：`sid`、`aoqTokenForClient`（传给 SDK 的 token）、`clientRelayEndpoints`（`endpoint`/`port`/`route_index`）、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash`；`sidExpiresInSecs` 仅在请求设置 `tokenExpiresInSecs` 时返回。
- Client SDK 覆盖 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux；音频由 SDK 采集/编解码/播放，模型事件走独立 Data 轨（`publishTracks`/`subscribeTracks` 同时包含 audio 与 data）。

详见 [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md)。

## 关键参数（session.update）

`session.update` 只需传变更字段，未传字段保持原值；参数非法返回 `error`，合法则返回携带完整配置的 `session.updated`。

| 参数 | 取值 / 默认 | 说明 |
| --- | --- | --- |
| `modalities` | `["audio","text"]`（默认）/ `["text"]` | 输出模态 |
| `voice` | 3.1 默认 `longanqian_v3.1`；3.0 默认 `longanqian` | 系统音色或复刻 `voice_id`，**仅首次 `session.update` 生效** |
| `speech_rate` | `[0.5, 2.0]`，默认 `1.0` | 输出语速 |
| `enable_speech_emotion` | 默认 `true` | 情绪增强 |
| `instructions` | string | 系统指令，全会话生效 |
| `input_audio_format` | 仅 `pcm`（16 kHz / 16 bit / 单声道） | 仅 IDLE 状态可改 |
| `output_audio_format` | 仅 `pcm`（24 kHz / 16 bit / 单声道） | — |
| `input_audio_transcription.language` | `zh/en/ja/ko/vi/th/id/ar/fr/de/es/pt/ru/it` | 仅 3.1 Plus/Flash |
| `input_audio_transcription.corpus.vocabulary` | 词 → 权重 | 普通热词权重 1–5；权重 50 为超级热词（≤50 个）；单次 ≤2000 词；新词表整体覆盖，`{}` 清空 |
| `output_audio.language` | 同语种列表 | 仅 3.1 Plus/Flash；作用于 TTS，不保证生效，也不改变回复文本语种 |
| `max_history_turns` | 1–50，默认 20 | 单次请求携带的历史 QA 轮数 |
| `enable_search` / `search_options.enable_source` | 默认 `false` | 联网搜索及是否返回来源，可与 `tools` 同时使用 |
| `tools` | `[{type:"function", function:{name, description, parameters}}]` | Function Calling |
| `turn_detection` | 见下表 | **仅首次发送音频前（IDLE）可改** |

轮次检测模式：

| 模式 | `turn_detection` | 行为 |
| --- | --- | --- |
| server_vad | `{type:"server_vad", threshold, silence_duration_ms}` | 服务端 VAD 检测语音起止并自动触发推理 |
| 智能语义轮次 | `{type:"smart_turn"}` 或 `{type:"smart_turn_v2"}`（推荐） | 声学 + 语义判断轮次；无语义声音经 `conversation.item.ambient_audio_transcription.delta` 透传，不触发对话轮或打断；v2 增强多人场景上下文理解 |
| push-to-talk | `null` | 客户端手动 `commit` + `response.create` |

完整字段见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)。

## 事件与典型时序

server_vad 模式一轮对话：

1. 建连 → 服务端 `session.created`
2. `session.update` → `session.updated`
3. 持续 `input_audio_buffer.append`
4. `input_audio_buffer.speech_started` + `conversation.item.input_audio_transcription.delta`
5. `input_audio_buffer.speech_stopped` → `input_audio_buffer.committed` → `conversation.item.created`
6. `response.audio_transcript.delta` / `response.audio.delta` → `response.done`

其他要点：

- 打断：播报期间检测到用户说话，服务端取消当前响应（`response.done` 状态 `cancelled`）后进入新一轮。
- `input_audio_buffer.speech_stopped.reason = turn_invalid` 仅 smart_turn / smart_turn_v2 返回，表示无效轮，不触发推理。
- Function Call：执行工具后用 `function_call_output` 写回结果，再 `response.create` 触发下一轮。
- 错误：`invalid_request_error` 不中断连接；`server_error` 终止连接。所有服务端事件含 `event_id` 与 `type`。

字段与 JSON 示例见 [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。

> **注意**：服务端事件文档中 `session.updated` 的示例仍使用旧模型名 `pre-fun-realtime-audiochat-beta-3` 与 `longanqian` 音色，属过时示例；实际请以 URL 中指定的 `qwen-audio-3.x-realtime-*` 型号及其默认音色为准。

## SDK

WebSocket SDK 覆盖 Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter，索引见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md)。

| SDK | 入口类 / 接口 | 关键约定 |
| --- | --- | --- |
| Node.js（≥18，`dashscope-sdk-nodejs/realtime`） | `RealtimeClient`：`connect/updateSession/appendAudio/commit/createResponse/cancelResponse/submitFunctionCallOutput/close` | `turnDetection` 默认 `{type:"server_vad"}`，`null` 为手动；`sessionExtras` 传 `speech_rate`、`enable_search` 等；`connectTimeoutMs` 默认 10000 |
| C#（`Bailian.DashScope`） | `QwenRealtimeConversation` + `QwenRealtimeConversationOptions` | `VadThreshold` ∈ [-1.0,1.0]、`VadSilenceMs` ∈ [200,6000]（仅 ServerVad）；`ToolsJson` 为 OpenAI 格式数组字符串；随包 CLI 示例需 .NET 10 |
| Ruby（`dashscope`） | `DashScope::Qwen::Conversation`：`connect/pump/append_audio/finish` | `turn_detection_mode` 默认 `:server_vad`，`:push_to_talk` 由应用触发；需自行 `pump` 读取事件 |
| Android / iOS / HarmonyOS | `initialize` → `setParams` → `startDialog` → 音频回调 → `stopDialog`/`cancel` → `release` | 连接 JSON：`url`、`apikey`、`service_mode:"1"`、`device_id`；效果参数在 `nls_config`；`audio_update_manually:"true"` 时启用端侧 AEC/VAD 并需设置 `workspace` |
| Flutter（`aliyun_neonui`，Dart ≥3.4 <4.0） | `nuiInitialize/dialogSetParams/dialogStart/sendAudio/dialogStop/nuiRelease/dialogAction` | `modalities`、`turn_detection` 需以 **JSON 字符串**传入；URL 的 `model` 与 `nls_config.model` 必须一致；`service_type: 4` |

通用调用节奏：建连 → 等 `session.updated`（或 SDK 对应确认事件）→ 按 20 ms 一帧（640 字节 @16 kHz/16 bit/单声道）发送 PCM → 手动模式在末尾补约 1 秒静音后 `commit` + `createResponse` → 等响应完成后关闭。

Node.js 最小示例（push-to-talk）：

```javascript
const client = new RealtimeClient({
  apiKey: process.env.DASHSCOPE_API_KEY,
  workspaceId: process.env.DASHSCOPE_WORKSPACE_ID,
  model: 'qwen-audio-3.1-realtime-plus',
  voice: 'longanqian_v3.1',
  turnDetection: null,
  inputTranscription: { language: 'zh' },
})
client.once('sessionUpdated', () => { /* appendAudio → commit → createResponse */ })
await client.connect()
```

完整示例见 [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) 与 [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md)。

## 音色复刻

- 通过声音复刻 HTTP API 创建/查询/更新/删除音色，创建时 `target_model` 必须与实际对话使用的模型一致。
- 音色状态为 `OK` 后，在**首次** `session.update` 中把 `voice` 设为返回的 `voice_id`。
- 创建音色免费；使用复刻音色对话按目标模型计费。

详见 [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md)。

## 限制与注意事项

- 音频格式固定：输入 16 kHz / 16 bit / 单声道 PCM，输出 24 kHz / 16 bit / 单声道 PCM；WAV/MP3 需先转裸 PCM（如 `ffmpeg -i input.mp3 -f s16le -ac 1 -ar 16000 input.pcm`）。
- `voice`、`turn_detection`、`input_audio_format` 有修改时机限制：音色仅首次 `session.update` 生效，后两者仅 IDLE 状态可改。
- 热词上限：单次 2000 个，超级热词（权重 50）最多 50 个；同会话再次传入整体覆盖。
- `max_history_turns` 上限 50；`output_audio.language` 只影响 TTS，不改变回复文本语种，需用 `instructions` 约束回答语言。
- 安全：长期 API Key 不得进入浏览器/移动端；WebRTC/AOQ 的鉴权与 SDP/Token 申请必须由 AppServer 代理。
- WebRTC/AOQ 的事件定义以 WebSocket 事件参考为基础，媒体走媒体轨道，事件走 DataChannel / Data 轨。
- 三种协议均可用于 Token Plan，可用模型与地域以 Token Plan 个人版/团队版说明为准。

> **注意**：Flutter 包内示例仅列出 `qwen-audio-3.1-realtime-plus`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash`，未包含 `qwen-audio-3.1-realtime-flash`；这是示例覆盖范围而非模型能力限制，可自行在 `url` 与 `nls_config.model` 中改为 3.1 Flash。

> **注意**：C# SDK 的 `Voice` 默认 `null`（由服务端选择），示例显式传 `longanfengyue_v3.1`，与客户端事件文档中的默认音色 `longanqian_v3.1` 不同；Ruby 示例同样使用 `longanfengyue_v3.1`。这些是示例取值，实际默认音色以模型型号为准。

## 来源文档

- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-api-directory)
- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-conversation-api-references)
- [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-websocket-access)
- [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-webrtc-access)
- [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-aoq-access)
- [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-audiochat-client-events)
- [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-websocket-sdk)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)
- [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-voice-cloning-api)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)



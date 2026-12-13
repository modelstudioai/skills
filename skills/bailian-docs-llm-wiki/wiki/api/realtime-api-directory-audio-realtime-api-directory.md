# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是百炼平台的实时语音对话 API，接收流式音频（可附带文本）输入，流式返回文本与音频。本目录汇总了模型型号、三种传输协议（WebSocket / WebRTC / AOQ）的接入方式、客户端与服务端事件协议、音色配置以及各语言 SDK 的入口。开发者可先按端侧形态选择协议，再按事件协议实现会话配置、音频收发与工具调用。

## 支持的模型与协议

适用模型：`qwen-audio-3.1-realtime-plus`、`qwen-audio-3.1-realtime-flash`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash`。四个型号均支持 WebSocket、WebRTC 和 AOQ，详见 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md)。

| 协议 | 音频通道 | 事件/文本通道 | 适用端 |
| --- | --- | --- | --- |
| WebSocket | `input_audio_buffer.append` 事件（Base64 PCM） | 同一连接的事件 | 服务端、浏览器、各语言 SDK |
| WebRTC | 媒体轨道 | DataChannel（`oai-events`） | 浏览器原生 API，其他端用标准 WebRTC 库；百炼不提供专用 WebRTC SDK |
| AOQ（AI over QUIC） | SDK 音频轨 | 独立 Data 轨 | Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux |

三种协议均可用于 Token Plan；使用 Token Plan 时接入域名中的 `WorkspaceId` 固定为 `token-plan`。

## 接入方式

### WebSocket

接口地址（必须使用 `wss://`，模型通过查询参数 `model` 指定）：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

请求头：

- `Authorization: Bearer <your_api_key>`（必选，握手阶段校验，失败返回 HTTP 401/403）
- `X-DashScope-WorkSpace`（可选，业务空间 ID）
- `user-agent`（可选，客户端标识）
- `X-DashScope-DataInspection`（数据合规检查，按模型要求使用）

完整说明见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

> **注意**：WebSocket 接入文档只列出业务空间专属域名，而多数 SDK（Node.js、C#、iOS/Android/HarmonyOS）示例仍默认 `wss://dashscope.aliyuncs.com/api-ws/v1/realtime`。旧域名仍可用，但北京/新加坡地域建议迁移到 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` / `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`，并保证 API Key 与域名同地域。

### WebRTC

浏览器把 Offer SDP 提交给自建业务 AppServer，由 AppServer 携带 API Key 转发：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<model_name>
Authorization: Bearer <API_KEY>
Content-Type: application/sdp
Body: Offer SDP
```

成功返回 HTTP 200，正文为 Answer SDP，需原样回传浏览器。鉴权在 SDP 交换阶段完成，**不需要**先申请 AOQ Token。连接建立仅代表传输通道就绪，须发送 `session.update` 并收到 `session.updated` 后再挂载上行音频轨道。流程与浏览器完整示例见 [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md)。

### AOQ

AppServer 调用与 WebRTC 相同的 URL，但使用 JSON 请求体并附加协议头：

```bash
curl -X POST "https://${ENDPOINT}/api/v1/webrtc/realtime?model=qwen-audio-3.1-realtime-plus" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "x-dashscope-rtc-transport: moq" \
  -d '{}'
```

响应中的 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash` 传给 Client SDK 建连。请求体可选 `clientIp`（客户端真实公网 IP），用于分配最佳 Relay 接入点；不填时使用网关 IP。详见 [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md)。

## 关键会话参数

通过 `session.update` 配置，仅传需要变更的字段；参数合法时服务端返回携带完整配置的 `session.updated`，否则返回 `error`。完整字段见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)。

| 参数 | 取值 / 默认 | 说明 |
| --- | --- | --- |
| `modalities` | `["audio","text"]`（默认）/ `["text"]` | 输出模态 |
| `voice` | 3.1 默认 `longanqian_v3.1`；3.0 默认 `longanqian` | **仅首次 `session.update` 生效**，后续传入被忽略 |
| `speech_rate` | `[0.5, 2.0]`，默认 `1.0` | 输出语速，四个型号均支持 |
| `enable_speech_emotion` | 默认 `true` | 情绪增强 |
| `instructions` | string | 系统指令，整个会话生效 |
| `input_audio_format` | 仅 `pcm`（16 kHz / 16 bit / 单声道） | 仅 IDLE 状态可改 |
| `output_audio_format` | 仅 `pcm`（24 kHz / 16 bit / 单声道） | — |
| `input_audio_transcription.language` | `zh`/`en`/`ja`/`ko`/`vi`/`th`/`id`/`ar`/`fr`/`de`/`es`/`pt`/`ru`/`it` | **仅 3.1 Plus/Flash** |
| `input_audio_transcription.corpus.vocabulary` | 权重 1–5；权重 50 为超级热词（≤50 个），单次 ≤2000 词 | 四个型号支持；再次传入整体覆盖，`{}` 清空 |
| `output_audio.language` | 同上述语种列表 | **仅 3.1 Plus/Flash**；只作用于 TTS，不改变回复文本语种 |
| `max_history_turns` | 1–50，默认 20 | 单次请求携带的历史 QA 轮数 |
| `enable_search` / `search_options.enable_source` | 默认 `false` | 联网搜索及是否返回来源，可与 `tools` 同时使用 |
| `tools` | `type: "function"` + `function.{name,description,parameters}` | Function Calling |
| `turn_detection` | 见下节 | **仅首次发送音频前（IDLE）可改** |

> **注意**：`output_audio.language` 不保证生效，也不会改变模型回复文本的语言。需要目标语种文本时，必须在 `instructions` 中显式要求。

## 交互模式与事件流程

`session.turn_detection` 决定何时触发推理：

| 模式 | 配置值 | 行为 |
| --- | --- | --- |
| `server_vad` | 对象，`type: "server_vad"` | 服务端 VAD 检测语音起止，自动触发推理；可配 `threshold`、`silence_duration_ms` |
| 智能语义轮次 | 对象，`type: "smart_turn"` 或 `"smart_turn_v2"`（推荐） | 声学 + 语义判断轮次边界，"嗯""啊"等无语义声音不触发对话轮或打断 |
| push-to-talk | 整个字段设为 `null` | 客户端手动 `commit` 并 `response.create` |

server_vad 模式典型时序：

1. 建连 → 服务端 `session.created`
2. `session.update` → `session.updated`
3. 持续 `input_audio_buffer.append`
4. `input_audio_buffer.speech_started` + `conversation.item.input_audio_transcription.delta`
5. `input_audio_buffer.speech_stopped` → `input_audio_buffer.committed` → `conversation.item.created`
6. `response.audio_transcript.delta` / `response.audio.delta` 流式输出 → `response.done`

打断：模型播报期间检测到用户说话，服务端取消当前响应（`response.done` 状态为 `cancelled`）并开始新一轮。smart_turn 模式下无效轮的 `speech_stopped` 带 `reason: "turn_invalid"`，无语义声音通过 `conversation.item.ambient_audio_transcription.delta` 透传。

Function Call：模型输出函数调用项 → 客户端执行后写回 `function_call_output` → 再 `response.create` 触发下一轮。

错误处理：`error` 事件中 `invalid_request_error` 不中断连接，`server_error` 会终止连接。字段定义见 [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md)。

> **注意**：服务端事件文档中 `session.updated` 的示例仍使用旧模型名 `pre-fun-realtime-audiochat-beta-3` 与音色 `longanqian`，属于历史示例；实际返回以所连接的模型为准（3.1 系列默认音色为 `longanqian_v3.1`）。

## 音色配置

- 系统音色：3.1 Plus/Flash 支持 `longanqian_v3.1` 及 3.1 TTS Plus/Flash 的全部音色；3.0 Plus/Flash 可选 `longanqian`、`longanlingxin`、`longanlingxi`、`longanxiaoxin`、`longanlufeng`。
- 复刻音色：通过声音复刻 HTTP API 创建，`target_model` 必须与实际调用的 Realtime 模型一致；音色状态为 `OK` 后，在首次 `session.update` 中把 `voice` 设为返回的 `voice_id`。

```json
{ "type": "session.update", "session": { "voice": "VOICE_ID" } }
```

创建音色免费，使用复刻音色对话按目标模型计费。增删改查接口与状态说明见 [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md)。

## SDK 一览

WebSocket SDK 覆盖 Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter，入口见 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md)。

| SDK | 关键入口 | 备注 |
| --- | --- | --- |
| Node.js | `RealtimeClient`（`dashscope-sdk-nodejs/realtime`） | Node.js ≥18；`connect/appendAudio/commit/createResponse/submitFunctionCallOutput`；`sessionExtras` 传 `speech_rate`、`enable_search` 等扩展字段 |
| C# | `QwenRealtimeConversation` + `QwenRealtimeConversationOptions` | 随包示例需 .NET 10 SDK；`TurnDetectionMode`、`VadThreshold`（-1.0~1.0）、`VadSilenceMs`（200~6000） |
| Ruby | `DashScope::Qwen::Conversation` | 单线程 `pump` 驱动事件；`turn_detection_mode` 默认 `:server_vad` |
| Android / iOS / HarmonyOS | `initialize` → `setParams` → `startDialog` → 音频回调 → `stopDialog` → `release` | 连接参数 JSON 中 `service_mode` 固定 `"1"`，`device_id` 必填；`audio_update_manually="true"` 且启用端侧 AEC/VAD 时必须设置 `workspace` |
| Flutter | `NativeNui()`：`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio` → `dialogStop` → `nuiRelease` | Dart ≥3.4 <4.0；`modalities`、`turn_detection` 在任务 JSON 中是**字符串形式的 JSON** |

Node.js 最小示例（push-to-talk）：

```javascript
const client = new RealtimeClient({
  apiKey: process.env.DASHSCOPE_API_KEY,
  model: 'qwen-audio-3.1-realtime-plus',
  voice: 'longanqian_v3.1',
  turnDetection: null,
  inputTranscription: { language: 'zh' },
})
client.once('sessionUpdated', async () => {
  for (let o = 0; o < pcm.length; o += 3200) {
    client.appendAudio(pcm.subarray(o, o + 3200))
    await sleep(100)
  }
  client.commit()
  client.createResponse()
})
await client.connect()
```

移动端 SDK 的参数与调用步骤参见 [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) 与 [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md)。

> **注意**：Flutter 整合包内示例仅列出 `qwen-audio-3.1-realtime-plus`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-realtime-flash`，未包含 `qwen-audio-3.1-realtime-flash`；这是示例覆盖范围而非模型支持范围，可自行替换模型 ID（需同步修改 URL 的 `model` 与 `nls_config.model`）。

## 限制和注意事项

- **音频格式固定**：输入 16 kHz / 16 bit / 单声道裸 PCM，输出 24 kHz / 16 bit / 单声道 PCM。WAV/MP3 需先转换，例如 `ffmpeg -i input.mp3 -f s16le -ac 1 -ar 16000 input.pcm`。
- **发送节奏**：按实时节奏推流（如 20 ms 一帧 640 字节，或 100 ms 一帧 3200 字节）；server_vad 模式下可在末尾补约 1 秒静音以促成断句。
- **配置时机**：`turn_detection`、`input_audio_format` 只能在首次发送音频前修改；`voice` 只在首次 `session.update` 生效。WebRTC/AOQ 必须等到 `session.updated` 后再开启上行媒体。
- **密钥安全**：长期 API Key 只保存在服务端，禁止硬编码进浏览器或移动端；客户端使用由服务端下发的临时 API Key。API Key、Workspace ID 与接入域名必须同地域。
- **浏览器约束**：采集音频需安全上下文与麦克风权限；播放需处理自动播放限制（示例中保留 `controls` 供手动播放）。iOS Flutter 端需先启动麦克风再启动播放器，否则回复可能无声。
- **型号差异**：`input_audio_transcription.language` 与 `output_audio` 仅 3.1 Plus/Flash 支持；热词、`speech_rate`、`enable_search` 四个型号均支持。
- **并发响应**：已有响应进行中时再次 `response.create` 会返回 `invalid_request_error`（`Cannot create response while another response is in progress.`）。
- **资源释放**：交互结束后停止采集、关闭连接并释放 SDK 资源；WebRTC 示例每次建立一条连接，复用需重新加载页面。

## 来源文档

- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-conversation-api-references)
- [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-websocket-access)
- [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-webrtc-access)
- [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-audiochat-client-events)
- [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-server-events)
- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-api-directory)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-websocket-sdk)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)
- [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-voice-cloning-api)
- [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-aoq-access)
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)



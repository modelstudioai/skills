# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼提供的全双工实时语音对话 API：客户端通过一条控制 WebSocket 配置会话、收发事件，音频既可走这条 WebSocket，也可走独立的 WebRTC / AOQ 媒体连接。除前台语音对话外，它还支持把复杂任务委派给应用（Client 模式）或后台 Responses 模型（Responses 模式），并支持前台函数调用。本页汇总接入方式、关键参数、事件流程与限制，详细字段以 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) 及其子文档为准。

## 模型与能力

| 层级 | 取值 | 说明 |
| --- | --- | --- |
| 服务入口模型（URL 查询参数 / SDK `Model`） | `qwen-audio-3.1-live` | 仅用于选择 Live 服务入口 |
| 前台语音模型（`session.model`） | `qwen-audio-4.0-realtime-preview`、`qwen-audio-3.1-realtime-flash` | 直接与用户对话；双工对话须用 `4.0-realtime-preview` + `turn_detection.type=duplex` |
| 后台任务模型（`session.delegation.responses.model`） | 如 `qwen4-max` | 仅 Responses 模式需要 |

核心能力：

- 实时语音输入/输出 + 用户转写（`session.input_transcript.delta`）与模型字幕（`session.output_transcript.delta`），均带会话时间线时间戳。
- 文本输入（`session.item.create`，`item.type=message`）。
- 输入静音/恢复（`session.input_audio.mute` / `unmute`）。
- 前台函数调用（`session.tools` + `session.event` + `function_call_output`）。
- 任务委派：进度上报、请用户补充信息、结果回传。
- 用量统计：服务端每 5 秒推送 `session.usage.updated`，`session.closed` 携带最终用量。

> **注意**：`qwen-audio-3.1-live` 是连接入口 ID，不是前台对话模型，不能填入 `session.model`；前台模型只能取 `qwen-audio-4.0-realtime-preview` 或 `qwen-audio-3.1-realtime-flash`。

## 连接与鉴权

仅支持业务空间专属域名，地域为华北2（北京）：

```
wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live
```

- 请求头 `Authorization: Bearer <API Key>`，API Key 必须属于同一业务空间（北京）。
- `WorkspaceId` 替换为业务空间 ID。
- WebRTC 浏览器场景中，长期 API Key 只能放在应用服务端，由服务端 WebSocket 代理转发 JSON 事件；示例代理还会在上游握手时附带 `X-Session-Id`（`sess_` + 32 位十六进制）。

详见 [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。

## 三种传输方式

| 方式 | `session.transport.type` | 音频通道 | 建连要点 |
| --- | --- | --- | --- |
| 纯 WebSocket | 省略或 `websocket` | 控制 WebSocket，Base64 PCM | 收到 `session.updated` 即可发音频 |
| WebRTC | `rtc` | WebRTC 媒体轨道 | `session.update` 携带 Offer SDP，从 `session.updated` 的 `session.transport.sdp` 取 Answer |
| AOQ | `aoq` | AOQ Client SDK ↔ Relay | 从 `session.updated` 取临时凭证后连接 Relay |

三种方式共用同一控制 WebSocket 地址与鉴权，且会话期间必须保持该连接。

### WebRTC 要点

- Offer SDP **必须**包含 `m=video` 与 `m=application` 两个媒体段：添加视频收发器（可 `recvonly`）并创建 DataChannel（示例命名 `oai-events`），纯语音无需采集摄像头。
- 音频收发器方向设为 `sendrecv`；等 `iceGatheringState === "complete"` 后再取 `localDescription.sdp` 提交。
- 示例使用 `iceServers: []`，需要穿透时自行配置 STUN/TURN。
- 媒体就绪后，服务端事件可能同时从控制 WebSocket 和 DataChannel 到达，按 `event_id` 去重。

完整浏览器 + Node 代理示例见 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

### AOQ 要点

在 `session.update` 的 `session` 中加入：

```json
{"transport":{"type":"aoq","aoq":{"ws_audio":false}}}
```

从 `session.updated` 的 `session.transport.aoq` 读取并传给 AOQ Client SDK：`sid`、`aoqTokenForClient`、`clientRelayCertFingerprint`、`clientRelayEndpoints`（每项含 `endpoint`、`port`、`route_index`），以及 `extraInfo.workspaceIdHash`。

- 凭证为一次性临时凭证，**每次新会话重新获取**，且需在收到 `session.updated` 后 **5 分钟内**发起连接；不要写入日志。
- 上行音频只能走 AOQ；若仍用 `session.input_audio.append`，服务返回 `audio_requires_aoq_media`。
- `ws_audio=true` 时，服务额外通过控制 WebSocket 下发一份下行音频（默认 `false`）。
- 事件可走控制 WebSocket 或 AOQ 数据轨（macOS SDK 回调 `onDataMsg:`），同样按 `event_id` 去重。
- 排查时区分 `session.transport.aoq.sid`（AOQ 会话）与 `session.id`（业务会话）。

详见 [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)。

## 关键参数：session.update

`type`、`event_id`（非空，≤128 字符）、`session` 必填。`session` 主要字段：

| 字段 | 必填性 | 说明 |
| --- | --- | --- |
| `model` | 必填 | 前台语音模型 ID |
| `instructions` | 可选 | 省略用内置提示词；填写则**覆盖**内置提示词 |
| `modalities` | 可选 | 默认 `["audio","text"]` |
| `voice` | 可选 | 默认 `yunshu`，推荐 `zhixia`；另有 `xiaoman`/`wanfeng`/`qingyou`/`poxiao`/`maiya`/`wulong`/`xuesong` |
| `turn_detection.type` | 可选 | 双工对话填 `duplex`（配合 4.0-preview） |
| `input_audio_format` / `output_audio_format` | 可选 | 纯 WebSocket 用 `pcm`，输入 16 kHz、输出 24 kHz，单声道 PCM16LE |
| `tools` | 可选 | 前台可执行函数，JSON Schema 描述参数，默认空数组 |
| `delegation.type` | 必填 | `client` 或 `responses` |
| `delegation.responses` | Responses 模式必填 | 含 `model`（必填）、`instructions`、`tools` |
| `transport` | 可选 | 省略或空对象即 WebSocket；`rtc` 需 `sdp`；`aoq` 可配 `ws_audio` |

Responses 模式最小示例：

```json
{
  "type": "session.update",
  "event_id": "evt_update_responses",
  "session": {
    "model": "qwen-audio-4.0-realtime-preview",
    "modalities": ["text", "audio"],
    "turn_detection": { "type": "duplex" },
    "delegation": {
      "type": "responses",
      "responses": { "model": "qwen4-max" }
    }
  }
}
```

> **注意**：Responses 模式的后台提示词无内置默认值，省略 `delegation.responses.instructions` 时百炼不会补默认提示词；这与前台 `session.instructions` 省略即使用内置提示词的行为不同。

> **注意**：[Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) 中 `session.created` 的默认 `turn_detection` 示例为 `server_vad`（含 `threshold`、`prefix_padding_ms`、`silence_duration_ms` 等字段），而客户端事件文档只描述了 `duplex`。默认值以服务端实际返回为准，双工场景请显式在 `session.update` 中声明 `duplex`。

## 事件流程

### 会话生命周期

1. 建连 → 服务端 `session.created`（含 `session.id`、默认模型/音色/轮次检测、`model_inference`）。
2. 发送 `session.update` → 等待 `session.updated`（返回生效配置及媒体连接信息）。
3. 收发音频与文本；期间每 5 秒收到 `session.usage.updated`。
4. 发送 `session.close` → 收到 `session.closed`（含最终用量）后释放资源。

### 音频与字幕（纯 WebSocket）

- 上行：`session.input_audio.append`，`audio` 为 Base64 的 16 kHz / 16 bit / 单声道 PCM16LE。
- 下行：`session.output_audio.delta`，`delta` 解码为 24 kHz / 16 bit / 单声道 PCM16LE，**无 WAV 头**，字节数为偶数。
- 字幕：`session.input_transcript.delta` / `session.output_transcript.delta`，按 `start_ms`/`end_ms` 定位时间线并累积文本。

### 委派与函数调用

| 操作 | 客户端事件 | 服务端回执 |
| --- | --- | --- |
| 接收派发任务 | — | `session.delegation.created`（`delegation_id`、`task_id`、`offset_ms`） |
| 上报任务进度 | `session.thinking.append` | `session.thinking.appended` |
| 请用户补充信息 | `session.instruction.append` | `session.instructions.appended`；补充内容从后续 `session.delegation.created` 的 `supplements` 读取 |
| 回传 Client 任务结果 | `session.commentary.append` | `session.commentary.appended` |
| 显式触发后台生成 | `response.item.create` → `response.create` | `response.event`（内层 `response.completed` 表示结束） |
| 前台函数调用 | `session.item.create`（`function_call_output` + `call_id`） | `session.event` 发起调用 |

> **注意**：请求事件名是单数 `session.instruction.append`，回执是复数 `session.instructions.appended`，不要按同名匹配。回执统一用 `client_event_id` 对应请求的 `event_id`。

`session.thinking.append` 的 `start_ms`/`end_ms` 需成对提供，为有限非负数且 `end_ms >= start_ms`。同一 `call_id` 的函数只执行一次。

完整字段见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)。

## SDK 接入

官方提供 WebSocket SDK（C#、Ruby，均需 1.2.0 版本），封装了连接、`session.update`、音频发送与事件回调。

C# 关键配置：

```csharp
await using var live = new QwenLiveConversation(new QwenLiveConversationOptions
{
    Url = "wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/live",
    Model = "qwen-audio-3.1-live",
    FrontModel = "qwen-audio-4.0-realtime-preview",
    TurnDetectionMode = QwenLiveTurnMode.Duplex,
    Voice = "zhixia",
    Delegation = QwenLiveDelegationMode.Client
});
```

Ruby 对应 `DashScope::Qwen::Live.new(url:, model:, front_model:, turn_detection_mode: :duplex, voice:, delegation: :client)`。

常用方法/回调映射（C# / Ruby）：

- `ConnectAsync` / `connect`：建连并自动发送 `session.update`。
- `AppendAudioAsync` / `append_audio`：发送一帧音频（示例帧长 1280 字节，间隔 40 ms）。
- `MuteInputAsync` / `mute_input`、`SendUserTextAsync` / `send_user_text`、`SendFunctionCallOutputAsync` / `send_function_call_output`。
- `SendThinkingAsync` / `SendInstructionAsync` / `SendCommentaryAsync` 对应三个委派回传事件。
- `AppendBackendItemAsync` / `CreateBackendResponseAsync`：后台 item 与响应触发。
- `FinishAsync` / `finish`：正常关闭并取最终用量；`AbortAsync` / `abort`：立即断开，可能拿不到最终用量。
- 回调：`AssistantAudioChunk`、`AssistantTextDelta`、`UserTranscriptDelta`、`DelegationCreated`、`BackendEvent`、`FunctionCall`、`UsageUpdated`、`Closed`、`RawServerEvent`、`ErrorOccurred`（Ruby 为 `on_*` 形式）。

输入文件准备：

```bash
ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le input.pcm
```

完整示例见 [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) 与 [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md)。

> **注意**：SDK 示例用固定 `Task.Delay(30s)` / 30 秒轮询等待回复，仅为演示。生产代码应在本轮回复接收完成后再调用 `finish`，否则可能截断音频或丢失最终用量。此外 `SessionReady` / `on_session_ready` 只表示拿到会话 ID，**必须等到 `session.updated` 才能发送音频**。

## 限制与注意事项

- **地域与域名**：仅华北2（北京）、业务空间专属域名，API Key 与业务空间需匹配。
- **音频格式固定**：上行 16 kHz、下行 24 kHz，均为 16 bit 单声道 PCM16LE 裸流；下行无文件头，需自行封装播放。
- **传输方式互斥**：WebRTC / AOQ 模式下不能用 `session.input_audio.append` 上行（AOQ 会返回 `audio_requires_aoq_media`）。
- **控制连接不可断**：任何媒体方式下，会话期间都要保持控制 WebSocket。
- **事件去重**：媒体通道与控制 WebSocket 可能推送同一 `event_id` 的事件，只处理一次。
- **凭证时效**：AOQ 临时凭证 5 分钟内使用，一会话一取，禁止落日志。
- **错误与重连**：收到 `error` 按错误码排查；收到 `session.closed` 后停止发送任何事件，需要继续对话必须新建连接并重新 `session.update`。
- **浏览器安全上下文**：WebRTC 页面需通过 HTTPS 或 `localhost` 提供并获取麦克风权限；API Key 不得下发到浏览器。

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)



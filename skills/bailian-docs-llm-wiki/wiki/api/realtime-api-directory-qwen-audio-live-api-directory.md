# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼平台的全双工实时语音对话 API：通过一条控制 WebSocket 完成会话配置与事件交互，音频可以走这条 WebSocket，也可以走独立的 WebRTC / AOQ 媒体连接。会话内区分"前台语音模型"（直接与用户对话）和"后台委派模型"（执行任务），支持函数调用、任务委派、转写与字幕增量输出。本页汇总接入方式、关键参数、事件流程与限制，完整字段定义见 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) 目录下的各篇参考文档。

## 模型与能力

| 层级 | 参数位置 | 取值 | 说明 |
| --- | --- | --- | --- |
| 服务入口 | URL 查询参数 `model` | `qwen-audio-3.1-live` | 仅用于选择 Live 服务入口，不是对话模型 |
| 前台语音模型 | `session.model` | `qwen-audio-4.0-realtime-preview`、`qwen-audio-3.1-realtime-flash` | 直接与用户对话；双工对话须用 `4.0-realtime-preview` |
| 后台任务模型 | `session.delegation.responses.model` | 如 `qwen4-max` | 仅 Responses 模式需要 |

> **注意**：连接 URL 中的 `model=qwen-audio-3.1-live` 与 `session.model` 是两个不同概念。前者固定为服务入口标识，后者才是实际对话模型，不要混用。详见 [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。

核心能力：

- 全双工语音对话（`turn_detection.type = duplex`，模型回复期间继续接收用户语音）。
- 用户转写 `session.input_transcript.delta` 与模型字幕 `session.output_transcript.delta`，均带会话时间线时间戳。
- 前台函数调用（`session.tools`）与任务委派（Client / Responses 两种模式）。
- 文本输入、输入静音/恢复、会话用量统计。

## 接入方式

三种传输方式共用同一套 WebSocket 地址与鉴权，区别在于音频通道：

| 方式 | `session.transport.type` | 音频通道 | 额外步骤 |
| --- | --- | --- | --- |
| 纯 WebSocket | 省略或 `websocket` | 控制 WebSocket，Base64 PCM | 无 |
| WebRTC | `rtc` | WebRTC 媒体轨 | 通过 WS 提交 Offer SDP，从 `session.updated` 读 Answer |
| AOQ | `aoq` | AOQ Client SDK ↔ Relay | 从 `session.updated` 取临时凭证后连接 Relay |

### 连接地址与鉴权

```
wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live
Authorization: Bearer <API Key>
```

- 仅支持**业务空间专属域名**，`WorkspaceId` 填华北2（北京）的业务空间 ID，API Key 也须来自同一地域同一业务空间。
- WebRTC 场景下浏览器不直连百炼：由应用服务端做 WebSocket 代理，长期 API Key 只保存在服务端；页面需通过 HTTPS 或 `localhost` 提供并获取麦克风权限。代理示例见 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

## 关键参数（session.update）

| 字段 | 必填 | 默认 / 说明 |
| --- | --- | --- |
| `type` | 是 | 固定 `session.update` |
| `event_id` | 是 | 非空，≤128 字符（其他客户端事件的 `event_id` 为可选） |
| `session.model` | 是 | 前台语音模型 ID |
| `session.delegation` | 是 | `type` 为 `client` 或 `responses` |
| `session.delegation.responses` | 条件 | Responses 模式必填，至少含 `model` |
| `session.instructions` | 否 | 省略则用前台内置提示词；填写则**覆盖**内置提示词 |
| `session.modalities` | 否 | 默认 `["audio","text"]` |
| `session.voice` | 否 | 默认 `yunshu`，推荐 `zhixia`；另有 `xiaoman`/`wanfeng`/`qingyou`/`poxiao`/`maiya`/`wulong`/`xuesong` |
| `session.turn_detection.type` | 否 | 双工填 `duplex`（配合 `4.0-realtime-preview`） |
| `session.input_audio_format` | 否 | `pcm`，16 kHz / 单声道 / PCM16LE |
| `session.output_audio_format` | 否 | `pcm`，24 kHz / 单声道 / PCM16LE |
| `session.tools` | 否 | 前台函数数组，`type=function` + JSON Schema `parameters` |
| `session.transport` | 否 | 省略或空对象即 WebSocket；`rtc` 需 `sdp`；`aoq.ws_audio` 默认 `false` |

> **注意**：`session.instructions` 与 `delegation.responses.instructions` 行为不同——前者省略时使用内置提示词，后者省略时百炼**不提供**任何后台提示词，需自行配置。

Responses 模式最小配置：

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

## 事件速查

按操作定位事件，完整字段与 JSON 示例见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) 与 [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。

### 会话生命周期

| 操作 | 客户端 | 服务端 |
| --- | --- | --- |
| 建连 | 发起 WebSocket | `session.created` |
| 配置会话 | `session.update` | `session.updated` |
| 用量上报 | — | `session.usage.updated`（每 5 秒） |
| 结束 | `session.close` | `session.closed`（含最终用量） |
| 错误 | — | `error` |

### 音频与文本

| 操作 | 客户端 | 服务端 |
| --- | --- | --- |
| 上传音频（仅 WebSocket） | `session.input_audio.append` | `session.output_audio.delta` |
| 静音 / 恢复 | `session.input_audio.mute` / `.unmute` | `.muted` / `.unmuted` |
| 转写 / 字幕 | — | `session.input_transcript.delta` / `session.output_transcript.delta` |
| 文本输入 | `session.item.create`（`item.type=message`，`content[].type=input_text`） | 按配置返回音频与字幕 |

### 委派与函数调用

| 操作 | 事件 | 关键字段 |
| --- | --- | --- |
| 收到派发任务 | `session.delegation.created` | `delegation_id`、`task_id`、`offset_ms` |
| 更新进度 | `session.thinking.append` → `session.thinking.appended` | `delegation_id`、`content`、可选 `start_ms`/`end_ms` |
| 请用户补充 | `session.instruction.append` → `session.instructions.appended` | 补充信息在后续 `delegation.created` 的 `supplements` |
| 回传 Client 结果 | `session.commentary.append` → `session.commentary.appended` | `delegation_id` |
| 显式触发后台生成 | `response.item.create` + `response.create` | `response.event`，内层 `response.completed` 表示结束 |
| 前台函数调用 | `session.event` → `session.item.create`（`function_call_output`） | `call_id` |

> **注意**：请求事件名用单数 `session.instruction.append`，回执用复数 `session.instructions.appended`，这是文档中的既有命名差异，按原样实现即可。

## 使用方式

### 纯 WebSocket 流程

1. 建连 → 收 `session.created` → 发 `session.update`（省略 `transport`）→ 等 `session.updated`。
2. 逐帧发送 `session.input_audio.append`（Base64 的 16 kHz/16 bit/单声道 PCM）。
3. 解码 `session.output_audio.delta.delta` 为 24 kHz/16 bit/单声道 PCM 播放；累积两类 transcript 增量显示字幕。
4. 发 `session.close`，收到 `session.closed` 后释放资源。

### WebRTC 流程

1. 创建 `RTCPeerConnection`，添加 `sendrecv` 音频收发器；**即使纯语音也必须**添加视频收发器（可 `recvonly`）并创建 DataChannel（示例命名 `oai-events`），以生成 `m=video` 与 `m=application` 两个媒体段。
2. `createOffer()` + `setLocalDescription()`，等 `iceGatheringState === "complete"` 后取完整 Offer。
3. 通过控制 WS 发 `session.update`，`transport.type=rtc`，`transport.sdp` 填 Offer。
4. 从 `session.updated.session.transport.sdp` 取 Answer，`setRemoteDescription({type:"answer", sdp})`；连接建立后挂载麦克风轨、播放远端音轨。
5. 需要 NAT 穿透时在 `iceServers` 中配置 STUN/TURN（示例用 `iceServers: []` 仅收集本机候选）。

### AOQ 流程

1. `session.update` 中带 `{"transport":{"type":"aoq","aoq":{"ws_audio":false}}}`。
2. 从 `session.updated.session.transport.aoq` 取 `sid`、`aoqTokenForClient`、`clientRelayCertFingerprint`、`clientRelayEndpoints`（含 `endpoint`/`port`/`route_index`）以及 `extraInfo.workspaceIdHash`，全部传给 AOQ Client SDK。
3. **5 分钟内**发起 AOQ 连接；连接成功回调后再开始采集与发送，下行音频由 SDK 播放。
4. 结束时先停采集/播放、断开 AOQ，再关闭 WebSocket 会话。

`ws_audio=true` 时，服务额外通过控制 WebSocket 下发一份下行音频（仅下行）。

### SDK

WebSocket 方式提供 C# 与 Ruby SDK（均需 1.2.0 版本），封装了 `connect`/`ConnectAsync`（建连并自动发 `session.update`）、`append_audio`、`mute_input`、`send_user_text`、`send_function_call_output`、`send_thinking`/`send_instruction`/`send_commentary`、`finish`/`abort` 等方法，以及字幕、音频分片、委派、后台事件、用量等回调。用法见 [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) 与 [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md)。

输入文件准备：

```bash
ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le input.pcm
```

SDK 示例以 1280 字节为一帧、每 40 ms 发送一帧（对应 16 kHz × 2 字节 × 0.04 s）。

## 限制与注意事项

- **地域与域名**：仅华北2（北京），仅业务空间专属域名，API Key 与业务空间需匹配。
- **音频格式固定**：上行 16 kHz、下行 24 kHz，均为单声道 16 位小端裸 PCM，无 WAV 头；解码后字节数必须为偶数。
- **时序约束**：必须等到 `session.updated` 才能发音频；WebRTC/AOQ 还需等媒体连接就绪。SDK 的 `on_session_ready`/`SessionReady` 只表示拿到会话 ID，不代表配置生效。
- **AOQ 上行限制**：AOQ 模式下若仍用 `session.input_audio.append` 发送音频，服务返回 `audio_requires_aoq_media`；`ws_audio` 只影响下行。
- **凭证安全**：AOQ 临时凭证每次新会话重新获取，有效期 5 分钟，禁止写入日志。
- **事件去重**：WebRTC DataChannel / AOQ 数据轨与控制 WebSocket 可能同时投递同一事件，按 `event_id` 去重，只处理一次。
- **函数幂等**：同一 `call_id` 的函数只执行一次。
- **时间戳字段**：`session.thinking.append` 的 `start_ms`/`end_ms` 须成对提供、为有限非负数且 `end_ms >= start_ms`。
- **会话不可复用**：收到 `session.closed` 后停止发送事件；继续对话需新建连接并重新配置会话。
- **ID 区分**：`session.id` 是业务会话 ID，`session.transport.aoq.sid` 是 AOQ 会话 ID，排查音频问题时用后者。
- **用量获取**：`abort`/`AbortAsync` 立即断连，可能拿不到最终用量；正常 `finish` 从 `session.closed` 读取。

> **注意**：`session.created` 返回的默认 `turn_detection.type` 为 `server_vad`（含 `threshold`、`prefix_padding_ms`、`silence_duration_ms` 等参数），而客户端事件文档只描述了 `duplex` 的显式配置方式。若需要双工，请在 `session.update` 中显式设置 `duplex` 并选用 `qwen-audio-4.0-realtime-preview`，不要依赖默认值。

> **注意**：C#/Ruby SDK 示例在发送完输入后固定追加 25 帧静音并等待 30 秒再关闭，这是演示写法。生产代码应以本轮回复接收完成（或 `session.closed`/用量事件）为关闭条件，避免截断回复或空等。

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)



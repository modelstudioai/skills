# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼提供的全双工实时语音对话 API，通过一条控制 WebSocket 完成会话配置、任务委派与事件收发，音频可走同一条 WebSocket，也可走独立的 WebRTC 或 AOQ 媒体连接。本页汇总接入地址、会话参数、事件流程与各传输方式的差异，便于开发者快速定位所需文档。完整目录见 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md)。

## 支持的模型与功能

| 层级 | 参数 | 取值 |
| --- | --- | --- |
| 服务入口（URL 查询参数） | `model` | `qwen-audio-3.1-live` |
| 前台语音模型 | `session.model` | `qwen-audio-4.0-realtime-preview`（双工）、`qwen-audio-3.1-realtime-flash` |
| 后台任务模型 | `session.delegation.responses.model` | Responses 模型 ID，例如 `qwen4-max` |

核心能力：

- 全双工语音对话：`turn_detection.type = duplex`，模型回复期间仍接收用户语音。
- 双向文本：`session.input_transcript.delta`（用户转写）、`session.output_transcript.delta`（模型字幕），均带 `start_ms` / `end_ms` 时间戳。
- 文本输入与前台函数调用（`tools` + `session.item.create`）。
- 任务委派：`client`（应用执行）或 `responses`（百炼调用后台模型）。
- 输入静音/恢复、会话用量统计（每 5 秒 `session.usage.updated`）。

## 接入地址与鉴权

仅支持业务空间专属域名，地域为华北2（北京）：

```
wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live
```

请求头 `Authorization: Bearer <API Key>`，API Key 需属于同一业务空间。详见 [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。

> **注意**：URL 中的 `model=qwen-audio-3.1-live` 只是服务入口标识，与 `session.model` 中的前台模型 ID（`qwen-audio-4.0-realtime-preview` / `qwen-audio-3.1-realtime-flash`）不是同一套命名，不要混用。C#/Ruby SDK 示例把入口 ID 放在 `Model`/`model`，前台模型放在 `FrontModel`/`front_model`，且 `Url` 未带 `?model=` 查询参数。

## 关键会话参数（session.update）

`session.update` 必填 `type`、`event_id`（≤128 字符）、`session`；`session` 中 `model` 与 `delegation` 必填。

| 字段 | 说明 |
| --- | --- |
| `model` | 前台语音模型 ID |
| `instructions` | 省略时使用内置提示词；填写则**覆盖**内置提示词 |
| `modalities` | 默认 `["audio","text"]` |
| `voice` | 默认 `yunshu`，推荐 `zhixia`；另有 `xiaoman`、`wanfeng`、`qingyou`、`poxiao`、`maiya`、`wulong`、`xuesong` |
| `turn_detection.type` | 双工填 `duplex`（需搭配 `qwen-audio-4.0-realtime-preview`） |
| `input_audio_format` / `output_audio_format` | 纯 WebSocket 用 `pcm`，输入 16 kHz、输出 24 kHz，单声道 PCM16LE |
| `tools` | 前台自定义函数，JSON Schema 描述参数 |
| `delegation.type` | `client` 或 `responses` |
| `delegation.responses` | Responses 模式必填，含 `model`、`instructions`、`tools` |
| `transport.type` | 省略/空对象 = `websocket`；`rtc` = WebRTC；`aoq` = AOQ |
| `transport.sdp` | `rtc` 时必填，客户端 Offer SDP |
| `transport.aoq.ws_audio` | 默认 `false`；`true` 时额外通过 WebSocket 下发一份音频 |

Responses 模式下若省略 `delegation.responses.instructions`，百炼**不提供**内置后台提示词，需自行配置。字段全集见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)。

> **注意**：`session.created` 返回的默认 `turn_detection` 为 `server_vad`（含 `threshold`、`silence_duration_ms` 等），这是部署默认值而非双工配置；需要双工必须显式在 `session.update` 中设置 `duplex`。同理，默认音色 `yunshu` 与文档推荐值 `zhixia` 不一致，建议显式指定。

## 使用方式

### 通用流程

1. 建立控制 WebSocket → 收到 `session.created`。
2. 发送 `session.update` → 等待 `session.updated`（使用返回的生效配置）。
3. 收发音频与事件；WebRTC/AOQ 还需等待媒体连接就绪。
4. 发送 `session.close` → 收到 `session.closed`（含最终用量）后释放资源。

### 三种传输方式

| 方式 | 音频通道 | 建连要点 |
| --- | --- | --- |
| 纯 WebSocket | 控制连接，Base64 PCM | 省略 `session.transport`；`session.input_audio.append` 上行，`session.output_audio.delta` 下行 |
| WebRTC | 媒体轨道 | `transport.type=rtc`，通过 WebSocket 提交 Offer、从 `session.updated.session.transport.sdp` 取 Answer |
| AOQ | AOQ Client SDK ↔ Relay | `transport.type=aoq`，从 `session.updated` 取临时凭证后连接 Relay |

WebRTC 注意事项（详见 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)）：

- 即使纯语音，Offer SDP 也必须包含 `m=video` 与 `m=application` 两段：添加视频收发器（可 `recvonly`）并创建 DataChannel（示例名 `oai-events`）。
- 等 `iceGatheringState === "complete"` 后再取 `localDescription.sdp`，确保携带 ICE 候选。
- 浏览器不要直连百炼：由应用服务端 WebSocket 代理携带长期 API Key，页面需 HTTPS 或 `localhost` 并获取麦克风权限。
- 媒体就绪后服务端事件可能同时来自 WebSocket 与 DataChannel，按 `event_id` 去重。

AOQ 注意事项（详见 [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)）：

- 将 `sid`、`aoqTokenForClient`、`clientRelayCertFingerprint`、`clientRelayEndpoints`（含 `endpoint`/`port`/`route_index`）及 `extraInfo.workspaceIdHash` 传给 SDK。
- 凭证为一次性临时凭证，**须在收到 `session.updated` 后 5 分钟内发起连接**，每次新会话重新获取，禁止写入日志。
- AOQ 模式下若仍用 `session.input_audio.append` 上行，服务返回错误 `audio_requires_aoq_media`。
- 排查时区分 `session.id`（业务会话）与 `session.transport.aoq.sid`（AOQ 会话）。

### 任务委派与函数调用

| 操作 | 客户端 | 服务端 |
| --- | --- | --- |
| 接收派发任务 | — | `session.delegation.created`（`delegation_id`） |
| 更新进度 | `session.thinking.append` | `session.thinking.appended` |
| 请求用户补充 | `session.instruction.append` | `session.instructions.appended`，补充信息在后续 `session.delegation.created.supplements` |
| 回传 Client 结果 | `session.commentary.append` | `session.commentary.appended` |
| 显式触发后台生成 | `response.item.create` → `response.create` | `response.event`（内层 `response.completed` 表示结束） |
| 前台函数调用 | `session.item.create`（`function_call_output` + `call_id`） | `session.event` |

> **注意**：请求事件名为 `session.instruction.append`（单数），回执为 `session.instructions.appended`（复数），按字符串匹配时容易写错。同一 `call_id` 的函数只执行一次。

### SDK

WebSocket 方式提供 C# 与 Ruby SDK（均需 1.2.0 版本），封装了 `connect`/`append_audio`/`finish` 等方法及字幕、音频、委派、用量回调，参见 [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) 与 [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md)。

输入音频准备：

```bash
ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le input.pcm
```

示例按 1280 字节/帧、40 ms 间隔发送（对应 16 kHz PCM16 单声道）。

## 限制与注意事项

- **地域与域名**：仅华北2（北京）、业务空间专属域名，API Key 必须属于该业务空间。
- **音频格式固定**：上行 16 kHz / 16 bit / 单声道 PCM16LE，下行 24 kHz；`output_audio.delta` 为裸 PCM，无 WAV 头，解码后字节数必为偶数。
- **时序约束**：收到 `session.updated` 前不要发送音频；WebRTC/AOQ 还需等媒体连接就绪。`session.created.model_inference` 表示服务具备推理能力，但需配置生效后才开始交互。
- **连接不可复用**：收到 `session.closed` 后停止发送事件，继续对话须新建连接并重新 `session.update`。
- **事件去重**：多通道接收时按 `event_id` 去重；回执用 `client_event_id` 关联请求的 `event_id`。
- **时间戳校验**：`session.thinking.append` 的 `start_ms`/`end_ms` 需成对提供、为有限非负数且 `end_ms >= start_ms`。
- **用量获取**：`abort`/`AbortAsync` 立即断开，可能拿不到最终用量；正常 `finish` 从 `session.closed` 读取。
- **示例代码非生产就绪**：SDK 示例固定等待 30 秒后关闭，实际应在本轮回复接收完毕后关闭；WebRTC 示例代理仅监听本机并校验 `Origin`。

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)



# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼平台的实时语音对话 API，通过控制 WebSocket 建立会话，支持纯 WebSocket、WebRTC 和 AOQ 三种音频传输方式。前台模型负责与用户进行双工语音交互，同时可将复杂任务委派给应用（Client 模式）或后台 Responses 模型处理。本页汇总接入地址、关键参数、事件协议和 SDK 用法，供开发者快速查阅。

## 支持的模型与功能

### 前台语音模型

通过 `session.update` 中的 `session.model` 选择前台模型：

| 模型 ID | 说明 |
| --- | --- |
| `qwen-audio-4.0-realtime-preview` | 支持双工对话（`turn_detection.type` 设为 `duplex`） |
| `qwen-audio-3.1-realtime-flash` | 轻量级实时语音模型 |

连接 URL 中的 `model=qwen-audio-3.1-live` 用于选择服务入口，与前台模型 ID 不同。详见 [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。

### 音色

默认音色为 `yunshu`（云舒）。可选音色包括：`xiaoman`（小满）、`wanfeng`（晚风）、`qingyou`（青柚）、`poxiao`（破晓）、`maiya`（麦芽）、`wulong`（乌龙）、`xuesong`（雪松）。

### 任务委派

- **Client 模式**（`delegation.type = "client"`）：前台模型派发任务后，应用接收 `session.delegation.created`，执行任务并通过 `session.commentary.append` 回传结果。
- **Responses 模式**（`delegation.type = "responses"`）：百炼调用配置的后台模型（如 `qwen4-max`），应用从 `response.event` 读取后台事件。

两种模式的完整操作步骤见 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md)。

## 接入方式

所有接入方式共用同一个控制 WebSocket 连接，区别在于音频的传输通道。

### 请求地址与鉴权

```
wss://<WorkspaceId>.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live
```

- 仅支持华北2（北京）地域的业务空间专属域名。
- 请求头 `Authorization: Bearer <API Key>`，API Key 需从对应业务空间获取。

### 纯 WebSocket

省略 `session.transport` 或将其 `type` 设为 `websocket`。音频以 Base64 编码的 PCM 通过 `session.input_audio.append` / `session.output_audio.delta` 收发。

- 上行音频：16 kHz、16 位、单声道 PCM16LE
- 下行音频：24 kHz、16 位、单声道 PCM16LE（无 WAV 文件头）

### WebRTC

将 `session.transport.type` 设为 `rtc`，通过控制 WebSocket 交换 SDP。Offer SDP 必须包含 `m=video` 和 `m=application` 两个媒体段（即使只收发语音）。浏览器端需通过应用服务端代理连接百炼，长期 API Key 存放在服务端。建连流程和示例代码见 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

### AOQ

将 `session.transport.type` 设为 `aoq`，从 `session.updated` 获取临时凭证后，使用 AOQ Client SDK 连接 Relay 收发音频。设置 `ws_audio=true` 可额外通过 WebSocket 接收一份下行音频。

> **注意**：AOQ 模式下不可通过 WebSocket 发送 `session.input_audio.append`，否则服务返回 `audio_requires_aoq_media` 错误。临时凭证须在收到 `session.updated` 后 5 分钟内使用，且每次新会话都需重新获取。

详细步骤见 [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)。

## 关键参数（session.update）

| 参数路径 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `session.model` | string | 是 | 前台语音模型 ID |
| `session.instructions` | string | 否 | 自定义提示词，覆盖内置提示词 |
| `session.modalities` | array | 否 | 输出模态，默认 `["audio", "text"]` |
| `session.voice` | string | 否 | 音色 ID，默认 `yunshu` |
| `session.turn_detection.type` | string | 否 | 双工对话设为 `duplex` |
| `session.input_audio_format` | string | 否 | 输入格式，WebSocket 下默认 `pcm`（16 kHz） |
| `session.output_audio_format` | string | 否 | 输出格式，WebSocket 下默认 `pcm`（24 kHz） |
| `session.tools` | array | 否 | 前台函数定义（JSON Schema） |
| `session.delegation.type` | string | 是 | `client` 或 `responses` |
| `session.delegation.responses.model` | string | 条件 | Responses 模式下的后台模型 ID |
| `session.transport.type` | string | 否 | `websocket`（默认）/ `rtc` / `aoq` |
| `session.transport.sdp` | string | 条件 | WebRTC 时传入 Offer SDP |
| `session.transport.aoq.ws_audio` | boolean | 否 | AOQ 时是否附加 WebSocket 下行音频，默认 `false` |

完整字段定义见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)。

## 核心事件速查

### 会话生命周期

| 阶段 | 客户端事件 | 服务端事件 |
| --- | --- | --- |
| 建连 | — | `session.created` |
| 配置 | `session.update` | `session.updated` |
| 用量上报 | — | `session.usage.updated`（每 5 秒） |
| 结束 | `session.close` | `session.closed` |
| 错误 | — | `error` |

### 音频与文本

| 操作 | 客户端事件 | 服务端事件 |
| --- | --- | --- |
| 发送音频帧 | `session.input_audio.append` | — |
| 接收音频 | — | `session.output_audio.delta` |
| 静音/恢复 | `session.input_audio.mute` / `.unmute` | `.muted` / `.unmuted` |
| 用户转写 | — | `session.input_transcript.delta` |
| 模型字幕 | — | `session.output_transcript.delta` |
| 发送文字 | `session.item.create`（`item.type=message`） | 按配置返回音频和字幕 |

### 任务委派

| 操作 | 事件 | 关键字段 |
| --- | --- | --- |
| 收到任务 | `session.delegation.created` | `delegation_id` |
| 更新进度 | `session.thinking.append` → `.appended` | `delegation_id`, `content` |
| 补充信息 | `session.instruction.append` → `session.instructions.appended` | `delegation_id` |
| 回传结果 | `session.commentary.append` → `.appended` | `delegation_id` |
| 前台函数调用 | `session.event` → `session.item.create`（`function_call_output`） | `call_id` |

> **注意**：请求事件名为 `session.instruction.append`（单数），回执事件名为 `session.instructions.appended`（复数），两者拼写不同，开发时需注意区分。

完整服务端事件字段见 [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。

## SDK

平台提供 Ruby 和 C# 两种 WebSocket SDK（均需 1.2.0 版本），封装了连接管理、音频收发和事件回调。

### 基本流程（以 Ruby 为例）

```ruby
live = DashScope::Qwen::Live.new(
  url: 'wss://<WorkspaceId>.cn-beijing.maas.aliyuncs.com/api-ws/v1/live',
  model: 'qwen-audio-3.1-live',
  front_model: 'qwen-audio-4.0-realtime-preview',
  turn_detection_mode: :duplex,
  voice: 'yunshu',
  delegation: :client
)
live.connect
# 等待 session.updated 后再发送音频
live.append_audio(pcm_frame)   # 1280 字节 = 40ms @16kHz
live.finish                     # 发送 session.close 并等待确认
```

C# SDK 用法类似，通过 `QwenLiveConversation` 类异步操作。两者的方法对照：

| 功能 | Ruby | C# |
| --- | --- | --- |
| 建连 | `connect` | `ConnectAsync` |
| 发送音频 | `append_audio` | `AppendAudioAsync` |
| 静音/恢复 | `mute_input` / `unmute_input` | `MuteInputAsync` / `UnmuteInputAsync` |
| 发送文字 | `send_user_text` | `SendUserTextAsync` |
| 回传函数结果 | `send_function_call_output` | `SendFunctionCallOutputAsync` |
| 正常关闭 | `finish` | `FinishAsync` |
| 立即断开 | `abort` | `AbortAsync` |

SDK 详细文档见 [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) 和 [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md)。

## 限制与注意事项

1. **地域限制**：仅支持华北2（北京）业务空间专属域名，不支持公共域名。
2. **音频格式固定**：WebSocket 上行 16 kHz / 下行 24 kHz，均为 16 位单声道 PCM16LE，不可自定义采样率。
3. **会话不可复用**：收到 `session.closed` 后须建立新连接并重新配置会话。
4. **事件去重**：WebRTC 和 AOQ 模式下，同一 `event_id` 的事件可能同时从控制 WebSocket 和媒体通道到达，应用需按 `event_id` 去重，只处理一次。
5. **函数调用幂等**：对同一 `call_id` 的前台函数调用只执行一次。
6. **AOQ 凭证时效**：临时凭证有效期 5 分钟，过期需重新建立会话获取。凭证不可记录到日志。
7. **WebRTC SDP 要求**：即使纯语音场景，Offer 也必须包含 video 和 application 媒体段。
8. **用量获取**：正常关闭时从 `session.closed` 获取最终用量；`abort` 立即断开时最终用量可能尚未返回。

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)



# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼平台提供的实时语音对话 API，支持全双工语音交互、任务委派和函数调用。开发者通过 WebSocket 控制连接管理会话生命周期，音频可通过 WebSocket 本身、WebRTC 或 AOQ 三种方式传输。本文汇总接入方式、核心参数、事件协议及 SDK 使用方法，供快速查阅。

## 支持的模型与功能

### 前台语音模型

| 模型 ID | 说明 |
|---|---|
| `qwen-audio-4.0-realtime-preview` | 支持双工对话（`turn_detection.type` 设为 `duplex`） |
| `qwen-audio-3.1-realtime-flash` | 轻量级实时语音模型 |

连接 URL 中的 `model=qwen-audio-3.1-live` 用于选择服务入口，实际前台模型在 `session.update` 的 `session.model` 中指定。详见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)。

### 后台任务模型

Responses 模式下，通过 `delegation.responses.model` 指定后台模型（如 `qwen4-max`），由百炼代为调用。Client 模式下由应用自行处理任务。

### 音色

默认音色为 `yunshu`（云舒），推荐使用 `zhixia`（知夏）。完整列表：`zhixia`、`yunshu`、`xiaoman`、`wanfeng`、`qingyou`、`poxiao`、`maiya`、`wulong`、`xuesong`。

## 接入方式

所有接入方式共用同一 WebSocket 地址和鉴权机制。根据 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) 的说明，有三种传输选择：

### 1. 纯 WebSocket

省略 `session.transport` 或设 `type` 为 `websocket`。音频以 Base64 编码 PCM 通过事件收发，适合服务端集成。

### 2. WebSocket + WebRTC

控制 WebSocket 负责会话配置和 SDP 协商，音频通过 WebRTC 媒体轨道传输。将 `session.transport.type` 设为 `rtc`，提交 Offer SDP 后从 `session.updated` 读取 Answer SDP。适合浏览器场景。

> **注意**：即使只收发语音，Offer SDP 也必须包含 `m=video` 和 `m=application` 两个媒体段（添加视频收发器和 DataChannel）。纯语音无需采集摄像头。详见 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

### 3. WebSocket + AOQ

使用 AOQ Client SDK 连接 Relay 收发音频。将 `session.transport.type` 设为 `aoq`，从 `session.updated` 获取临时凭证（`sid`、`aoqTokenForClient`、`clientRelayCertFingerprint`、`clientRelayEndpoints`）。适合终端原生应用。

> **注意**：AOQ 临时凭证须在收到 `session.updated` 后 **5 分钟内**使用，且每次新会话需重新获取。请勿将凭证记录到日志。详见 [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)。

## 关键参数

### 连接地址与鉴权

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live
```

- **地域**：仅支持华北2（北京），使用业务空间专属域名。
- **请求头**：`Authorization: Bearer <API Key>`，API Key 从对应业务空间获取。

### session.update 核心字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `session.model` | string | 是 | 前台模型 ID |
| `session.instructions` | string | 否 | 自定义提示词，覆盖内置提示词 |
| `session.modalities` | array | 否 | 输出模态，默认 `["audio", "text"]` |
| `session.voice` | string | 否 | 音色 ID，默认 `yunshu` |
| `session.turn_detection.type` | string | 否 | 双工对话设为 `duplex` |
| `session.input_audio_format` | string | 否 | 输入格式，WebSocket 时为 `pcm`（16 kHz/16bit/mono） |
| `session.output_audio_format` | string | 否 | 输出格式，WebSocket 时为 `pcm`（24 kHz/16bit/mono） |
| `session.tools` | array | 否 | 前台可调用的函数定义 |
| `session.delegation.type` | string | 是 | `client`（应用执行）或 `responses`（百炼执行） |
| `session.delegation.responses` | object | 条件 | Responses 模式必填，含 `model`、`instructions`、`tools` |
| `session.transport` | object | 否 | 传输方式配置，省略则用 WebSocket |

### 音频规格

| 方向 | 采样率 | 位深 | 声道 | 编码 |
|---|---|---|---|---|
| 上行（输入） | 16 kHz | 16 bit LE | 单声道 | Base64 PCM（WebSocket）/ 原始轨道（WebRTC/AOQ） |
| 下行（输出） | 24 kHz | 16 bit LE | 单声道 | Base64 PCM（WebSocket）/ 原始轨道（WebRTC/AOQ） |

## 事件协议概览

### 会话生命周期

| 阶段 | 客户端事件 | 服务端事件 |
|---|---|---|
| 建立连接 | — | `session.created` |
| 配置会话 | `session.update` | `session.updated` |
| 结束会话 | `session.close` | `session.closed` |
| 错误 | — | `error` |

### 音频与文本

| 操作 | 客户端事件 | 服务端事件 |
|---|---|---|
| 发送音频帧 | `session.input_audio.append` | — |
| 接收音频 | — | `session.output_audio.delta` |
| 静音/恢复 | `session.input_audio.mute` / `.unmute` | `.muted` / `.unmuted` |
| 用户转写 | — | `session.input_transcript.delta` |
| 模型字幕 | — | `session.output_transcript.delta` |
| 发送文字 | `session.item.create`（`item.type=message`） | 按配置返回音频和字幕 |

### 任务委派与函数调用

| 操作 | 事件 | 关键字段 |
|---|---|---|
| 接收派发任务 | `session.delegation.created` | `delegation_id` |
| 更新进度 | `session.thinking.append` → `.appended` | `delegation_id`, `content` |
| 请求补充信息 | `session.instruction.append` → `session.instructions.appended` | `delegation_id` |
| 回传 Client 结果 | `session.commentary.append` → `.appended` | `delegation_id` |
| 前台函数调用 | `session.event` → `session.item.create`（`function_call_output`） | `call_id` |
| 显式触发后台生成 | `response.item.create` + `response.create` → `response.event` | 内层 `response.completed` 表示结束 |

> **注意**：请求事件名为 `session.instruction.append`（单数），回执名为 `session.instructions.appended`（复数），开发时注意区分。

## SDK 使用

百炼提供 C# 和 Ruby 两种 WebSocket SDK（均需 1.2.0 版本），封装了连接、音频收发和事件回调。

### C# 示例

```csharp
await using var live = new QwenLiveConversation(new QwenLiveConversationOptions
{
    Url = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live",
    Model = "qwen-audio-3.1-live",
    FrontModel = "qwen-audio-4.0-realtime-preview",
    TurnDetectionMode = QwenLiveTurnMode.Duplex,
    Voice = "zhixia",
    Delegation = QwenLiveDelegationMode.Client
});
live.AssistantTextDelta += (_, e) => Console.Write(e.Text);
live.AssistantAudioChunk += (_, e) => output.Write(e.Pcm);
await live.ConnectAsync();
// 等待 session.updated 后再发送音频
await live.AppendAudioAsync(audioFrame);
await live.FinishAsync();
```

### Ruby 示例

```ruby
live = DashScope::Qwen::Live.new(
  url: 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live',
  model: 'qwen-audio-3.1-live',
  front_model: 'qwen-audio-4.0-realtime-preview',
  turn_detection_mode: :duplex,
  voice: 'zhixia',
  delegation: :client
)
live.on_assistant_text_delta = ->(text, _, _) { print text }
live.connect
# 等待 session.updated 后再发送音频
live.append_audio(frame)
live.finish
```

两种 SDK 的核心方法对照：

| 功能 | C# | Ruby |
|---|---|---|
| 建立连接 | `ConnectAsync` | `connect` |
| 发送音频 | `AppendAudioAsync` | `append_audio` |
| 静音/恢复 | `MuteInputAsync` / `UnmuteInputAsync` | `mute_input` / `unmute_input` |
| 发送文本 | `SendUserTextAsync` | `send_user_text` |
| 回传函数结果 | `SendFunctionCallOutputAsync` | `send_function_call_output` |
| 正常关闭 | `FinishAsync` | `finish` |
| 强制断开 | `AbortAsync` | `abort` |

## 限制与注意事项

1. **地域限制**：当前仅支持华北2（北京）业务空间专属域名，不支持公共域名。
2. **事件去重**：使用 WebRTC 或 AOQ 时，服务端事件可能同时从控制 WebSocket 和媒体通道到达。相同 `event_id` 的事件只处理一次。
3. **AOQ 上行限制**：AOQ 模式下不可通过 WebSocket 发送 `session.input_audio.append`，否则返回 `audio_requires_aoq_media` 错误。如需 WebSocket 下行音频副本，设置 `aoq.ws_audio=true`。
4. **会话重建**：收到 `session.closed` 后须停止发送事件。继续对话需建立新连接并重新配置会话。
5. **用量监控**：服务端每 5 秒上报 `session.usage.updated`；正常关闭时 `session.closed` 包含最终用量。强制断开（`abort`）可能丢失最终用量。
6. **浏览器安全**：WebRTC 接入时，长期 API Key 必须存放在应用服务端，浏览器通过代理连接百炼。页面须通过 HTTPS 或 localhost 提供。

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)



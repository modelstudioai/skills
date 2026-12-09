# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼平台提供的实时语音对话 API，支持全双工语音交互、任务委派和函数调用。开发者可通过 WebSocket、WebRTC 或 AOQ 三种传输方式接入，实现低延迟的语音输入/输出、实时转写字幕以及前台/后台模型协作。本页汇总接入方式、核心参数、事件协议及 SDK 用法，供快速查阅。

---

## 支持的模型与功能

### 前台语音模型

通过 `session.update` 中的 `session.model` 选择前台模型：

| 模型 ID | 说明 |
|---|---|
| `qwen-audio-4.0-realtime-preview` | 支持双工对话（`turn_detection.type` 设为 `duplex`） |
| `qwen-audio-3.1-realtime-flash` | 轻量级实时语音模型 |

连接 URL 中的 `model=qwen-audio-3.1-live` 为服务入口标识，不等同于前台模型选择。详见 [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。

### 后台 Responses 模型

当 `delegation.type` 设为 `responses` 时，需指定后台模型（如 `qwen4-max`），由百炼服务端自动调用。

### 音色列表

| 音色名称 | 音色 ID |
|---|---|
| 云舒 | `yunshu`（默认） |
| 小满 | `xiaoman` |
| 晚风 | `wanfeng` |
| 青柚 | `qingyou` |
| 破晓 | `poxiao` |
| 麦芽 | `maiya` |
| 乌龙 | `wulong` |
| 雪松 | `xuesong` |

### 核心能力

- **全双工语音对话**：模型回复期间持续接收用户语音，支持自然打断
- **实时转写与字幕**：通过 `session.input_transcript.delta` / `session.output_transcript.delta` 获取带时间戳的文本增量
- **任务委派**：Client 模式由应用执行任务并回传结果；Responses 模式由百炼调用后台模型
- **前台函数调用**：通过 `tools` 声明函数，收到 `session.event` 后执行并通过 `session.item.create` 回传结果
- **文字消息输入**：通过 `session.item.create`（`item.type = message`）发送文本

---

## 接入方式

所有接入方式共用同一控制 WebSocket 地址和鉴权机制。详细协议对比见 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md)。

### 请求地址与鉴权

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live
```

- **地域**：仅支持华北2（北京），使用业务空间专属域名
- **鉴权**：请求头 `Authorization: Bearer <API Key>`，API Key 从对应业务空间获取

### 三种传输方式

| 传输方式 | `session.transport.type` | 音频通道 | 适用场景 |
|---|---|---|---|
| **纯 WebSocket** | 省略或 `websocket` | 控制 WebSocket（Base64 PCM） | 服务端集成、简单客户端 |
| **WebRTC** | `rtc` | WebRTC 媒体轨道 | 浏览器端，需 SDP 协商 |
| **AOQ** | `aoq` | AOQ Client SDK → Relay | 终端原生应用，低延迟音频 |

#### 纯 WebSocket

省略 `session.transport`，收到 `session.updated` 后即可通过 `session.input_audio.append` 上传音频帧。

#### WebRTC

通过控制 WebSocket 提交 Offer SDP，从 `session.updated` 读取 Answer SDP。Offer 必须包含 `m=video` 和 `m=application` 媒体段（即使纯语音场景）。浏览器需通过应用服务端代理连接百炼，API Key 保留在服务端。详见 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

#### AOQ

设置 `transport.type` 为 `aoq`，从 `session.updated` 获取临时凭证（`sid`、`aoqTokenForClient`、`clientRelayCertFingerprint`、`clientRelayEndpoints`），传给 AOQ Client SDK 建立媒体连接。凭证有效期 **5 分钟**。可选设置 `ws_audio=true` 通过 WebSocket 额外接收一份下行音频。详见 [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)。

> **注意**：使用 WebRTC 或 AOQ 时，服务端事件可能同时从控制 WebSocket 和媒体通道到达。两路收到相同 `event_id` 的事件只处理一次，避免重复渲染字幕或播放音频。

---

## 关键参数（session.update）

以下为 `session.update` 事件中 `session` 对象的核心字段，完整定义见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `model` | string | ✅ | 前台语音模型 ID |
| `instructions` | string | — | 系统提示词，省略则使用内置提示词 |
| `modalities` | array | — | 输出模态，默认 `["text", "audio"]` |
| `voice` | string | — | 音色 ID，默认 `yunshu` |
| `turn_detection.type` | string | — | `duplex`（双工）或 `server_vad` |
| `input_audio_format` | string | — | 输入格式，WebSocket 时为 `pcm`（16kHz/16bit/mono） |
| `output_audio_format` | string | — | 输出格式，WebSocket 时为 `pcm`（24kHz/16bit/mono） |
| `tools` | array | — | 前台函数声明（JSON Schema） |
| `delegation.type` | string | ✅ | `client` 或 `responses` |
| `delegation.responses.model` | string | 条件 | Responses 模式必填，后台模型 ID |
| `transport.type` | string | — | `websocket` / `rtc` / `aoq` |
| `transport.sdp` | string | 条件 | WebRTC 时必填，Offer SDP |
| `transport.aoq.ws_audio` | boolean | — | AOQ 时是否附加 WebSocket 下行音频，默认 `false` |

### 轮次检测（server_vad 模式）

| 参数 | 说明 |
|---|---|
| `threshold` | VAD 阈值 |
| `prefix_padding_ms` | 语音开始前保留的前置音频时长（ms） |
| `silence_duration_ms` | 判定语音结束的静音时长（ms） |
| `create_response` | 语音结束后是否自动生成回复 |
| `interrupt_response` | 用户开口时是否打断正在生成的回复 |

---

## 事件协议概览

### 会话生命周期

```
连接建立 → session.created
         → 客户端发送 session.update
         → session.updated（配置生效）
         → 收发音频 / 处理任务
         → 客户端发送 session.close
         → session.closed（释放资源）
```

### 核心客户端事件

| 事件 | 用途 |
|---|---|
| `session.update` | 配置会话参数 |
| `session.input_audio.append` | 上传一帧 Base64 PCM 音频（仅 WebSocket） |
| `session.input_audio.mute` / `unmute` | 静音 / 恢复上行音频 |
| `session.item.create` | 发送文字消息或回传函数调用结果 |
| `session.thinking.append` | 更新委派任务进度 |
| `session.instruction.append` | 请用户补充信息 |
| `session.commentary.append` | 回传 Client 任务结果 |
| `response.item.create` / `response.create` | 显式启动后台生成 |
| `session.close` | 结束会话 |

### 核心服务端事件

| 事件 | 用途 |
|---|---|
| `session.created` / `session.updated` | 会话创建 / 配置确认 |
| `session.output_audio.delta` | 前台语音音频分片（Base64 24kHz PCM） |
| `session.input_transcript.delta` | 用户语音转写增量 |
| `session.output_transcript.delta` | 模型回复字幕增量 |
| `session.delegation.created` | 任务派发（含 `delegation_id`） |
| `session.event` | 前台函数调用请求（含 `call_id`） |
| `response.event` | 后台 Responses 事件流 |
| `session.usage.updated` | 每 5 秒上报用量 |
| `session.closed` | 会话结束（含最终用量） |
| `error` | 错误信息 |

完整字段和 JSON 示例见 [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。

---

## SDK 快速接入

百炼提供 C# 和 Ruby 的 WebSocket SDK（v1.2.0），封装了连接管理、音频收发和事件回调。

### 通用流程

1. 安装 SDK 并配置 API Key
2. 准备 16kHz/16bit/mono 裸 PCM 输入文件（可用 `ffmpeg -i input.wav -ar 16000 -ac 1 -f s16le input.pcm` 转换）
3. 创建会话实例，指定 URL、前台模型、双工模式和音色
4. 调用 `connect`，等待 `session.updated`
5. 逐帧发送音频（每帧 1280 字节 = 40ms），监听字幕和音频回调
6. 调用 `finish` 正常关闭，获取最终用量

### C# 示例要点

```csharp
await using var live = new QwenLiveConversation(new QwenLiveConversationOptions
{
    Url = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live",
    Model = "qwen-audio-3.1-live",
    FrontModel = "qwen-audio-4.0-realtime-preview",
    TurnDetectionMode = QwenLiveTurnMode.Duplex,
    Voice = "yunshu",
    Delegation = QwenLiveDelegationMode.Client
});
```

关键方法：`ConnectAsync`、`AppendAudioAsync`、`SendFunctionCallOutputAsync`、`FinishAsync`。详见 [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md)。

### Ruby 示例要点

```ruby
live = DashScope::Qwen::Live.new(
  url: 'wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/live',
  model: 'qwen-audio-3.1-live',
  front_model: 'qwen-audio-4.0-realtime-preview',
  turn_detection_mode: :duplex,
  voice: 'yunshu',
  delegation: :client
)
```

关键方法：`connect`、`append_audio`、`send_function_call_output`、`finish`。详见 [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md)。

---

## 限制与注意事项

1. **地域限制**：仅支持华北2（北京）业务空间专属域名，不支持公共 endpoint。
2. **音频格式固定**：上行 16kHz/16bit/mono PCM16LE，下行 24kHz/16bit/mono PCM16LE，无 WAV 头。
3. **AOQ 凭证时效**：`session.updated` 返回的临时凭证须在 **5 分钟内**使用，每次新会话需重新获取，禁止记录到日志。
4. **AOQ 上行限制**：AOQ 模式下通过 WebSocket 发送 `session.input_audio.append` 会返回 `audio_requires_aoq_media` 错误，上行音频必须走 AOQ 媒体连接。
5. **WebRTC Offer 要求**：即使纯语音场景，Offer SDP 也必须包含 `m=video` 和 `m=application` 媒体段。
6. **事件去重**：WebRTC / AOQ 模式下，同一 `event_id` 可能从控制 WebSocket 和媒体通道同时到达，应用须去重。
7. **函数调用幂等**：对同一 `call_id` 只执行一次函数并回传结果。
8. **会话不可复用**：收到 `session.closed` 后须建立新连接，不能在原连接上继续发送事件。
9. **SDK 版本**：C# 和 Ruby SDK 均需 v1.2.0 及以上。

> **注意**：URL 查询参数 `model=qwen-audio-3.1-live` 是服务入口标识，实际前台对话模型由 `session.update` 中的 `session.model` 决定（如 `qwen-audio-4.0-realtime-preview`）。两者不要混淆。

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)



# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼平台的实时语音对话 API，通过控制 WebSocket 建立会话，支持纯 WebSocket、WebRTC 和 AOQ 三种音频传输方式。前台模型负责与用户进行双工语音交互，同时可将复杂任务委派给应用（Client 模式）或后台 Responses 模型处理。本页汇总接入地址、会话参数、事件协议和 SDK 用法，供开发者快速查阅。

## 支持的模型与功能

### 前台语音模型

连接 URL 中的 `model=qwen-audio-3.1-live` 用于选择服务入口。实际与用户对话的前台模型通过 `session.update` 的 `session.model` 指定：

| 前台模型 ID | 说明 |
| --- | --- |
| `qwen-audio-4.0-realtime-preview` | 支持双工对话（`turn_detection.type` 设为 `duplex`） |
| `qwen-audio-3.1-realtime-flash` | 轻量级实时语音模型 |

详见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) 中 `session.update` 的 `model` 字段。

### 系统音色

默认音色为 `yunshu`，可选值：

| 音色名称 | ID |
| --- | --- |
| 云舒 | `yunshu` |
| 小满 | `xiaoman` |
| 晚风 | `wanfeng` |
| 青柚 | `qingyou` |
| 破晓 | `poxiao` |
| 麦芽 | `maiya` |
| 乌龙 | `wulong` |
| 雪松 | `xuesong` |

### 任务委派模式

- **Client 模式**（`delegation.type = "client"`）：前台模型派发任务后，应用接收 `session.delegation.created`，执行任务并通过 `session.commentary.append` 回传结果。
- **Responses 模式**（`delegation.type = "responses"`）：百炼调用配置的后台模型（如 `qwen4-max`），应用从 `response.event` 读取后台事件。

两种模式的完整操作流程见 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md)。

## 接入方式与关键参数

### WebSocket 连接地址与鉴权

仅支持业务空间专属域名，地域为华北2（北京）：

```
wss://<WorkspaceId>.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live
```

请求头 `Authorization: Bearer <API Key>`，API Key 需从对应业务空间获取。详见 [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。

### 三种传输方式对比

| 传输方式 | `session.transport.type` | 音频收发通道 | 适用场景 |
| --- | --- | --- | --- |
| 纯 WebSocket | 省略或 `websocket` | 控制 WebSocket（Base64 PCM） | 服务端集成、SDK 调用 |
| WebRTC | `rtc` | WebRTC 媒体轨道 | 浏览器端低延迟语音 |
| AOQ | `aoq` | AOQ Client SDK ↔ Relay | 终端原生应用 |

三种方式共用同一控制 WebSocket 进行会话配置和事件交换。WebRTC 和 AOQ 在 `session.updated` 返回后还需等待各自媒体连接就绪。

### 音频格式

| 方向 | 采样率 | 位深 | 声道 | 编码 |
| --- | --- | --- | --- | --- |
| 上行（输入） | 16 kHz | 16 位 | 单声道 | PCM16LE，Base64 编码 |
| 下行（输出） | 24 kHz | 16 位 | 单声道 | PCM16LE，Base64 编码 |

> **注意**：上行和下行采样率不同（16 kHz vs 24 kHz），播放下行音频时需使用 24 kHz 采样率，否则会出现变速。

### session.update 核心字段

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `session.model` | string | 是 | 前台语音模型 ID |
| `session.instructions` | string | 否 | 自定义提示词，覆盖内置提示词 |
| `session.modalities` | array | 否 | 输出模态，默认 `["audio", "text"]` |
| `session.voice` | string | 否 | 音色 ID，默认 `yunshu` |
| `session.turn_detection.type` | string | 否 | 双工对话设为 `duplex` |
| `session.delegation.type` | string | 是 | `client` 或 `responses` |
| `session.delegation.responses.model` | string | 条件 | Responses 模式必填，后台模型 ID |
| `session.tools` | array | 否 | 前台函数定义（JSON Schema） |
| `session.transport.type` | string | 否 | `websocket` / `rtc` / `aoq` |
| `session.transport.sdp` | string | 条件 | WebRTC 时传入 Offer SDP |
| `session.transport.aoq.ws_audio` | boolean | 否 | AOQ 模式下是否通过 WebSocket 附加下行音频，默认 `false` |

## 使用方式

### 纯 WebSocket 流程

1. 建立 WebSocket 连接，收到 `session.created`。
2. 发送 `session.update` 配置会话，等待 `session.updated`。
3. 通过 `session.input_audio.append` 逐帧上传 Base64 编码的 PCM 音频。
4. 从 `session.output_audio.delta` 解码下行音频，从 `session.input_transcript.delta` / `session.output_transcript.delta` 读取转写和字幕。
5. 发送 `session.close`，收到 `session.closed` 后释放资源。

### WebRTC 流程

1. 浏览器通过应用服务端代理连接百炼控制 WebSocket（API Key 存于服务端）。
2. 创建 `RTCPeerConnection`，添加音频收发器（`sendrecv`）、视频收发器（`recvonly`）和 DataChannel（命名 `oai-events`）。
3. 生成 Offer SDP（等 ICE 收集完成），通过 `session.update` 提交，`transport.type` 设为 `rtc`。
4. 从 `session.updated` 读取 Answer SDP，调用 `setRemoteDescription` 应用。
5. 媒体连接就绪后挂载麦克风轨道，播放远端音轨。

> **注意**：即使纯语音场景，Offer SDP 也必须包含 `m=video` 和 `m=application` 两个媒体段，否则协商会失败。详见 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

### AOQ 流程

1. 通过控制 WebSocket 发送 `session.update`，`transport.type` 设为 `aoq`。
2. 从 `session.updated` 提取 `sid`、`aoqTokenForClient`、`clientRelayCertFingerprint`、`clientRelayEndpoints` 和 `extraInfo.workspaceIdHash`。
3. **5 分钟内**使用临时凭证通过 AOQ Client SDK 连接 Relay。
4. 连接成功后启动音频采集和播放，会话期间保持控制 WebSocket。

详见 [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)。

### SDK 支持

平台提供 C# 和 Ruby 两种 WebSocket SDK（均需 1.2.0 版本），封装了连接管理、音频收发和事件回调：

| SDK | 核心类 / 模块 | 安装参考 |
| --- | --- | --- |
| C# | `QwenLiveConversation` | [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) |
| Ruby | `DashScope::Qwen::Live` | [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) |

两者均提供 `connect` → `append_audio` → 事件回调 → `finish` 的标准流程，以及 `mute_input`、`send_user_text`、`send_function_call_output`、`send_thinking` 等方法。

## 核心事件速查

### 客户端 → 服务端

| 事件 | 用途 |
| --- | --- |
| `session.update` | 配置会话参数 |
| `session.input_audio.append` | 上传一帧音频（仅 WebSocket 模式） |
| `session.input_audio.mute` / `unmute` | 静音 / 恢复上行 |
| `session.item.create` | 发送用户文本或回传函数结果 |
| `session.thinking.append` | 更新委派任务进度 |
| `session.instruction.append` | 请用户补充信息 |
| `session.commentary.append` | 回传 Client 任务结果 |
| `response.item.create` / `response.create` | 显式启动后台生成 |
| `session.close` | 结束会话 |

### 服务端 → 客户端

| 事件 | 用途 |
| --- | --- |
| `session.created` | 连接建立，返回默认会话信息 |
| `session.updated` | 配置生效确认（含 WebRTC Answer / AOQ 凭证） |
| `session.output_audio.delta` | 下行音频分片 |
| `session.input_transcript.delta` | 用户语音转写增量 |
| `session.output_transcript.delta` | 模型回复字幕增量 |
| `session.delegation.created` | 任务派发通知 |
| `session.event` | 前台函数调用请求 |
| `response.event` | Responses 模式后台事件 |
| `session.usage.updated` | 每 5 秒上报用量 |
| `session.closed` | 会话结束确认（含最终用量） |
| `error` | 请求错误 |

完整字段定义和 JSON 示例见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) 和 [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。

## 限制和注意事项

- **地域限制**：当前仅支持华北2（北京）业务空间专属域名，不支持公共域名。
- **AOQ 凭证时效**：`session.updated` 返回的临时凭证须在 5 分钟内使用，每次新会话需重新获取，禁止记录到日志。
- **AOQ 模式音频通道**：AOQ 模式下不可通过 WebSocket 发送 `session.input_audio.append`，否则返回 `audio_requires_aoq_media` 错误。上行音频必须走 AOQ 媒体连接。
- **事件去重**：WebRTC 和 AOQ 模式下，服务端事件可能同时从控制 WebSocket 和媒体通道（DataChannel / 数据轨）到达。相同 `event_id` 的事件只处理一次。
- **函数调用幂等**：应用对同一 `call_id` 只执行一次函数，避免重复回传。
- **会话关闭后不可复用**：收到 `session.closed` 后须停止发送事件。继续对话需建立新连接并重新配置。
- **SDK 示例中的等待时间**：C# 和 Ruby 示例为回复预留固定 30 秒，生产环境应改为监听本轮回复结束后再关闭会话。
- **`instruction` 与 `instructions` 命名差异**：客户端请求事件名为 `session.instruction.append`（单数），服务端回执名为 `session.instructions.appended`（复数），开发时注意区分。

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



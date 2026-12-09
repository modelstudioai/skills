# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼平台提供的全双工实时语音对话 API，通过控制 WebSocket 建立会话，支持纯 WebSocket、WebRTC 和 AOQ 三种音频传输方式。开发者可实现语音输入/输出、实时转写与字幕、前台函数调用以及任务委派（Client / Responses 两种模式）。本页汇总接入方式、关键参数、事件协议和 SDK 用法，完整目录见 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md)。

## 支持的模型与功能

### 模型选择

| 层级 | 参数位置 | 可选值 |
| --- | --- | --- |
| 服务入口 | URL 查询参数 `model` | `qwen-audio-3.1-live` |
| 前台语音模型 | `session.update` 的 `session.model` | `qwen-audio-4.0-realtime-preview`、`qwen-audio-3.1-realtime-flash` |
| 后台任务模型 | `delegation.responses.model` | Responses 模型 ID，例如 `qwen4-max` |

> **注意**：URL 中的 `model=qwen-audio-3.1-live` 仅用于选择服务入口，实际对话的前台模型由 `session.model` 决定，两者不要混淆。双工对话必须使用 `qwen-audio-4.0-realtime-preview` 并将 `turn_detection.type` 设为 `duplex`。

### 核心功能

- **全双工语音对话**：模型回复期间可继续接收用户语音（duplex 模式）
- **实时转写与字幕**：`session.input_transcript.delta`（用户转写）、`session.output_transcript.delta`（模型字幕），均带毫秒级时间戳
- **文本输入**：通过 `session.item.create` 发送用户文字消息
- **前台函数调用**：在 `session.tools` 中声明函数，收到 `session.event` 后执行并通过 `session.item.create`（`function_call_output`）回传结果
- **任务委派**：`client` 模式由应用执行任务；`responses` 模式由百炼调用配置的后台模型
- **用量上报**：服务端每 5 秒推送 `session.usage.updated`，`session.closed` 包含最终用量

## 接入方式

三种方式共用同一 WebSocket 连接地址和鉴权，详见 [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。

### 请求地址与鉴权

```
wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live
```

- 仅支持业务空间专属域名，`WorkspaceId` 填华北2（北京）的业务空间 ID
- 请求头 `Authorization: Bearer <API Key>`，API Key 需从华北2（北京）对应业务空间获取

### 传输方式对比

| 方式 | `session.transport.type` | 音频通道 | 适用场景 |
| --- | --- | --- | --- |
| 纯 WebSocket | 省略或 `websocket` | 控制 WebSocket 收发 Base64 PCM | 服务端集成、快速验证 |
| WebRTC | `rtc` | WebRTC 媒体轨道 | 浏览器实时对话 |
| AOQ | `aoq` | AOQ Client SDK 连接 Relay | 终端原生应用 |

**WebRTC 要点**（详见 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)）：

- Offer SDP 必须包含 `m=video` 和 `m=application` 两个媒体段（添加视频收发器 + 创建 DataChannel），即使纯语音接入也不例外
- 通过控制 WebSocket 提交 Offer，从 `session.updated` 的 `session.transport.sdp` 读取 Answer
- 浏览器不应直连百炼：长期 API Key 保存在应用服务端，由服务端 WebSocket 代理转发 JSON 事件；页面需通过 HTTPS 或 `localhost` 提供

**AOQ 要点**（详见 [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)）：

- 从 `session.updated` 的 `transport.aoq` 中获取 `sid`、`aoqTokenForClient`、`clientRelayCertFingerprint`、`clientRelayEndpoints` 及 `extraInfo.workspaceIdHash`，传给 AOQ Client SDK
- 临时凭证须在收到 `session.updated` 后 **5 分钟内**使用；每次新会话重新获取，勿记录到日志
- `ws_audio` 默认 `false`；设为 `true` 后额外通过 WebSocket 下发一份下行音频
- AOQ 模式下不能通过 WebSocket 发送 `session.input_audio.append`，否则返回 `audio_requires_aoq_media` 错误

## 关键参数（session.update）

完整字段定义见 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md)。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `session.model` | 是 | 前台语音模型 ID |
| `session.delegation.type` | 是 | `client` 或 `responses` |
| `session.delegation.responses` | Responses 模式必填 | 含后台 `model`、`instructions`、`tools` |
| `session.instructions` | 否 | 省略时使用内置提示词；填写后覆盖内置提示词 |
| `session.modalities` | 否 | 默认 `["audio", "text"]` |
| `session.voice` | 否 | 默认 `yunshu`，推荐 `zhixia`；另支持 `xiaoman`、`wanfeng`、`qingyou`、`poxiao`、`maiya`、`wulong`、`xuesong` |
| `session.turn_detection.type` | 否 | 双工对话设为 `duplex` |
| `session.input_audio_format` / `output_audio_format` | 否 | 纯 WebSocket 用 `pcm`，输入默认 16 kHz、输出默认 24 kHz，均为单声道 PCM16LE |
| `session.tools` | 否 | 前台函数声明（JSON Schema 描述参数），默认空数组 |
| `session.transport` | 否 | 省略时走 WebSocket；`rtc` 需附 `sdp`，`aoq` 可配 `ws_audio` |

Responses 模式配置示例：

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

> **注意**：Responses 模式下省略 `delegation.responses.instructions` 时，百炼**不提供**内置后台提示词，需自行配置；这与前台模型的 `session.instructions`（省略时用内置提示词）行为不同。

## 使用方式

### 基本流程（纯 WebSocket）

1. 建立连接，收到 `session.created`
2. 发送 `session.update`，等待 `session.updated` 确认（WebRTC/AOQ 还需等媒体连接就绪）
3. 通过 `session.input_audio.append` 逐帧上传 Base64 编码的 16 kHz PCM；解码 `session.output_audio.delta` 得到 24 kHz PCM 播放
4. 累积 `input_transcript.delta` / `output_transcript.delta` 显示转写和字幕
5. 发送 `session.close`，收到 `session.closed` 后释放资源

### 事件速查

按操作分类的完整事件映射见 [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md)，服务端事件字段见 [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。

| 操作 | 客户端事件 | 服务端回执 |
| --- | --- | --- |
| 配置会话 | `session.update` | `session.updated` |
| 上传音频帧 | `session.input_audio.append` | `session.output_audio.delta` |
| 静音/恢复 | `session.input_audio.mute` / `unmute` | `session.input_audio.muted` / `unmuted` |
| 发送文本/函数结果 | `session.item.create` | 按配置返回音频和字幕 |
| 更新任务进度 | `session.thinking.append` | `session.thinking.appended` |
| 请用户补充信息 | `session.instruction.append` | `session.instructions.appended` |
| 回传 Client 任务结果 | `session.commentary.append` | `session.commentary.appended` |
| 触发后台生成 | `response.item.create` + `response.create` | `response.event`（内层 `response.completed` 表示结束） |
| 结束会话 | `session.close` | `session.closed` |

> **注意**：请求事件名为 `session.instruction.append`（单数），回执名为 `session.instructions.appended`（复数），命名不对称，解析时需区分。补充信息从后续 `session.delegation.created` 的 `supplements` 字段读取。

### SDK

官方提供 C# 和 Ruby WebSocket SDK（均需 1.2.0 版本），封装了连接、音频发送和事件回调：

- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md)：`QwenLiveConversation` 类，`ConnectAsync` / `AppendAudioAsync` / `FinishAsync` 等方法，`AssistantAudioChunk`、`DelegationCreated` 等事件
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md)：`DashScope::Qwen::Live` 类，`connect` / `append_audio` / `finish` 等方法，需配合 `pump` 驱动事件循环

两者典型用法一致：以 1280 字节（40 ms）为一帧发送音频，等待 `session.updated` 后再开始发送；正常关闭用 `finish`（可获取最终用量），`abort` 立即断开但可能丢失最终用量。

## 限制和注意事项

- **地域限制**：仅支持华北2（北京）业务空间专属域名，不支持通用域名
- **音频格式固定**：上行 16 kHz / 16 位 / 单声道 PCM16LE，下行 24 kHz / 16 位 / 单声道 PCM16LE，Base64 编码，无 WAV 文件头
- **事件去重**：WebRTC DataChannel / AOQ 数据轨与控制 WebSocket 可能同时下发相同 `event_id` 的事件，应用须按 `event_id` 去重，只处理一次
- **函数幂等**：对同一 `call_id` 的前台函数调用只执行一次
- **event_id 约束**：客户端 `event_id` 非空且最长 128 字符；服务端回执通过 `client_event_id` 关联请求
- **会话不可复用**：收到 `session.closed` 后停止发送事件，继续对话需新建连接并重新配置会话
- **AOQ 凭证时效**：临时凭证 5 分钟内有效，且不可跨会话复用
- **时间戳字段**：`session.thinking.append` 的 `start_ms` / `end_ms` 须成对提供，为有限非负数且结束不早于开始

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)



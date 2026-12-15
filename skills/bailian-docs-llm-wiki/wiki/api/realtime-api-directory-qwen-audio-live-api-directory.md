# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼平台提供的实时语音交互 API，支持通过 WebSocket、WebRTC 或 AOQ 协议实现低延迟的双工语音对话。该接口允许开发者配置前台语音模型与后台任务委派模式，实现复杂的语音助手场景，包括实时转写、字幕生成及函数调用。本文档汇总了接入方式、核心事件定义、SDK 使用指南及关键参数配置。

## 支持的模型与功能

Qwen-Audio-Live 主要包含两个层级的模型配置：连接入口模型和前台对话模型。

*   **连接入口模型**：在建立 WebSocket 连接时，URL 中的 `model` 参数固定为 `qwen-audio-3.1-live`，用于选择服务入口 [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md)。
*   **前台语音模型**：通过 `session.update` 事件中的 `session.model` 字段指定。目前支持以下模型：
    *   `qwen-audio-4.0-realtime-preview`：推荐用于双工对话（需设置 `turn_detection.type` 为 `duplex`）。
    *   `qwen-audio-3.1-realtime-flash`：适用于常规实时语音交互。
*   **后台任务模型**：当启用 `responses` 委派模式时，可配置如 `qwen4-max` 等后台模型处理复杂逻辑。

核心功能包括：
1.  **实时语音收发**：支持上行 16kHz PCM 音频输入，下行 24kHz PCM 音频输出。
2.  **实时转写与字幕**：提供用户输入转写 (`session.input_transcript.delta`) 和模型回复字幕 (`session.output_transcript.delta`)。
3.  **任务委派 (Delegation)**：支持 `client` 模式（应用自行处理任务）和 `responses` 模式（由百炼后台模型处理），实现语音与业务逻辑的解耦。
4.  **函数调用**：支持前台模型触发工具调用，应用回传结果后继续对话。

## 接入方式与传输协议

开发者可根据网络环境和客户端能力选择三种接入方式。所有方式均需先建立控制 WebSocket 连接以进行会话配置。

### 1. 仅用 WebSocket (Pure WebSocket)
*   **适用场景**：简单集成，无需额外媒体服务器。
*   **配置**：省略 `session.transport` 或将其 `type` 设为 `websocket`。
*   **音频传输**：音频数据通过 Base64 编码嵌入 JSON 事件中发送。上行使用 `session.input_audio.append`，下行接收 `session.output_audio.delta` [Qwen-Audio-Live API 参考](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md)。

### 2. WebSocket + WebRTC
*   **适用场景**：浏览器端应用，利用 WebRTC 的低延迟和抗弱网特性。
*   **配置**：`session.transport.type` 设为 `rtc`。
*   **流程**：
    1.  客户端生成 Offer SDP，通过控制 WebSocket 发送 `session.update`。
    2.  服务端返回 Answer SDP（在 `session.updated` 事件中）。
    3.  建立 WebRTC 媒体轨道，音频通过 RTP 传输，控制信令仍走 WebSocket。
*   **注意**：即使只传输音频，Offer SDP 也必须包含 `m=video` 和 `m=application` 段 [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)。

### 3. WebSocket + AOQ
*   **适用场景**：移动端或需要专用中继服务的场景。
*   **配置**：`session.transport.type` 设为 `aoq`。
*   **流程**：
    1.  通过控制 WebSocket 获取临时凭证（`sid`, `aoqTokenForClient` 等）。
    2.  使用 AOQ Client SDK 连接 Relay 服务器。
    3.  音频通过 AOQ 通道传输。可选设置 `ws_audio=true` 以便同时通过 WebSocket 接收一份下行音频副本。
*   **限制**：AOQ 临时凭证有效期为 5 分钟，需在收到 `session.updated` 后尽快建立连接 [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)。

> **注意**：不同文档中关于“纯 WebSocket”模式的描述略有差异。[API 参考](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md)指出省略 `session.transport` 即为 WebSocket 模式，而部分旧版示例可能显式要求填写 `type: websocket`。建议优先遵循最新 API 参考中的“省略即默认”规则，或在不确定时显式指定以确保兼容性。

## 关键参数与会话配置

会话配置主要通过 `session.update` 事件完成。以下是核心字段说明：

| 参数路径 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `session.model` | string | 是 | 前台语音模型 ID，如 `qwen-audio-4.0-realtime-preview`。 |
| `session.voice` | string | 否 | 系统音色 ID。默认 `yunshu`，推荐 `zhixia`。其他选项包括 `xiaoman`, `wanfeng` 等。 |
| `session.turn_detection.type` | string | 否 | 轮次检测类型。双工对话设为 `duplex`；传统 VAD 设为 `server_vad`。 |
| `session.delegation.type` | string | 是 | 任务执行模式。`client` 表示应用处理任务；`responses` 表示后台模型处理。 |
| `session.delegation.responses.model` | string | 条件 | 当 `delegation.type` 为 `responses` 时必填，指定后台模型 ID。 |
| `session.tools` | array | 否 | 定义前台可调用的函数列表，符合 OpenAI Function Calling 格式。 |
| `session.instructions` | string | 否 | 自定义系统提示词。若省略，使用内置提示词。 |

**音频格式规范：**
*   **上行音频**：16 kHz, 16-bit, Mono, PCM16LE。
*   **下行音频**：24 kHz, 16-bit, Mono, PCM16LE。
*   **编码方式**：WebSocket 模式下需 Base64 编码；WebRTC/AOQ 模式下为原始二进制流。

## 事件交互流程

### 1. 会话生命周期
1.  **连接建立**：客户端发起 WebSocket 连接，服务端返回 `session.created`。
2.  **配置更新**：客户端发送 `session.update`，服务端返回 `session.updated` 确认配置生效。
3.  **音频交互**：
    *   客户端发送 `session.input_audio.append`（WebSocket 模式）或通过媒体轨道发送音频。
    *   服务端返回 `session.output_audio.delta`（音频）、`session.input_transcript.delta`（用户转写）、`session.output_transcript.delta`（模型字幕）。
4.  **会话结束**：客户端发送 `session.close`，服务端返回 `session.closed`。

### 2. 任务委派与函数调用
*   **自动派发**：当检测到需要外部信息时，服务端发送 `session.delegation.created`，包含 `delegation_id`。
*   **进度反馈**：应用可通过 `session.thinking.append` 向用户展示思考过程。
*   **补充信息**：若需用户澄清，应用发送 `session.instruction.append`。
*   **结果回传**：
    *   **Client 模式**：应用执行任务后，通过 `session.commentary.append` 回传结果文本。
    *   **Responses 模式**：后台模型自动生成回复，应用监听 `response.event`。
*   **函数调用**：若配置了 `tools`，服务端发送 `session.event` 包含 `call_id`，应用执行函数后通过 `session.item.create` 回传 `function_call_output`。

## SDK 使用指南

百炼提供了 C# 和 Ruby 的官方 SDK，简化了 WebSocket 连接管理和事件解析。

### C# SDK
*   **安装**：需安装 DashScope C# SDK 1.2.0+。
*   **核心类**：`QwenLiveConversation`。
*   **常用方法**：
    *   `ConnectAsync()`：建立连接并初始化会话。
    *   `AppendAudioAsync()`：发送音频帧。
    *   `FinishAsync()`：优雅关闭会话。
*   **事件回调**：`AssistantTextDelta`（字幕）、`AssistantAudioChunk`（音频）、`DelegationCreated`（任务派发）等 [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md)。

### Ruby SDK
*   **安装**：需安装 DashScope Ruby SDK 1.2.0+。
*   **核心类**：`DashScope::Qwen::Live`。
*   **常用方法**：
    *   `connect`：建立连接。
    *   `append_audio`：发送音频。
    *   `finish`：关闭会话。
*   **事件回调**：`on_assistant_text_delta`、`on_assistant_audio_chunk`、`on_delegation_created` 等 [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md)。

## 限制与注意事项

1.  **地域限制**：Qwen-Audio-Live 仅支持华北2（北京）地域的业务空间专属域名。URL 格式必须包含正确的 `WorkspaceId`。
2.  **鉴权**：必须在请求头中携带有效的 `Authorization: Bearer <API Key>`。API Key 需从对应业务空间获取。
3.  **并发与用量**：服务端每 5 秒上报一次 `session.usage.updated` 事件，包含累计时长等信息。正常结束时通过 `session.closed` 获取最终用量。
4.  **错误处理**：遇到 `error` 事件时，应根据错误码排查。若连接断开，需重新建立 WebSocket 并重新发送 `session.update` 恢复会话状态。
5.  **去重机制**：在 WebRTC 或 AOQ 模式下，若同时通过控制 WebSocket 和媒体通道接收事件，需根据 `event_id` 进行去重，避免重复处理字幕或音频片段。

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)



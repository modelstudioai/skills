# realtime api directory qwen audio live api directory

Qwen-Audio-Live 是百炼平台提供的实时语音交互 API，支持全双工对话、低延迟音频流传输及任务委派。开发者可通过 WebSocket、WebRTC 或 AOQ 等多种方式接入，实现语音识别、合成及后台模型协同处理。本文档汇总了接入方式、核心事件协议、SDK 使用指南及关键配置参数。

## 支持的模型与功能

Qwen-Audio-Live 主要提供前台语音交互与后台任务处理能力：

*   **前台语音模型**：
    *   `qwen-audio-4.0-realtime-preview`：推荐用于双工对话（Duplex），需将 `turn_detection.type` 设为 `duplex`。
    *   `qwen-audio-3.1-realtime-flash`：适用于常规实时语音场景。
    *   连接入口模型 ID 固定为 `qwen-audio-3.1-live`，具体前台模型在会话配置中指定。
*   **核心功能**：
    *   **实时语音收发**：支持上行 16 kHz PCM 和下行 24 kHz PCM 音频流。
    *   **转写与字幕**：实时返回用户输入转写 (`session.input_transcript.delta`) 和模型输出字幕 (`session.output_transcript.delta`)。
    *   **任务委派 (Delegation)**：支持两种模式。
        *   `client`：由应用端接收并执行任务，通过事件回传结果。
        *   `responses`：由百炼调用配置的后台 Responses 模型（如 `qwen4-max`）处理复杂逻辑。
    *   **函数调用**：支持前台模型触发工具调用，应用端执行后回传结果。

详细的事件定义和操作映射可参考 [Qwen-Audio-Live API 参考](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md)。

## 接入方式与关键参数

所有接入方式均需先建立控制 WebSocket 连接进行鉴权和会话配置。请求地址格式为 `wss://<WorkspaceId>.cn-beijing.maas.aliyuncs.com/api-ws/v1/live?model=qwen-audio-3.1-live`，仅支持华北2（北京）业务空间专属域名。

### 1. 纯 WebSocket 接入
*   **适用场景**：简单集成，无需额外媒体服务器。
*   **配置**：省略 `session.transport` 或设置 `type: "websocket"`。
*   **音频传输**：通过 `session.input_audio.append` 发送 Base64 编码的 PCM 数据；通过 `session.output_audio.delta` 接收音频。
*   **注意**：此模式下音频带宽占用较高，适合短片段或低并发场景。

### 2. WebRTC 接入
*   **适用场景**：浏览器端或需要高质量低延迟音频传输的场景。
*   **配置**：设置 `session.transport.type: "rtc"`。
*   **流程**：
    1.  客户端生成 Offer SDP（必须包含 `m=video` 和 `m=application` 段，即使不使用视频）。
    2.  通过控制 WebSocket 发送 `session.update` 提交 Offer。
    3.  从服务端返回的 `session.updated` 事件中读取 Answer SDP 并设置远端描述。
    4.  媒体连接就绪后，通过 WebRTC 轨道收发音频。
*   **参考文档**：[Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md)

### 3. AOQ 接入
*   **适用场景**：移动端或特定 SDK 环境，利用阿里云音视频通信基础设施。
*   **配置**：设置 `session.transport.type: "aoq"`。可选配置 `ws_audio: true` 以同时通过 WebSocket 接收一份下行音频副本。
*   **流程**：
    1.  发送 `session.update`。
    2.  从 `session.updated` 中获取临时凭证（`sid`, `aoqTokenForClient`, `clientRelayEndpoints` 等）。
    3.  在 5 分钟内使用这些凭证初始化 AOQ Client SDK 并建立连接。
    4.  通过 AOQ 数据轨收发音频和控制事件。
*   **参考文档**：[Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md)

> **注意**：不同接入方式下，服务端事件的接收通道可能不同。例如在 WebRTC 和 AOQ 模式下，事件既可以通过控制 WebSocket 接收，也可以通过媒体连接的数据通道接收。若两路收到相同 `event_id` 的事件，请只处理一次以避免重复响应。

## 核心事件协议

API 采用 JSON 格式的事件驱动机制。以下是关键的生命周期事件：

| 阶段 | 客户端事件 (Request) | 服务端事件 (Response) | 说明 |
| :--- | :--- | :--- | :--- |
| **连接** | - | `session.created` | 连接建立后自动返回默认配置。 |
| **配置** | `session.update` | `session.updated` | 确认会话参数生效。WebRTC/AOQ 在此步交换 SDP 或凭证。 |
| **音频上行** | `session.input_audio.append` | - | 仅 WebSocket 模式使用。Base64 PCM 数据。 |
| **音频下行** | - | `session.output_audio.delta` | 仅 WebSocket 模式使用。Base64 PCM 数据。 |
| **文本/字幕** | - | `session.input_transcript.delta` <br> `session.output_transcript.delta` | 实时转写和回复字幕增量。 |
| **任务委派** | - | `session.delegation.created` | 前台模型派发任务时触发。 |
| **任务反馈** | `session.thinking.append` <br> `session.commentary.append` | `session.thinking.appended` <br> `session.commentary.appended` | Client 模式下更新进度或回传结果。 |
| **结束** | `session.close` | `session.closed` | 释放资源，获取最终用量统计。 |

完整的字段定义和 JSON 示例请查阅 [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) 和 [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md)。

## SDK 使用指南

百炼提供了 C# 和 Ruby 的官方 SDK，简化了 WebSocket 连接管理和事件解析。

### C# SDK
*   **安装**：需安装 DashScope C# SDK 1.2.0 及以上版本。
*   **核心类**：`QwenLiveConversation`。
*   **用法**：
    ```csharp
    var live = new QwenLiveConversation(new QwenLiveConversationOptions {
        Url = "wss://...", // 替换 WorkspaceId
        Model = "qwen-audio-3.1-live",
        FrontModel = "qwen-audio-4.0-realtime-preview",
        TurnDetectionMode = QwenLiveTurnMode.Duplex,
        Voice = "zhixia"
    });
    await live.ConnectAsync();
    await live.AppendAudioAsync(pcmBytes);
    ```
*   **参考文档**：[Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md)

### Ruby SDK
*   **安装**：需安装 DashScope Ruby SDK 1.2.0 及以上版本。
*   **核心类**：`DashScope::Qwen::Live`。
*   **用法**：
    ```ruby
    live = DashScope::Qwen::Live.new(
      url: 'wss://...',
      model: 'qwen-audio-3.1-live',
      front_model: 'qwen-audio-4.0-realtime-preview'
    )
    live.connect
    live.append_audio(frame)
    ```
*   **参考文档**：[Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md)

## 限制与注意事项

1.  **地域限制**：目前仅支持华北2（北京）地域，必须使用业务空间专属域名。
2.  **音频格式**：
    *   上行：16 kHz, 16-bit, Mono, PCM16LE。
    *   下行：24 kHz, 16-bit, Mono, PCM16LE。
    *   WebSocket 模式下需自行进行 Base64 编解码。
3.  **凭证时效**：AOQ 接入时，从 `session.updated` 获取的临时凭证有效期为 5 分钟，超时需重新建立会话。
4.  **错误处理**：收到 `error` 事件时应检查错误码。若连接断开或会话关闭，需重新建立连接并发送 `session.update` 恢复状态。
5.  **并发与性能**：纯 WebSocket 传输音频对网络带宽要求较高，生产环境建议优先评估 WebRTC 或 AOQ 方案以降低延迟和提升稳定性。

## 来源文档

- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-directory)
- [Qwen-Audio-Live](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-api-reference)
- [Qwen-Audio-Live WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-access)
- [媒体连接](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-media-connections.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-media-connections)
- [Qwen-Audio-Live WebRTC 接入](../../raw/_short/qwen-audio-live-webrtc-access-2a873a21a2d29a3b.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-webrtc-access)
- [Qwen-Audio-Live AOQ 接入](../../raw/_short/qwen-audio-live-aoq-access-7fc752b6a8e53044.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-aoq-access)
- [Qwen-Audio-Live 客户端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-client-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-websocket-sdk)
- [Qwen-Audio-Live C# SDK](../../raw/_short/qwen-audio-live-csharp-sdk-8a1102e0ca7de642.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-csharp-sdk)
- [Qwen-Audio-Live Ruby SDK](../../raw/_short/qwen-audio-live-ruby-sdk-7edb169c22ea1171.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-ruby-sdk)
- [Qwen-Audio-Live 服务端事件](../../raw/model-api-reference/realtime-api-directory/qwen-audio-live-api-directory/qwen-audio-live-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-live-server-events)



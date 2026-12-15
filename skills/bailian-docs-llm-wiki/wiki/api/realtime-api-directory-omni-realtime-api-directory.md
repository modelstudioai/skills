# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 系列模型支持结合语音、画面和文本进行实时多模态对话，能够接收流式音频与视觉输入并返回文本及音频响应。该 API 提供 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入协议，开发者可根据客户端环境（如浏览器原生支持或移动端 SDK 需求）选择最适合的传输方式。本文档汇总了支持的模型列表、关键配置参数、各协议的接入流程以及交互限制。

## 支持的模型与功能

目前主要支持以下实时多模态模型，均具备语音和视觉理解能力：
*   **qwen3.8-omni-flash-realtime**：最新型号，支持 WebSocket、WebRTC 和 AOQ。必须使用业务空间专属域名。
*   **qwen3.5-omni-plus-realtime** / **qwen3.5-omni-flash-realtime**：支持上述三种协议。
*   **qwen3-omni-flash-realtime-2025-09-15**：历史型号，主要参考 [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) 中的 Python SDK 资料。

核心功能包括：
*   **多模态输入**：支持文本、流式音频（PCM/WAV）和图像/视频帧。
*   **多模态输出**：可配置仅输出文本，或同时输出文本和音频。
*   **工具调用**：支持 Function Calling 和 MCP（Model Context Protocol），允许模型自主决定调用外部工具。
*   **联网搜索**：部分模型支持启用 `enable_search` 以获取实时信息。

> **注意**：不同模型对音频格式、采样率及 VAD（语音活动检测）类型的支持存在差异。例如，`qwen3.8-omni-flash-realtime` 的多通道输入仅支持 PCM 格式且固定为 16000 Hz，而旧型号可能支持更灵活的配置。具体参数约束请参照 [客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)。

## 接入协议选型

根据 [概述](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)，三种协议的主要区别如下：

| 协议 | 适用场景 | 媒体传输 | 事件传输 | 鉴权方式 |
| :--- | :--- | :--- | :--- | :--- |
| **WebSocket** | 通用后端服务、浏览器原生支持 | 通过消息体 Base64 编码发送音频/图片 | JSON 消息 | Header: `Authorization: Bearer <API_KEY>` |
| **WebRTC** | 低延迟音视频通话、浏览器端 | 音频/视频轨道 (Media Tracks) | DataChannel | SDP 交换时由服务端转发鉴权 |
| **AOQ** | 移动端 App (Android/iOS/HarmonyOS等) | SDK 接管采集、编解码与播放 | 独立 Data 轨 | 服务端生成临时 Token，SDK 连接时使用 |

### WebSocket 接入要点
*   **地址格式**：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>`。
*   **安全建议**：长期 API Key 严禁放入前端代码，应由服务端代理或生成临时 Key。
*   **图像输入限制**：若通过 WebSocket 发送图片或视频帧，需先发送至少一次音频输入事件，再发送图像事件。

### WebRTC 接入要点
*   **SDP 交换**：客户端创建 Offer SDP，发送至业务 AppServer；AppServer 携带 API Key 请求百炼网关获取 Answer SDP 并返回给客户端。
*   **VAD 模式**：WebRTC 仅支持服务端 VAD (`server_vad`) 自动划分轮次，不支持 Manual 模式。
*   **初始化顺序**：建立连接后，需先发送 `session.update` 并收到 `session.updated` 确认，再挂载上行媒体轨道。

### AOQ 接入要点
*   **SDK 依赖**：需下载对应平台的 Client SDK。
*   **凭证获取**：业务服务端调用接口获取 `aoqTokenForClient`、`sid` 和 Relay 端点信息，传递给客户端 SDK 进行连接。
*   **分轨传输**：音视频媒体数据由 SDK 内部处理，应用层仅通过 Data 轨收发模型控制事件。

## 关键参数配置

会话配置通过 `session.update` 事件完成，主要参数包括：

### 1. 输出模态 (`modalities`)
*   `["text"]`：仅输出文本。
*   `["text", "audio"]`：默认值，同时输出文本和音频。

### 2. 音色 (`voice`)
*   Qwen3.8/3.5 系列默认音色为 `Tina`。
*   历史型号 `qwen3-omni-flash-realtime-2025-09-15` 默认音色为 `Cherry`。
*   新接入建议使用嵌套字段 `session.audio.output.voice`。

### 3. 语音活动检测 (`turn_detection`)
*   **类型**：
    *   `server_vad`（默认）：基于声学特征检测语音结束。
    *   `semantic_vad`：基于语义有效性检测，可过滤背景音和无意义回应语（支持 Qwen3.8/3.5）。
    *   `semantic_vad_ec`：适用于客服场景，更易检测到用户打断（仅支持 Qwen3.8）。
*   **阈值 (`threshold`)**：范围 [-1.0, 1.0]，默认 0.5。值越低越灵敏。
*   **静音持续时间 (`silence_duration_ms`)**：范围 [200, 6000]，默认 800 ms。超时后触发模型响应。
*   **静默超时 (`idle_timeout_ms`)**：仅 `qwen3.5` 系列在 `server_vad` 模式下生效，用于在长时间静默后主动引导对话。

### 4. 工具调用 (`tools`)
*   **Function Calling**：定义函数名称、描述和参数 Schema。
*   **MCP**：配置 MCP Server URL 和标签。Qwen3.8 支持在同一会话中混合使用 Function Calling 和 MCP。
*   **互斥项**：`tools` 与 `enable_search`（联网搜索）不可同时开启。

## 交互流程示例

### VAD 模式流程
1.  客户端发送 `session.update` 配置 `turn_detection.type` 为 `server_vad`。
2.  客户端持续发送 `input_audio_buffer.append` 追加音频。
3.  服务端检测到语音开始，发送 `input_audio_buffer.speech_started`。
4.  服务端检测到语音结束，发送 `input_audio_buffer.speech_stopped` 并提交缓冲区。
5.  服务端生成响应，通过 `response.audio.delta` 或 `response.text.delta` 返回结果。

### Manual 模式流程
1.  客户端设置 `turn_detection` 为 `null`。
2.  客户端发送音频片段。
3.  客户端显式发送 `input_audio_buffer.commit` 提交当前音频。
4.  客户端发送 `response.create` 触发模型生成响应。
5.  服务端返回结果。

## 限制与注意事项

*   **Token 上限**：Qwen3.8-Omni-Flash-Realtime 全部输入 Token 总数上限为 196,608。
*   **多通道音频**：Qwen3.8 支持 1、2、4 声道输入。2 和 4 声道的输入 Token 消耗量为普通单声道音频的 2 倍。
*   **视频表征聚合**：Qwen3.8 支持 `representation_compact` 参数，设为 `normal` 可降低计算开销，Token 数为 `none` 模式的 1/4。
*   **MCP 费用**：百炼不额外收取 MCP 工具调用费，但模型推理仍按标准价格计费。
*   **错误处理**：连接建立成功不代表业务请求完成，需监听 `error` 事件处理配置错误或运行时异常。
*   **SDK 版本**：Python SDK 需 >= 2.0.1，Java SDK 需 >= v2.22.15。

> **注意**：关于 `qwen3.8-omni-flash-realtime` 的 WebSocket 接入，文档明确指出必须使用业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），而旧型号仍可继续使用通用域名 `dashscope.aliyuncs.com`。迁移至专属域名可提供更好的稳定性和性能。

## 来源文档

- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api-directory)
- [实时多模态](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-api)
- [Qwen-Omni-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-access)
- [Qwen-Omni-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-webrtc-access)
- [Qwen-Omni-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-aoq-access)
- [Qwen-Omni-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/client-events)
- [Qwen-Omni-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-sdk-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-websocket-sdk-reference)
- [Qwen-Omni-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-omni-realtime-e50924065f85dda8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-omni-realtime)
- [Qwen-Omni-Realtime Java SDK](../../raw/_short/omni-realtime-java-sdk-13dfd16f685872d7.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-java-sdk)
- [Qwen-Omni-Realtime C# SDK](../../raw/_short/omni-realtime-csharp-sdk-f5e5dc6601296458.md) · [官网](https://help.aliyun.com/zh/model-studio/omni-realtime-csharp-sdk)



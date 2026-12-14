# realtime api directory omni realtime api directory

Qwen-Omni-Realtime 系列模型支持结合语音、画面和文本进行实时多模态对话，能够接收流式音频与视觉输入并返回文本及音频响应。该 API 提供 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入协议，开发者可根据客户端平台特性及网络环境选择最适合的传输方式。

## 支持的模型与功能

目前主要支持 `qwen3.8-omni-flash-realtime`、`qwen3.5-omni-plus-realtime` 和 `qwen3.5-omni-flash-realtime` 三个型号，均全面支持上述三种接入协议。历史型号 `qwen3-omni-flash-realtime-2025-09-15` 仅推荐通过 WebSocket 接入，且部分参数配置存在差异 [原文标题](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)。

核心功能包括：
*   **多模态输入**：支持文本、流式音频（PCM/WAV）以及图像/视频帧输入。
*   **多模态输出**：可配置仅输出文本或同时输出文本与音频。
*   **工具调用**：支持 Function Calling 和 MCP（Model Context Protocol）工具调用，其中 Qwen3.8 版本可在同一会话中混合使用两者 [原文标题](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)。
*   **联网搜索**：Qwen3.8 和 Qwen3.5 系列支持启用联网搜索以获取实时信息。

> **注意**：Function Calling/MCP 工具配置与 `enable_search`（联网搜索）互斥，不可在同一会话中同时开启。

## 关键参数配置

在建立连接后，需通过 `session.update` 事件配置会话参数。以下是核心配置项说明：

### 基础配置
*   **modalities**: 输出模态，可选 `["text"]` 或 `["text", "audio"]`（默认）。
*   **voice**: 输出音色。Qwen3.8/3.5 默认为 `Tina`，旧版 `qwen3-omni-flash-realtime-2025-09-15` 默认为 `Cherry`。新接入建议使用 `session.audio.output.voice` 字段 [原文标题](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md)。
*   **instructions**: 系统提示词，用于设定模型角色或目标。更新时会完全替换原有指令，不会自动追加。

### 音频格式
*   **输入音频**: 
    *   Qwen3.5/3.8: 支持 `pcm` (默认) 或 `wav`。采样率可选 8000, 16000 (默认), 24000, 48000 Hz。
    *   Qwen3.8 多通道: 仅支持 PCM, 16000 Hz, s16le, interleaved。声道数支持 1, 2, 4。
*   **输出音频**: 
    *   Qwen3.5/3.8: 支持 `pcm` 或 `wav`。采样率可选 8000, 16000, 24000 (默认), 48000 Hz。
    *   旧版模型: 固定为 24 kHz PCM，不支持自定义。

### VAD (语音活动检测)
*   **server_vad** (默认): 基于声学特征检测语音结束。适用于持续发送音频的场景。
*   **semantic_vad**: 基于语义有效性检测，可过滤背景音和无意义回应语。Qwen3.8/3.5 支持。
*   **semantic_vad_ec**: 适用于客服场景，更易检测到用户打断。仅 Qwen3.8 支持。
*   **Manual 模式**: 将 `turn_detection` 设为 `null`，由客户端手动发送 `input_audio_buffer.commit` 和 `response.create` 触发响应。

## 使用方式与接入协议

### 1. WebSocket 接入
浏览器原生支持，适合 Web 端开发。
*   **鉴权**: 在握手请求头中设置 `Authorization: Bearer <API_KEY>`。长期 API Key 必须保存在服务端，严禁放入前端代码。
*   **地址**: 推荐使用业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。`qwen3.8-omni-flash-realtime` **必须**使用此专属域名 [原文标题](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md)。
*   **流程**: 连接 -> 收到 `session.created` -> 发送 `session.update` -> 收到 `session.updated` -> 开始发送音频/图像数据。

### 2. WebRTC 接入
适合需要低延迟音视频通话的场景，百炼不提供专用 SDK，需使用标准 WebRTC 库。
*   **媒体传输**: 音频和视频通过 Media Track 传输，模型事件通过 DataChannel 传输。
*   **鉴权**: 通过 SDP 交换完成。客户端向业务 AppServer 提交 Offer SDP，AppServer 携带 API Key 转发至百炼网关并获取 Answer SDP。
*   **限制**: 仅支持 VAD 自动划分轮次，不支持 Manual 模式。

### 3. AOQ (AI over QUIC) 接入
适合移动端（Android/iOS/HarmonyOS）及桌面端高性能需求场景。
*   **SDK**: 需下载对应平台的 Client SDK。
*   **鉴权**: 业务 AppServer 调用接口获取 `aoqTokenForClient` 和 Relay 端点信息，下发给客户端 SDK 进行建连。
*   **优势**: 相比 WebRTC，AOQ 在弱网环境下具有更好的抗丢包能力和更低的延迟。

## 限制与注意事项

1.  **Token 限制**: Qwen3.8-Omni-Flash-Realtime 全部输入 Token 总数上限为 196608。多通道音频输入（2/4 声道）的 Token 消耗量为普通单声道的 2 倍。
2.  **图像输入顺序**: 通过 WebSocket 发送图片或视频帧时，必须先发送至少一次音频输入事件，再发送图像事件 [原文标题](../../raw/model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-api.md)。
3.  **MCP 工具发现**: 配置 MCP 后，工具发现是异步过程。`session.updated` 仅表示配置接受，不代表工具可用。客户端需在收到 `mcp_list_tools.completed` 后才能确保工具生效。
4.  **SDK 版本要求**:
    *   Python SDK: >= 2.0.1
    *   Java SDK: >= v2.22.15
    *   C# SDK: 需从本地 NuGet 源安装指定版本。
5.  **安全上下文**: WebRTC 和 WebSocket 在浏览器中使用麦克风/摄像头时，必须在 HTTPS 或 localhost 等安全上下文中运行。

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



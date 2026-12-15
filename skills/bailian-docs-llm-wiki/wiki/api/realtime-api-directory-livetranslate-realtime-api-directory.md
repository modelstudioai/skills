# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 系列模型支持实时语音翻译，并可结合画面辅助理解，输出目标语种的译文及部分译音。该系列提供 WebSocket、WebRTC 和 AOQ 三种接入协议，适配不同终端场景与网络环境。开发者需根据具体型号（如 `qwen3.8` 或 `qwen3.5`）选择对应的配置参数与事件处理逻辑。

## 支持的模型与功能

目前主要包含以下模型版本：
*   **qwen3.8-livetranslate-flash-realtime**：当前推荐版本，支持音频及图片输入，具备实时说话人分离能力。
*   **qwen3.5-livetranslate-flash-realtime**：兼容旧版接口，配置字段与 3.8 存在差异。
*   **快照版**：如 `qwen3.5-livetranslate-flash-realtime-2026-05-19`，用于锁定特定行为。

核心功能包括：
*   **多模态输入**：支持纯音频或“音频+视频”输入，视频帧可辅助提升翻译准确性。
*   **实时声音复刻**：支持在会话中动态提取输入音色进行译音合成，无需额外付费即可使用实时复刻功能 [原文标题](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)。
*   **热词定制**：通过 `corpus.phrases` 配置源语言到目标语言的映射，提升专业术语翻译准确率。

## 关键参数配置

不同模型版本的 `session.update` 配置结构有所不同，开发时需严格区分。

### qwen3.8 版本配置要点
*   **输入模态**：使用 `input_modalities`，可选 `["audio"]` 或 `["audio", "video"]`。
*   **输出模态**：使用 `output_modalities`，可选 `["text"]` 或 `["text", "audio"]`。
*   **语音检测**：默认启用 `speaker_detection`（说话人分离），阈值固定为 `0.5`；也可切换为 `server_vad`。
*   **ASR 状态**：源语言识别始终开启且免费，不支持关闭。

### qwen3.5 版本配置要点
*   **输出模态**：使用顶层 `modalities` 字段。
*   **音色设置**：通过 `voice` 字段指定预设音色或复刻 ID。
*   **ASR 控制**：可通过 `input_audio_transcription.model` 设为 `null` 来关闭源语言识别。
*   **VAD 配置**：支持自定义 `threshold` 和 `silence_duration_ms`。

> **注意**：
> `qwen3.8` 与 `qwen3.5` 的事件字段命名存在显著差异。例如，增量文本返回时，3.8 使用 `response.text.delta`，而 3.5 使用 `response.text.text`。混用配置会导致服务端报错或无响应 [原文标题](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。

## 使用方式与接入协议

### 1. WebSocket 接入
适用于后端服务集成或需要精细控制数据流的场景。
*   **地址格式**：`wss://{WorkspaceId}.{Region}.maas.aliyuncs.com/api-ws/v1/realtime?model={ModelName}`
*   **鉴权**：握手请求头携带 `Authorization: Bearer <API_KEY>`。
*   **流程**：连接 -> 接收 `session.created` -> 发送 `session.update` -> 接收 `session.updated` -> 发送音频/图片 -> 接收结果 -> 发送 `session.finish` -> 接收 `session.finished` -> 断开。
*   **SDK 支持**：官方提供 Python、Java、C#、Ruby 和 Flutter SDK。Python SDK 示例展示了如何通过 `client.audio.realtime.connect` 快速建立会话并迭代事件 [原文标题](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md)。

### 2. WebRTC 接入
适用于浏览器端或移动端原生应用，利用媒体轨道传输音频，DataChannel 传输事件。
*   **SDP 交换**：客户端生成 Offer SDP，发送至业务 AppServer；AppServer 使用 API Key 向百炼网关发起 POST 请求获取 Answer SDP，再返回给客户端。
*   **安全建议**：长期 API Key 必须保存在服务端，严禁嵌入前端代码。建议使用临时 API Key 或代理转发机制。
*   **初始化顺序**：连接建立后，必须先完成 `session.update` 并收到确认，再挂载上行媒体轨道，否则可能导致初始化失败。

### 3. AOQ (AI over QUIC) 接入
适用于对弱网对抗性要求较高的移动端场景，通过专用 Client SDK 分轨传输。
*   **凭证获取**：业务 AppServer 调用 `/api/v1/webrtc/realtime` 接口（Header 含 `x-dashscope-rtc-transport: moq`）获取 `sid`、`aoqTokenForClient` 和 Relay 接入点信息。
*   **SDK 集成**：下载对应平台（Android/iOS/HarmonyOS 等）的 AOQ SDK，使用获取的 Token 和 Endpoint 配置连接。
*   **优势**：自动处理媒体编解码与传输优化，简化了底层网络细节的处理。

## 限制与注意事项

*   **域名迁移**：阿里云百炼已推出业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），相比通用域名具有更高的稳定性和性能。建议新项目直接使用专属域名，旧域名仍可用但可能逐步弃用 [原文标题](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。
*   **音频格式**：
    *   输入：通常支持 PCM (16kHz, 16bit, Mono) 或 Opus。
    *   输出：PCM (24kHz, 16bit, Mono)。播放译音时需确保采样率匹配，否则会出现变速或杂音。
*   **错误处理**：不要仅依赖 HTTP 状态码判断业务成功与否。WebSocket/WebRTC 连接建立仅代表通道就绪，真正的业务错误通过 `error` 事件返回。务必保留 `event_id` 以便排查问题。
*   **计费说明**：模型调用按 Token 用量计费。实时声音复刻功能本身不收取额外费用，但若使用预先创建的固定音色（预建音色），创建过程可能涉及其他计费项，具体以控制台为准。

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)



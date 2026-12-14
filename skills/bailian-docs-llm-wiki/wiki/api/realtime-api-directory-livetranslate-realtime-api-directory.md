# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 系列模型支持实时语音翻译，并可结合画面辅助理解，输出目标语种的译文及译音。该服务提供 WebSocket、WebRTC 和 AOQ 三种接入协议，适用于不同终端场景，并支持声音复刻与热词配置以提升翻译效果。开发者需根据业务需求选择合适的协议与模型版本，注意区分 `qwen3.8` 与 `qwen3.5` 在事件字段和配置参数上的差异。

## 支持的模型与功能

当前主要支持以下模型版本：
*   **qwen3.8-livetranslate-flash-realtime**：最新推荐版本，支持音频和图片输入，具备更精细的说话人分离能力。
*   **qwen3.5-livetranslate-flash-realtime**：稳定版本，当前能力与快照版 `qwen3.5-livetranslate-flash-realtime-2026-05-19` 相同。

核心功能包括：
*   **多模态输入**：支持纯音频或“音频+视频”输入（仅部分型号/协议支持）。
*   **实时翻译**：低延迟输出译文文本和译音音频。
*   **声音复刻**：支持实时提取输入音色进行翻译输出，或使用预建音色。
*   **热词定制**：通过 `corpus` 参数指定特定词汇的翻译映射，提升专业术语准确率。

详细的功能列表与协议选型建议请参见 [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)。

## 关键参数配置

会话配置通过 `session.update` 事件发送。不同模型版本的参数结构存在显著差异，开发时需严格对应。

### qwen3.8-livetranslate-flash-realtime
*   **输入模态**：使用 `input_modalities`，可选 `["audio"]` 或 `["audio", "video"]`。
*   **输出模态**：使用 `output_modalities`，可选 `["text"]` 或 `["text", "audio"]`。
*   **音频配置**：嵌套在 `audio` 对象中，包含 `input.turn_detection`（默认 `speaker_detection`）和 `output.voice`。
*   **声音复刻**：启用 `enable_voice_clone: true`，并通过 `voice_clone_options.frequency` 控制复刻频率（`once`, `always`, `never`）。当 frequency 为 `once` 或 `always` 时，`voice` 必须设为 `default`。

### qwen3.5-livetranslate-flash-realtime
*   **输出模态**：使用顶层 `modalities` 字段。
*   **音色设置**：使用顶层 `voice` 字段。
*   **源语言识别**：可通过 `input_audio_transcription.language` 指定源语种，省略则自动识别。
*   **VAD 配置**：使用 `turn_detection` 对象，类型为 `server_vad`，可调整 `threshold` 和 `silence_duration_ms`。

> **注意**：
> `qwen3.8` 与 `qwen3.5` 的事件字段命名不同。例如，原文识别增量在 3.8 中为 `conversation.item.input_audio_transcription.delta`，而在 3.5 中为 `.text`；译文增量在 3.8 中为 `response.text.delta` / `response.audio_transcript.delta`，在 3.5 中为 `response.text.text` / `response.audio_transcript.text`。请务必查阅对应的 [客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) 文档以获取准确字段定义。

## 使用方式与接入协议

### 1. WebSocket 接入
适用于浏览器原生环境或服务端集成。
*   **地址**：`wss://{WorkspaceId}.{Region}.maas.aliyuncs.com/api-ws/v1/realtime?model={ModelName}`
*   **鉴权**：握手请求头中设置 `Authorization: Bearer <API_KEY>`。长期 API Key 应保存在服务端，前端建议使用临时 API Key。
*   **流程**：连接 -> 收到 `session.created` -> 发送 `session.update` -> 收到 `session.updated` -> 发送音频 (`input_audio_buffer.append`) -> 接收结果 -> 发送 `session.finish` -> 收到 `session.finished` -> 关闭连接。

具体接入细节参考 [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。

### 2. WebRTC 接入
适用于需要高质量媒体传输的 Web 端应用。
*   **机制**：音频通过 Media Track 传输，模型事件通过 DataChannel 传输。
*   **鉴权**：通过业务 AppServer 代理 SDP 交换完成鉴权，避免在前端暴露 API Key。
*   **SDK**：百炼不提供专用 WebRTC SDK，需使用标准 WebRTC API 或第三方库实现。

### 3. AOQ (AI over QUIC) 接入
适用于移动端（Android, iOS, HarmonyOS）及桌面端高性能场景。
*   **机制**：使用 Client SDK 分轨传输媒体和模型事件。
*   **鉴权**：由业务 AppServer 调用接口获取 `aoqTokenForClient` 和 Relay 接入点信息，下发给客户端 SDK 进行连接。
*   **SDK**：提供 Android、iOS、Windows、macOS、Electron 和 Linux 平台的官方 SDK。

## 限制与注意事项

1.  **音频格式**：
    *   输入音频默认采样率为 16 kHz，格式支持 PCM 和 Opus。
    *   输出音频（译音）通常为 24 kHz PCM 格式，播放时需确保本地播放器支持该采样率。
2.  **安全上下文**：
    *   WebRTC 和 WebSocket 在浏览器中使用麦克风时，必须在 HTTPS 安全上下文中运行。
    *   严禁将长期 API Key 硬编码在浏览器或移动端应用中。
3.  **计费与配额**：
    *   模型调用按 Token 用量计费。
    *   实时声音复刻不额外收取复刻费用，但创建预建音色 API 可能涉及单独计费。
    *   可用模型和地域限制请以 [Token Plan](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) 个人版及团队版的说明为准。
4.  **错误处理**：
    *   连接建立成功不代表业务初始化完成，必须等待 `session.updated` 事件确认配置生效后再发送数据。
    *   遇到错误时，检查 `error` 事件中的 `code` 和 `message`，并核对域名、地域、API Key 权限及模型开通状态。

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)



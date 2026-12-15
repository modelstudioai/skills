# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是阿里云百炼平台提供的实时语音对话 API，支持通过 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种协议接入。该服务允许开发者构建低延迟的语音助手或实时翻译应用，模型能够接收流式音频输入并返回文本及音频输出，同时支持智能轮次检测、声音复刻及联网搜索等高级功能。

## 支持的模型与接入方式

目前主要支持以下四个模型版本，均兼容三种接入协议：
*   `qwen-audio-3.1-realtime-plus` / `flash`
*   `qwen-audio-3.0-realtime-plus` / `flash`

### 协议选型建议
根据 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) 的文档指引，不同场景推荐不同的接入方式：
*   **WebSocket**：适合服务端集成或需要完全控制事件流的场景。浏览器原生支持，但需注意鉴权安全。
*   **WebRTC**：适合 Web 端实时音视频通话，利用媒体轨道传输音频，DataChannel 传输事件。百炼不提供专用 SDK，需使用标准 WebRTC API。
*   **AOQ (AI over QUIC)**：适合移动端（Android/iOS/HarmonyOS）及桌面端高性能场景。提供官方 Client SDK，自动处理音频采集、编解码及网络优化。

> **注意**：阿里云百炼已推出业务空间专属域名以提升稳定性和性能。建议将原有的 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（北京）或 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`（新加坡）。现有通用域名仍可用，但新域名能提供更优的服务体验。

## 关键参数配置

核心配置通过 `session.update` 客户端事件完成。以下是影响交互体验的关键参数：

### 1. 轮次检测 (Turn Detection)
决定何时触发模型推理，支持三种模式：
*   **server_vad**：服务端基于声学信号检测语音起止。适用于免提对话。
*   **smart_turn / smart_turn_v2**：**推荐使用**。融合声学与语义理解，能过滤“嗯”、“啊”等无意义声音，减少误打断。`smart_turn_v2` 进一步增强了多人场景下的意图判断能力。
*   **push-to-talk**：客户端手动提交音频并触发推理。适用于按键说话场景，需将 `turn_detection` 设为 `null`。

### 2. 音色与语音合成
*   **voice**：指定 TTS 音色。3.1 系列默认 `longanqian_v3.1`，3.0 系列默认 `longanqian`。支持系统音色或通过声音复刻 API 生成的自定义 `voice_id`。
    *   *限制*：音色仅可在首次 `session.update` 中设置，后续修改无效。
*   **speech_rate**：语速调节，范围 `[0.5, 2.0]`，默认 `1.0`。
*   **enable_speech_emotion**：是否开启情绪增强，使回复语气更自然，默认 `true`。

### 3. 其他重要参数
*   **modalities**：输出模态，可选 `["text"]` 或 `["audio", "text"]`（默认）。
*   **instructions**：系统指令，用于设定角色身份、回答风格。
*   **enable_search**：是否开启联网搜索，默认 `false`。开启后模型可自主判断是否需要检索实时信息。
*   **tools**：定义 Function Calling 工具列表，允许模型调用外部函数。

详细的事件字段定义请参考 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)。

## 使用方式与 SDK 支持

### WebSocket 接入流程
1.  **建立连接**：使用 `wss://` 协议连接指定 URL，并在 Header 中携带 `Authorization: Bearer <API_KEY>`。
2.  **初始化会话**：发送 `session.update` 事件配置模型参数。
3.  **音频流传输**：持续发送 `input_audio_buffer.append` 事件追加 PCM 音频数据（16kHz, 16bit, Mono）。
4.  **接收响应**：监听服务端事件，如 `response.audio.delta`（音频增量）、`response.audio_transcript.delta`（文本转写增量）及 `response.done`。

### 多语言 SDK 支持
百炼提供了多种语言的 SDK 以简化开发：
*   **Node.js / C# / Ruby**：适用于后端服务集成。例如 Node.js SDK 封装了 `RealtimeClient`，提供 `appendAudio`、`commit` 等方法。
*   **Android / iOS / HarmonyOS / Flutter**：移动端 SDK 通常包含端侧 VAD/AEC 能力，需配合临时 API Key 使用以确保安全。

具体代码示例可参考 [Qwen-Audio-Realtime WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) 目录下的各语言文档。

## 限制与注意事项

1.  **音频格式要求**：
    *   输入：仅支持 `pcm` 格式，采样率 16kHz，位深 16bit，单声道。
    *   输出：仅支持 `pcm` 格式，采样率 24kHz，位深 16bit，单声道。
2.  **安全性**：
    *   **严禁**在浏览器前端或移动应用中硬编码长期 API Key。
    *   移动端/Web 端应通过业务服务器生成**临时 API Key** 下发给客户端进行鉴权。
3.  **音色复刻**：
    *   创建复刻音色时，`target_model` 必须与实际使用的 Realtime 模型一致。
    *   音色状态为 `OK` 后方可在会话中使用。
4.  **历史上下文**：
    *   `max_history_turns` 控制单次请求保留的历史 QA 轮数，范围 1-50，默认 20。超出部分将被截断。
5.  **错误处理**：
    *   客户端错误（`invalid_request_error`）不会中断连接，但需修正参数重试。
    *   服务端错误（`server_error`）会导致连接终止，需重新建立会话。

## 来源文档

- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-api-directory)
- [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-websocket-access)
- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-conversation-api-references)
- [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-webrtc-access)
- [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-aoq-access)
- [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-audiochat-client-events)
- [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-voice-cloning-api)
- [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-server-events)
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-websocket-sdk)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)



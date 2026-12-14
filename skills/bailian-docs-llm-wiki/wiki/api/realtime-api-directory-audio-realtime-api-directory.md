# realtime api directory audio realtime api directory

Qwen-Audio-Realtime 是阿里云百炼平台提供的实时语音对话 API，支持通过 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种协议接入。该服务允许开发者构建低延迟的语音交互应用，实现流式音频输入与文本/音频输出的双向实时通信，适用于智能客服、语音助手及实时翻译等场景。

## 支持的模型与功能

目前主要支持以下四个模型版本，均具备实时语音识别（ASR）、大模型推理及语音合成（TTS）能力：
*   `qwen-audio-3.1-realtime-plus` / `flash`
*   `qwen-audio-3.0-realtime-plus` / `flash`

核心功能包括：
*   **多模态输出**：可配置仅输出文本或同时输出文本与音频。
*   **音色定制**：支持系统预设音色及通过声音复刻 API 创建的自定义音色。
*   **联网搜索与工具调用**：支持开启联网搜索以获取实时信息，并可通过 Function Calling 集成外部工具。
*   **情绪增强**：部分模型支持根据语境调整回复语音的情绪表现。

详细的功能列表及事件定义请参考 [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md)。

## 关键参数配置

在建立会话时，需通过 `session.update` 事件配置关键参数。以下是核心配置项说明：

| 参数 | 类型 | 说明 |
| :--- | :--- | :--- |
| `voice` | string | TTS 音色名称。3.1 系列默认 `longanqian_v3.1`，3.0 系列默认 `longanqian`。**注意**：音色仅在首次 `session.update` 中设置有效，后续修改将被忽略。 |
| `turn_detection` | object/null | 轮次检测模式。可选 `server_vad`（服务端 VAD）、`smart_turn_v2`（推荐，语义级轮次检测）或 `null`（Push-to-Talk 手动触发）。 |
| `modalities` | array | 输出模态，如 `["text", "audio"]` 或 `["text"]`。 |
| `input_audio_format` | string | 输入音频格式，当前仅支持 `pcm` (16kHz, 16bit, mono)。 |
| `output_audio_format` | string | 输出音频格式，当前仅支持 `pcm` (24kHz, 16bit, mono)。 |
| `enable_search` | boolean | 是否开启联网搜索，默认 `false`。 |
| `speech_rate` | float | 语速调节，范围 `[0.5, 2.0]`，默认 `1.0`。 |

关于客户端事件的完整字段定义，请参见 [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md)。

## 使用方式与接入协议

开发者可根据应用场景选择以下三种接入方式之一：

### 1. WebSocket 接入
最通用的接入方式，适合服务器端集成或需要完全控制数据流的场景。
*   **地址**：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>`
*   **鉴权**：在 HTTP 握手请求头中携带 `Authorization: Bearer <API_KEY>`。
*   **流程**：连接 -> `session.created` -> `session.update` -> 发送音频 (`input_audio_buffer.append`) -> 接收响应事件。

具体接入细节见 [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md)。

### 2. WebRTC 接入
适合浏览器端或移动端原生应用，利用媒体轨道传输音频，DataChannel 传输控制事件。
*   **SDP 交换**：客户端生成 Offer SDP，发送至业务 AppServer；AppServer 携带 API Key 向百炼网关发起 POST 请求获取 Answer SDP，并返回给客户端。
*   **优势**：自动处理网络抖动、回声消除等底层音频问题，无需自行实现复杂的音频缓冲逻辑。

### 3. AOQ (AI over QUIC) 接入
基于 QUIC 协议的专用 SDK 接入方式，提供 Android、iOS、HarmonyOS、Windows、macOS、Linux 等多平台支持。
*   **特点**：SDK 封装了音频采集、编解码及传输，应用只需关注 Data 轨上的模型事件。
*   **鉴权**：需先由服务端申请临时 Token，再下发给客户端 SDK 进行连接。

## 限制与注意事项

> **注意**：域名迁移建议
> 阿里云百炼已为华北2（北京）和新加坡地域推出业务空间专属域名（格式为 `{WorkspaceId}.{region}.maas.aliyuncs.com`），相比旧的 `dashscope.aliyuncs.com` 具有更高的稳定性和性能。建议新接入项目直接使用新域名，旧域名虽仍可用但不再作为首选推荐。

> **注意**：API Key 安全
> 长期有效的 API Key **严禁**硬编码在浏览器前端代码或移动客户端应用中。
> *   **Web 端**：必须通过后端代理转发请求或使用 WebRTC/AOQ 的服务端鉴权机制。
> *   **移动端**：建议使用服务端生成的“临时 API Key”下发给客户端，或在服务端完成鉴权后透传数据。

> **注意**：音色与模型绑定
> 声音复刻创建的音色 ID (`voice_id`) 与特定的 `target_model` 绑定。例如，为 `qwen-audio-3.1-realtime-plus` 创建的音色不能直接用于 `qwen-audio-3.0-realtime-flash`，否则会导致调用失败。

> **注意**：轮次检测模式切换
> `turn_detection` 参数仅在会话处于 IDLE 状态（即尚未开始发送音频或上一轮对话已结束）时允许修改。一旦进入活跃对话状态，尝试修改该参数将报错。推荐使用 `smart_turn_v2` 以获得更自然的打断体验和误触过滤能力。

## 来源文档

- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-api-directory)
- [Qwen-Audio-Realtime WebSocket 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-websocket-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-websocket-access)
- [Qwen-Audio-Realtime](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/voice-conversation-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/voice-conversation-api-references)
- [Qwen-Audio-Realtime WebRTC 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-webrtc-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-webrtc-access)
- [Qwen-Audio-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-aoq-access)
- [Qwen-Audio-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/fun-audiochat-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-audiochat-client-events)
- [Qwen-Audio-Realtime 音色配置](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/audio-realtime-voice-cloning-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-realtime-voice-cloning-api)
- [Qwen-Audio-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-server-events)
- [WebSocket SDK](../../raw/model-api-reference/realtime-api-directory/audio-realtime-api-directory/qwen-audio-realtime-websocket-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-websocket-sdk)
- [Qwen-Audio-Realtime Node.js SDK](../../raw/_short/qwen-audio-realtime-nodejs-sdk-a2a0cc33ba0a85a8.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-nodejs-sdk)
- [Qwen-Audio-Realtime C# SDK](../../raw/_short/qwen-audio-realtime-csharp-sdk-7c78b8d6a3bc97a4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-csharp-sdk)
- [Qwen-Audio-Realtime Ruby SDK](../../raw/_short/qwen-audio-realtime-ruby-sdk-484c4d8df39d901f.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-realtime-ruby-sdk)
- [Qwen-Audio-Realtime iOS SDK](../../raw/_short/ios-sdk-for-qwen-audio-realtime-service-11c3579f6cded913.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-qwen-audio-realtime-service-c258297df757a167.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-qwen-audio-realtime-service)
- [Qwen-Audio-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-audio-realti-8fa612950516022e.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-audio-realtime)
- [Qwen-Audio-Realtime Android SDK](../../raw/_short/android-sdk-for-qwen-audio-realtime-service-fbe978d80b5ee150.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-qwen-audio-realtime-service)



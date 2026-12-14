# realtime api directory realtime tts model apis

百炼平台实时语音合成（Realtime TTS）API 目录主要涵盖 Qwen-Audio-TTS、CosyVoice 以及 Sambert 等模型系列。这些服务支持通过 WebSocket 或 AOQ 协议进行双向流式交互，实现低延迟的文本转语音功能，并提供丰富的 SDK 支持以适配多端开发场景。开发者可根据业务对音质、延迟及特定音色需求选择合适的模型与接入方式。

## 支持的模型与功能

实时语音合成服务主要分为以下三大类模型，各自具备不同的特性与适用场景：

1.  **Qwen-Audio-TTS**
    *   **核心模型**：包括 `qwen-audio-3.1-tts-flash`、`qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash` 和 `qwen-audio-3.0-tts-plus`。
    *   **功能特点**：支持系统音色、复刻音色及音色设计音色。提供高保真音频输出，支持多种采样率（如 22050Hz, 48000Hz 等）。
    *   **参考文档**：[Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md)

2.  **CosyVoice**
    *   **核心模型**：包括 `cosyvoice-v3-plus`、`cosyvoice-v3-flash` 等。
    *   **功能特点**：同样支持系统、复刻及设计音色。在部分 SDK 示例中，CosyVoice 与 Qwen-Audio-TTS 共用底层接口逻辑，但需指定对应的模型 ID 和音色列表。
    *   **参考文档**：[CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md)

3.  **其他模型 (Sambert & Qwen-TTS-Realtime)**
    *   **Sambert**：传统高性能 TTS 模型，仅支持北京地域。每个模型 ID 对应特定发音人（如 `sambert-zhinan-v1`），不支持独立的 `voice` 参数切换，而是通过 `model` 字段指定。
    *   **Qwen-TTS-Realtime**：基于 WebSocket 的实时合成接口，支持 `server_commit`（服务端自动分段）和 `commit`（客户端手动触发）两种模式。
    *   **参考文档**：[其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md)

## 关键参数配置

不同模型的参数结构略有差异，但核心控制参数如下：

### 通用任务参数 (`run-task`)
在建立连接后，客户端需发送 `run-task` 事件启动任务。关键字段包括：
*   **header.action**: 固定为 `run-task`。
*   **header.task_id**: UUID 格式，用于关联后续事件。
*   **payload.model**: 模型名称（如 `qwen-audio-3.1-tts-flash`）。
*   **payload.parameters.voice**: 音色 ID。**注意**：Sambert 模型不使用此参数，而是直接通过 `model` 指定发音人。
*   **payload.parameters.format**: 音频编码格式，可选 `pcm`, `wav`, `mp3` (默认), `opus`。
*   **payload.parameters.sample_rate**: 采样率，常见值为 8000, 16000, 22050 (默认), 24000, 44100, 48000 Hz。

> **注意**：对于 Qwen-Audio-TTS 和 CosyVoice，必须收到服务端返回的 `task-started` 事件后，才能通过 `continue-task` 发送待合成的文本内容。`run-task` 仅用于初始化配置。

### Qwen-TTS-Realtime 特有参数
该模型使用 `session.update` 事件而非标准的 `run-task` 流程来配置会话：
*   **mode**: `server_commit`（推荐，平衡延迟与质量）或 `commit`（最低延迟，需客户端管理句子完整性）。
*   **language_type**: 指定语种（如 `Chinese`, `English`）可显著提升单一语种下的合成质量，默认为 `Auto`。

## 使用方式与接入指南

### 1. WebSocket 接入
适用于大多数后端服务及前端应用。
*   **接口地址**：
    *   华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
    *   新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`
    *   Qwen-TTS-Realtime 专用地址：`wss://dashscope.aliyuncs.com/api-ws/v1/realtime` (北京) / `wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime` (新加坡)
*   **鉴权**：请求头中需包含 `Authorization: Bearer <your_api_key>`。
*   **数据通道**：文本通过 JSON 消息传输，音频数据通过二进制帧（Binary Frame）独立传输。

### 2. AOQ 接入
适用于移动端或需要更低网络开销的场景。
*   **机制**：客户端通过 Data 轨提交文本和任务事件，通过 Audio 轨接收合成语音。
*   **凭证获取**：需先调用 HTTP POST 接口获取连接凭证（Token/SID），再建立 WebRTC/MOQ 连接。
*   **参考文档**：[Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md)

### 3. SDK 支持
平台提供了多语言 SDK 简化开发：
*   **服务端/桌面端**：Python, Java, Node.js, C#, Ruby。
*   **移动端**：Android, iOS, HarmonyOS, Flutter。
*   **快速开始**：以 Python 为例，使用 `dashscope.Client` 初始化并调用 `client.audio.tts` 相关方法即可实现流式合成。

## 限制与注意事项

1.  **域名迁移建议**：阿里云百炼已推出业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），相比旧域名 `dashscope.aliyuncs.com` 能提供更优的性能和稳定性。建议所有新项目直接使用新域名。
2.  **地域限制**：
    *   **Sambert**：目前仅支持华北2（北京）地域。
    *   **Qwen-Audio-TTS/CosyVoice**：支持北京和新加坡等地域，具体取决于模型版本。
3.  **安全规范**：移动端应用严禁硬编码长期 API Key。应通过服务端生成临时 API Key 下发给客户端，或使用 AOQ 接入时的 Token 机制。
4.  **事件顺序**：严格遵守 `run-task` -> `task-started` -> `continue-task` (多次) -> `finish-task` -> `task-finished` 的状态机流转。乱序发送可能导致任务失败。
5.  **音色匹配**：`voice` 参数必须与所选 `model` 兼容。例如，CosyVoice 的音色不能用于 Qwen-Audio-TTS 模型，反之亦然。请查阅各模型对应的音色列表文档。

## 来源文档

- [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis)
- [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-api)
- [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-api)
- [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-server-events)
- [SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk)
- [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-python)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-java-ec88c8d98488df37.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)



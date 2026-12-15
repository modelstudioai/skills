# realtime api directory realtime tts model apis

百炼平台实时语音合成（Realtime TTS）API 目录提供了多种模型接入方式，主要涵盖 Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 及 Sambert 系列。这些接口支持通过 WebSocket 或 AOQ 协议进行双向流式交互，允许开发者在发送文本的同时接收音频数据，适用于实时对话、长文本边说边合等低延迟场景。

## 支持的模型与功能

### 1. Qwen-Audio-TTS
Qwen-Audio-TTS 是新一代大模型语音合成服务，支持系统音色、复刻音色及音色设计。其核心特性包括：
*   **双向流式交互**：客户端可分段发送文本，服务端实时返回音频分片及句子元信息。
*   **多格式输出**：支持 `pcm`、`wav`、`mp3`（默认）、`opus` 等编码格式。
*   **高保真采样率**：支持 8000Hz 至 48000Hz 的多种采样率配置。

详细的事件定义和参数说明请参考 [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md)。

### 2. CosyVoice
CosyVoice 提供高质量的自然语音合成能力，同样采用双向流式架构。它与 Qwen-Audio-TTS 共用大部分 SDK 接口逻辑，但在音色列表和部分高级参数上有所区别。CosyVoice 特别适用于需要特定风格音色（如新闻播报、情感表达）的场景。

### 3. Qwen-TTS-Realtime
该模型基于更底层的 Realtime API 协议，支持两种交互模式：
*   **ServerCommit 模式**：服务端自动判断合成时机，平衡延迟与质量，推荐大多数场景使用。
*   **Commit 模式**：客户端手动触发合成，延迟最低，但需自行管理句子完整性。

### 4. Sambert
Sambert 为传统高性能语音合成模型，仅支持北京地域。其特点是**不支持流式输入**，待合成文本需在 `run-task` 中一次性发送，适合短文本快速合成场景。

> **注意**：不同模型对地域的支持存在差异。例如，Sambert 仅支持华北2（北京），而 Qwen-Audio-TTS 和 CosyVoice 支持北京、新加坡及德国（法兰克福）等地域。请根据业务部署位置选择正确的 Endpoint。

## 关键参数与事件流程

所有基于 WebSocket 的 TTS 模型均遵循统一的事件交互流程，以 Qwen-Audio-TTS 为例：

1.  **启动任务 (`run-task`)**：建立连接后，客户端发送包含模型 ID、音色、采样率等配置的 `run-task` 事件。
    *   `task_id`: UUID 格式，用于关联后续事件。
    *   `voice`: 必填，指定音色 ID。
    *   `format`: 可选，默认 `mp3`。
    *   `sample_rate`: 可选，默认 `22050` (Hz)。
2.  **等待确认 (`task-started`)**：服务端返回 `task-started` 事件，标志任务启动成功。**必须收到此事件后才能发送文本**。
3.  **发送文本 (`continue-task`)**：客户端通过 `continue-task` 分段发送待合成文本。
4.  **接收结果 (`result-generated` & Audio)**：
    *   `result-generated`：返回句子开始、结束及时间戳等元信息。
    *   **音频数据**：通过独立通道传输。WebSocket 使用二进制帧，AOQ 使用 Audio Track。
5.  **结束任务 (`finish-task`)**：文本发送完毕后，客户端发送 `finish-task`，继续接收剩余音频直至收到 `task-finished`。

具体字段定义详见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 和 [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md)。

## 使用方式与 SDK 支持

### 接入协议
*   **WebSocket**：标准接入方式，适用于大多数后端服务及前端应用。
*   **AOQ (Audio over QUIC)**：针对移动端优化的低延迟协议，通过 Data 轨提交文本，Audio 轨接收语音。需导入对应平台的 AOQ SDK 及 Opus 插件。

### SDK 覆盖范围
百炼提供了丰富的官方 SDK，简化了底层协议处理：
*   **服务端语言**：Python, Java, Node.js, C#, Ruby。
*   **移动端/跨平台**：Android, iOS, HarmonyOS, Flutter。

以 Python SDK 调用 Qwen-Audio-TTS 为例，初始化 Client 时需指定 `workspace` 和 `region`，并通过 `client.audio.tts` 发起合成请求。Node.js SDK 则通过 `SpeechSynthesizer` 类实例化，支持 `synthesize`（一次性）和流式回调两种方式。

### 鉴权与域名迁移
*   **鉴权**：所有请求头需包含 `Authorization: Bearer <your_api_key>`。
*   **域名建议**：阿里云百炼已推出业务空间专属域名（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），相比通用域名 `dashscope.aliyuncs.com` 能提供更稳定的性能。建议新项目直接使用专属域名，旧项目逐步迁移。

## 限制与注意事项

1.  **并发与速率限制**：不同模型等级（Flash/Plus）可能有不同的 QPS 限制，具体配额请在控制台查看。
2.  **音色匹配**：`voice` 参数必须与所选 `model` 兼容。例如，Qwen-Audio-TTS 的音色不能直接用于 CosyVoice 模型。
3.  **SSML 支持**：部分模型（如 Sambert、CosyVoice）支持 SSML 标记语言以控制停顿、语速等，但 Qwen-Audio-TTS 目前主要依赖自然语言理解，SSML 支持情况需查阅最新文档。
4.  **安全最佳实践**：移动端应用严禁硬编码长期 API Key。应通过服务端生成临时 API Key 下发给客户端，以降低密钥泄露风险。
5.  **Sambert 特殊性**：Sambert 不支持 `continue-task` 和 `finish-task`，文本必须在 `run-task` 的 `input.text` 中一次性传入，且仅支持北京地域。

## 来源文档

- [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-api)
- [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events)
- [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-api)
- [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis)
- [SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-java-ec88c8d98488df37.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java)
- [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-python)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)



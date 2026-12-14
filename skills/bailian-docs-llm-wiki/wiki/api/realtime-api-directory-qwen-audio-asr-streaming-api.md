# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼平台提供的实时语音识别服务，支持通过 WebSocket 或 AOQ（Audio over QUIC）协议进行低延迟的双向流式交互。该 API 允许开发者在音频传输过程中实时获取中间结果和最终定稿，并支持热词、上下文增强及方言保留等高级功能。本文档汇总了接入方式、核心参数配置及多语言 SDK 的使用指南。

## 支持的模型与接入方式

目前主要支持 `qwen-audio-3.1-asr-flash-streaming` 和 `qwen-audio-3.0-asr-flash-streaming` 两个模型版本。其中 3.1 版本支持更丰富的 VAD（语音活动检测）配置和方言处理。

### 接入协议
*   **WebSocket**：适用于大多数后端服务及前端应用，通过二进制帧发送音频数据。详细接口地址及鉴权方式请参见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。
*   **AOQ (Audio over QUIC)**：专为移动端及弱网环境优化，通过 Audio Track 上传音频，Data Track 交换控制事件。具体建连流程参考 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)。

### 地域支持
服务部署在华北2（北京）、新加坡和德国（法兰克福）。建议使用业务空间专属域名以提升稳定性，例如北京地域格式为 `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`。

> **注意**：部分旧版文档或示例中可能仍使用通用域名 `dashscope.aliyuncs.com`，但官方强烈建议迁移至包含 WorkspaceId 的专属域名以获取更好的性能隔离。

## 关键参数配置

在启动任务时，需通过 `run-task` 事件设置音频格式、采样率及识别策略。以下是核心参数说明：

### 基础音频参数
*   **format**：必填。支持 `pcm`, `wav`, `mp3`, `opus`, `speex`, `aac`, `amr`。
    *   `opus`/`speex` 必须使用 Ogg 封装。
    *   `wav` 必须为 PCM 编码。
    *   `amr` 仅支持 AMR-NB。
*   **sample_rate**：必填。单位为 Hz，支持任意采样率，常见为 16000。

### 识别效果优化参数
*   **vocabulary / vocabulary_id**：
    *   `vocabulary`：即时热词，键值对形式 `{ "词": 权重 }`。权重范围 `[1, 5]` 或 `50`（超级热词，最多 50 个）。
    *   `vocabulary_id`：预编译热词列表 ID，适合跨请求复用。
    *   若同时配置，系统会合并两类热词，超过 2000 个时随机选取。
*   **context**：对话上下文数组，用于辅助识别专有名词。`user` 和 `assistant` 消息各最多 5 条，每轮文本总长度不超过 400 字符。
*   **keep_dialect**：布尔值，默认 `false`。设为 `true` 时保留方言表达，否则转写为普通话。**仅适用于 `qwen-audio-3.1-asr-flash-streaming`**。
*   **vad_model**：VAD 模型选择，默认 `far_field_meeting_16k`。可选 `near_meeting_16k`（近场，如耳麦、手机手持）。**仅适用于 `qwen-audio-3.1-asr-flash-streaming`**。
*   **max_sentence_silence**：VAD 断句静音阈值（ms），默认 800，范围 `[200, 6000]`。
*   **speech_noise_threshold**：语音与噪音判定阈值，范围 `[-1.0, 1.0]`。调整需谨慎，建议步长 0.1。

### 其他功能
*   **heartbeat**：是否启用心跳包。设为 `true` 可在持续发送静音音频时保持连接不中断。
*   **special_word_filter**：敏感词过滤规则 JSON 字符串，支持星号替换或移除。

## 使用方式与事件流程

标准的交互流程遵循“启动-传输-结束”的生命周期。客户端与服务端的事件定义详见 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) 和 [服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)。

### 1. 建立连接与启动任务
客户端发送 `run-task` 事件，包含模型名称、音频参数及输入配置。
*   **重要**：`run-task` 不携带音频数据。
*   等待服务端返回 `task-started` 事件后，方可开始发送音频。

### 2. 发送音频与接收结果
*   **发送**：通过 WebSocket 二进制帧或 AOQ Audio Track 持续发送音频流。
*   **接收**：服务端持续返回 `result-generated` 事件。
    *   `sentence_end=false`：中间结果，文本可能变化。
    *   `sentence_end=true`：句子最终定稿。
    *   `heartbeat=true`：心跳包，可跳过处理。
    *   `stash`：暂存的下一句预览内容，可用于实时展示但不作为最终依据。

### 3. 更新上下文（可选）
对于 `qwen-audio-3.1-asr-flash-streaming`，可在任务运行期间通过 `continue-task` 事件动态更新对话上下文，无需重启任务。

### 4. 结束任务
音频发送完毕后，客户端发送 `finish-task` 事件。继续接收剩余的 `result-generated` 事件，直到收到 `task-finished` 表示任务彻底结束。若发生错误，将收到 `task-failed`。

## SDK 集成指南

百炼提供了覆盖主流语言的 SDK，简化了 WebSocket 握手、事件解析及重连逻辑。

*   **Python**：使用 `dashscope.Client`，通过 `client.audio.asr.recognize_file` 处理本地文件或 `recognize` 创建双向流会话。
*   **Java**：使用 `Recognition` 类，支持非流式调用和基于回调的流式调用。
*   **Node.js**：使用 `RecognitionClient`，通过 `start()`, `sendAudio()`, `finish()` 方法控制生命周期。
*   **C#**：使用 `FunAsrSpeechTranscriber`，订阅 `SentenceEnd` 和 `PartialResult` 事件。
*   **移动端 (Android/iOS/HarmonyOS/Flutter)**：通常使用 NUI SDK 整合包，通过 `initialize`, `setParams`, `startDialog` 等接口进行配置。具体参数映射请参考各平台 SDK 文档。

> **注意**：不同 SDK 对参数的命名风格略有差异（如 Python 使用 snake_case，Node.js 使用 camelCase），但在底层协议中均映射到相同的 JSON 字段。请以对应语言的 SDK 文档为准。

## 限制与注意事项

1.  **计费模式差异**：
    *   `qwen-audio-3.0-asr-flash-streaming`：按音频时长（duration）计费。
    *   `qwen-audio-3.1-asr-flash-streaming`：按 Token 数（input_tokens, output_tokens）计费。
    *   读取用量时，优先从 `payload.usage` 获取，避免重复计量。
2.  **音频通道要求**：WebSocket 传输的音频必须为**单声道**。
3.  **超时机制**：若未启用 `heartbeat`，持续发送静音音频可能导致连接因超时而断开。建议在长时间静默场景下开启心跳保活。
4.  **敏感信息处理**：移动端应用严禁硬编码长期 API Key，应通过服务端生成临时 API Key 下发给客户端。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)



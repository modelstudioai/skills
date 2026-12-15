# realtime api directory realtime asr other models

百炼平台实时语音识别（Realtime ASR）目录下的“其他模型”主要包含 **Fun-ASR-Realtime**、**Qwen-ASR-Realtime** 和 **Paraformer** 三大系列。这些模型均支持通过 WebSocket 协议进行低延迟的流式音频转写，适用于会议记录、直播字幕、智能客服等场景。开发者可根据对语种支持、上下文增强能力及特定业务场景的需求选择合适的模型接入。

## 支持的模型与功能特性

### 1. Fun-ASR-Realtime
该模型是通用的实时语音识别服务，支持多种音频格式和高精度的中文及英文识别。其核心优势在于支持**上下文增强**，能够利用对话历史提升专有词汇的识别准确率。
*   **参考文档**：[Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md)
*   **关键能力**：支持 `run-task` 启动任务时传入 `context` 参数，用于辅助识别。注意仅 `fun-asr-realtime` 模型支持此功能。

### 2. Qwen-ASR-Realtime
基于通义千问大模型的语音识别能力，提供更强的语义理解潜力。它支持两种交互模式：**VAD 模式**（服务端自动断句，适合连续对话）和 **Manual 模式**（客户端控制断句，适合明确边界的场景）。
*   **参考文档**：[WebSocket 接入指南 (Qwen)](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md)
*   **限制说明**：该模型不返回转写文本的句级或字词级时间戳，VAD 事件中的时间仅用于描述语音活动状态。

### 3. Paraformer
阿里自研的高性能非自回归端到端语音识别模型，分为通用版 `paraformer-realtime-v2` 和电话专用版 `paraformer-realtime-8k-v2`。
*   **参考文档**：[Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md)
*   **语种支持**：`v2` 版本支持中文（含多种方言）、英、日、韩、德、法、俄等；`8k-v2` 版本主要针对中文电话场景优化。

## 关键参数配置

在建立连接并发送 `run-task` 指令时，需根据所选模型配置以下核心参数：

| 参数名 | 类型 | 说明 | 备注 |
| :--- | :--- | :--- | :--- |
| `model` | string | 模型 ID | 如 `fun-asr-realtime`, `qwen3-asr-flash-realtime`, `paraformer-realtime-v2` |
| `format` | string | 音频格式 | 支持 `pcm`, `wav`, `mp3`, `opus` 等。**注意**：Paraformer 使用 opus/speex 时必须为 Ogg 封装；wav 必须为 PCM 编码。 |
| `sample_rate` | integer | 采样率 (Hz) | 常见值为 16000。`paraformer-realtime-8k-v2` 仅支持 8000 Hz。 |
| `input.context` | array | 对话上下文 | **仅 Fun-ASR-Realtime 支持**。最多 5 条消息，每轮总长度不超过 400 字符。 |
| `parameters.vad_mode` | boolean/string | VAD 开关 | Qwen-ASR 默认开启 VAD，可切换为 Manual 模式由客户端控制。 |

> **注意**：不同模型对音频格式的约束略有差异。例如，Paraformer 对 `amr` 格式仅支持 AMR-NB 类型，而 Fun-ASR 和 Qwen-ASR 通常推荐标准的 PCM 或 WAV 输入以获得最佳兼容性。

## 使用方式与接入流程

所有模型均遵循标准的 WebSocket 双向通信流程：

1.  **建立连接**：使用 API Key 进行鉴权，连接到指定地域的 WebSocket 端点（如 `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`）。
2.  **启动任务**：发送 `run-task` 事件，设置模型、格式、采样率等参数。
3.  **等待确认**：接收服务端返回的 `task-started` 事件。
4.  **发送音频**：持续发送二进制音频数据（须为单声道）。
5.  **接收结果**：服务端推送 `result-generated` 事件，包含中间结果（`sentence_end=false`）和最终结果（`sentence_end=true`）。
6.  **结束任务**：发送 `finish-task` 事件，等待 `task-finished` 确认后关闭连接。

对于移动端开发，建议使用官方提供的 SDK（Android, iOS, HarmonyOS, Flutter），它们封装了上述底层 WebSocket 逻辑，提供了更简洁的接口（如 `startDialog`, `sendAudio`, `stopDialog`）。

## 限制与注意事项

*   **域名迁移建议**：阿里云百炼已推出业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`），相比旧域名 `dashscope.aliyuncs.com` 具有更高的稳定性和性能。建议新接入项目直接使用新域名。
    *   **参考文档**：[Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md)
*   **上下文截断规则**：在使用 Fun-ASR-Realtime 的上下文增强功能时，若传入的上下文超过限制，系统会自动保留最近的 5 条消息，并对超出字符限制的文本从末尾截断。
*   **心跳包处理**：在 `result-generated` 事件中，若 `heartbeat` 字段为 `true`，表示这是服务端发送的心跳包，客户端应跳过该结果的处理，避免误判为空句子。
*   **安全规范**：移动端应用严禁硬编码长期有效的 API Key。建议通过服务端生成临时 Token（有效期通常为 60 秒）下发给客户端进行鉴权，以降低密钥泄露风险。

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)
- [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-server-events)
- [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) · [官网](https://help.aliyun.com/zh/model-studio/websocket-for-paraformer-real-time-service)
- [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-websocket-sdk)
- [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-paraformer)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)



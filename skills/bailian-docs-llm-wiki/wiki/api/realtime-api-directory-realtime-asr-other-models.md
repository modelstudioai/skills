# realtime api directory realtime asr other models

百炼平台提供多种实时语音识别（ASR）模型，主要包括 Fun-ASR-Realtime、Qwen-ASR-Realtime 和 Paraformer。这些模型均支持通过 WebSocket 协议进行低延迟的流式音频转写，适用于会议记录、直播字幕及智能客服等场景。开发者可根据对多语言支持、上下文增强或特定采样率的需求选择合适的模型接入方式。

## 支持的模型与功能特性

### Fun-ASR-Realtime
Fun-ASR-Realtime 是通用的实时语音识别模型，支持任意采样率的音频输入。其核心优势在于支持**上下文增强**功能，允许客户端在 `run-task` 事件中传入对话历史，以提升专有词汇的识别准确率。根据 [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) 文档索引，该模型提供了完整的 API 参考及 SDK 支持。

> **注意**：仅 `fun-asr-realtime` 模型支持上下文参数。上下文消息中 `input_text` 和 `text` 类型各最多保留最近 5 条，且每轮文本总长度不超过 400 个字符，超出部分将从末尾截断。

### Qwen-ASR-Realtime
Qwen-ASR-Realtime 基于通义千问大模型能力，支持更广泛的语言种类（包括中文方言、英语、日语、韩语等 20+ 种语言）。它支持 VAD（语音活动检测）模式和 Manual 模式两种交互流程。VAD 模式下服务端自动断句，适合连续对话；Manual 模式由客户端控制断句，适合明确语句边界的场景。该模型不返回句级或字词级的时间戳，主要关注文本内容的实时输出。

### Paraformer
Paraformer 系列包含 `paraformer-realtime-v2` 和 `paraformer-realtime-8k-v2` 两个版本。前者支持任意采样率及多语种（含中文多方言），后者专为电话客服等 8kHz 窄带音频场景优化。Paraformer 默认支持标点符号预测和逆文本正则化（ITN），无需额外配置即可输出带有标点的规范文本。

## 关键参数与接口地址

所有模型均通过 WebSocket 连接访问，但不同模型的接口路径略有差异。请确保使用对应地域的业务空间专属域名以获得最佳性能。

| 模型 | 接口路径 (WebSocket) | 关键请求头 | 备注 |
| :--- | :--- | :--- | :--- |
| **Fun-ASR / Paraformer** | `/api-ws/v1/inference` | `Authorization: Bearer <API_KEY>` | 需发送 `run-task` 启动任务 |
| **Qwen-ASR-Realtime** | `/api-ws/v1/realtime` | `Authorization: Bearer <API_KEY>` | 需发送 `session.update` 配置会话 |

**通用请求头说明：**
*   `Authorization`: 必选，格式为 `Bearer <your_api_key>`。鉴权在握手阶段验证，无效 Key 将导致 HTTP 401/403 错误。
*   `X-DashScope-WorkSpace`: 可选，指定业务空间 ID。
*   `user-agent`: 可选，用于追踪客户端来源。

**音频格式要求：**
*   **Fun-ASR**: 支持 PCM, WAV, MP3, OPUS, SPEEX, AAC, AMR。其中 OPUS/SPEEX 必须使用 Ogg 封装，WAV 必须为 PCM 编码。
*   **Qwen-ASR**: 支持 `pcm` 和 `opus` 格式。默认采样率为 16000 Hz，若设置为 8000 Hz，服务端会升采样至 16000 Hz 处理，可能引入微小延迟。
*   **Paraformer**: 同 Fun-ASR，需注意特定格式的封装要求。

## 使用方式与交互流程

### 1. 建立连接与初始化
客户端首先建立 WebSocket 连接。对于 **Fun-ASR** 和 **Paraformer**，连接成功后需立即发送 `run-task` 事件以启动识别任务。对于 **Qwen-ASR-Realtime**，建议连接后立即发送 `session.update` 事件来配置音频格式、采样率及语言偏好，否则系统将使用默认配置。

### 2. 发送音频流
收到服务端返回的 `task-started` (Fun-ASR/Paraformer) 或确认事件后，客户端开始持续发送二进制音频数据。
*   **Fun-ASR/Paraformer**: 音频须为单声道。
*   **Qwen-ASR**: 支持 Base64 编码的音频片段或直接二进制流，具体取决于 SDK 实现。

### 3. 接收识别结果
服务端通过 `result-generated` 事件推送识别结果。
*   **中间结果**: `sentence_end=false`，文本内容可能会随后续音频输入而修正。
*   **最终结果**: `sentence_end=true`，表示该句子识别完成，文本定稿。
*   **心跳包**: 若 `heartbeat=true`，客户端可跳过该结果处理。

### 4. 结束任务
当音频发送完毕，客户端需发送 `finish-task` (Fun-ASR/Paraformer) 或关闭连接信号。服务端在处理完剩余音频后，会返回 `task-finished` 事件，标志着整个识别流程结束。

## SDK 支持与限制

百炼平台为上述模型提供了丰富的 SDK 支持，涵盖 Python, Java, C#, Ruby, Android, iOS, HarmonyOS 和 Flutter。

*   **Python/Java SDK**: 推荐用于后端服务集成。例如，[Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) 提供了 `recognize_file` 和 `recognize` 方法简化调用。
*   **移动端 SDK**: Android/iOS/HarmonyOS SDK 通常采用 NUI 框架，需通过 `initialize`、`setParams` 和 `startDialog` 等接口管理生命周期。移动端应用严禁硬编码长期 API Key，建议使用服务端生成的临时 Token。
*   **AOQ/WebRTC 接入**: Fun-ASR-Realtime 还支持通过 AOQ (Audio over QUIC) 或 WebRTC 协议接入，适用于弱网环境下的低延迟传输，需通过 POST 请求获取连接凭证。

> **注意**：不同 SDK 版本的最低要求可能不同。例如，Qwen-ASR-Realtime Java SDK 要求 DashScope SDK 版本不低于 2.22.5，而 Python SDK 要求不低于 2.0.1。请务必查阅最新 [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) 以确保兼容性。

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)
- [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-server-events)
- [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-websocket-sdk)
- [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-paraformer)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)
- [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) · [官网](https://help.aliyun.com/zh/model-studio/websocket-for-paraformer-real-time-service)



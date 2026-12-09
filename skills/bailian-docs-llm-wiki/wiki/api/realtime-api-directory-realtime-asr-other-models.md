# realtime api directory realtime asr other models

本页汇总百炼平台实时语音识别（Realtime ASR）中"其他模型"系列的 API 参考，涵盖 Fun-ASR-Realtime、Qwen-ASR-Realtime 和 Paraformer 三大模型族。这些模型均通过 WebSocket 协议提供流式语音转文字能力，但在事件协议、接入方式和功能特性上存在差异。开发者可根据场景需求选择合适的模型和 SDK 进行集成。

## 支持的模型与功能概览

### Fun-ASR-Realtime

Fun-ASR-Realtime 系列包含 `fun-asr-realtime` 和 `fun-asr-flash-8k-realtime` 两个模型。前者支持任意采样率，后者仅支持 8000 Hz。该系列采用 **Duplex 任务协议**（`run-task` / `finish-task`），支持上下文增强以提升专有词汇识别准确率。详见 [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md)。

接入方式包括：
- **WebSocket 直连**：适用于服务端集成
- **AOQ 接入**：适用于移动端低延迟场景，通过 Audio 轨上传音频、Data 轨收发事件
- **多语言 SDK**：Python、Java、C#、Ruby、Android、iOS、HarmonyOS、Flutter

### Qwen-ASR-Realtime

Qwen-ASR-Realtime 采用 **Session 会话协议**（`session.update` / `session.created`），支持 VAD 模式和 Manual 模式两种交互流程。典型模型为 `qwen3-asr-flash-realtime`。支持超过 20 种语言（中文含方言、粤语、英语、日语、韩语等），音频格式支持 PCM 和 Opus，采样率支持 16000 Hz 和 8000 Hz。详见 [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md)。

SDK 覆盖 Python 和 Java。

### Paraformer

Paraformer 系列推荐模型为 `paraformer-realtime-v2`（任意采样率）和 `paraformer-realtime-8k-v2`（8 kHz 专用）。同样采用 Duplex 任务协议，默认支持标点符号预测和逆文本正则化（ITN），支持定制热词。`paraformer-realtime-v2` 支持中文（含多种方言）、英文、日语、韩语、德语、法语、俄语。**仅支持华北2（北京）地域**。详见 [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md)。

SDK 覆盖 Python、Java、C#、Ruby、Android、iOS、HarmonyOS、Flutter。

## 关键参数对比

| 维度 | Fun-ASR-Realtime | Qwen-ASR-Realtime | Paraformer |
|------|------------------|--------------------|------------|
| **协议风格** | Duplex（`run-task`/`finish-task`） | Session（`session.update`） | Duplex（`run-task`/`finish-task`） |
| **WebSocket 路径** | `/api-ws/v1/inference` | `/api-ws/v1/realtime?model=<name>` | `/api-ws/v1/inference` |
| **音频格式** | pcm、wav 等 | pcm、opus | pcm、wav、mp3、opus、speex、aac、amr |
| **采样率** | 任意（flash-8k 仅 8kHz） | 16000 / 8000 | 任意（8k-v2 仅 8kHz） |
| **上下文增强** | ✅（仅 `fun-asr-realtime`） | — | — |
| **定制热词** | — | — | ✅ |
| **语义断句** | — | — | ✅ |
| **可用地域** | 华北2（北京）、新加坡 | 华北2（北京）、新加坡 | 仅华北2（北京） |

> **注意**：Fun-ASR-Realtime 和 Paraformer 的 C# SDK 中 `Model` 参数默认值均为 `qwen-audio-3.1-asr-flash-streaming`，这是共享 SDK 类的默认值，使用时必须显式指定为目标模型名称（如 `fun-asr-realtime` 或 `paraformer-realtime-v2`），否则会调用错误的模型。参见 [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) 和 [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md)。

## 使用方式

### WebSocket 接入地址

所有模型均使用业务空间专属域名，格式如下：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference      # Fun-ASR / Paraformer
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>  # Qwen-ASR
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/...        # 新加坡（Fun-ASR / Qwen-ASR）
```

将 `{WorkspaceId}` 替换为实际的业务空间 ID。请求头中必须携带 `Authorization: Bearer <your_api_key>`，鉴权在 WebSocket 握手阶段完成。

> **注意**：旧域名 `dashscope.aliyuncs.com` 和 `dashscope-intl.aliyuncs.com` 仍可使用，但官方建议迁移至新的业务空间专属域名以获得更好的性能和稳定性。

### Duplex 协议交互流程（Fun-ASR / Paraformer）

1. 建立 WebSocket 连接
2. 发送 `run-task` 指令（含 model、format、sample_rate 等参数）
3. 收到 `task-started` 后开始发送二进制音频帧（单声道）
4. 持续接收 `result-generated` 事件（`sentence_end=false` 为中间结果，`true` 为最终结果）
5. 音频发送完毕后发送 `finish-task`
6. 收到 `task-finished` 后关闭连接

### Session 协议交互流程（Qwen-ASR）

1. 建立 WebSocket 连接，收到 `session.created`
2. 发送 `session.update` 配置音频格式、采样率、语言等
3. 按 VAD 或 Manual 模式发送音频并接收识别结果
4. 结束时关闭会话

### SDK 快速示例

**Python（Fun-ASR-Realtime）**：通过 `dashscope.Client` 初始化，使用 `client.audio.asr.recognize_file` 识别本地文件或 `recognize` 创建流式会话。

**C#（通用）**：创建 `FunAsrSpeechTranscriber` 实例，订阅 `SentenceEnd` 事件，调用 `StartAsync` → `SendAudioAsync` → `StopAsync` 完成识别。

**Ruby**：创建 `DashScope::Speech::FunAsrSpeechTranscriber`，设置 `on_sentence_end` 回调，调用 `transcribe_pcm_file` 即可。

**移动端（Android/iOS/HarmonyOS/Flutter）**：统一遵循 initialize → setParams → startDialog → 音频回调 → stopDialog → release 的生命周期。

## 限制和注意事项

1. **音频要求**：所有模型均要求单声道音频输入。`format` 和 `sample_rate` 参数必须与实际音频一致。Paraformer 的 opus/speex 格式必须使用 Ogg 封装，wav 必须为 PCM 编码，amr 仅支持 AMR-NB。

2. **上下文增强限制**（Fun-ASR-Realtime）：`input_text` 和 `text` 类型消息各最多 5 条，每轮上下文文本总长度不超过 400 字符，超出部分从末尾截断。消息必须按对话轮次排列。

3. **API Key 安全**：服务端应用应将 API Key 配置到环境变量，禁止硬编码。移动端应用应使用临时 API Key（有效期 60 秒），由应用服务端生成后下发给客户端。

4. **地域隔离**：不同地域的 API Key 不互通。Paraformer 仅限华北2（北京）地域，Fun-ASR 和 Qwen-ASR 同时支持北京和新加坡。

5. **SDK 版本要求**：Qwen-ASR-Realtime Python SDK 要求 DashScope ≥ 2.0.1，Java SDK 要求 ≥ 2.22.5。Fun-ASR 和 Paraformer 建议安装最新版 SDK。

6. **AOQ 接入**：仅 Fun-ASR-Realtime 支持 AOQ 协议接入，需确认模型在 AOQ 支持范围内，并使用对应平台的 AOQ SDK 和 Opus 插件。

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)
- [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-server-events)
- [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) · [官网](https://help.aliyun.com/zh/model-studio/websocket-for-paraformer-real-time-service)
- [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-websocket-sdk)
- [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-paraformer)
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)



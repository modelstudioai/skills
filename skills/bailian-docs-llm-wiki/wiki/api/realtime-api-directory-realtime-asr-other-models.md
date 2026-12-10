# realtime api directory realtime asr other models

本页汇总百炼平台实时语音识别（Realtime ASR）中"其他模型"系列的 API 参考，涵盖 Fun-ASR-Realtime、Qwen-ASR-Realtime 和 Paraformer 三个模型族。这些模型均通过 WebSocket 协议提供流式语音转文字能力，但在事件协议、接入方式和功能特性上存在差异。开发者可根据场景需求选择合适的模型和 SDK 进行集成。

## 支持的模型与功能概览

根据[其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md)目录，当前包含以下三个模型系列：

| 模型系列 | 代表模型 ID | 核心特点 |
|---------|-----------|---------|
| **Fun-ASR-Realtime** | `fun-asr-realtime`、`fun-asr-flash-8k-realtime` | 支持上下文增强、AOQ 接入；任意采样率（8k 版仅 8kHz） |
| **Qwen-ASR-Realtime** | `qwen3-asr-flash-realtime` | 基于 Realtime API 协议（session.update 模式）；支持 VAD 和 Manual 两种交互模式；多语种 |
| **Paraformer** | `paraformer-realtime-v2`、`paraformer-realtime-8k-v2` | 经典 ASR 引擎；支持热词定制、语义断句；v2 支持任意采样率 |

### 语种支持

- **Qwen-ASR-Realtime**：中文（含方言）、粤语、英文、日语、韩语、德语、法语、俄语等 20+ 语种，通过 `session.input_audio_transcription.language` 指定。
- **Paraformer v2**：中文（含 18 种方言）、英文、日语、韩语、德语、法语、俄语。8k 版仅支持中文。
- **Fun-ASR-Realtime**：具体语种支持参见各模型文档。

## 接入方式与协议差异

### WebSocket 接口地址

三个模型系列使用不同的 WebSocket 路径：

| 模型系列 | WebSocket 路径 | 地域支持 |
|---------|---------------|---------|
| Fun-ASR-Realtime | `/api-ws/v1/inference` | 华北2（北京）、新加坡 |
| Qwen-ASR-Realtime | `/api-ws/v1/realtime?model=<model_name>` | 华北2（北京）、新加坡 |
| Paraformer | `/api-ws/v1/inference` | 仅华北2（北京） |

域名格式统一为 `wss://{WorkspaceId}.<region>.maas.aliyuncs.com`，需将 `{WorkspaceId}` 替换为实际业务空间 ID。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但建议迁移至业务空间专属域名以获得更好的性能和稳定性。详见 [WebSocket 接入指南（Fun-ASR）](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md)。

### 事件协议对比

**Fun-ASR-Realtime 与 Paraformer** 采用相同的任务式协议：

1. 客户端发送 `run-task` → 服务端返回 `task-started`
2. 客户端持续发送二进制音频帧
3. 服务端推送 `result-generated`（含中间结果和最终结果）
4. 客户端发送 `finish-task` → 服务端返回 `task-finished`

关键区别在于 Fun-ASR-Realtime 的 `run-task` 支持 `input.context` 字段用于上下文增强（仅 `fun-asr-realtime` 模型），而 Paraformer 的 `input` 固定为 `{}`。

**Qwen-ASR-Realtime** 采用 Realtime API 会话式协议：

1. 连接后服务端自动发送 `session.created`
2. 客户端发送 `session.update` 配置会话参数
3. 客户端通过 `input_audio_buffer.append` 发送 Base64 编码音频
4. 服务端推送转写结果事件
5. 支持 VAD 自动断句和 Manual 手动提交两种模式

详细事件定义参见 [Qwen-ASR-Realtime 客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) 和 [Qwen-ASR-Realtime 服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md)。

### AOQ 接入（仅 Fun-ASR-Realtime）

Fun-ASR-Realtime 额外支持通过 AOQ（Audio over QUIC）协议接入，适用于移动端低延迟场景。流程为：AppServer 获取连接凭证 → 客户端初始化 AOQ SDK → 通过 Audio 轨上传音频、Data 轨收发事件。详见 [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md)。

## 关键参数

### 音频格式与采样率

| 模型 | 支持格式 | 采样率要求 |
|------|---------|-----------|
| `fun-asr-realtime` | pcm, wav, opus 等 | 任意采样率 |
| `fun-asr-flash-8k-realtime` | pcm, wav, opus 等 | 仅 8000 Hz |
| `qwen3-asr-flash-realtime` | pcm, opus | 16000 Hz（默认）或 8000 Hz |
| `paraformer-realtime-v2` | pcm, wav, mp3, opus, speex, aac, amr | 任意采样率 |
| `paraformer-realtime-8k-v2` | 同上 | 仅 8000 Hz |

> **注意**：Paraformer 对音频封装有额外约束——opus/speex 必须使用 Ogg 封装，wav 必须为 PCM 编码，amr 仅支持 AMR-NB。Qwen-ASR-Realtime 设置 8000 Hz 时服务端会升采样到 16000 Hz，可能引入微小延迟。

### 通用请求头

所有模型的 WebSocket 握手均需以下请求头：

| 参数 | 必选 | 说明 |
|------|-----|------|
| `Authorization` | 是 | `Bearer <your_api_key>` |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据合规检测，如非必要勿启用 |

鉴权在握手阶段验证，API Key 无效将返回 HTTP 401/403。

### Fun-ASR 上下文增强参数

`fun-asr-realtime` 模型支持在 `run-task` 的 `payload.input.context` 中传入对话上下文以提升专有词汇识别率：
- `input_text` 和 `text` 类型消息各最多 5 条
- 每轮上下文文本总长度不超过 400 字符
- 消息须按对话轮次排列，`user` 在 `assistant` 之前

### Paraformer 特色参数

- **语义断句**（`semantic_punctuation_enabled`）：基于语义而非纯静音进行断句
- **VAD 静音阈值**（`max_sentence_silence`）：控制断句灵敏度，单位毫秒
- **定制热词**：通过独立的热词 API 配置，提升特定词汇识别率

## SDK 支持矩阵

| 语言/平台 | Fun-ASR-Realtime | Qwen-ASR-Realtime | Paraformer |
|-----------|:---:|:---:|:---:|
| Python | ✅ | ✅ | ✅ |
| Java | ✅ | ✅ | ✅ |
| C# | ✅ | ❌ | ✅ |
| Ruby | ✅ | ❌ | ✅ |
| Android | ✅ | ❌ | ✅ |
| iOS | ✅ | ❌ | ✅ |
| HarmonyOS | ✅ | ❌ | ✅ |
| Flutter | ✅ | ❌ | ✅ |

Python SDK 统一使用 `dashscope.Client`，通过 `workspace` 和 `region` 参数自动决定端点。Java SDK 需手动设置 `Constants.baseWebsocketApiUrl`。

> **注意**：C#/Ruby SDK 中 Fun-ASR 和 Paraformer 共用 `FunAsrSpeechTranscriber` 类，通过 `Model` 参数切换模型。该类的默认 Model 值为 `qwen-audio-3.1-asr-flash-streaming`，使用时务必显式指定目标模型 ID。

### 快速示例（Python / Fun-ASR）

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
# 使用 client.audio.asr.recognize_file 或 recognize 进行识别
```

### 快速示例（C# / Paraformer）

```csharp
await using var client = new FunAsrSpeechTranscriber(new FunAsrTranscriberOptions
{
    Model = "paraformer-realtime-v2",
    Url = "wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference",
    Format = "wav",
    SampleRate = 16000,
});
client.SentenceEnd += (_, e) => Console.WriteLine(e.Sentence.Text);
await client.StartAsync();
// 循环发送音频帧...
await client.StopAsync();
```

## 限制与注意事项

1. **地域限制**：Paraformer 仅支持华北2（北京）地域，Fun-ASR 和 Qwen-ASR 同时支持北京和新加坡。不同地域的 API Key 不互通。

2. **音频要求**：所有模型均要求单声道音频。发送音频时需按实时节奏推送，避免一次性灌入大量数据。

3. **移动端安全**：Android/iOS/HarmonyOS/Flutter 应用禁止硬编码长期 API Key，应由服务端生成临时 API Key（有效期 60 秒）下发给客户端。

4. **SDK 版本要求**：Qwen-ASR-Realtime Python SDK 要求 DashScope ≥ 2.0.1，Java SDK 要求 ≥ 2.22.5。Fun-ASR 和 Paraformer 建议使用最新版 SDK。

5. **中间结果与最终结果**：`result-generated` 事件中 `sentence_end=false` 为中间结果（文本可能变化），`sentence_end=true` 为最终定稿。业务逻辑应以最终结果为准。

6. **心跳包处理**：Fun-ASR 的 `result-generated` 中若 `heartbeat=true`，应跳过该结果不做业务处理。

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)
- [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-server-events)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-websocket-sdk)
- [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-paraformer)
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) · [官网](https://help.aliyun.com/zh/model-studio/websocket-for-paraformer-real-time-service)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)



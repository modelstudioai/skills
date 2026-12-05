# realtime api directory realtime asr other models

本页汇总百炼平台实时语音识别（Realtime ASR）中除 Qwen-Audio-ASR 系列之外的三类模型：Fun-ASR-Realtime、Qwen-ASR-Realtime 和 Paraformer。三者均通过 WebSocket 提供流式音频转写能力，但在协议风格、支持地域、采样率约束和 SDK 覆盖范围上存在差异，开发者需根据场景选择合适的模型与接入方式。

## 支持的模型与功能概览

| 模型系列 | 代表模型 ID | 协议风格 | 支持地域 | 接入方式 |
|---|---|---|---|---|
| Fun-ASR-Realtime | `fun-asr-realtime`、`fun-asr-flash-8k-realtime` | DashScope duplex（run-task / finish-task） | 华北2（北京）、新加坡 | WebSocket、AOQ |
| Qwen-ASR-Realtime | `qwen3-asr-flash-realtime` | OpenAI Realtime 风格（session.update 等） | 华北2（北京）、新加坡 | WebSocket |
| Paraformer | `paraformer-realtime-v2`、`paraformer-realtime-8k-v2` | DashScope duplex（run-task / finish-task） | 仅华北2（北京） | WebSocket |

各模型的详细 API 入口见 [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md)。

### Fun-ASR-Realtime

- `fun-asr-realtime`：支持任意采样率，支持上下文增强（context），可提升专有词汇识别准确率。
- `fun-asr-flash-8k-realtime`：仅支持 8000 Hz 采样率，适用于电话客服等场景。
- 额外支持 AOQ（基于 WebRTC/MoQ）接入，适合移动端低延迟场景。

### Qwen-ASR-Realtime

- 采用类 OpenAI Realtime API 的事件协议（`session.update`、`input_audio_buffer.append` 等）。
- 支持 VAD 模式和 Manual 模式两种交互流程。
- 支持 20+ 语种，包括中文（含方言）、粤语、英语、日语、韩语等。
- 音频格式支持 `pcm` 和 `opus`，采样率支持 16000 Hz 和 8000 Hz。

### Paraformer

- `paraformer-realtime-v2`（推荐）：支持任意采样率，覆盖中文（含 18 种方言）、英文、日语、韩语、德语、法语、俄语。
- `paraformer-realtime-8k-v2`（推荐）：仅支持 8 kHz，面向电话客服场景，仅支持中文。
- 默认支持标点符号预测和逆文本正则化（ITN），无需额外配置。
- 支持定制热词。

## 关键参数

### WebSocket 接口地址

**Fun-ASR-Realtime 和 Paraformer** 使用相同的 URL 路径：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference  # 仅 Fun-ASR
```

**Qwen-ASR-Realtime** 使用不同路径，且模型通过查询参数指定：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>
```

详见 [WebSocket 接入指南（Fun-ASR）](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) 和 [WebSocket 接入指南（Qwen-ASR）](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md)。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但官方建议迁移至业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`，以获得更好的性能和稳定性。

### 请求头（通用）

| 参数 | 必选 | 说明 |
|---|---|---|
| `Authorization` | 是 | `Bearer <your_api_key>` |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据合规检测，默认不启用 |

鉴权在 WebSocket 握手阶段完成，API Key 无效时返回 HTTP 401/403。

### Fun-ASR-Realtime / Paraformer 核心事件参数

**客户端事件**（参见 [Fun-ASR 客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md)）：

- `run-task`：启动任务，设置 `model`、`format`、`sample_rate` 等。`header.streaming` 固定为 `duplex`。
- `finish-task`：通知服务端音频发送完毕。
- 二进制帧：单声道音频数据，须在收到 `task-started` 后发送。

**服务端事件**：

- `task-started`：任务就绪，可开始送音频。
- `result-generated`：识别结果。`sentence_end=false` 为中间结果，`sentence_end=true` 为最终结果。`heartbeat=true` 时为心跳包，可跳过。
- `task-finished`：任务正常结束。
- `task-failed`：任务异常。

### Qwen-ASR-Realtime 核心事件参数

**客户端事件**（参见 [Qwen-ASR 客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md)）：

- `session.update`：连接建立后首先发送，配置 `input_audio_format`（pcm/opus）、`sample_rate`（16000/8000）、`language` 等。
- `input_audio_buffer.append`：发送 Base64 编码的音频数据。
- `input_audio_buffer.commit`：Manual 模式下手动提交音频缓冲区。

**服务端事件**：

- `session.created`：连接成功后的首个事件，包含默认配置。
- `error`：错误事件，包含 `error.code`、`error.message` 等字段。

### 音频格式约束

| 模型 | 支持格式 | 采样率 |
|---|---|---|
| `fun-asr-realtime` | pcm、wav、mp3、opus 等 | 任意 |
| `fun-asr-flash-8k-realtime` | 同上 | 仅 8000 Hz |
| `qwen3-asr-flash-realtime` | pcm、opus | 16000 / 8000 Hz |
| `paraformer-realtime-v2` | pcm、wav、mp3、opus、speex、aac、amr | 任意 |
| `paraformer-realtime-8k-v2` | 同上 | 仅 8000 Hz |

Paraformer 的 opus/speex 必须使用 Ogg 封装，wav 必须为 PCM 编码，amr 仅支持 AMR-NB。

## 使用方式

### SDK 覆盖

| 语言/平台 | Fun-ASR-Realtime | Qwen-ASR-Realtime | Paraformer |
|---|---|---|---|
| Python | ✅ | ✅ | ✅ |
| Java | ✅ | ✅ | ✅ |
| C# | ✅ | ❌ | ✅ |
| Ruby | ✅ | ❌ | ✅ |
| Android | ✅ | ❌ | ✅ |
| iOS | ✅ | ❌ | ✅ |
| HarmonyOS | ✅ | ❌ | ✅ |
| Flutter | ✅ | ❌ | ✅ |

完整 SDK 列表见 [Fun-ASR SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md)、[Qwen-ASR SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) 和 [Paraformer SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md)。

### Python 快速示例（Fun-ASR-Realtime）

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
# 使用 client.audio.asr.recognize_file 识别本地文件
# 或 client.audio.asr.recognize 创建双向流式会话
```

SDK 版本要求：DashScope Python SDK ≥ 2.0.1；Qwen-ASR-Realtime Java SDK ≥ 2.22.5。

### C# 快速示例（Fun-ASR / Paraformer 共用接口）

```csharp
await using var client = new FunAsrSpeechTranscriber(new FunAsrTranscriberOptions
{
    Model = "fun-asr-realtime",  // 或 "paraformer-realtime-v2"
    Url = "wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference",
    Format = "wav",
    SampleRate = 16000,
});
client.SentenceEnd += (_, e) => Console.WriteLine(e.Sentence.Text);
await client.StartAsync();
// 循环 SendAudioAsync ...
await client.StopAsync();
```

### AOQ 接入（仅 Fun-ASR-Realtime）

AOQ 基于 WebRTC/MoQ 协议，客户端通过 Audio 轨上传音频、Data 轨收发事件。流程：AppServer 获取连接凭证 → 客户端初始化 AOQ SDK → 建连并发布/订阅媒体轨 → 通过 Data 轨发送 run-task 等事件。详见 [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md)。

## 限制和注意事项

1. **地域限制**：Paraformer 仅支持华北2（北京）地域，不可在新加坡使用。Fun-ASR-Realtime 和 Qwen-ASR-Realtime 同时支持北京和新加坡。

2. **上下文增强**：仅 `fun-asr-realtime` 模型支持 `input.context` 字段。上下文消息（`input_text` 和 `text` 类型）各最多 5 条，每轮文本总长度不超过 400 字符。

3. **采样率匹配**：`sample_rate` 参数必须与实际输入音频一致。8k 专用模型（`fun-asr-flash-8k-realtime`、`paraformer-realtime-8k-v2`）不接受非 8000 Hz 输入。Qwen-ASR-Realtime 设置 8000 Hz 时服务端会升采样到 16000 Hz，可能引入微小延迟。

4. **移动端安全**：Android / iOS / HarmonyOS / Flutter 应用禁止硬编码长期 API Key，应由服务端生成临时 API Key（有效期 60 秒）下发给客户端。

5. **协议差异**：Fun-ASR-Realtime 和 Paraformer 使用 DashScope duplex 协议（`run-task` → 二进制音频 → `finish-task`），而 Qwen-ASR-Realtime 使用类 OpenAI Realtime 协议（`session.update` → `input_audio_buffer.append`）。两者事件结构不兼容，切换模型时需同步修改客户端逻辑。

> **注意**：C# SDK 中 `FunAsrTranscriberOptions.Model` 的默认值为 `qwen-audio-3.1-asr-flash-streaming`（属于 Qwen-Audio-ASR 系列而非本目录模型），使用 Fun-ASR 或 Paraformer 时必须显式指定正确的模型 ID。

6. **音频发送节奏**：客户端应按音频实际播放速率发送数据（如每 100ms 发送 3200 字节 @16kHz/16bit），避免一次性灌入大量数据导致服务端缓冲溢出或识别质量下降。

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)
- [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-server-events)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)
- [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) · [官网](https://help.aliyun.com/zh/model-studio/websocket-for-paraformer-real-time-service)
- [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-websocket-sdk)
- [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-paraformer)
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)



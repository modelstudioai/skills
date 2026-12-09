# realtime api directory realtime asr other models

本页面汇总百炼平台 Realtime API 目录下「其他模型」类实时语音识别（ASR）服务的接入方式，涵盖 Fun-ASR-Realtime、Qwen-ASR-Realtime 和 Paraformer 三个模型系列。三者均通过 WebSocket 提供流式语音转写能力，但在协议风格、支持地域、音频格式和 SDK 覆盖面上存在差异，开发者可按场景选型。目录索引见 [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md)。

## 支持的模型与功能

| 模型系列 | 代表模型 ID | 协议风格 | 支持地域 | 特点 |
| --- | --- | --- | --- | --- |
| Fun-ASR-Realtime | `fun-asr-realtime`、`fun-asr-flash-8k-realtime` | DashScope duplex（run-task / finish-task） | 华北2（北京）、新加坡 | 支持上下文增强（仅 `fun-asr-realtime`）；额外支持 AOQ 接入 |
| Qwen-ASR-Realtime | `qwen3-asr-flash-realtime` | OpenAI Realtime 风格（session.update 等事件） | 华北2（北京）、新加坡 | 支持 VAD / Manual 两种交互模式，多语种识别 |
| Paraformer | `paraformer-realtime-v2`（推荐）、`paraformer-realtime-8k-v2`（推荐） | DashScope duplex（run-task / finish-task） | 仅华北2（北京） | 默认支持标点预测与 ITN，支持定制热词，中文方言覆盖广 |

各系列的接口文档入口：[Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md)、[Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md)、[Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md)。

### 采样率与语种要点

- `fun-asr-realtime` 支持任意采样率；`fun-asr-flash-8k-realtime` 仅支持 8000 Hz。
- Qwen-ASR-Realtime 支持 16000 / 8000 Hz（默认 16000）。设为 8000 时服务端会先升采样到 16000 Hz 再识别，可能引入微小延迟，建议仅在源音频为 8 kHz（如电话线路）时使用。语种通过 `session.input_audio_transcription.language` 指定，覆盖中（含方言）、粤、英、日、韩、德、法、俄等二十余种。
- `paraformer-realtime-v2` 支持任意采样率，语种含中文（普通话及多种方言）、英、日、韩、德、法、俄；`paraformer-realtime-8k-v2` 仅支持 8 kHz、仅中文。详见 [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) 中的模型列表。

## 接口地址与鉴权

所有服务均使用 `wss://` 协议，推荐使用业务空间专属域名（`{WorkspaceId}` 替换为真实 Workspace ID）：

| 系列 | 华北2（北京） | 新加坡 |
| --- | --- | --- |
| Fun-ASR-Realtime / Paraformer | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference` | Fun-ASR 另有 `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`；Paraformer 不支持 |
| Qwen-ASR-Realtime | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>` | `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>` |

注意路径差异：Fun-ASR / Paraformer 走 `/api-ws/v1/inference`，模型在任务事件的 `payload.model` 中指定；Qwen-ASR-Realtime 走 `/api-ws/v1/realtime`，模型通过 URL 查询参数 `model` 指定。详见 [WebSocket 接入指南（Qwen-ASR-Realtime）](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md)。

请求头（三个系列一致）：

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <your_api_key>`，握手阶段验证，无效或缺失返回 HTTP 401/403 |
| `user-agent` | 否 | 客户端标识 |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据合规检测开关，如非必要请勿启用 |

> **注意**：多篇文档提示旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可正常使用，但官方建议迁移至业务空间专属域名以获得更好的性能与稳定性。新代码请直接使用新域名。

## 关键参数与事件协议

### Fun-ASR-Realtime / Paraformer（duplex 协议）

交互流程：建立连接 → 发送 `run-task` → 收到 `task-started` 后发送二进制音频（须单声道）→ 持续接收 `result-generated` → 发送 `finish-task` → 收到 `task-finished`。失败时服务端推送 `task-failed`。

`run-task` 关键字段（详见 [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) 与 [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md)）：

- `header.action` = `run-task`，`header.task_id` 为客户端生成的 UUID，`header.streaming` = `duplex`
- `payload.task_group` = `audio`，`payload.task` = `asr`，`payload.function` = `recognition`，`payload.model` 为模型名
- `payload.parameters.format` / `sample_rate`：音频格式与采样率，须与实际输入一致
- Fun-ASR 的 `payload.input.context`（可选）：对话上下文，用于提升专有词汇识别准确率，**仅 `fun-asr-realtime` 支持**。`input_text` 和 `text` 类型消息各最多 5 条（超出保留最近 5 条），每轮 user + assistant 文本总长不超过 400 字符（超出从末尾截断），且必须按对话轮次排列、user 在对应 assistant 之前。Paraformer 的 `input` 固定为 `{}`。

Paraformer 音频格式约束：支持 `pcm`、`wav`、`mp3`、`opus`、`speex`、`aac`、`amr`；其中 opus/speex 必须 Ogg 封装，wav 必须 PCM 编码，amr 仅支持 AMR-NB。

`result-generated` 结果结构（两系列基本一致）：`payload.output.sentence` 包含 `begin_time` / `end_time`（毫秒）、`text`、`sentence_begin`、`sentence_end`。`sentence_end=false` 为中间结果（文本可能变化），`sentence_end=true` 为最终定稿。Fun-ASR 结果中的 `heartbeat=true` 表示心跳包，可跳过。Paraformer 在句子结束时于 `usage.duration` 返回计费时长。

### Qwen-ASR-Realtime（Realtime 事件协议）

连接成功后服务端首先推送 `session.created`（含默认配置）。客户端建议立即发送 `session.update` 更新会话配置（未发送则使用默认配置），关键参数（详见 [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md)）：

| 参数 | 说明 |
| --- | --- |
| `session.input_audio_format` | `pcm`（默认）或 `opus` |
| `session.sample_rate` | `16000`（默认）或 `8000` |
| `session.input_audio_transcription.language` | 源语言代码，如 `zh`、`yue`、`en`、`ja` 等 |

支持 VAD 模式（服务端自动断句）和 Manual 模式（客户端手动控制提交）。出错时服务端推送 `error` 事件，含 `error.type` / `code` / `message` / `param` / `event_id`，按平台错误码文档处理。

## 使用方式

### SDK 覆盖

| 语言/平台 | Fun-ASR-Realtime | Qwen-ASR-Realtime | Paraformer |
| --- | --- | --- | --- |
| Python | ✅（`client.audio.asr`） | ✅（DashScope ≥ 2.0.1） | ✅ |
| Java | ✅ | ✅（DashScope ≥ 2.22.5） | ✅ |
| C# / Ruby | ✅ | — | ✅ |
| Android / iOS / HarmonyOS / Flutter | ✅ | — | ✅ |

SDK 索引见 [Fun-ASR-Realtime SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) 与 [Paraformer SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md)。

> **注意**：[WebSocket 接入指南（Paraformer）](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) 中写有"DashScope SDK 目前仅支持 Java 和 Python"，但同目录 SDK 参考已列出 C#、Ruby、Android、iOS、HarmonyOS、Flutter 等实现，该表述已过时，请以 SDK 参考页为准。

### Python 快速开始（Fun-ASR / Paraformer 通用）

Python SDK 中 Streaming、Message 和 Fun-ASR-Realtime 均使用 `client.audio.asr`：`recognize_file` 识别本地文件，`recognize` 创建双向流式会话。端点由 `Client` 的 `workspace` 与 `region` 自动决定：

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",   # 替换为真实业务空间 ID
    region="cn-beijing",
)
```

完整示例见 [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md)。

### C# 示例（Fun-ASR / Paraformer 共用 Transcriber 类）

```csharp
using DashScope.Speech;

await using var client = new FunAsrSpeechTranscriber(new FunAsrTranscriberOptions
{
    Model = "fun-asr-realtime",  // Paraformer 改为 paraformer-realtime-v2
    Url = "wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference",
    Format = "wav",
    SampleRate = 16000,
});
client.SentenceEnd += (_, e) => Console.WriteLine(e.Sentence.Text);

await client.StartAsync();
// 循环 SendAudioAsync 按播放节奏上行音频帧...
await client.StopAsync();
```

调用步骤：创建实例并订阅事件 → `StartAsync`（内部发送 run-task 并等待 task-started）→ `SendAudioAsync` 持续送音频 → 在 `SentenceBegin` / `PartialResult` / `SentenceEnd` 获取结果（以 `SentenceEnd` 定稿为准）→ `StopAsync` 等待 task-finished → `DisposeAsync` 释放连接。可选参数包括 `MaxSentenceSilence`（VAD 静音断句阈值，ms）、`SemanticPunctuationEnabled`（语义断句，Paraformer）等，`null` 时不下发。参见 [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md)。

> **注意**：C# SDK 文档中 `FunAsrTranscriberOptions.Model` 的默认值标注为 `qwen-audio-3.1-asr-flash-streaming`，并非本系列模型。使用 Fun-ASR / Paraformer 时务必显式指定 `Model`，不要依赖默认值。

### Qwen-ASR-Realtime Java 示例要点

使用 `OmniRealtimeParam.builder().model("qwen3-asr-flash-realtime")` 构建参数，音频建议 PCM16、16 kHz、单声道。MP3/WAV 可用 ffmpeg 转换：

```bash
ffmpeg -i your_audio.mp3 -ar 16000 -ac 1 -f s16le your_audio_file.pcm
```

详见 [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) 与 [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md)。

### 移动端 SDK 通用流程

Android / iOS / HarmonyOS / Flutter 的 Fun-ASR 与 Paraformer SDK 共用 NUI 会话接口，流程一致：初始化（`initialize` / `nui_initialize`，设置连接与控制参数）→ `setParams` 设置模型与识别效果参数 → `startDialog` 启动 → 在 `onNuiAudioStateChanged` 中管理录音设备 → 在 `onNuiNeedAudioData` 回调供音频或主动 `updateAudio` 推送 → 在 `onNuiEventCallback` 获取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release` 释放资源。Flutter 侧通过 `nls_config.model` 切换模型，示例工程要求 Dart ≥ 3.4 且 < 4.0。参考 [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) 与 [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md)。

### AOQ 接入（仅 Fun-ASR-Realtime）

除 WebSocket 外，Fun-ASR-Realtime 还支持 AOQ 接入：客户端通过 Audio 轨上传音频、Data 轨收发任务事件。流程为：AppServer 调用 `POST https://{endpoint}/api/v1/webrtc/inference?model=fun-asr-realtime`（携带 `x-dashscope-rtc-transport: moq` 头）获取建连凭证 → 将 `aoqTokenForClient`、`sid`、`certFingerprint`、`relayEndpoints` 等下发客户端 → 客户端用 AOQ SDK 建连并发布 Audio/Data 轨。API Key 仅保存在 AppServer；使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`。详见 [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md)。

## 限制和注意事项

1. **地域限制**：Paraformer 仅支持华北2（北京）；Fun-ASR-Realtime 与 Qwen-

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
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
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)



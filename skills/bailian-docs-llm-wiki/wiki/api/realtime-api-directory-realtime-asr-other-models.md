# realtime api directory realtime asr other models

本页汇总百炼 Realtime API 中「实时语音识别 · 其他模型」目录下的三个模型系列：Fun-ASR-Realtime、Qwen-ASR-Realtime 和 Paraformer。三者都通过 WebSocket 流式上行音频、流式下行识别文本，但事件协议分为两类：Fun-ASR 与 Paraformer 使用 `run-task`/`task-started` 的任务式 duplex 协议，Qwen-ASR-Realtime 使用 `session.update`/`session.created` 的 Realtime 会话式协议。目录索引见 [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md)。

## 支持的模型与功能

| 系列 | 主要模型 ID | 采样率 | 特点 |
| --- | --- | --- | --- |
| Fun-ASR-Realtime | `fun-asr-realtime`、`fun-asr-flash-8k-realtime` | `fun-asr-realtime` 任意采样率；`fun-asr-flash-8k-realtime` 仅 8000 Hz | 支持句级时间戳；仅 `fun-asr-realtime` 支持上下文增强（`input.context`） |
| Qwen-ASR-Realtime | `qwen3-asr-flash-realtime` | 16000 / 8000 Hz | 多语种（zh/yue/en/ja/ko/ru/fr/…）；VAD 与 Manual 两种断句模式；**不返回句级/字词级时间戳** |
| Paraformer | `paraformer-realtime-v2`、`paraformer-realtime-8k-v2` | v2 任意采样率；8k-v2 仅 8000 Hz | 默认支持标点预测与 ITN；支持定制热词；v2 覆盖中文方言与英日韩德法俄 |

模型能力与选型细节分别见 [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md)、[Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md)、[Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md)。

## 接入地址与鉴权

推荐使用业务空间专属域名，`{WorkspaceId}` 替换为业务空间 ID，API Key 必须与地域匹配。

| 系列 | 华北2（北京） | 新加坡 |
| --- | --- | --- |
| Fun-ASR-Realtime / Paraformer | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference` | Fun-ASR 支持 `ap-southeast-1`；Paraformer 文档仅列出北京 |
| Qwen-ASR-Realtime | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime` | `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime` |

请求头（三者一致）：

- `Authorization: Bearer <api_key>`（必选，握手阶段校验，失败返回 HTTP 401/403）
- `user-agent`（可选，客户端标识）
- `X-DashScope-WorkSpace`（可选，业务空间 ID）
- `X-DashScope-DataInspection`（可选，数据合规检测，非必要勿启用）

详见 [WebSocket 接入指南（Fun-ASR）](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) 与 [WebSocket 接入指南（Qwen-ASR-Realtime）](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md)。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移到业务空间专属域名。各 SDK 文档中的示例地址已使用新域名，混用时注意地域与 API Key 一致。

## 交互流程与关键参数

### Fun-ASR / Paraformer：任务式 duplex 协议

流程：建连 → 发送 `run-task` → 收到 `task-started` → 发送二进制音频（单声道）并持续接收 `result-generated` → 发送 `finish-task` → 收到 `task-finished`（失败为 `task-failed`）。

`run-task` 关键字段（见 [Paraformer 客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md)、[Fun-ASR 客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md)）：

- `header.action=run-task`、`header.task_id`（UUID，客户端生成）、`header.streaming=duplex`
- `payload.task_group=audio`、`task=asr`、`function=recognition`、`model=<模型 ID>`
- `payload.input`：Paraformer 固定 `{}`；Fun-ASR 不携带上下文时传 `{}`，`fun-asr-realtime` 可传 `context`
- `payload.parameters.format`：`pcm`/`wav`/`mp3`/`opus`/`speex`/`aac`/`amr`；`sample_rate` 须与实际音频一致
  - Paraformer 约束：opus/speex 必须 Ogg 封装，wav 必须 PCM 编码，amr 仅 AMR-NB

上下文增强限制（仅 `fun-asr-realtime`）：`input_text` 与 `text` 类型消息各最多 5 条（超出保留最近 5 条）；每轮 `user`+`assistant` 文本总长不超过 400 字符，超出从末尾截断；消息须按对话轮次排列，`user` 在对应 `assistant` 之前。

服务端 `result-generated` 的 `payload.output.sentence` 含 `begin_time`/`end_time`（ms）、`text`、`sentence_begin`、`sentence_end`、`heartbeat`。`heartbeat=true` 为心跳包可跳过；`sentence_end=false` 为中间结果，`true` 为定稿。Paraformer 在 `sentence_end=true` 时通过 `usage.duration` 返回计费时长，中间结果 `usage` 为 `null`（见 [Paraformer 服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md)）。

### Qwen-ASR-Realtime：会话式 Realtime 协议

建连后服务端先下发 `session.created`（含默认配置），客户端建议立即发送 `session.update` 覆盖配置；未发送则使用默认值。关键 `session` 字段（见 [Qwen-ASR-Realtime 客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md)）：

| 字段 | 默认值 | 说明 |
| --- | --- | --- |
| `input_audio_format` | `pcm` | 支持 `pcm`、`opus` |
| `sample_rate` | `16000` | 支持 `16000`、`8000`；设 8000 时服务端先升采样到 16 kHz，会引入微小延迟，仅建议源音频为 8 kHz（如电话线路）时使用 |
| `input_audio_transcription.language` | — | 源语言，如 `zh`、`yue`、`en`、`ja`、`ko` 等 |
| `input_audio_transcription.model` | — | 转写模型 ID |

断句模式：**VAD 模式（默认）**由服务端检测语音起止，适合实时对话/会议；**Manual 模式**由客户端控制断句，适合语音消息发送等已知边界的场景。错误通过 `error` 事件返回，含 `error.type`/`code`/`message`/`param`/`event_id`。

> **注意**：Qwen-ASR-Realtime 服务端事件文档中的 `error` 示例使用了 `whisper-1` 字样，这是协议示例遗留内容，并非百炼支持的模型 ID；实际应填 `qwen3-asr-flash-realtime` 等百炼模型。

## 使用方式

### SDK 覆盖

| 语言/平台 | Fun-ASR-Realtime | Qwen-ASR-Realtime | Paraformer |
| --- | --- | --- | --- |
| Python | ✅ | ✅（SDK ≥ 2.0.1） | ✅ |
| Java | ✅ | ✅（SDK ≥ 2.22.5） | ✅ |
| C# / Ruby | ✅ | — | ✅ |
| Android / iOS / HarmonyOS / Flutter | ✅ | — | ✅ |

- Python：Fun-ASR 与 Qwen-Audio-ASR 系列共用 `client.audio.asr`，`recognize_file` 识别本地文件、`recognize` 创建双向流式会话；端点由 `Client` 的 `workspace` 与 `region` 自动决定。
- Java：Fun-ASR 需在初始化前设置 `Constants.baseWebsocketApiUrl`；Qwen-ASR-Realtime 使用 `OmniRealtimeParam`（`com.alibaba.dashscope.audio.omni`）。
- 移动端统一走 NUI 风格接口：`initialize`（连接与控制参数）→ `setParams`（识别效果参数）→ `startDialog` → `onNuiNeedAudioData`/`updateAudio` 供音频 → `onNuiEventCallback` 取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。

### 最小示例（C#，Fun-ASR / Paraformer 通用）

```csharp
await using var client = new FunAsrSpeechTranscriber(new FunAsrTranscriberOptions
{
    Model = "fun-asr-realtime",           // Paraformer 改为 paraformer-realtime-v2
    Url = "wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference",
    Format = "wav",
    SampleRate = 16000,
});
client.SentenceEnd += (_, e) => Console.WriteLine(e.Sentence.Text);

using var audio = File.OpenRead("asr_example.wav");
byte[] buffer = new byte[3200];
await client.StartAsync();               // 发送 run-task，等待 task-started
int count;
while ((count = await audio.ReadAsync(buffer)) > 0)
{
    await client.SendAudioAsync(buffer.AsMemory(0, count));
    await Task.Delay(100);               // 按音频播放节奏上行
}
await client.StopAsync();                // finish-task，等待 task-finished
```

Ruby 侧对应 `DashScope::Speech::FunAsrSpeechTranscriber`，`transcribe_pcm_file` 按实时节奏发送并等待完成，也可用 `start`/`send_audio`/`stop` 手动控制，超时由 `connect_timeout`/`start_timeout`/`stop_timeout` 控制。

音频预处理（Qwen-ASR-Realtime 示例要求 PCM16、16 kHz、单声道）：

```bash
ffmpeg -i your_audio.mp3 -ar 16000 -ac 1 -f s16le your_audio_file.pcm
```

### AOQ 接入（仅 Fun-ASR-Realtime）

Fun-ASR-Realtime 额外支持 AOQ：Audio 轨上行音频，Data 轨收发任务事件与结果。先由 AppServer 调用 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference?model=fun-asr-realtime`（请求头带 `Authorization` 与 `x-dashscope-rtc-transport: moq`）获取连接凭证，再把 `aoqTokenForClient`→`token`、`sid`、`clientRelayCertFingerprint`→`certFingerprint`、`clientRelayEndpoints`→`relayEndpoints` 等下发客户端。使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`；`tokenExpiresInSecs` 对应响应中的 `sidExpiresInSecs`，表示建连 Token 有效期而非会话时长。详见 [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md)。

## 限制与注意事项

- **必须显式指定模型**：C# SDK 的 `FunAsrTranscriberOptions.Model` 默认值为 `qwen-audio-3.1-asr-flash-streaming`，调用 Fun-ASR 或 Paraformer 时必须显式覆盖。
- **采样率与格式必须与实际音频一致**，否则识别异常；8k 系列（`fun-asr-flash-8k-realtime`、`paraformer-realtime-8k-v2`）只接受 8000 Hz。Flutter 示例固定采集 16 kHz，改用 8k 模型需同时修改 `example/lib/audio_input.dart` 的录音采样率与 `nls_config.sample_rate`。
- **中间结果不可作为最终文本**：`sentence_end=false` / `PartialResult` 的文本会被后续修正，以 `SentenceEnd`（`sentence_end=true`）为准。
- **时间戳能力差异**：Fun-ASR、Paraformer 返回句级 `begin_time`/`end_time`；Qwen-ASR-Realtime 不返回句级与字词级时间戳，VAD 事件中的起止时间仅描述语音活动区间。
- **鉴权安全**：API Key 放环境变量，勿硬编码；移动端由 AppServer 下发临时 API Key（临时鉴权 Token 有效期约 60 秒）。AOQ 场景 API Key 只能保存在 AppServer。
- **音频必须单声道**，且需按接近实时的节奏分块上行，避免一次性灌入。

> **注意**：Paraformer 的 [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) 中「DashScope SDK 目前仅支持 Java 和 Python」的说法已过时，同目录 [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) 已提供 C#、Ruby、Android、iOS、HarmonyOS、Flutter 接入文档。

> **注意**：移动端 SDK 包形态在不同文档中不一致——Fun-ASR iOS 使用 `nuisdk.xcframework`，Paraformer iOS 使用 `nuisdk.framework`；Fun-ASR HarmonyOS 从 ZIP 的 `entry/libs/neonui.har` 取包，Paraformer HarmonyOS 从 TAR 的 `neonui` 目录取包。以实际下载的整合包目录为准。此外 Fun-ASR 的 Android/iOS/HarmonyOS 文档中「接口参考」链接指向 Qwen-Audio-ASR-Message 页面，参数语义可复用，但模型 ID 需按 Fun-ASR 填写。

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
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
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)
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
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)



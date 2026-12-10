# realtime api directory realtime asr other models

本页汇总百炼实时语音识别（Realtime ASR）「其他模型」目录下的三类模型系列：**Fun-ASR-Realtime**、**Qwen-ASR-Realtime** 和 **Paraformer**，覆盖各自的 WebSocket 端点、事件协议、关键参数与 SDK 接入方式。三者虽同属实时 ASR，但事件协议分为两派（任务式 `run-task` 与会话式 `session.update`），端点路径也不同，接入前需先确认所选模型属于哪一派。

## 支持的模型与文档入口

| 模型系列 | 常见模型 ID | 协议风格 | 入口文档 |
| --- | --- | --- | --- |
| Fun-ASR-Realtime | `fun-asr-realtime`、`fun-asr-flash-8k-realtime` | 任务式（run-task/finish-task） | [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) |
| Qwen-ASR-Realtime | `qwen3-asr-flash-realtime` | 会话式（session.update） | [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) |
| Paraformer | `paraformer-realtime-v2`、`paraformer-realtime-8k-v2` | 任务式（run-task/finish-task） | [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) |

完整子目录见 [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md)。每个系列下均包含「客户端事件 / 服务端事件 / WebSocket 接入 / SDK 参考」四类文档，Fun-ASR-Realtime 额外提供 AOQ 接入。

### 模型能力要点

- **Paraformer**：`paraformer-realtime-v2` 支持任意采样率，覆盖中文（含多种方言）、英、日、韩、德、法、俄；`paraformer-realtime-8k-v2` 仅支持 8 kHz、中文，面向电话客服场景。标点预测与 ITN 默认开启，无需配置；支持定制热词。详见 [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md)。
- **Fun-ASR-Realtime**：`fun-asr-realtime` 支持任意采样率并支持**上下文增强**；`fun-asr-flash-8k-realtime` 仅支持 8000 Hz。
- **Qwen-ASR-Realtime**：支持多语种显式指定（zh/yue/en/ja/ko/ru/…），支持 VAD 与 Manual 两种断句模式。

## 接入方式

### WebSocket 端点

所有端点均使用业务空间专属域名，`{WorkspaceId}` 替换为业务空间 ID，API Key 必须与地域匹配。

| 模型系列 | 华北2（北京） | 新加坡 |
| --- | --- | --- |
| Fun-ASR-Realtime | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference` | `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference` |
| Paraformer | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference` | 文档未列出 |
| Qwen-ASR-Realtime | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime` | `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime` |

> **注意**：Qwen-ASR-Realtime 的路径是 `/api-ws/v1/realtime`，与 Fun-ASR / Paraformer 的 `/api-ws/v1/inference` 不同，事件协议也不通用，切勿混用。参见 [WebSocket 接入指南（Qwen-ASR-Realtime）](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md)。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移到业务空间专属域名。Paraformer 系列文档目前仅描述北京地域，Fun-ASR / Qwen-ASR 文档同时给出北京与新加坡端点；跨地域调用前请以对应模型的用户指南确认地域支持范围。

### 请求头（三类模型一致）

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <your_api_key>`，在 WebSocket 握手阶段校验，失败返回 HTTP 401/403 |
| `user-agent` | 否 | 客户端标识 |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据合规检测，默认不传或 `enable`；非必要勿启用 |

### AOQ 接入（Fun-ASR-Realtime）

除 WebSocket 外，Fun-ASR-Realtime 支持通过 AOQ 接入：Audio 轨上行音频，Data 轨收发任务事件与识别结果。先由 AppServer 调用 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference?model=fun-asr-realtime`（携带 `x-dashscope-rtc-transport: moq`）获取连接凭证，再把 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints` 等下发客户端。API Key 只能保存在 AppServer。使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`。详见 [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md)。

## 事件协议

### 任务式：Fun-ASR-Realtime / Paraformer

客户端事件：`run-task`（建连后立即发送）、`finish-task`（音频送完后发送）。
服务端事件：`task-started`、`result-generated`、`task-finished`、`task-failed`。

标准流程：建连 → `run-task` → 收到 `task-started` → 发送二进制音频（**必须单声道**）并持续接收 `result-generated` → `finish-task` → 继续接收剩余结果 → `task-finished`。

`run-task` 关键字段：

```json
{
  "header": { "action": "run-task", "task_id": "<UUID>", "streaming": "duplex" },
  "payload": {
    "task_group": "audio", "task": "asr", "function": "recognition",
    "model": "fun-asr-realtime",
    "input": {},
    "parameters": { "format": "pcm", "sample_rate": 16000 }
  }
}
```

`result-generated` 的 `payload.output.sentence` 含 `begin_time`、`end_time`（ms）、`text`、`sentence_begin`、`sentence_end`、`heartbeat`。`sentence_end=false` 为中间结果（文本可能变化），`true` 为最终结果；`heartbeat=true` 的结果可直接跳过。Paraformer 的 `usage` 仅在 `sentence_end=true` 时有值。字段定义见 [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) 与 [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md)。

### 会话式：Qwen-ASR-Realtime

建连后服务端首先推送 `session.created`（含默认配置）；客户端建议立即发送 `session.update` 覆盖配置，未发送则使用默认值。错误通过 `error` 事件返回，包含 `error.type/code/message/param/event_id`。

两种交互模式：

- **VAD 模式（默认）**：服务端自动检测语音起止并断句，适合实时对话、会议记录。
- **Manual 模式**：客户端控制断句，适合语音消息发送等边界明确的场景。

> **注意**：Qwen-ASR-Realtime **不返回**转写文本的句级、字词级时间戳，VAD 事件中的语音起止时间仅用于描述语音活动区间；需要时间戳的场景应选用 Fun-ASR-Realtime 或 Paraformer。

## 关键参数

### 音频格式与采样率

| 模型 | 采样率 | 格式 |
| --- | --- | --- |
| `fun-asr-realtime` | 任意 | 由 `parameters.format` 指定 |
| `fun-asr-flash-8k-realtime` | 仅 8000 Hz | 同上 |
| `paraformer-realtime-v2` | 任意 | `pcm`/`wav`/`mp3`/`opus`/`speex`/`aac`/`amr` |
| `paraformer-realtime-8k-v2` | 仅 8000 Hz | 同上 |
| Qwen-ASR-Realtime | `16000`（默认）/`8000` | `pcm`（默认）/`opus` |

Paraformer 格式约束（见 [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md)）：

- `opus`/`speex` 必须使用 Ogg 封装；
- `wav` 必须为 PCM 编码；
- `amr` 仅支持 AMR-NB。

Qwen-ASR-Realtime 设为 8000 Hz 时服务端会先升采样到 16000 Hz 再识别，可能引入微小延迟，建议仅在源音频确为 8 kHz（如电话线路）时使用。

### 识别效果参数

- `max_sentence_silence`：VAD 断句静音阈值（毫秒）。
- `multi_threshold_mode_enabled`：多阈值模式。
- `semantic_punctuation_enabled`：语义断句（Paraformer）。
- `session.input_audio_transcription.language`：Qwen-ASR-Realtime 显式指定源语言。

### 上下文增强（仅 `fun-asr-realtime`）

在 `run-task` 的 `payload.input.context` 中传入对话上下文以提升专有词汇准确率。约束（见 [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md)）：

- `input_text` 与 `text` 类型消息**各最多 5 条**，超出保留最近 5 条；
- 每轮上下文文本总长度（`user` + `assistant` 的 `text` 之和）不超过 **400 字符**，超出从末尾截断；
- 消息必须按对话轮次排列，每轮 `user`（`input_text`）在对应 `assistant` 之前；
- 不携带上下文时 `input` 传 `{}`；Paraformer 的 `input` 固定为 `{}`。

## SDK 支持

| 语言/平台 | Fun-ASR-Realtime | Qwen-ASR-Realtime | Paraformer |
| --- | --- | --- | --- |
| Python | ✅ | ✅（SDK ≥ 2.0.1） | ✅ |
| Java | ✅ | ✅（SDK ≥ 2.22.5） | ✅ |
| C# | ✅ | — | ✅ |
| Ruby | ✅ | — | ✅ |
| Android / iOS / HarmonyOS / Flutter | ✅ | — | ✅ |

> **注意**：[WebSocket 接入指南（Paraformer）](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) 中写有「DashScope SDK 目前仅支持 Java 和 Python」，但同目录的 SDK 参考已列出 C#、Ruby、Android、iOS、HarmonyOS、Flutter，该表述应视为过时信息。

### Python（Fun-ASR / Paraformer 共用入口）

Streaming、Message 与 Fun-ASR-Realtime 均使用 `client.audio.asr`：`recognize_file` 识别本地文件，`recognize` 创建双向流式会话。端点由 `Client` 的 `workspace` 与 `region` 自动推导：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
```

Qwen-ASR-Realtime 的 Python 调用同样基于 `dashscope.Client`，但走 realtime 事件协议，示例见 [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md)；Java 侧使用 `OmniRealtimeParam`（`com.alibaba.dashscope.audio.omni`）。Java SDK 需在初始化前设置 `Constants.baseWebsocketApiUrl`。

### C# / Ruby（任务式模型）

```csharp
await using var client = new FunAsrSpeechTranscriber(new FunAsrTranscriberOptions
{
    Model = "paraformer-realtime-v2",   // 或 fun-asr-realtime
    Url = "wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference",
    Format = "wav",
    SampleRate = 16000,
});
client.SentenceEnd += (_, e) => Console.WriteLine(e.Sentence.Text);
await client.StartAsync();
// 循环 SendAudioAsync(buffer)，按音频播放节奏发送
await client.StopAsync();
```

调用顺序：`StartAsync`（发 `run-task`，等 `task-started`）→ `TranscriberStarted` 后 `SendAudioAsync` → `SentenceBegin`/`PartialResult`/`SentenceEnd` 取结果 → `StopAsync`（等 `task-finished`）→ `DisposeAsync`。Ruby 侧对应 `start` / `send_audio` / `stop`，或直接用 `transcribe_pcm_file` 按实时节奏发送；超时由 `connect_timeout`、`start_timeout`、`stop_timeout` 控制。

> **注意**：C# 与 Ruby 的 Fun-ASR / Paraformer 文档共用 `FunAsrSpeechTranscriber` 类，且 `Model` 默认值为 `qwen-audio-3.1-asr-flash-streaming`。调用本目录模型时**必须显式指定** `Model`，否则会误调用其他系列模型。参见 [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md)。

### 移动端（NUI 系列）

Android / iOS / HarmonyOS / Flutter 共用 NUI 接口，流程一致：

1. `initialize` / `nui_initialize` / `nuiInitialize` 设置连接与控制参数（`url`、`apikey`、`device_id`、`service_mode`）；
2. `setParams` / `nui_set_params` / `dialogSetParams` 设置模型与识别效果参数（`nls_config.model`、`nls_config.sample_rate`）；
3. `startDialog` / `nui_dialog_start` / `dialogStart` 启动；
4. `onNuiAudioStateChanged` 中按状态开关录音设备；
5. `onNuiNeedAudioData` 回调供音频，或主动 `updateAudio` / `sendAudio` 推送；
6. `onNuiEventCallback` / `eventStream` 取结果；
7. `stopDialog` / `nui_dialog_cancel` 停止，等待 `EVENT_TRANSCRIBER_COMPLETE`；
8. `release` / `nui_release` 释放资源。

安装包差异：Fun-ASR iOS 使用 `nuisdk.xcframework`，Paraformer iOS 文档写的是 `nuisdk.framework`；HarmonyOS 分别为 `entry/libs/neonui.har` 与 `neonui` 目录下的 HAR。以实际下载的最新整合包为准。Flutter 需 Dart ≥ 3.4 且 < 4.0，本地依赖 `packages/aliyun_neonui`。

> **注意**：Flutter 示例工程固定采集 16 kHz 音频。使用 `fun-asr-flash-8k-realtime` 或 `paraformer-realtime-8k-v2` 时，需同时修改 `example/lib/audio_input.dart` 的录音采样率为 8 kHz 并将 `nls_config.sample_rate` 设为 `8000`，否则识别结果异常。

## 限制与注意事项

- **音频必须单声道**，`format` 与 `sample_rate` 必须与实际输入严格一致。MP3/WAV 转裸 PCM 可用：
  `ffmpeg -i your_audio.mp3 -ar 16000 -ac 1 -f s16le your_audio_file.pcm`
- **发送节奏**：按音频播放节奏分块上行（如 3200 字节 / 100 ms，或 1024 字节 / 30 ms），不要一次性灌入整个文件。
- **中间结果不可信**：`sentence_end=false` / `PartialResult` 的文本会被后续修正，落库或展示定稿以 `sentence_end=true` / `SentenceEnd` 为准。
- **鉴权安全**：API Key 配置到环境变量，勿硬编码；移动端由应用服务端下发临时 API Key（有效期约 60 秒），使用时直接替换鉴权字段即可。AOQ 场景 API Key 只能留在 AppServer。
- **心跳与空结果**：Fun-ASR 的 `heartbeat=true` 结果应跳过；`task-started` 的 `payload` 固定为 `{}`。
- **错误处理**：任务式模型通过 `task-failed` 返回错误；Qwen-ASR-Realtime 通过 `error` 事件返回，按 `error.code` 对照错误码文档处理。
- **地域一致性**：北京与新加坡的 API Key 不通用，`WorkspaceId`、`region`、API Key 必须同地域。

## 来源文档

- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-server-events)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)
- [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) · [官网](https://help.aliyun.com/zh/model-studio/websocket-for-paraformer-real-time-service)
- [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-websocket-sdk)
- [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-paraformer)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)



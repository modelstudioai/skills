# realtime api directory realtime asr other models

本页汇总百炼实时语音识别（Realtime ASR）目录下「其他模型」分支的 API 参考，涵盖 Fun-ASR-Realtime、Qwen-ASR-Realtime、Paraformer 三个模型系列的接入端点、事件协议、关键参数与 SDK 支持情况。三者均基于 WebSocket 流式交互，但事件协议分为两类：Fun-ASR-Realtime 与 Paraformer 使用 `run-task`/`finish-task` 任务式协议，Qwen-ASR-Realtime 使用 `session.update` 会话式协议。目录索引见 [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md)。

## 模型系列与文档入口

| 系列 | 代表模型 ID | 协议风格 | 接入方式 |
| --- | --- | --- | --- |
| Fun-ASR-Realtime | `fun-asr-realtime`、`fun-asr-flash-8k-realtime` | 任务式（run-task） | WebSocket、AOQ、SDK |
| Qwen-ASR-Realtime | `qwen3-asr-flash-realtime` | 会话式（session.update） | WebSocket、SDK |
| Paraformer | `paraformer-realtime-v2`、`paraformer-realtime-8k-v2` | 任务式（run-task） | WebSocket、SDK |

- Fun-ASR-Realtime：[Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md)
- Qwen-ASR-Realtime：[Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md)
- Paraformer：[Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md)

## 接入端点与鉴权

所有请求头统一为：

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <your_api_key>`，在 WebSocket 握手阶段校验，失败返回 HTTP 401/403 |
| `user-agent` | 否 | 客户端标识 |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据合规检测，默认不传或 `enable`；非必要勿启用 |

端点（`{WorkspaceId}` 替换为业务空间 ID，API Key 需与地域匹配）：

| 系列 | 华北2（北京） | 新加坡 |
| --- | --- | --- |
| Fun-ASR-Realtime | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference` | `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference` |
| Paraformer | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference` | 文档未列出 |
| Qwen-ASR-Realtime | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime` | `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime` |

注意路径差异：任务式协议走 `/api-ws/v1/inference`，Qwen-ASR-Realtime 走 `/api-ws/v1/realtime`。详见 [WebSocket 接入指南（Fun-ASR）](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) 与 [WebSocket 接入指南（Qwen-ASR）](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md)。

> **注意**：Paraformer 的 [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) 仅列出北京地域，且写有「DashScope SDK 目前仅支持 Java 和 Python」，但同目录的 [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) 已列出 C#、Ruby、Android、iOS、HarmonyOS、Flutter。该表述应为过时信息，以 SDK 参考页为准。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`。

### AOQ 接入（仅 Fun-ASR-Realtime）

Fun-ASR-Realtime 额外支持 AOQ：Audio 轨上传音频，Data 轨收发任务事件与结果。先由 AppServer 调用 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference?model=fun-asr-realtime`（请求头带 `x-dashscope-rtc-transport: moq`）换取连接凭证，再把 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints` 等映射为客户端 `AoqConnectConfig`。API Key 只能保存在 AppServer。使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`。参见 [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md)。

## 事件协议

### 任务式（Fun-ASR-Realtime / Paraformer）

客户端事件：`run-task`、`finish-task`；服务端事件：`task-started`、`result-generated`、`task-finished`、`task-failed`。

交互顺序：建连 → 发送 `run-task` → 收到 `task-started` → 发送二进制音频（单声道）并持续接收 `result-generated` → 发送 `finish-task` → 继续接收剩余结果 → 收到 `task-finished`。

`run-task` 关键字段：

- `header.action = run-task`、`header.task_id`（客户端生成的 UUID）、`header.streaming = duplex`
- `payload.task_group = audio`、`payload.task = asr`、`payload.function = recognition`、`payload.model = <模型 ID>`
- `payload.input`：Paraformer 固定 `{}`；Fun-ASR 不携带上下文时传 `{}`
- `payload.parameters`：`format`、`sample_rate` 等识别参数

`result-generated` 的 `payload.output.sentence` 含 `begin_time`/`end_time`（ms）、`text`、`sentence_begin`、`sentence_end`、`heartbeat`。`sentence_end=false` 为中间结果（文本可能变化），`sentence_end=true` 为最终结果；`heartbeat=true` 的心跳包可直接跳过。Paraformer 在 `sentence_end=true` 时通过 `usage.duration` 返回计费时长，中间结果时 `usage` 为 `null`。字段细节见 [Fun-ASR 客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md)、[Fun-ASR 服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) 与 [Paraformer 服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md)。

### 会话式（Qwen-ASR-Realtime）

建连后服务端首先下发 `session.created`（含默认配置）；客户端建议立即发送 `session.update` 覆盖配置，未发送则使用默认值。错误通过 `error` 事件返回，含 `error.type`/`code`/`message`/`param`/`event_id`。

两种交互模式：

- **VAD 模式（默认）**：服务端自动检测语音起止并断句，适合实时对话、会议记录。
- **Manual 模式**：客户端控制断句，适合语音消息发送等已知语句边界的场景。

> **注意**：Qwen-ASR-Realtime **不返回**转写文本的句级、字词级时间戳，VAD 事件中的语音起止时间仅用于描述语音活动区间。需要时间戳请选用 Fun-ASR-Realtime 或 Paraformer。

## 关键参数

### 音频格式与采样率

| 模型 | 采样率 | 说明 |
| --- | --- | --- |
| `fun-asr-realtime` | 任意 | 须与实际输入一致 |
| `fun-asr-flash-8k-realtime` | 仅 8000 Hz | 电话场景 |
| `paraformer-realtime-v2` | 任意 | 直播、会议 |
| `paraformer-realtime-8k-v2` | 仅 8000 Hz | 电话客服、语音信箱 |
| Qwen-ASR-Realtime | 16000（默认）/ 8000 | 设为 8000 时服务端先升采样到 16000，可能引入微小延迟 |

Paraformer 的 `format` 取值：`pcm`、`wav`、`mp3`、`opus`、`speex`、`aac`、`amr`，约束为 opus/speex 必须 Ogg 封装、wav 必须 PCM 编码、amr 仅支持 AMR-NB。Qwen-ASR-Realtime 的 `session.input_audio_format` 支持 `pcm`（默认）和 `opus`。上行音频必须为单声道。

### 识别效果参数

- `MaxSentenceSilence` / `max_sentence_silence`：VAD 断句静音阈值（毫秒）。
- `MultiThresholdModeEnabled`：多阈值模式。
- `SemanticPunctuationEnabled`：语义断句（Paraformer）。
- 标点预测与逆文本正则化（ITN）：Paraformer 默认开启，无需配置。
- 定制热词：Paraformer 支持，参见定制热词文档。

### 上下文增强（仅 `fun-asr-realtime`）

`payload.input.context` 为消息数组，用于提升专有词汇识别准确率。限制：

- `input_text` 与 `text` 类型消息各最多 5 条，超出保留最近 5 条。
- 每轮上下文文本总长度（`user` + `assistant` 的 `text` 之和）不超过 400 字符，超出从末尾截断。
- 消息必须按对话轮次排列，每轮 `user`（`input_text`）在对应 `assistant` 之前。

> **注意**：仅 `fun-asr-realtime` 支持 `context`，`fun-asr-flash-8k-realtime` 及 Paraformer 的 `input` 固定为 `{}`。

### 语种

Qwen-ASR-Realtime 通过 `session.input_audio_transcription.language` 指定，覆盖 zh、yue、en、ja、de、ko、ru、fr、pt、ar、it、es、hi、id、th、tr、uk、vi、cs、da、fil、fi 等。`paraformer-realtime-v2` 支持中文（含多种方言）、英、日、韩、德、法、俄；`paraformer-realtime-8k-v2` 仅中文。

## SDK 支持矩阵

| 语言/平台 | Fun-ASR-Realtime | Qwen-ASR-Realtime | Paraformer |
| --- | --- | --- | --- |
| Python | ✅ | ✅（SDK ≥ 2.0.1） | ✅ |
| Java | ✅ | ✅（SDK ≥ 2.22.5） | ✅ |
| C# | ✅ | — | ✅ |
| Ruby | ✅ | — | ✅ |
| Android / iOS / HarmonyOS / Flutter | ✅ | — | ✅ |

- Python：Streaming、Message 与 Fun-ASR-Realtime 统一使用 `client.audio.asr`，`recognize_file` 识别本地文件，`recognize` 创建双向流式会话；端点由 `Client` 的 `workspace` 与 `region` 自动推导。见 [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md)。
- Java：Fun-ASR/Paraformer 需在初始化前设置 `Constants.baseWebsocketApiUrl`；Qwen-ASR-Realtime 使用 `OmniRealtimeParam`（`com.alibaba.dashscope.audio.omni`）。
- C#/Ruby：Fun-ASR 与 Paraformer 共用 `FunAsrSpeechTranscriber` / `DashScope::Speech::FunAsrSpeechTranscriber`，仅 `Model` 不同。典型流程：`StartAsync` → `SendAudioAsync`（按播放节奏）→ `StopAsync` → `DisposeAsync`；Ruby 可用 `transcribe_pcm_file` 一步完成，或 `start`/`send_audio`/`stop` 手动控制，超时由 `connect_timeout`、`start_timeout`、`stop_timeout` 控制。
- 移动端（NUI 系）：`initialize`（连接与控制参数）→ `setParams`（识别效果参数）→ `startDialog` → `onNuiAudioStateChanged` 开录音 → `onNuiNeedAudioData`/`updateAudio` 供音频 → `onNuiEventCallback` 取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。iOS 对应 `nui_initialize`/`nui_set_params`/`nui_dialog_start`/`nui_update_audio_data`/`nui_dialog_cancel`/`nui_release`。
- Flutter：本地依赖 `packages/aliyun_neonui`，导入 `package:aliyun_neonui/neonui.dart`；先订阅 `eventStream`，再 `nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio`。模型通过 `nls_config.model` 切换，要求 Dart ≥ 3.4 且 < 4.0。

## 限制与注意事项

1. **API Key 安全**：服务端使用环境变量注入，勿硬编码；移动端一律由应用服务端下发临时 API Key / 临时鉴权 Token（有效期约 60 秒），不要下发长期 Key。
2. **地域一致性**：北京与新加坡的 API Key 不通用，业务空间 ID 与端点地域必须与 Key 匹配。
3. **采样率必须与实际音频一致**，否则识别异常。8k 系列模型不接受 16 kHz 输入；移动端示例默认采集 16 kHz，改用 8k 模型时需同时修改录音采样率与 `nls_config.sample_rate`。
4. **中间结果不可作为最终文本**：以 `sentence_end=true` / `SentenceEnd` 的文本为准。
5. **发送节奏**：需按音频播放节奏分块上行（示例常用 3200 字节 / 100 ms 或 1024 字节 / 30 ms），避免一次性灌入。
6. **格式转换**：Qwen-ASR-Realtime 示例读取 PCM16/16 kHz/单声道，可用 `ffmpeg -i in.mp3 -ar 16000 -ac 1 -f s16le out.pcm` 转换。

> **注意**：C# 与 Ruby SDK 中 `Model` 的默认值为 `qwen-audio-3.1-asr-flash-streaming`，而非 Fun-ASR 或 Paraformer 模型。调用本目录模型时**必须显式指定** `Model`（如 `fun-asr-realtime`、`paraformer-realtime-v2`），否则会请求到错误的模型。

> **注意**：Fun-ASR-Realtime 的 Android / iOS / HarmonyOS 页面中，「接口参考」链接指向 Qwen-Audio-ASR-Message 的对应章节（共用 NUI 接口），阅读时注意区分模型专属参数。

> **注意**：移动端 SDK 包体在不同文档中描述不一致——Fun-ASR iOS 使用 `nuisdk.xcframework`，Paraformer iOS 使用 `nuisdk.framework`；Fun-ASR HarmonyOS 描述为 ZIP 包中的 `entry/libs/neonui.har`，Paraformer HarmonyOS 描述为 TAR 包中的 `neonui` 目录。请以实际下载的[最新 SDK 整合包](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md)内容为准。

> **注意**：Qwen-ASR-Realtime 服务端事件文档的 `error` 示例中使用了 `whisper-1` 作为模型名，属于示例残留，实际应填百炼模型 ID（如 `qwen3-asr-flash-realtime`）。

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)
- [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-websocket-sdk)
- [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-server-events)
- [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) · [官网](https://help.aliyun.com/zh/model-studio/websocket-for-paraformer-real-time-service)
- [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-paraformer)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)



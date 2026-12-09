# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼平台的实时语音识别 API，当前对应模型为 `qwen-audio-3.1-asr-flash-message`。它采用双工事件协议：客户端通过 `run-task` / `continue-task` / `finish-task` 控制任务，服务端通过 `task-started` / `result-generated` / `task-finished` / `task-failed` 返回状态与识别结果；音频本身走独立的媒体通道（WebSocket 二进制帧或 AOQ Audio Track），不放在事件 JSON 中。本页汇总接入方式、关键参数与常见坑点，便于快速集成。

## 支持的模型与功能

| 项目 | 说明 |
| --- | --- |
| 模型 ID | `qwen-audio-3.1-asr-flash-message` |
| 采样率 | 仅支持 `16000` Hz，单声道 |
| 音频格式 | `pcm`、`wav`（PCM 编码）、`mp3`、`opus`/`speex`（Ogg 封装）、`aac`、`amr`（AMR-NB） |
| 接入协议 | WebSocket（`wss://`）、AOQ（Audio Track + Data Track） |
| 语种 | 自动识别，或通过 `language_hints` 指定最多 4 个语种（zh/en/ja/ko/vi/th/id/ms/tl/hi/ar/fr/de/es/pt/ru/it/nl/sv/da/fi/no/el/pl/cs/hu/ro/bg/hr/sk） |
| 增强能力 | 预编译热词、即时热词、对话上下文增强、方言保留、语气词过滤润色、字级时间戳 |

同组还有 Qwen-Audio-ASR-Streaming 与 Fun-ASR-Realtime，多数 SDK 共用同一套会话接口，只需替换 `model`。注意部分参数（如 `multi_threshold_mode_enabled`、`special_word_filter`）仅适用于 Streaming 系列，而 `intermediate_result_enabled`、`disfluency_removal_enabled` 仅适用于 Message 系列，详见 [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) 的参数表。

## 事件交互流程

1. 建立连接（WebSocket 握手完成鉴权，或 AOQ 建连成功）。
2. 发送 `run-task` 配置模型与音频参数，**收到 `task-started` 后才能上行音频**。
3. 持续发送音频，同时接收 `result-generated`（句子开始 / 中间结果 / 句子最终结果 / 心跳）。
4. 运行期间可用 `continue-task` 更新对话上下文，音频仍走音频通道。
5. 音频发完后发送 `finish-task`，继续接收剩余结果，直到 `task-finished`；失败时返回 `task-failed`。
6. 关闭连接、释放资源。

字段定义分别见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) 和 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

### run-task 最小请求

```json
{
  "header": {
    "action": "run-task",
    "task_id": "1a8804af-8782-4710-8771-1b4f885286bc",
    "streaming": "duplex"
  },
  "payload": {
    "task_group": "audio",
    "task": "asr",
    "function": "recognition",
    "model": "qwen-audio-3.1-asr-flash-message",
    "parameters": { "format": "pcm", "sample_rate": 16000 },
    "input": {}
  }
}
```

`task_group=audio`、`task=asr`、`function=recognition`、`streaming=duplex` 均为固定值；`task_id` 由客户端生成（UUID），同一轮任务的所有事件复用该值。不带上下文时 `input` 传 `{}`。

## 关键参数

### 识别效果

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | 音频格式，需与实际输入一致 |
| `sample_rate` | int | 必填 | 固定 `16000` |
| `intermediate_result_enabled` | bool | `false` | 开启后返回可修订的流式中间结果 |
| `disfluency_removal_enabled` | bool | `false` | 过滤语气词并润色输出 |
| `keep_dialect` | bool | `false` | `true` 保留方言表达，`false` 转写为普通话文本 |
| `language_hints` | array[string] | 无 | 语种提示，最多前 4 个生效 |

> **注意**：`keep_dialect` 与 `language_hints` 仅在最终结果（`sentence_end=true`）生效，中间结果不支持这两项处理。

### VAD 与断句

| 参数 | 取值 | 默认 |
| --- | --- | --- |
| `vad_model` | `near_meeting_16k`（耳麦、手持手机等近场）/ `far_field_meeting_16k`（音箱、会议室、车载等远场） | `far_field_meeting_16k` |
| `max_sentence_silence` | 200–6000 ms，静音超过阈值判定句子结束 | 800 |
| `speech_noise_threshold` | -1.0 ~ 1.0，越接近 -1 噪音更易被判为语音，越接近 +1 语音更易被过滤 | 无 |
| `heartbeat` | `true` 时持续发送静音音频可保活；`false` 时静音会因超时断连 | `false` |

`speech_noise_threshold` 属高级参数，建议以 0.1 为步长小幅调整并充分验证。

### 热词与上下文

- `vocabulary_id`：预编译热词列表 ID，适合词表稳定、跨请求复用的场景。
- `vocabulary`：即时热词键值对，权重 `[1,5]`（越大越倾向输出）或 `50`（超级热词，召回率大幅提升，数量上限 50 个），适合会话级临时优化。
- `input.context`：对话上下文数组，`role=user` 配 `type=input_text`（历史识别结果或领域词表），`role=assistant` 配 `type=text`（历史 LLM 回复）。每类消息最多 5 条（超出保留最近 5 条），每轮 user+assistant 文本合计不超过 400 字符（超出从末尾截断），且必须按对话轮次排列、user 在 assistant 之前。

> **注意**：预编译热词与即时热词同时配置时会合并，合并后超过 2000 个将**随机**选取 2000 个使用，因此不要依赖超大词表的完整覆盖。

### 结果字段要点

- `sentence_id` 从 1 递增；心跳包（`heartbeat=true`）固定为 0，可直接跳过。
- 中间文本会被修订，应按 `sentence_id` **覆盖更新**同一句展示内容，不要拼接中间文本。
- `sentence_end=true` 只代表当前句子结束，任务是否结束以 `task-finished` 为准。
- `words` 提供字级 `begin_time`/`end_time`/`text`/`punctuation`。
- `usage` 为**当前任务累计用量**（`input_tokens`/`output_tokens`/`total_tokens`/`duration`），不要把各事件的 usage 相加，最终以 `task-finished` 中的值为准。

## 使用方式

### WebSocket 直连

接口地址（必须 `wss://`）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，无效返回 HTTP 401/403）；可选 `user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（数据合规检测，非必要不开启）。完整说明与 Java 原生 WebSocket 示例见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍在部分 SDK 文档与移动端示例中出现（如 Android/iOS/HarmonyOS 的 `url` 示例、Node.js SDK 的 `baseUrl` 默认值），但官方已推荐迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`。新接入请直接用新域名，并确保 API Key 与地域、业务空间匹配。

### AOQ 接入

适用于移动端低延迟场景：AppServer 用 API Key 调用 `POST https://{endpoint}/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-message`（带 `x-dashscope-rtc-transport: moq`）换取连接凭证，下发给客户端；客户端用 AOQ SDK 发布 Audio/Data 轨、订阅 Data 轨，事件 JSON 以 UTF-8 写入 `AoqDataMsg.data` 通过 Data 轨收发，音频通过 Audio 轨上行。建连时先关闭 Audio 发送，收到 `task-started` 后再 `enableSendMediaStream(..., true)`。Token Plan 场景下域名中的 `WorkspaceId` 固定为 `token-plan`。流程细节见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)。

### SDK

覆盖 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter，入口见 [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md)。典型形态：

- **Python**：`client.audio.asr.recognize_file(...)` 识别本地文件；`recognize(...)` 创建双向流式会话，`send_audio_frame` 发送、`events()` 迭代结果、`stop()` 收尾。建议每帧约 100 ms、1 KB–16 KB。参见 [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md)。
- **Java**：`Recognition` + `RecognitionParam`，`call(param, file)` 非流式，或用回调/Flowable 做流式；初始化前设置 `Constants.baseWebsocketApiUrl`，结束后 `getDuplexApi().close(...)`。
- **Node.js**：`RecognitionClient`，`start()` → `sendAudio()` → `finish()` → `close()`，事件 `started`/`result`/`sentenceEnd`/`finished`/`failed`；`updateContext()` 可在运行中更新上下文。需要 Node.js 18+。
- **C#**：`FunAsrSpeechTranscriber`，`StartAsync` → `SendAudioAsync` → `StopAsync` → `DisposeAsync`，订阅 `SentenceEnd`（需要中间结果再订阅 `PartialResult`），运行中可 `SendContextAsync`。
- **Ruby**：`transcribe_pcm_file` 一步完成，或 `start`/`send_audio`/`stop` 手动控制。
- **移动端（Android/iOS/HarmonyOS/Flutter）**：统一 NUI 风格接口——初始化 → 设置连接参数与 `nls_config`（`model`、`sample_rate`、`sr_format`）→ 启动会话 → 回调供音或主动 `updateAudio`/`sendAudio` → 停止并等待 `EVENT_TRANSCRIBER_COMPLETE` → 释放。`service_mode` 固定 `"1"`，`device_id` 必填用于日志追踪。

> **注意**：Ruby SDK 1.2.0 无法通过 `intermediate_result_enabled` 开启中间结果，如需中间结果需在 `run-task` 事件中直接设置该参数（见 [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md)）。此外 HarmonyOS 文档正文声明示例使用 `qwen-audio-3.1-asr-flash-message`，但代码片段中的 `nls_config.model` 仍写着 `qwen-audio-3.0-asr-flash-streaming`，复制代码时务必改为目标模型 ID。

## 限制与注意事项

- **音频规格**：仅 16 kHz、单声道；`format`/`sample_rate` 必须与实际输入严格一致，否则识别异常。Opus/Speex 必须 Ogg 封装，WAV 必须 PCM 编码，AMR 仅 AMR-NB。
- **时序约束**：未收到 `task-started` 就上行音频属违规用法；`finish-task` 后不要立即断开，需等 `task-finished` 才能拿到全部尾句结果。
- **任务标识**：每轮任务生成新的 `task_id`，本轮所有事件复用；AOQ 重连需重新获取连接凭证，不能复用旧 Token。
- **安全**：API Key 只保存在服务端，移动端建议由 AppServer 下发临时 API Key，不要硬编码长期 Key。
- **静音保活**：默认情况下长时间静音会超时断连，需要长连接空闲的场景请开启 `heartbeat` 并持续发送静音音频。
- **错误处理**：`task-failed` 时读取 `header.error_code` 与 `header.error_message`，停止本轮上行并清理本地任务状态。
- **计量**：以 `task-finished` 的累计 `usage` 为计费/统计依据，避免重复累加中间事件。

## 来源文档

- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)
- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)



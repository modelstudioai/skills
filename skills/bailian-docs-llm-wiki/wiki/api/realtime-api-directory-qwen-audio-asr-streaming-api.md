# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼实时语音识别（ASR）模型系列，通过双向流式协议边上传音频边返回中间结果与句子定稿。接入方式分为 WebSocket 与 AOQ（Audio Track + Data Track）两种，任务控制统一使用 `run-task` / `finish-task` 事件，音频通过独立的二进制通道传输。本页汇总模型能力、事件协议、关键参数与各语言 SDK 的使用要点。

## 支持的模型与接入方式

模型 ID：

| 模型 | 说明 |
| --- | --- |
| `qwen-audio-3.1-asr-flash-streaming` | 主力模型，支持 `continue-task` 运行中更新上下文、`keep_dialect`、`vad_model`；按 Token 计费 |
| `qwen-audio-3.0-asr-flash-streaming` | 早期版本，按音频时长（`duration`）计费 |

接入通道（详见目录页 [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md)）：

- **WebSocket**：`wss://{WorkspaceId}.<region>.maas.aliyuncs.com/api-ws/v1/inference`，支持华北2（北京）`cn-beijing`、新加坡 `ap-southeast-1`、德国（法兰克福）`eu-central-1`。
- **AOQ**：先 POST `https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/webrtc/inference?model=<model>`（带 `x-dashscope-rtc-transport: moq`）换取连接凭证，再用 AOQ SDK 建连；Audio 轨上行音频，Data 轨收发任务事件。AOQ 目前仅列出北京与新加坡两个地域。

WebSocket 握手阶段校验 `Authorization: Bearer <api_key>`，Key 无效直接返回 HTTP 401/403。可选请求头：`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`、`user-agent`。

## 事件协议

交互顺序（[Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md)）：

1. 建连后发送 `run-task`（仅配置任务，**不携带音频**）。
2. 收到 `task-started` 后才开始发送音频：WebSocket 用二进制帧，AOQ 用 Audio Track（`enableSendMediaStream(..., true)`）。
3. 持续上行音频，同时接收 `result-generated`。
4. 使用 3.1 模型时，可在任务运行期间发送 `continue-task` 更新对话上下文。
5. 音频发完后发送 `finish-task`，继续接收结果直到 `task-finished`；失败返回 `task-failed`（读取 `header.error_code` / `error_message`）。

`run-task` 最小报文：

```json
{
  "header": { "action": "run-task", "task_id": "<uuid>", "streaming": "duplex" },
  "payload": {
    "task_group": "audio", "task": "asr", "function": "recognition",
    "model": "qwen-audio-3.1-asr-flash-streaming",
    "parameters": { "format": "pcm", "sample_rate": 16000 },
    "input": {}
  }
}
```

服务端结果解析要点（[Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)）：

- 正文只读 `payload.output.sentence.text`；`payload.output.text` 与 `payload.output.output` 为拼接/兼容结构，不要重复处理。
- `sentence_begin` 标识句子开始，`sentence_end=false` 为中间结果、`true` 为该句定稿；按 `sentence_id` 覆盖同一句文本。
- `heartbeat=true`（此时 `sentence_id=0`）为心跳，直接跳过。
- `words[]` 提供字级时间戳与 `fixed` 稳定标记，`fixed` 不能替代 `sentence_end`。
- `stash` 是下一句的预览文本，仅用于实时展示，**不要拼进最终正文**。
- `usage` 为任务累计值，读 `payload.usage`，不要逐事件累加，也不要与 `payload.output.usage` 重复计量。

> **注意**：`sentence_end=true` 只代表当前句子结束，任务结束必须以 `task-finished` 为准。

## 关键参数

`payload.parameters` 常用字段：

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | `pcm`/`wav`/`mp3`/`opus`/`speex`/`aac`/`amr`；Opus/Speex 需 Ogg 封装，WAV 需 PCM 编码，AMR 仅 AMR-NB |
| `sample_rate` | int | 必填 | 采样率（Hz），协议层支持任意采样率，须与实际音频一致 |
| `max_sentence_silence` | int | 800 | VAD 断句静音阈值（ms），范围 [200, 6000] |
| `multi_threshold_mode_enabled` | bool | false | 多阈值模式，避免断句过长 |
| `speech_noise_threshold` | float | — | VAD 灵敏度，[-1.0, 1.0]，建议以 0.1 步长小幅调整并充分测试 |
| `vad_model` | string | `far_field_meeting_16k` | 仅 3.1；近场用 `near_meeting_16k`（耳麦、手持手机） |
| `keep_dialect` | bool | false | 仅 3.1；true 保留方言表达，false 转写为普通话 |
| `vocabulary_id` | string | — | 预编译热词表 ID，适合跨请求复用 |
| `vocabulary` | object | — | 即时热词，权重 [1,5] 或 50（超级热词，最多 50 个） |
| `language_hints` | array[string] | 自动识别 | `zh`/`en`/`ja`/`ko` 等 30 种语言代码 |
| `heartbeat` | bool | false | 开启后持续发送静音音频可保活；关闭时长时间静音会超时断连 |
| `special_word_filter` | string | — | 敏感词过滤规则的 JSON 字符串，最多 32 词，支持替换为等长星号或移除 |

`payload.input.context`：对话上下文增强。`role` 为 `user`（`content.type=input_text`）或 `assistant`（`content.type=text`），按对话轮次排列，user 在对应 assistant 之前；两类消息各最多 5 条（超出保留最近 5 条），每轮 user+assistant 文本合计不超过 400 字符，超出从末尾截断。

热词合并规则：预编译热词与即时热词同时配置时会合并，合并后超过 2000 个则随机取 2000 个。

## 使用方式

### WebSocket 原生接入

参见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)，文档提供 Java（Java-WebSocket + org.json）完整示例。音频须为**单声道**，按播放节奏分块发送（示例为 3200 字节 / 100 ms，对应 16 kHz 16-bit PCM）。

### AOQ 接入

参见 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)。要点：

- API Key 只保存在 AppServer，网关返回 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`extraInfo.workspaceIdHash`，映射为 `AoqConnectConfig` 字段下发客户端。
- `sidExpiresInSecs` 是建连 Token 有效期，**不是会话时长**，且仅在请求指定 `tokenExpiresInSecs` 时返回。
- 建连时先关闭 Audio 发送，`onConnectionStatusChange` 返回 `AoqConnectionStatusConnected` 且收到 `task-started` 后再开启上行。
- SDK 的编码配置（如 Opus 16 kHz 单声道）用于媒体轨传输，模型输入格式仍由 `run-task` 的 `parameters` 指定。
- 断连后重连必须重新获取连接凭证；每轮任务生成新的 `task_id`。

### SDK

覆盖 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter（见 [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md)）。

- **Python**：`dashscope.Client(api_key=..., workspace=..., region=...)`，端点自动推导。`client.audio.asr.recognize_file(...)` 识别本地文件（自动分块并驱动到结束）；`recognize(...)` 创建双向流式会话，适合麦克风等实时输入。
- **Java**：初始化前设置 `Constants.baseWebsocketApiUrl`，用 `Recognition` + `RecognitionParam`；`call()` 为非流式，流式用回调/Flowable。结束后 `recognizer.getDuplexApi().close(1000, "bye")`，可读取 `getFirstPackageDelay()` 等指标。
- **Node.js**：需 Node.js ≥ 18，`RecognitionClient`（`dashscope-sdk-nodejs/asr`）。方法 `start()` / `sendAudio()` / `finish()` / `close()`；事件 `started`、`result`、`sentenceEnd`、`finished`、`failed|error`、`close`。`connectTimeoutMs` 默认 10000，`taskTimeoutMs` 默认 60000（0 表示不限）。
- **C#**：`FunAsrSpeechTranscriber` + `FunAsrTranscriberOptions`，`StartAsync` → `SendAudioAsync` → `StopAsync` → `DisposeAsync`；事件 `TranscriberStarted`、`SentenceBegin`、`PartialResult`、`SentenceEnd`、`Completed`。
- **Ruby**：`DashScope::Speech::FunAsrSpeechTranscriber`，`transcribe_pcm_file` 一键识别裸 PCM，或 `start` / `send_audio` / `stop` 手动控制；超时由 `connect_timeout`、`start_timeout`、`stop_timeout` 控制。
- **Android / iOS / HarmonyOS**：NUI 风格接口，`initialize`（连接参数 JSON，`service_mode="1"`）→ `setParams`（模型与识别效果）→ `startDialog` → 在 `onNuiNeedAudioData` 供音频或 `updateAudio` 主动推送 → `onNuiEventCallback` 取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。
- **Flutter**：`aliyun_neonui` 本地依赖，`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio(Uint8List)` → `dialogStop` → `nuiRelease`；任务参数放在 `nls_config`（`model`、`sample_rate`、`sr_format`），事件从 `eventStream` 读取。

> **注意**：域名不一致。Python/Java SDK 文档明确要求从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`，但 Node.js SDK 的 `baseUrl` 默认值、Android/iOS/HarmonyOS 的示例 `url` 仍写作旧域名 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。新接入建议直接使用专属域名，并保证 API Key 与地域匹配（北京与新加坡的 Key 不通用）。

> **注意**：模型版本在文档间不一致。[Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) 的“快速开始”称示例使用 `qwen-audio-3.1-asr-flash-streaming`，而同页“示例中的模型 ID”表格与代码写的是 `qwen-audio-3.0-asr-flash-streaming`；Python/Java 文档中麦克风与 Flowable 示例也使用 3.0。请以显式传入的 `model` 为准，需要 `keep_dialect`、`vad_model`、`continue-task` 时必须用 3.1。

> **注意**：上下文字段限制表述有差异。客户端事件文档规定 `input_text` 与 `text` 各最多 5 条、**每轮** user+assistant 文本合计 ≤ 400 字符；Node.js SDK 文档简述为“每种角色最多 5 条，文本共少于 400 字符”。以客户端事件文档的协议定义为准。

## 限制与注意事项

- **时序强约束**：未收到 `task-started` 就发送音频属于协议错误；`run-task` 不携带音频数据。
- **音频要求**：单声道；`format` 与 `sample_rate` 必须与实际输入完全一致，否则识别异常。同组的 Qwen-Audio-ASR-Message 仅支持 16000 Hz，不要照搬其采样率约束到 Streaming。
- **参数适用范围**：`multi_threshold_mode_enabled`、`special_word_filter` 仅 Streaming 系列；`keep_dialect`、`vad_model` 仅 `qwen-audio-3.1-asr-flash-streaming`；`IntermediateResultEnabled`、`DisfluencyRemovalEnabled` 仅 Message 系列（Streaming 默认持续返回中间结果）。
- **中间结果不稳定**：`PartialResult` / `sentence_end=false` 的文本会被后续结果修正，落库或下游处理请以句子定稿为准。
- **计费口径**：3.0 看 `usage.duration`（秒），3.1 看 `input_tokens` / `output_tokens` / `total_tokens`，均为累计值。
- **保活**：长时间静音需开启 `heartbeat=true` 并持续发送静音帧，否则连接会超时断开。
- **移动端安全**：不要硬编码长期 API Key，由应用服务端生成临时 API Key 下发；AOQ 场景 API Key 只留在 AppServer。
- **资源释放**：任务结束或不再使用时关闭连接 / `release`，避免连接与任务资源泄漏；`request_id` 建议记录以便排查。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)



# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼实时语音识别（Realtime ASR）目录下的消息式接入协议，当前对应模型为 `qwen-audio-3.1-asr-flash-message`。它通过 `run-task` / `continue-task` / `finish-task` 三类客户端事件与 `task-started` / `result-generated` / `task-finished` / `task-failed` 服务端事件驱动一次双工识别任务，音频本身走独立的音频通道（WebSocket 二进制帧或 AOQ Audio Track）。本页汇总模型能力、关键参数、接入方式与常见限制，便于快速对接。

## 支持的模型与功能

| 项目 | 说明 |
| --- | --- |
| 模型 ID | `qwen-audio-3.1-asr-flash-message` |
| 任务标识 | `task_group=audio`、`task=asr`、`function=recognition`、`streaming=duplex` |
| 采样率 | 仅支持 `16000` Hz，单声道 |
| 音频格式 | `pcm`、`wav`、`mp3`、`opus`、`speex`、`aac`、`amr` |
| 语种 | 不设置时自动识别；`language_hints` 最多取前 4 个值（zh/en/ja/ko/vi/th/id/ms/tl/hi/ar/fr/de/es/pt/ru/it/nl/sv/da/fi/no/el/pl/cs/hu/ro/bg/hr/sk） |
| 特色能力 | 中间结果、语气词过滤润色、方言保留、热词（预编译 + 即时）、对话上下文增强、字级时间戳、静音心跳保活 |

格式约束：`opus`/`speex` 必须使用 Ogg 封装，`wav` 必须为 PCM 编码，`amr` 仅支持 AMR-NB。详见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md)。

## 事件交互流程

1. 建连后发送 `run-task`（**不携带音频**），等待 `task-started`。
2. 收到 `task-started` 后才开始上行音频，同时接收 `result-generated`。
3. 任务运行期间可用 `continue-task` 更新对话上下文，音频仍走音频通道。
4. 音频发完后发送 `finish-task`，继续接收剩余结果，直到 `task-finished`；失败时返回 `task-failed`（读取 `header.error_code` / `header.error_message`）。

`result-generated` 的 `payload.output.sentence` 关键字段：

- `sentence_id`：句子序号，从 1 递增；心跳包固定为 0。
- `sentence_begin` / `sentence_end`：句子开始 / 定稿标志。`sentence_end=true` **只代表该句结束，不代表任务结束**。
- `text`、`words[]`（含 `begin_time`、`end_time`、`punctuation`）、`begin_time` / `end_time`（ms，中间结果可能为 `null`）。
- `heartbeat=true` 的结果应直接跳过。
- `usage`：当前任务的**累计**用量（`input_tokens`、`output_tokens`、`total_tokens`、`duration`），不要逐事件相加，最终以 `task-finished` 为准。

字段定义见 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

## 关键参数（run-task.payload.parameters）

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | 音频格式，见上表 |
| `sample_rate` | integer | 必填 | 固定 `16000` |
| `intermediate_result_enabled` | boolean | `false` | 开启后返回可修订的中间文本 |
| `disfluency_removal_enabled` | boolean | `false` | 过滤语气词并润色输出 |
| `keep_dialect` | boolean | `false` | 保留方言表达；仅对最终结果生效 |
| `vad_model` | string | `far_field_meeting_16k` | 近场用 `near_meeting_16k`（耳麦、手持手机），远场用默认值（音箱、会议室、车载） |
| `max_sentence_silence` | integer | `800` | VAD 断句静音阈值（ms），范围 `[200, 6000]` |
| `speech_noise_threshold` | float | — | VAD 灵敏度，范围 `[-1.0, 1.0]`；越接近 -1 噪音更易被当作语音，越接近 +1 语音更易被过滤。建议以 0.1 步长小幅调整并充分测试 |
| `vocabulary_id` | string | — | 预编译热词列表 ID，适合跨请求复用的稳定词表 |
| `vocabulary` | object | — | 即时热词 `{词: 权重}`，权重 `[1,5]` 或 `50`（超级热词，最多 50 个） |
| `language_hints` | array[string] | 自动识别 | 最多前 4 个生效；仅对最终结果生效 |
| `heartbeat` | boolean | `false` | 开启后持续发送静音音频可保活连接，否则静音超时会断连 |

`payload.input.context` 用于上下文增强：`role` 为 `user`（`content.type=input_text`）或 `assistant`（`content.type=text`），按对话轮次排列且 user 在前；两类消息各最多 5 条（超出保留最近 5 条），每轮 user + assistant 文本合计不超过 400 字符（超出从末尾截断）。不带上下文时传 `input: {}`。

最小请求示例：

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

## 使用方式

### WebSocket 直连

接口地址（必须 `wss://`）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

握手请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 HTTP 401/403）、可选 `X-DashScope-WorkSpace`、`user-agent`、`X-DashScope-DataInspection`（非必要勿启用）。完整时序与 Java 原生 WebSocket 示例见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)。

> **注意**：部分 SDK 文档（Node.js、Android、iOS、HarmonyOS）仍以旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 作为默认值或示例，而 WebSocket 接入指南与 Python/Java/C#/Ruby SDK 已要求迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`。新接入请统一使用专属域名，并保证 API Key 与地域、业务空间一致。

### AOQ 接入（移动端低延迟）

音频走 Audio 轨、事件走 Data 轨。流程：AppServer 用 `POST https://{endpoint}/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-message`（带 `x-dashscope-rtc-transport: moq`）换取连接凭证 → 客户端用 `AoqConnectConfig` 建连 → 连接状态变为 `Connected` 后通过 Data 轨发送 `run-task` → 收到 `task-started` 再 `enableSendMediaStream(..., true)` 上行音频 → 结束时 `finish-task` 并等待 `task-finished` → `stopAudioCapture` / `disconnect` / `destroy`。API Key 只保存在 AppServer；重连需重新获取凭证。详见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)。

### SDK

| 语言/平台 | 入口 | 要点 |
| --- | --- | --- |
| Python | `client.audio.asr.recognize_file` / `recognize` | `Client(workspace=..., region=...)` 自动拼接端点；`recognize` 会话内 `send_audio_frame` + `events()` 并发收发，`stop()` 收尾 |
| Java | `Recognition` + `RecognitionParam` | 初始化前设置 `Constants.baseWebsocketApiUrl`；结束后 `getDuplexApi().close(1000, "bye")` |
| Node.js | `RecognitionClient`（`dashscope-sdk-nodejs/asr`） | Node.js ≥ 18；`start()` → `sendAudio()` → `finish()` → `close()`；`updateContext()` 对应 `continue-task`；事件 `started`/`result`/`sentenceEnd`/`finished`/`failed` |
| C# | `FunAsrSpeechTranscriber` | `StartAsync` → `SendAudioAsync` → `StopAsync` → `DisposeAsync`；`SendContextAsync` 更新上下文 |
| Ruby | `DashScope::Speech::FunAsrSpeechTranscriber` | `transcribe_pcm_file` 或 `start`/`send_audio`/`stop` |
| Android / iOS / HarmonyOS / Flutter | NUI 系接口 | `initialize` → `setParams` → `startDialog` → 回调供音 → `stopDialog`（等待 `EVENT_TRANSCRIBER_COMPLETE`）→ `release` |

Python 用法与流式细节见 [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md)，Node.js 构造参数与事件映射见 [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md)。

发送节奏建议：每帧约 100 ms 音频，单帧 1 KB–16 KB（16 kHz/16-bit 单声道 PCM 约 3200 字节）。

## 限制与注意事项

- **时序硬约束**：未收到 `task-started` 就上行音频会被丢弃或报错；`run-task` 不承载音频数据。
- **中间文本处理**：中间结果会随识别过程修订，应按 `sentence_id` 覆盖同一句展示内容，**不要拼接中间文本**；定稿以 `sentence_end=true` 为准。
- **参数生效范围**：`keep_dialect`、`language_hints` 仅在最终结果生效，中间结果不支持。
- **热词合并上限**：预编译热词与即时热词同时配置时会合并，超过 2000 个则随机取 2000 个；超级热词（权重 50）最多 50 个。
- **上下文限额**：每类角色最多 5 条消息、每轮文本合计 ≤ 400 字符，超限自动截断。
- **静音断连**：`heartbeat=false`（默认）时长时间静音会超时断开；需要长连接保活请置 `true` 并持续发送静音帧。
- **用量统计**：`usage` 为累计值，禁止跨事件累加。
- **移动端安全**：不要硬编码长期 API Key，由服务端签发临时 API Key 下发；AOQ 场景 API Key 仅留在 AppServer。

> **注意**：Ruby SDK 1.2.0 无法通过 `intermediate_result_enabled` 开启中间结果（见 [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md)），如需中间结果请在 `run-task` 中直接设置该参数或改用其他 SDK。

> **注意**：C# SDK 的 `Model` 默认值为 `qwen-audio-3.1-asr-flash-streaming`，调用本协议时必须显式指定 `qwen-audio-3.1-asr-flash-message`；`MultiThresholdModeEnabled`、`SpecialWordFilter` 仅适用于 Streaming 系列，而 `IntermediateResultEnabled`、`DisfluencyRemovalEnabled` 仅适用于 Message 系列，混用无效。

> **注意**：`task_id` 在协议中要求 UUID 格式，但 WebSocket 接入指南的 Java 示例使用了去掉连字符的 32 位随机串。建议统一使用标准 UUID，并在同一轮任务的所有事件中复用同一个值。

## 来源文档

- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)



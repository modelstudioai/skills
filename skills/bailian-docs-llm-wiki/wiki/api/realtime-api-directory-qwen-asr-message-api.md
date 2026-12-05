# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼平台的实时语音识别 API，当前对应模型为 `qwen-audio-3.1-asr-flash-message`。它采用双工事件协议：客户端通过 `run-task` / `continue-task` / `finish-task` 控制任务，音频走独立通道（WebSocket 二进制帧或 AOQ Audio Track），服务端以 `result-generated` 持续返回句子级识别结果。本文汇总接入方式、关键参数与常见坑点，便于快速集成。

## 支持的模型与功能

| 项目 | 说明 |
| --- | --- |
| 模型 ID | `qwen-audio-3.1-asr-flash-message` |
| 任务标识 | `task_group=audio`、`task=asr`、`function=recognition`、`streaming=duplex` |
| 采样率 | **仅支持 16000 Hz**，单声道 |
| 音频格式 | `pcm`、`wav`、`mp3`、`opus`、`speex`、`aac`、`amr` |
| 语种 | 不设置时自动识别；`language_hints` 最多生效前 4 个（zh/en/ja/ko/vi/th/id/ms/tl/hi/ar/fr/de/es/pt/ru/it/nl/sv/da/fi/no/el/pl/cs/hu/ro/bg/hr/sk） |
| 特色能力 | 流式中间结果、语气词过滤润色、方言保留、热词（预编译 + 即时）、对话上下文增强、字级时间戳、静音心跳保活 |

格式约束：`opus`/`speex` 必须 Ogg 封装，`wav` 必须 PCM 编码，`amr` 仅支持 AMR-NB。详见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md)。

> **注意**：同组 SDK 文档中的示例默认使用 `qwen-audio-3.1-asr-flash-streaming` 或 `qwen-audio-3.0-asr-flash-streaming`（属于 Qwen-Audio-ASR-Streaming 系列）。调用 Message 系列时必须显式把 `model` 改为 `qwen-audio-3.1-asr-flash-message`，否则参数语义（如中间结果默认行为）会不一致。

## 事件交互流程

1. 建连后发送 `run-task`（配置模型、格式、采样率等，**不携带音频**）。
2. 收到 `task-started` 后才开始上行音频。
3. 持续发送音频，同时接收 `result-generated`。
4. 运行期间可用 `continue-task` 更新对话上下文（音频仍走音频通道）。
5. 音频发完后发送 `finish-task`，继续接收剩余结果，直到 `task-finished`；失败时返回 `task-failed`（读取 `header.error_code` / `error_message`）。

服务端 `result-generated` 的 `payload.output.sentence` 关键字段：

- `sentence_id`：从 1 递增；心跳包固定为 0。
- `sentence_begin` / `sentence_end`：句子开始 / 定稿标志。
- `text`、`words[]`（含 `begin_time`、`end_time`、`punctuation`）。
- `heartbeat=true` 的结果应直接跳过。
- `usage`：**累计值**，不要逐事件相加，最终以 `task-finished` 为准。

字段定义见 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

> **注意**：`sentence_end=true` 只代表当前句子结束，不代表任务结束；判断任务完成必须以 `task-finished` 为准。中间文本会被修订，应按 `sentence_id` 覆盖同一句展示内容，**不要拼接中间文本**。

## 关键参数（run-task.payload.parameters）

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | 音频格式，见上表 |
| `sample_rate` | int | 必填 | 固定 `16000` |
| `intermediate_result_enabled` | bool | `false` | 开启后返回可修订的中间结果 |
| `disfluency_removal_enabled` | bool | `false` | 过滤语气词并润色输出 |
| `keep_dialect` | bool | `false` | 保留方言表达；**仅最终结果生效** |
| `vad_model` | string | `far_field_meeting_16k` | 近场用 `near_meeting_16k`（耳麦、手持手机） |
| `max_sentence_silence` | int | `800` | VAD 断句静音阈值 ms，范围 `[200, 6000]` |
| `speech_noise_threshold` | float | — | VAD 灵敏度，`[-1.0, 1.0]`；越接近 -1 噪音更易被当作语音，建议步长 0.1 微调 |
| `vocabulary_id` | string | — | 预编译热词列表 ID，适合跨请求复用 |
| `vocabulary` | object | — | 即时热词 `{词: 权重}`，权重 `[1,5]` 或 `50`（超级热词，最多 50 个） |
| `language_hints` | array | 自动 | 最多前 4 个生效；**仅最终结果生效** |
| `heartbeat` | bool | `false` | 开启后持续发送静音音频可保活连接 |

`payload.input.context` 用于上下文增强：`role=user` 配 `type=input_text`，`role=assistant` 配 `type=text`；两类各最多 5 条（超出保留最近 5 条），每轮 user+assistant 文本合计不超过 400 字符（超出从末尾截断），且 user 必须在对应 assistant 之前。不传上下文时 `input` 传 `{}`。

热词合并规则：预编译与即时热词同时配置时会合并，超过 2000 个则随机取 2000 个。

最小 `run-task` 示例：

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

## 接入方式

### WebSocket

接口地址（必须 `wss://`）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 HTTP 401/403）；可选 `X-DashScope-WorkSpace`、`user-agent`、`X-DashScope-DataInspection`（数据合规检测，非必要勿启用）。完整说明与 Java 原生示例见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)。

> **注意**：部分移动端 SDK 文档（Android/iOS/HarmonyOS）和 Node.js SDK 仍以旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 作为默认值或示例。官方已推荐迁移至业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`，新项目请直接使用新域名，并确保 API Key 与地域、业务空间匹配。

### AOQ（移动端低延迟接入）

音频走 Audio 轨，任务事件走 Data 轨。流程：AppServer 用 API Key 调 `POST https://{endpoint}/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-message`（带 `x-dashscope-rtc-transport: moq`）换取连接凭证 → 客户端填入 `AoqConnectConfig` 建连 → 连接状态为 Connected 后通过 Data 轨发 `run-task` → 收到 `task-started` 再 `enableSendMediaStream(..., true)` 上行音频 → 结束时发 `finish-task` 并等待 `task-finished`。API Key 只保存在 AppServer，重连需重新获取凭证。详见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)。

### SDK

覆盖 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter，入口见 [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md)。

Python 最简用法（`recognize_file` 自动分块并驱动到任务结束）：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.environ['DASHSCOPE_API_KEY'],
    workspace="{WorkspaceId}", region="cn-beijing",
)
for event in client.audio.asr.recognize_file(
        'asr_example.wav', model='qwen-audio-3.1-asr-flash-message',
        format='wav', sample_rate=16000):
    s = ((event.get('payload') or {}).get('output') or {}).get('sentence') or {}
    if s.get('text') and not s.get('heartbeat'):
        print(s['text'])
```

需要麦克风等实时流时用 `recognize` 会话：`with` 上下文自动 start，循环 `send_audio_frame`，另一线程迭代 `events()`，最后 `stop()`。建议每帧约 100 ms、1 KB–16 KB。参见 [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md)。

其他语言要点：

- **Java**：`Recognition` + `RecognitionParam`，初始化前设置 `Constants.baseWebsocketApiUrl`；结束后 `recognizer.getDuplexApi().close(1000, "bye")`。
- **Node.js**：需 Node 18+，`RecognitionClient` 提供 `start/sendAudio/updateContext/finish/close`，事件 `started/result/sentenceEnd/finished/failed/close`；默认建连超时 10 s、任务超时 60 s。
- **C#**：`FunAsrSpeechTranscriber` + `FunAsrTranscriberOptions`，`StartAsync → SendAudioAsync → StopAsync → DisposeAsync`；运行中更新上下文用 `SendContextAsync`。
- **Ruby**：`transcribe_pcm_file` 按实时节奏发送；手动控制用 `start/send_audio/stop`。
- **Android / iOS / HarmonyOS / Flutter**：统一 NUI 风格接口（`initialize → setParams → startDialog → 音频回调/updateAudio → stopDialog → release`），以 `EVENT_TRANSCRIBER_COMPLETE` 确认结束。

> **注意**：Ruby SDK 1.2.0 无法通过 `intermediate_result_enabled` 开启中间结果，需要中间结果时请改用其他 SDK 或直接构造 `run-task` 事件。另据 [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md)，`MultiThresholdModeEnabled`、`SpecialWordFilter` 仅适用于 Streaming 系列，而 `IntermediateResultEnabled`、`DisfluencyRemovalEnabled` 仅适用于 Message 系列，跨系列复用配置时需剔除不适用字段。

## 限制与注意事项

- **时序硬约束**：未收到 `task-started` 就发送音频属违规；`run-task` 不携带音频数据。
- **音频规格**：16 kHz、单声道；WAV 需 PCM 编码，Opus/Speex 需 Ogg 封装，AMR 仅 NB。格式/采样率参数必须与实际输入一致。
- **task_id**：客户端生成 UUID，同一任务的所有事件复用同一值；新任务需换新 ID。
- **中间结果**：默认关闭；开启后文本会修订，按 `sentence_id` 覆盖而非累加。`keep_dialect`、`language_hints` 只在 `sentence_end=true` 时生效。
- **用量统计**：`usage` 为累计值，取 `task-finished` 的最终值计费/统计。
- **保活**：默认情况下即使持续发送静音也会超时断连，长静默场景需 `heartbeat=true` 并真的发送静音音频。
- **鉴权安全**：API Key 放环境变量或 AppServer，移动端建议下发临时 API Key，不要硬编码长期 Key；北京与新加坡的 API Key 不通用。
- **资源释放**：任务结束后关闭 WebSocket；AOQ 依次 `stopAudioCapture → disconnect → destroy`；NUI 系 SDK 调用 `release`。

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



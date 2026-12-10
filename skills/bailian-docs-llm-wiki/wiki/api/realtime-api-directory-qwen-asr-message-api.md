# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼实时语音识别 API，当前模型为 `qwen-audio-3.1-asr-flash-message`。它采用双工事件协议：客户端通过 `run-task`/`continue-task`/`finish-task` 控制任务，音频经独立通道上行（WebSocket 二进制帧或 AOQ Audio Track），服务端以 `result-generated` 流式返回句子级识别结果。本文汇总接入方式、关键参数与开发注意事项，完整字段定义见 [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) 目录下的各篇参考文档。

## 支持的模型与功能

| 项目 | 说明 |
| --- | --- |
| 模型 ID | `qwen-audio-3.1-asr-flash-message` |
| 采样率 | 仅支持 **16000 Hz**，单声道 |
| 音频格式 | `pcm`、`wav`（PCM 编码）、`mp3`、`opus`/`speex`（Ogg 封装）、`aac`、`amr`（仅 AMR-NB） |
| 中间结果 | 默认关闭，`intermediate_result_enabled=true` 开启；默认只返回每句最终文本 |
| 多语种 | `language_hints` 最多 4 个语言代码（zh/en/ja/ko/vi/th/id/ms/tl/hi/ar/fr/de/es/pt/ru/it/nl/sv/da/fi/no/el/pl/cs/hu/ro/bg/hr/sk），不设置时自动识别 |
| 热词 | 预编译热词（`vocabulary_id`）+ 即时热词（`vocabulary`） |
| 上下文增强 | `input.context` 传入历史对话或领域词表，可在任务中动态更新 |
| 其他 | 语气词过滤润色、方言保留、近/远场 VAD、静音心跳保活 |

> **注意**：同组还有 Qwen-Audio-ASR-Streaming（`qwen-audio-3.1-asr-flash-streaming` / `qwen-audio-3.0-asr-flash-streaming`）和 Fun-ASR-Realtime（`fun-asr-realtime`）。多数 SDK 示例默认使用 Streaming 模型，调用 Message 系列时必须显式替换 `model`。`MultiThresholdModeEnabled`、`SpecialWordFilter` 等参数仅适用于 Streaming 系列，不要用于本模型。

## 事件协议

交互顺序（详见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) 与 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)）：

1. 建连后发送 `run-task`（配置模型、格式、采样率等，**不携带音频**）。
2. 收到 `task-started` 后才开始发送音频。
3. 持续上行音频，同时接收 `result-generated`；期间可用 `continue-task` 更新上下文。
4. 音频发完后发送 `finish-task`，继续接收剩余结果，直到 `task-finished`；失败时返回 `task-failed`（读取 `header.error_code` / `error_message`）。

`run-task` 最小示例：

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

固定值：`streaming=duplex`、`task_group=audio`、`task=asr`、`function=recognition`；`task_id` 为客户端生成的 UUID，同一任务的所有事件复用该值。

### result-generated 关键字段

- `payload.output.sentence`：`sentence_id`（从 1 递增，心跳包固定为 0）、`begin_time`/`end_time`（ms）、`text`、`sentence_begin`、`sentence_end`、`words`（字级时间戳）。
- `sentence_end=true` 表示**当前句子**定稿，不代表任务结束；任务结束以 `task-finished` 为准。
- `heartbeat=true` 的结果直接跳过。
- `usage` 为**累计用量**（`input_tokens`/`output_tokens`/`total_tokens`/`duration`），不要将各事件的 usage 相加，最终以 `task-finished` 中的值为准。

## 关键参数（parameters）

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | 音频格式，见上表 |
| `sample_rate` | int | 必填 | 仅 `16000` |
| `intermediate_result_enabled` | bool | `false` | 返回可修订的中间结果 |
| `disfluency_removal_enabled` | bool | `false` | 过滤语气词并润色输出 |
| `keep_dialect` | bool | `false` | 保留方言表达；仅在最终结果生效 |
| `vad_model` | string | `far_field_meeting_16k` | 近场用 `near_meeting_16k`（耳麦、手持手机），远场用默认值（音箱、会议室、车载） |
| `max_sentence_silence` | int | `800` | VAD 断句静音阈值（ms），范围 [200, 6000] |
| `speech_noise_threshold` | float | — | VAD 灵敏度，[-1.0, 1.0]；越接近 -1 噪音越易被转写，越接近 +1 语音越易被过滤。建议以 0.1 步长小幅调整并充分测试 |
| `vocabulary_id` | string | — | 预编译热词列表 ID，需预先创建，适合跨请求复用 |
| `vocabulary` | object | — | 即时热词 `{词: 权重}`，权重 [1,5] 或 50（超级热词，最多 50 个） |
| `language_hints` | array | 自动识别 | 最多前 4 个生效；仅在最终结果生效 |
| `heartbeat` | bool | `false` | 开启后持续发送静音音频可保活连接，否则静音超时断连 |

上下文（`input.context`）约束：`user`（`input_text`）和 `assistant`（`text`）消息各最多 5 条（超出保留最近 5 条）；每轮 user+assistant 文本合计不超过 400 字符（超出从末尾截断）；按对话轮次排列，user 在对应 assistant 之前。

## 接入方式

### WebSocket

接口地址与鉴权见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头 `Authorization: Bearer <api_key>` 在握手阶段校验，无效返回 HTTP 401/403。可选头：`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（数据合规检测，非必要勿启用）。

> **注意**：官方建议从旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移至业务空间专属域名。但部分 SDK 文档（如 Node.js 的 `baseUrl` 默认值、Android/iOS/HarmonyOS 的连接参数示例）仍使用旧域名，新接入请直接使用专属域名，并确保 API Key 与地域匹配。

### AOQ（移动端低延迟接入）

流程见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)：

1. AppServer 调用 `POST https://{endpoint}/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-message`（带 `x-dashscope-rtc-transport: moq` 头）获取连接凭证，API Key 只保存在服务端。Token Plan 场景下 `WorkspaceId` 固定为 `token-plan`。
2. 客户端用凭证初始化 AOQ SDK，发布 Audio + Data 轨、订阅 Data 轨；建连时先关闭 Audio 上行。
3. 连接就绪后通过 Data 轨发送 `run-task`（JSON 序列化为 UTF-8），收到 `task-started` 再调用 `enableSendMediaStream(..., true)` 上行音频。
4. 结束时发送 `finish-task`，等待 `task-finished` 后依次 `stopAudioCapture` → `disconnect` → `destroy`。重连需重新获取凭证。

注意区分两层配置：SDK 的编码配置（如 Opus 16 kHz 单声道）用于媒体轨传输，模型实际输入格式由任务事件的 `parameters.format` 指定。

### SDK

覆盖 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter，入口见 [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md)。典型用法：

- **Python**（[Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md)）：`client.audio.asr.recognize_file(...)` 识别本地文件；`recognize` 会话做双向流式，`send_audio_frame` 发送、`events()` 并发接收、`stop` 结束。建议每帧约 100 ms、1–16 KB。
- **Java**：`Recognition` + `RecognitionParam`，初始化前设置 `Constants.baseWebsocketApiUrl`；结束后 `getDuplexApi().close(1000, "bye")`。
- **Node.js**（[Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md)）：需 Node.js ≥ 18，`RecognitionClient` 提供 `start/sendAudio/updateContext/finish/close`，事件 `started/result/sentenceEnd/finished/failed`（已过滤心跳）。
- **C#/Ruby**：`FunAsrSpeechTranscriber`，订阅 `SentenceEnd`（C# 中间结果为 `PartialResult`），任务中可用 `SendContextAsync` 更新上下文。
- **Android/iOS/HarmonyOS/Flutter**：基于 NativeNui 接口，流程为 initialize → setParams → startDialog → 回调供音/收结果 → stopDialog（等待 `EVENT_TRANSCRIBER_COMPLETE`）→ release。移动端勿硬编码长期 API Key，建议服务端下发临时 API Key。

## 限制与注意事项

- **时序**：必须收到 `task-started` 后才能发送音频；`run-task` 不携带音频数据。
- **中间文本处理**：中间结果会随识别修订，按 `sentence_id` 覆盖更新同一句展示内容，**不要拼接**中间文本；定稿以 `sentence_end=true` 为准。
- **热词上限**：预编译与即时热词合并后超过 2000 个时随机取 2000 个；超级热词（权重 50）最多 50 个。
- **参数生效范围**：`keep_dialect` 和 `language_hints` 仅在最终结果生效，中间结果不支持。
- **静音断连**：默认情况下持续发送静音音频也会超时断连，长连接场景需开启 `heartbeat=true`。
- **用量统计**：`usage` 是累计值，取 `task-finished` 的最终值，切勿逐事件累加。

> **注意**：Ruby SDK 1.2.0 无法通过 `intermediate_result_enabled` 开启中间结果（见 [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md)），如需中间结果请改用原生协议在 `run-task` 中设置该参数，或升级/更换 SDK。

> **注意**：C# SDK 的 `Model` 默认值为 `qwen-audio-3.1-asr-flash-streaming`（Streaming 系列），使用本模型时必须显式指定 `qwen-audio-3.1-asr-flash-message`；HarmonyOS 文档的部分示例代码同样残留 Streaming 模型 ID 与旧域名，以参数表和快速开始说明为准。

## 来源文档

- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)



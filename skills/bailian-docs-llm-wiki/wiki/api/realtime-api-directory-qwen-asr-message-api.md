# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼实时语音识别（Realtime ASR）系列中的消息式接入协议，当前对应模型为 `qwen-audio-3.1-asr-flash-message`。它通过 `run-task` / `continue-task` / `finish-task` 三类客户端事件与 `task-started` / `result-generated` / `task-finished` / `task-failed` 四类服务端事件驱动一次双工识别任务，音频本身走独立的音频通道（WebSocket 二进制帧或 AOQ Audio Track）。本页汇总模型能力、关键参数、接入方式与常见限制，便于快速对接。

## 支持的模型与功能

- **模型**：`qwen-audio-3.1-asr-flash-message`。同组还有 Qwen-Audio-ASR-Streaming（`qwen-audio-3.1-asr-flash-streaming` / `qwen-audio-3.0-asr-flash-streaming`）和 Fun-ASR-Realtime（`fun-asr-realtime`），多数 SDK 共用同一套会话接口，仅切换 `model` 即可。
- **核心能力**：流式语音转写、VAD 断句、字级时间戳、多语种自动识别（最多 4 个 `language_hints`）、方言保留/普通话转写、语气词过滤润色、预编译热词与即时热词、对话上下文增强、静音心跳保活。
- **默认行为**：只返回每句的最终结果（`sentence_end=true`）；中间结果需显式开启 `intermediate_result_enabled=true`。这一点与 Streaming 系列（默认持续返回中间结果）不同，详见 [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) 的参数说明。

## 事件交互流程

完整字段定义见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) 与 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

1. 建连后发送 `run-task`（配置模型、格式、采样率等，**不携带音频**）。
2. 收到 `task-started` 后才开始上行音频。
3. 持续发送音频，同时接收 `result-generated`；期间可用 `continue-task` 更新对话上下文。
4. 音频发完后发送 `finish-task`，继续接收剩余结果，直到 `task-finished`；失败时返回 `task-failed`。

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

固定值：`streaming=duplex`、`task_group=audio`、`task=asr`、`function=recognition`。`task_id` 由客户端生成（UUID），同一任务的所有事件复用该值。

## 关键参数

### 音频与识别控制（`payload.parameters`）

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | `pcm`/`wav`/`mp3`/`opus`/`speex`/`aac`/`amr`。Opus/Speex 必须 Ogg 封装，WAV 必须 PCM 编码，AMR 仅 AMR-NB |
| `sample_rate` | int | 必填 | **仅支持 16000 Hz** |
| `intermediate_result_enabled` | bool | `false` | 是否返回可修订的中间文本 |
| `disfluency_removal_enabled` | bool | `false` | 过滤语气词并润色输出 |
| `keep_dialect` | bool | `false` | 保留方言表达；仅最终结果生效 |
| `vad_model` | string | `far_field_meeting_16k` | 近场用 `near_meeting_16k`（耳麦、手持手机），远场用默认值（音箱、会议室、车载） |
| `max_sentence_silence` | int | `800` | VAD 断句静音阈值（ms），范围 `[200, 6000]` |
| `speech_noise_threshold` | float | — | VAD 灵敏度，范围 `[-1.0, 1.0]`；越接近 -1 越易把噪音判为语音，建议以 0.1 步长小幅调整 |
| `heartbeat` | bool | `false` | 开启后持续发送静音音频可保活连接，否则静音超时会断连 |
| `language_hints` | array[string] | 自动识别 | 最多前 4 个生效；仅最终结果生效 |

### 热词与上下文

- `vocabulary_id`：预编译热词表 ID，适合跨请求复用的稳定词表。
- `vocabulary`：即时热词键值对，权重 `[1,5]`（越大越倾向输出）或 `50`（超级热词，最多 50 个）。两类热词合并后超过 2000 个时随机取 2000 个。
- `input.context`：对话上下文数组。`role=user` 配 `type=input_text`，`role=assistant` 配 `type=text`；每种类型最多 5 条（超出保留最近 5 条），每轮 user+assistant 文本合计不超过 400 字符（超出从末尾截断），且 user 必须排在对应 assistant 之前。运行中可通过 `continue-task` 更新。

### 结果解析要点（`result-generated`）

- `sentence_id` 从 1 递增；心跳包 `sentence_id=0` 且 `heartbeat=true`，应跳过。
- 中间文本会被后续结果覆盖，**按 `sentence_id` 更新同一句展示内容，不要拼接中间文本**。
- `sentence_end=true` 只代表当前句结束，任务是否结束以 `task-finished` 为准。
- `usage` 是**累计**用量（`input_tokens`/`output_tokens`/`total_tokens`/`duration`），不要把各事件的 usage 相加，最终以 `task-finished` 为准。

## 使用方式

### WebSocket 直连

接口地址（必须 `wss://`）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

握手请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 HTTP 401/403）；可选 `X-DashScope-WorkSpace`、`user-agent`、`X-DashScope-DataInspection`。音频必须以**单声道二进制帧**发送，建议每帧约 100 ms、1 KB–16 KB。完整流程与 Java 原生示例见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)。

> **注意**：[WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) 与 Python/Java SDK 文档均建议从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移到业务空间专属域名，但 Android、iOS、HarmonyOS、Flutter SDK 的示例以及 Node.js SDK 的 `baseUrl` 默认值仍使用旧域名 `dashscope.aliyuncs.com`。新项目请直接使用 `{WorkspaceId}` 专属域名，避免依赖旧默认值。

### AOQ 接入

移动端低延迟场景可走 AOQ：Audio 轨上传音频，Data 轨收发任务事件。流程为 AppServer 调用 `POST https://{endpoint}/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-message`（带 `x-dashscope-rtc-transport: moq`）获取连接凭证 → 客户端初始化引擎、发布 Audio/Data 轨并订阅 Data 轨 → 连接成功后通过 Data 轨发送 `run-task` → 收到 `task-started` 再 `enableSendMediaStream(..., true)` 上行音频。API Key 只保存在 AppServer，不下发客户端。细节见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)。

### SDK

官方提供 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter 九种 SDK，入口见 [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md)。

| SDK | 入口类/方法 | 备注 |
| --- | --- | --- |
| Python | `client.audio.asr.recognize_file()` / `recognize()` | `Client(workspace=..., region=...)` 自动拼端点；流式用 `send_audio_frame` + `events()` 并发收发 |
| Java | `Recognition` + `RecognitionParam` | 需先设置 `Constants.baseWebsocketApiUrl`；结束后 `getDuplexApi().close()` |
| Node.js | `RecognitionClient`（`dashscope-sdk-nodejs/asr`） | 需 Node.js ≥ 18；`start/sendAudio/updateContext/finish/close`，事件 `started/result/sentenceEnd/finished/failed` |
| C# | `FunAsrSpeechTranscriber` | `StartAsync/SendAudioAsync/SendContextAsync/StopAsync`；中间结果订阅 `PartialResult` |
| Ruby | `DashScope::Speech::FunAsrSpeechTranscriber` | `transcribe_pcm_file` 或 `start/send_audio/stop` |
| Android / iOS / HarmonyOS / Flutter | NUI 系接口（`initialize`→`setParams`→`startDialog`→`stopDialog`→`release`） | 连接参数与识别效果参数分两处 JSON 配置；`service_mode="1"`，`device_id` 必填 |

Python 最小示例：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
for event in client.audio.asr.recognize_file(
        'asr_example.wav',
        model='qwen-audio-3.1-asr-flash-message',
        format='wav', sample_rate=16000):
    s = ((event.get('payload') or {}).get('output') or {}).get('sentence') or {}
    if s.get('text') and not s.get('heartbeat'):
        print(s['text'])
```

> **注意**：Ruby SDK 1.2.0 无法通过 `intermediate_result_enabled` 开启中间结果（见 [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md)），需要中间结果时请改用其他 SDK 或在原生 `run-task` 中设置该参数。另外 C# SDK 的 `Model` 默认值为 `qwen-audio-3.1-asr-flash-streaming`，使用 Message 系列时必须显式指定模型。

## 限制与注意事项

- **采样率**：Message 系列仅支持 16000 Hz，且音频必须单声道；8 kHz 场景请使用 `fun-asr-flash-8k-realtime` 等其他模型。
- **时序约束**：未收到 `task-started` 就发送音频会导致失败；`finish-task` 后仍需继续接收结果直到 `task-finished`，不要提前关闭连接。
- **参数适用范围**：`MultiThresholdModeEnabled`、`SpecialWordFilter` 仅适用于 Streaming 系列；`DisfluencyRemovalEnabled`、`IntermediateResultEnabled` 仅适用于 Message 系列。`keep_dialect` 与 `language_hints` 只在最终结果生效，中间结果不支持。
- **超时**：Node.js SDK 默认建连超时 10 s、任务启停等待 60 s（`taskTimeoutMs=0` 表示不限制）；Ruby 提供 `connect_timeout`/`start_timeout`/`stop_timeout`。长时间静音需开启 `heartbeat` 并持续送静音帧。
- **安全**：API Key 通过环境变量注入，勿硬编码；移动端建议由服务端签发临时 API Key 下发，AOQ 场景 API Key 只留在 AppServer。
- **错误处理**：`task-failed` 时读取 `header.error_code` 与 `header.error_message`，停止本轮上行；AOQ 重连需重新获取连接凭证。

## 来源文档

- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)
- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)



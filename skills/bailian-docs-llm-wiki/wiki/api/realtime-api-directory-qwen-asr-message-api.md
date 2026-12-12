# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼实时语音识别（Realtime API）目录下的消息式 ASR 接口，模型 ID 为 `qwen-audio-3.1-asr-flash-message`。它通过 `run-task` / `continue-task` / `finish-task` 三类客户端事件与 `task-started` / `result-generated` / `task-finished` / `task-failed` 服务端事件驱动一次双向流式识别任务，音频本身走独立通道（WebSocket 二进制帧或 AOQ Audio Track）。默认只返回每句的最终文本，开启 `intermediate_result_enabled` 后可获得可修订的中间结果。

## 支持的模型与功能

| 项目 | 说明 |
| --- | --- |
| 模型 ID | `qwen-audio-3.1-asr-flash-message` |
| 任务标识 | `task_group=audio`、`task=asr`、`function=recognition`、`streaming=duplex` |
| 接入协议 | WebSocket、AOQ（Audio Track 上行 + Data Track 事件） |
| 地域 | 华北2（北京）、新加坡 |
| 采样率 | 仅 `16000` Hz，单声道 |
| 音频格式 | `pcm`、`wav`（PCM 编码）、`mp3`、`opus`/`speex`（Ogg 封装）、`aac`、`amr`（仅 AMR-NB） |
| 特色能力 | 中间结果、语气词过滤润色、方言保留、热词（预编译/即时）、上下文增强、多语种提示、字级时间戳、静音心跳保活 |

接口目录与子文档入口见 [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md)。

## 事件交互流程

1. 建连（WebSocket 握手或 AOQ 建连）。
2. 发送 `run-task` 配置任务，**收到 `task-started` 后才允许上行音频**。
3. 持续发送音频，同时接收 `result-generated`。
4. 任务运行期间可用 `continue-task` 更新对话上下文（音频仍走音频通道，不放进事件里）。
5. 音频发送完毕后发送 `finish-task`，继续接收结果，直到 `task-finished`；失败时返回 `task-failed`（读取 `header.error_code` / `header.error_message`）。
6. 关闭连接、释放资源。

字段定义分别见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) 与 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

### run-task 最小示例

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

不带上下文时 `input` 传 `{}`；带上下文时在 `input.context` 中传入消息数组。

## 关键参数（payload.parameters）

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | 音频格式，见上表 |
| `sample_rate` | integer | 必填 | 仅 `16000` |
| `intermediate_result_enabled` | boolean | `false` | 开启后返回流式中间结果 |
| `disfluency_removal_enabled` | boolean | `false` | 过滤语气词并润色输出 |
| `keep_dialect` | boolean | `false` | `true` 保留方言表达，`false` 转写为普通话 |
| `language_hints` | array[string] | 自动识别 | 语种提示，如 `zh`/`en`/`ja`/`ko` 等 30 种语言代码 |
| `vad_model` | string | `far_field_meeting_16k` | 近场 `near_meeting_16k`（耳麦、手持手机）/ 远场（音箱、会议室、车载） |
| `max_sentence_silence` | integer | `800` | VAD 断句静音阈值（ms），范围 `[200, 6000]` |
| `speech_noise_threshold` | float | — | VAD 灵敏度，范围 `[-1.0, 1.0]`；越接近 -1 越易把噪音当语音，越接近 +1 越易过滤语音。建议以 0.1 步长小幅调整并充分测试 |
| `vocabulary_id` | string | — | 预编译热词列表 ID，需预先创建，适合跨请求复用 |
| `vocabulary` | object | — | 即时热词，键为词、值为权重 `[1,5]` 或 `50`（超级热词，最多 50 个） |
| `heartbeat` | boolean | `false` | 开启后持续发送静音音频可保活；关闭时长时间静音会超时断连 |

上下文（`input.context`）约束：

- `role` 为 `user`（`content.type=input_text`）或 `assistant`（`content.type=text`），按对话轮次排列，`user` 在对应 `assistant` 之前。
- `input_text` 与 `text` 类型各最多 5 条，超出保留最近 5 条。
- 每轮 `user` + `assistant` 的 `text` 总长度不超过 400 字符，超出从末尾截断。

热词合并规则：预编译热词与即时热词同时配置时会合并，合并后超过 2000 个则随机取 2000 个使用。

### 结果字段要点（result-generated）

- `payload.output.sentence`：`sentence_id`（从 1 递增）、`begin_time`/`end_time`（ms，中间结果可能为 `null`）、`text`、`sentence_begin`、`sentence_end`、`heartbeat`、`words`（字级时间戳与标点）。
- 中间文本会被修订：**按 `sentence_id` 覆盖更新同一句，不要拼接中间文本**。
- `heartbeat=true` 的结果可直接跳过，此时 `sentence_id` 固定为 0。
- `sentence_end=true` 只代表当前句结束，任务结束以 `task-finished` 为准。
- `usage` 为**当前任务累计用量**（`input_tokens`/`output_tokens`/`total_tokens`/`duration`），不要把各事件的 `usage` 相加，最终以 `task-finished` 为准。

## 使用方式

### 1. WebSocket 直连

端点（`{WorkspaceId}` 替换为业务空间 ID）：

- 北京：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 HTTP 401/403）；可选 `user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（数据合规检测，非必要勿启用）。音频以二进制帧发送，须为单声道。完整流程与 Java 示例见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)。

### 2. AOQ 接入

适合移动端低延迟场景：Audio 轨上行音频，Data 轨收发任务事件。

1. AppServer 侧 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-message`，带 `Authorization` 与 `x-dashscope-rtc-transport: moq`，获取 `aoqTokenForClient`、`sid`、`clientRelayEndpoints` 等凭证后下发客户端（API Key 只保存在 AppServer）。
2. 初始化 AOQ SDK，配置编码（如 16 kHz、单声道、Opus、24 kbps），发布 Audio/Data 轨并订阅 Data 轨，建连时先关闭 Audio 发送。
3. `onConnectionStatusChange` 返回 `Connected` 后，通过 Data 轨发送 `run-task`；收到 `task-started` 再 `enableSendMediaStream(Audio, true)`。
4. 结束时停止采集、发送 `finish-task` 并释放资源；重连需重新获取凭证。

详见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)。Token Plan 场景下域名中的 `WorkspaceId` 固定为 `token-plan`；`sidExpiresInSecs` 表示建连 Token 有效期，不是会话时长。

### 3. SDK

覆盖 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter，入口见 [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md)。

**Python**（`client.audio.asr`，与 Streaming、Fun-ASR-Realtime 共用）：

```python
client = dashscope.Client(api_key=os.environ["DASHSCOPE_API_KEY"],
                          workspace="{WorkspaceId}", region="cn-beijing")
for event in client.audio.asr.recognize_file(
        'asr_example.wav', model='qwen-audio-3.1-asr-flash-message',
        format='wav', sample_rate=16000):
    s = (event.get('payload') or {}).get('output', {}).get('sentence', {})
    if s.get('text') and not s.get('heartbeat'):
        print(s['text'])
```

`recognize_file` 自动分块并驱动到任务结束；实时流用 `recognize` 会话（`with` 上下文自动 `start`，`send_audio_frame` 上行、`events()` 并发接收、`stop` 收尾）。建议每帧约 100 ms、1 KB–16 KB。参见 [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md)。

**Java**：设置 `Constants.baseWebsocketApiUrl` 为对应地域端点，用 `Recognition` + `RecognitionParam`（`model`/`format`/`sampleRate`）；`call(param, file)` 为非流式，回调/Flowable 为双向流式；结束后 `recognizer.getDuplexApi().close(1000, "bye")`。

**Node.js**：`RecognitionClient`（`dashscope-sdk-nodejs/asr`，需 Node.js ≥ 18），方法 `start()` / `sendAudio()` / `updateContext()` / `finish()` / `close()`，事件 `started` / `result` / `sentenceEnd` / `finished` / `failed|error` / `close`（`result` 已过滤心跳）。默认建连超时 10 s、任务超时 60 s。参见 [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md)。

**C#**：`FunAsrSpeechTranscriber` + `FunAsrTranscriberOptions`，`StartAsync` → `SendAudioAsync` → `StopAsync` → `DisposeAsync`；事件 `SentenceBegin` / `PartialResult` / `SentenceEnd` / `Completed`，运行中可 `SendContextAsync` 更新上下文。

**Ruby**：`DashScope::Speech::FunAsrSpeechTranscriber`，`transcribe_pcm_file` 按实时节奏发送并等待完成，或手动 `start`/`send_audio`/`stop`；超时由 `connect_timeout`/`start_timeout`/`stop_timeout` 控制。

**移动端（Android / iOS / HarmonyOS / Flutter）**：统一 NUI 风格接口——初始化（`initialize` / `nui_initialize` / `nuiInitialize`）→ 设置识别参数（`setParams` / `nui_set_params` / `dialogSetParams`）→ `startDialog` → 在音频回调中供音或主动 `updateAudio`/`sendAudio` → 事件回调取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。连接参数中 `service_mode` 固定 `"1"`，`device_id` 必填用于日志追踪；任务参数通过 `nls_config.model` / `sample_rate` / `sr_format` 指定，须与实际音频一致。

## 限制与注意事项

- **采样率固定 16 kHz、单声道**；`format`/`sample_rate` 必须与实际音频一致，否则识别异常。
- **必须先收到 `task-started` 再上行音频**；`run-task` 不携带音频数据。
- `keep_dialect` 与 `language_hints` **仅在最终结果（`sentence_end=true`）生效**，中间结果不支持。
- 中间结果默认关闭，需显式 `intermediate_result_enabled=true`；中间文本会被修订，以最终句为准。
- 长时间静音需开启 `heartbeat` 并持续发送静音音频，否则连接会超时断开。
- 移动端不要硬编码长期 API Key，建议由应用服务端签发临时 API Key；API Key 与端点必须同地域。
- 每次任务生成新的 `task_id`，同一轮所有事件复用该值；AOQ 重连需重新获取连接凭证。

> **注意**：域名存在新旧两套写法。[Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) 与 Java SDK 明确要求从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`；而 Node.js SDK 的 `baseUrl` 默认值、以及 Android/iOS/HarmonyOS 的参数示例仍使用旧域名 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。新接入请显式配置专属域名。

> **注意**：`task_id` 在客户端事件文档中规定为 UUID 格式，但 WebSocket 的 Java 示例使用 `UUID.randomUUID().toString().replace("-","").substring(0,32)` 生成 32 位无连字符字符串。建议按协议文档使用标准 UUID。

> **注意**：C# `FunAsrTranscriberOptions.Model` 的默认值是 `qwen-audio-3.1-asr-flash-streaming`（Streaming 系列），使用本模型必须显式设置为 `qwen-audio-3.1-asr-flash-message`。同理，`MultiThresholdModeEnabled`、`SpecialWordFilter` 仅适用于 Streaming 系列，`IntermediateResultEnabled`、`DisfluencyRemovalEnabled` 仅适用于 Message 系列，不要混用。

> **注意**：Ruby SDK 1.2.0 无法通过 `intermediate_result_enabled` 开启中间结果；如需中间结果，需自行在 `run-task` 事件中设置该参数，或改用其他 SDK / 直连 WebSocket。

> **注意**：Python、Java、HarmonyOS、Flutter 文档中的部分示例默认使用 Streaming 系列模型（如 `qwen-audio-3.0-asr-flash-streaming`、`qwen-audio-3.1-asr-flash-streaming`），复用示例时务必替换 `model` 并核对采样率与格式。

## 来源文档

- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)
- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)



# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼实时语音识别（ASR）的消息式接口，模型 ID 为 `qwen-audio-3.1-asr-flash-message`，通过 `run-task` / `continue-task` / `finish-task` 客户端事件与 `task-started` / `result-generated` / `task-finished` / `task-failed` 服务端事件驱动一次双工识别任务。音频不随事件 JSON 传输：WebSocket 走二进制帧，AOQ 走 Audio Track。本页汇总模型与接入方式、事件流程、关键参数、SDK 用法及限制。

## 支持的模型与接入方式

| 项目 | 说明 |
| --- | --- |
| 模型 ID | `qwen-audio-3.1-asr-flash-message` |
| 任务标识 | `task_group=audio`、`task=asr`、`function=recognition`、`streaming=duplex` |
| 接入协议 | WebSocket、AOQ（Audio Track 上行音频 + Data Track 收发事件） |
| 地域 | 华北2（北京）、新加坡 |
| 采样率 | 仅 16000 Hz、单声道 |

WebSocket 端点（详见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)）：

- 北京：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 HTTP 401/403）；可选 `user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（默认不启用，非必要勿开）。

AOQ 需先由 AppServer 调用 `POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-message`（带 `x-dashscope-rtc-transport: moq`）换取连接凭证，再把 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`extraInfo.workspaceIdHash` 映射到 `AoqConnectConfig`。API Key 只保留在 AppServer。完整流程见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)。

> **注意**：部分 SDK 文档（[Android](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md)、iOS、HarmonyOS、Node.js）仍把 `dashscope.aliyuncs.com` 作为默认/示例地址，而 Java、Python SDK 文档已明确要求迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`。新接入请统一使用专属域名，并保证 API Key 与地域一致。

## 事件交互流程

1. 建连后发送 `run-task`（仅配置任务，**不携带音频**）。
2. 收到 `task-started` 后才开始上行音频；WebSocket 用二进制帧，AOQ 用 `enableSendMediaStream(..., true)` 打开 Audio 轨。
3. 持续上行音频，同时接收 `result-generated`。
4. 任务运行期间可用 `continue-task` 更新对话上下文（音频仍走音频通道）。
5. 音频发完后发送 `finish-task`，继续接收结果直到 `task-finished`；失败返回 `task-failed`（读取 `header.error_code` / `header.error_message`）。
6. 关闭连接、释放资源。

字段定义分别见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) 与 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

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

`task_id` 为客户端生成的 UUID，同一轮任务的所有事件复用该值；不带上下文时 `input` 传 `{}`。

## 关键参数（payload.parameters）

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | `pcm`/`wav`/`mp3`/`opus`/`speex`/`aac`/`amr`；`wav` 必须 PCM 编码，`opus`/`speex` 必须 Ogg 封装，`amr` 仅 AMR-NB |
| `sample_rate` | integer | 必填 | 仅 `16000` |
| `intermediate_result_enabled` | boolean | `false` | 开启后返回可修订的中间结果 |
| `disfluency_removal_enabled` | boolean | `false` | 过滤语气词并润色（Message 系列专有） |
| `keep_dialect` | boolean | `false` | 保留方言表达；仅最终结果生效 |
| `language_hints` | array[string] | 自动识别 | `zh`/`en`/`ja`/`ko`/`vi`/`th`/`ar`/`fr`/`de`/`es`/`ru` 等 30 种；仅最终结果生效 |
| `vad_model` | string | `far_field_meeting_16k` | 近场用 `near_meeting_16k`（耳麦、手持手机），远场用默认值（音箱、会议室、车载） |
| `max_sentence_silence` | integer | `800` | VAD 断句静音阈值（ms），范围 [200, 6000] |
| `speech_noise_threshold` | float | — | VAD 灵敏度，范围 [-1.0, 1.0]；越接近 -1 越易把噪音当语音，越接近 +1 越易过滤语音。建议以 0.1 步长小幅调整并充分测试 |
| `vocabulary_id` | string | — | 预编译热词列表 ID，适合跨请求复用的稳定词表 |
| `vocabulary` | object | — | 即时热词，键为词、值为权重 [1,5] 或 50（超级热词，最多 50 个） |
| `heartbeat` | boolean | `false` | 开启后持续发送静音音频可保活；关闭时长时间静音会超时断连 |

热词合并规则：预编译热词与即时热词同时配置时会合并，超过 2000 个则随机取 2000 个使用。

### 上下文增强（payload.input.context）

- `role`：`user`（前几轮用户识别结果或领域词表，`content.type=input_text`）/ `assistant`（大模型回复，`content.type=text`）。
- 数量：`input_text` 与 `text` 各最多 5 条，超出保留最近 5 条。
- 长度：每轮 `user` + `assistant` 的 `text` 合计不超过 400 字符，超出从末尾截断。
- 顺序：按对话轮次排列，同一轮 `user` 必须在 `assistant` 之前。
- 运行中更新用 `continue-task`（Node.js 为 `updateContext`，C# 为 `SendContextAsync`）。

## 结果解析要点

`result-generated.payload.output.sentence` 主要字段：`sentence_id`、`begin_time`、`end_time`、`text`、`sentence_begin`、`sentence_end`、`heartbeat`、`words[]`（字级时间戳与 `punctuation`）。

- `sentence_end=true` 只表示当前句结束，**不代表任务结束**；任务结束以 `task-finished` 为准。
- `heartbeat=true` 的心跳包（`sentence_id=0`）应跳过。
- 中间文本会被修订，应按 `sentence_id` 覆盖更新同一句，不要拼接中间文本。
- `usage`（`duration`、`input_tokens`、`output_tokens`、`total_tokens`）是**当前任务累计值**，不要逐事件相加，最终以 `task-finished` 为准。

## SDK 使用方式

[SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) 覆盖 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter。

**Python**（`client.audio.asr`）：`recognize_file` 自动分块并驱动到任务结束；`recognize` 创建双向流式会话，`with` 上下文自动 `start`，循环 `send_audio_frame`，用 `events()` 并发接收，最后 `stop`。建议每帧约 100 ms、1 KB–16 KB。

```python
client = dashscope.Client(api_key=os.environ["DASHSCOPE_API_KEY"],
                          workspace="{WorkspaceId}", region="cn-beijing")
for event in client.audio.asr.recognize_file(
        "asr_example.wav", model="qwen-audio-3.1-asr-flash-message",
        format="wav", sample_rate=16000):
    sentence = ((event.get("payload") or {}).get("output") or {}).get("sentence") or {}
    if sentence.get("text") and not sentence.get("heartbeat"):
        print(sentence["text"])
```

**Java**：初始化前设置 `Constants.baseWebsocketApiUrl`，用 `Recognition` + `RecognitionParam`（`model`/`format`/`sampleRate`）；`call` 为非流式，Flowable/回调为双向流式；结束后 `recognizer.getDuplexApi().close(1000, "bye")`。参见 [Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md)。

**Node.js**：需 Node.js 18+，本地安装 `dashscope-sdk-nodejs-0.1.0.tgz`。`RecognitionClient` 方法为 `start()` → `sendAudio()` → `updateContext()` → `finish()` → `close()`；事件 `started`/`result`/`sentenceEnd`/`finished`/`failed|error`/`close`。超时由 `connectTimeoutMs`（默认 10000）与 `taskTimeoutMs`（默认 60000，`0` 为不限）控制。详见 [Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md)。

**C#**：`FunAsrSpeechTranscriber` + `FunAsrTranscriberOptions`，`StartAsync` → `SendAudioAsync` → `StopAsync` → `DisposeAsync`；订阅 `SentenceEnd`，需要中间结果时订阅 `PartialResult` 并设置 `IntermediateResultEnabled=true`。

**Ruby**：`DashScope::Speech::FunAsrSpeechTranscriber`，`transcribe_pcm_file` 按实时节奏发送；手动控制用 `start`/`send_audio`/`stop`，超时用 `connect_timeout`/`start_timeout`/`stop_timeout`。

**移动端（Android / iOS / HarmonyOS / Flutter）**：共用 NUI 会话接口，流程为 `initialize`（连接参数 JSON：`url`、`apikey`、`service_mode="1"`、`device_id`）→ `setParams`（`nls_config.model`、`sample_rate`、`sr_format`）→ `startDialog` → `onNuiNeedAudioData` 回调供音或 `updateAudio` 主动推音 → `onNuiEventCallback` 取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。关键事件：`EVENT_ASR_PARTIAL_RESULT`、`EVENT_SENTENCE_END`、`EVENT_TRANSCRIBER_COMPLETE`、`EVENT_ASR_ERROR`。

> **注意**：C# SDK 的 `Model` 默认值是 `qwen-audio-3.1-asr-flash-streaming`，HarmonyOS 文档正文示例代码里的 `nls_config.model` 也写成 `qwen-audio-3.0-asr-flash-streaming`，与"示例使用 `qwen-audio-3.1-asr-flash-message`"的说明不一致。调用 Message 模型时必须显式指定 `qwen-audio-3.1-asr-flash-message`。

> **注意**：[Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) 1.2.0 无法通过 `intermediate_result_enabled` 开启中间结果，需要中间结果时请改用其他 SDK 或自行在 `run-task` 中设置该参数。

## 限制与注意事项

- **采样率固定 16 kHz、单声道**；`format`/`sample_rate` 必须与实际音频一致，否则识别异常。8 kHz 场景请改用 `fun-asr-flash-8k-realtime` 等其他模型。
- **必须等 `task-started` 再上行音频**，`run-task` 不携带音频数据。
- **中间结果默认关闭**（Message 系列），与 Qwen-Audio-ASR-Streaming 系列默认持续返回中间结果的行为不同；`disfluency_removal_enabled`、`intermediate_result_enabled` 仅适用于 Message 系列，而 `MultiThresholdModeEnabled`、`SpecialWordFilter` 仅适用于 Streaming 系列，不要混用。
- `keep_dialect` 与 `language_hints` 只在 `sentence_end=true` 的最终结果生效，中间结果不支持。
- 长时间静音需开启 `heartbeat` 并持续发送静音音频，否则连接会超时断开。
- API Key 通过环境变量注入，勿硬编码；移动端建议由服务端下发临时 API Key。北京与新加坡的 API Key 不通用。
- AOQ 建连凭证有有效期（请求指定 `tokenExpiresInSecs` 时响应返回 `sidExpiresInSecs`，表示建连 Token 有效期而非会话时长）；连接异常后需重新获取凭证再建连，并清理本地任务状态。
- 任务结束务必关闭连接 / `release` 释放资源，避免连接泄漏。

## 来源文档

- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)



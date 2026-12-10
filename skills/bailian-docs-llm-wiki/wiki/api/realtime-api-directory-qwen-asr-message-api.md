# realtime api directory qwen asr message api

Qwen-Audio-ASR-Message 是百炼实时语音识别（Realtime ASR）中的"消息式"接口族，当前模型为 `qwen-audio-3.1-asr-flash-message`。它通过 `run-task` / `continue-task` / `finish-task` 三类客户端事件与 `task-started` / `result-generated` / `task-finished` / `task-failed` 服务端事件驱动一次双工识别任务，音频本身走独立的音频通道（WebSocket 二进制帧或 AOQ Audio Track）。默认只返回每句的最终文本，中间结果需显式开启。

## 模型与接入方式

| 项目 | 说明 |
| --- | --- |
| 模型 ID | `qwen-audio-3.1-asr-flash-message` |
| 任务标识 | `task_group=audio`、`task=asr`、`function=recognition`、`streaming=duplex` |
| 采样率 | 仅支持 `16000` Hz，单声道 |
| 接入协议 | WebSocket、AOQ（Audio Track + Data Track） |
| 地域 | 华北2（北京）、新加坡 |

接口总览与子文档索引见 [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md)。同组的 Qwen-Audio-ASR-Streaming、Fun-ASR-Realtime 共用大部分 SDK 入口，切换模型即可，但参数支持范围不同（见下文注意事项）。

## 事件交互流程

1. 建立连接（WebSocket 握手或 AOQ 建连）。
2. 发送 `run-task` 配置任务，**收到 `task-started` 后才能发送音频**。
3. 持续发送音频，同时接收 `result-generated`。
4. 任务运行期间可用 `continue-task` 更新对话上下文（音频仍走音频通道）。
5. 音频发送完毕后发送 `finish-task`，继续接收剩余结果。
6. 收到 `task-finished` 表示任务结束；失败时返回 `task-failed`，读取 `header.error_code` / `header.error_message`。
7. 关闭连接、释放资源。

字段级定义参见 [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) 与 [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md)。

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

`task_id` 由客户端生成（UUID），同一轮任务的所有事件复用同一个值；不携带上下文时 `input` 传 `{}`。

## 关键参数

### 音频与结果控制

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | `pcm` / `wav` / `mp3` / `opus` / `speex` / `aac` / `amr`。`wav` 必须 PCM 编码；`opus`/`speex` 必须 Ogg 封装；`amr` 仅 AMR-NB |
| `sample_rate` | integer | 必填 | 仅 `16000` |
| `intermediate_result_enabled` | boolean | `false` | 开启后返回可修订的流式中间结果 |
| `disfluency_removal_enabled` | boolean | `false` | 过滤语气词并润色输出（Message 系列专有） |
| `keep_dialect` | boolean | `false` | `true` 保留方言表达；仅对 `sentence_end=true` 生效 |
| `heartbeat` | boolean | `false` | 开启后持续发送静音音频可保活连接，否则静音会超时断连 |

### VAD 与断句

| 参数 | 取值 | 说明 |
| --- | --- | --- |
| `vad_model` | `near_meeting_16k` / `far_field_meeting_16k`（默认） | 近场（耳麦、手持手机）/ 远场（音箱、会议室、车载） |
| `max_sentence_silence` | `[200, 6000]` ms，默认 `800` | 静音超过该阈值判定句子结束 |
| `speech_noise_threshold` | `[-1.0, 1.0]` | 越接近 -1 噪音更易被判为语音；越接近 +1 语音更易被过滤。建议以 0.1 为步长小幅调整并充分测试 |

### 准确率增强

- **预编译热词** `vocabulary_id`：预先创建热词列表后跨请求复用。
- **即时热词** `vocabulary`：`{词: 权重}`，权重 `[1,5]` 或 `50`（超级热词，最多 50 个）。与预编译热词合并后超过 2000 个时随机取 2000 个。
- **上下文** `input.context`：`role` 为 `user`（`content.type=input_text`）或 `assistant`（`content.type=text`），按对话轮次排列，`user` 在对应 `assistant` 之前；两类消息各最多 5 条（超出保留最近 5 条），每轮 `text` 总长度不超过 400 字符（超出从末尾截断）。任务运行中可通过 `continue-task` 更新。
- **语种提示** `language_hints`：数组，如 `zh`、`en`、`ja`、`ko`、`fr`、`de` 等 30 种语言代码；不设置则自动识别。仅对最终结果生效。

## 服务端结果处理

`result-generated` 的 `payload.output.sentence` 包含：

- `sentence_id`：从 1 递增；心跳包固定为 0。
- `sentence_begin` / `sentence_end`：句子开始 / 句子定稿。**`sentence_end=true` 只代表当前句结束，任务结束以 `task-finished` 为准。**
- `text`、`begin_time` / `end_time`（中间结果或心跳可能为 `null`）、`words[]`（字级时间戳与标点）。
- `heartbeat=true` 的结果直接跳过。

处理要点：

- 中间文本会被修订，**按 `sentence_id` 覆盖更新同一句**，不要拼接中间文本。
- `usage` 是**当前任务的累计用量**（`input_tokens` / `output_tokens` / `total_tokens` / `duration`），不要把各事件的 `usage` 相加，以 `task-finished` 为准。

## 使用方式

### WebSocket 原生接入

端点（`{WorkspaceId}` 替换为业务空间 ID）：

- 北京：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 HTTP 401/403）；可选 `user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`。音频必须为单声道二进制帧。完整流程与 Java 原生示例见 [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md)。

### Python SDK

`client.audio.asr` 提供 `recognize_file`（本地文件，SDK 自动分块并驱动到任务结束）与 `recognize`（双向流式会话）：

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
    sentence = ((event.get('payload') or {}).get('output') or {}).get('sentence') or {}
    if sentence.get('text') and not sentence.get('heartbeat'):
        print(sentence['text'])
```

双向流式：`with` 上下文自动 `start`，循环 `send_audio_frame`（建议每帧约 100 ms、1 KB–16 KB），另起线程迭代 `events()`，最后 `stop`。详见 [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md)。

### Java SDK

初始化前设置 `Constants.baseWebsocketApiUrl` 为对应地域端点，使用 `Recognition` + `RecognitionParam`（`model` / `format` / `sampleRate`）；非流式 `call(param, file)`，流式使用回调或 Flowable。任务结束后调用 `recognizer.getDuplexApi().close(1000, "bye")`。参见 [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md)。

### Node.js / C# / Ruby

- **Node.js**（Node ≥ 18）：`RecognitionClient`，方法 `start()` → `sendAudio()` → `finish()` → `close()`，任务中可 `updateContext()`；事件 `started` / `result` / `sentenceEnd` / `finished` / `failed|error` / `close`（`result` 已过滤心跳）。默认建连超时 10 s、任务超时 60 s。见 [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md)。
- **C#**：`FunAsrSpeechTranscriber` + `FunAsrTranscriberOptions`，`StartAsync` → `SendAudioAsync` → `StopAsync` → `DisposeAsync`；事件 `SentenceBegin` / `PartialResult` / `SentenceEnd` / `Completed`，运行中可 `SendContextAsync`。
- **Ruby**：`DashScope::Speech::FunAsrSpeechTranscriber`，`transcribe_pcm_file` 或 `start` / `send_audio` / `stop`，定稿走 `on_sentence_end`。

### 移动端 SDK（Android / iOS / HarmonyOS / Flutter）

统一流程：`initialize`（连接参数 JSON：`url`、`apikey`、`device_id`、`service_mode="1"`）→ `setParams`（`nls_config.model` / `sample_rate` / `sr_format`）→ `startDialog` → 在 `onNuiNeedAudioData` 提供录音或 `updateAudio` 主动推送 → `onNuiEventCallback` 取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。移动端不要硬编码长期 API Key，建议由应用服务端下发临时 API Key。Flutter 侧参数示例见 [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md)。

### AOQ 接入

1. AppServer 用 API Key 请求 `POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-message`，带头 `x-dashscope-rtc-transport: moq`，获取 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`extraInfo.workspaceIdHash` 并映射为 `AoqConnectConfig`。API Key 只保存在 AppServer。
2. 初始化引擎，发布 Audio + Data 轨、订阅 Data 轨；建连时先关闭 Audio 发送（`enableSendMediaStream(..., false)`）。
3. 连接状态为 `Connected` 后，通过 Data 轨发送 `run-task`；收到 `task-started` 再打开 Audio 上行。
4. 结束时停止采集、发送 `finish-task`，等待 `task-finished` 后释放资源。重连需重新获取凭证。

细节见 [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md)。使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`；`sidExpiresInSecs` 是建连 Token 有效期，不是会话时长。

## 限制与注意事项

- 采样率固定 16 kHz、单声道；`format` / `sample_rate` 必须与实际音频一致。
- 默认只返回句子定稿；需要中间结果必须显式设置 `intermediate_result_enabled=true`。
- `keep_dialect`、`language_hints` 只在 `sentence_end=true` 时生效。
- `MultiThresholdModeEnabled`、`SpecialWordFilter` 仅适用于 Streaming 系列；`DisfluencyRemovalEnabled`、`IntermediateResultEnabled` 仅适用于 Message 系列。
- 未开启 `heartbeat` 时，长时间发送静音会导致连接超时断开。
- AOQ 场景下 SDK 的编码配置（如 Opus 16 kHz 单声道）只用于媒体轨传输，模型输入格式仍由任务事件的 `parameters.format` 指定，两者不要混淆。

> **注意**：域名存在新旧两套。[Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) 与 Java SDK 明确要求从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`；而 Node.js SDK 的 `baseUrl` 默认值、Android/iOS/HarmonyOS 的 `url` 示例仍写的是旧域名 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。新接入请统一使用专属域名，并保证 API Key 与地域一致。

> **注意**：Ruby SDK 1.2.0 无法通过 `intermediate_result_enabled` 开启中间结果（见 [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md)），如需中间结果请改用其他 SDK 或自行在 `run-task` 中传参。C# SDK 的 `Model` 默认值是 `qwen-audio-3.1-asr-flash-streaming`，使用本接口时必须显式指定 `qwen-audio-3.1-asr-flash-message`。

> **注意**：上下文长度约束在不同文档中表述不一致——客户端事件文档为"每轮 `user` 与 `assistant` 的 `text` 总长度不超过 400 字符"，Node.js SDK 文档写作"文本共少于 400 字符"。以客户端事件文档的按轮次 400 字符为准。另外 HarmonyOS 文档正文声明示例使用 `qwen-audio-3.1-asr-flash-message`，但代码片段中的 `nls_config.model` 仍为 `qwen-audio-3.0-asr-flash-streaming`，复制示例时需自行替换模型 ID。

## 来源文档

- [Qwen-Audio-ASR-Message](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-api)
- [Qwen-Audio-ASR-Message客户端事件](../../raw/_short/qwen-asr-message-client-events-1721a061cc8750e6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-client-events)
- [Qwen-Audio-ASR-Message服务端事件](../../raw/_short/qwen-asr-message-server-events-f2a670ecbf4abcc9.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-message-websocket-api-8b78d8662335cafa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-api)
- [Qwen-Audio-ASR-Message AOQ 接入](../../raw/_short/qwen-asr-message-aoq-access-7699c2c24f2a0149.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-aoq-access)
- [Qwen-Audio-ASR-Message Python SDK](../../raw/_short/qwen-asr-message-websocket-sdk-python-06f03701cdddda13.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-python)
- [SDK 参考](../../raw/_short/qwen-asr-message-websocket-sdk-b2b433d2975fa641.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk)
- [Qwen-Audio-ASR-Message Java SDK](../../raw/_short/qwen-asr-message-websocket-sdk-java-4524c054fb74f217.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-java)
- [Qwen-Audio-ASR-Message Node.js SDK](../../raw/_short/qwen-asr-message-websocket-sdk-nodejs-627576e97b262b0a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Message C# SDK](../../raw/_short/qwen-asr-message-websocket-sdk-csharp-7aa85c2b1a5a929c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Message Ruby SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ruby-13c0fb89c6e5594a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Message Android SDK](../../raw/_short/qwen-asr-message-websocket-sdk-android-b9e8e19722b5d570.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-android)
- [Qwen-Audio-ASR-Message iOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-ios-fb447b88c464d9d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-ios)
- [Qwen-Audio-ASR-Message HarmonyOS SDK](../../raw/_short/qwen-asr-message-websocket-sdk-harmonyos-98cb0f5731fef1cb.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Message Flutter SDK](../../raw/_short/qwen-asr-message-websocket-sdk-flutter-1042f8131f3deccc.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-message-websocket-sdk-flutter)



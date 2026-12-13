# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼平台的实时（双向流式）语音识别接口族，客户端持续上行音频、服务端持续返回中间结果与句子定稿，支持热词、上下文增强、字级时间戳与多语种识别。接入方式分为 WebSocket（服务端/桌面端）与 AOQ（移动端实时媒体通道），两者共用同一套 `run-task` / `result-generated` / `finish-task` 事件协议。本页汇总模型能力、关键参数、接入方式与常见限制，细节以各原始文档为准。

## 支持的模型与功能

| 模型 ID | 说明 |
| --- | --- |
| `qwen-audio-3.1-asr-flash-streaming` | 主推模型，支持 `continue-task` 运行中更新上下文、`keep_dialect`、`vad_model`；按 Token 计费 |
| `qwen-audio-3.0-asr-flash-streaming` | 早期版本，按音频时长计费；部分 SDK 麦克风示例仍使用该模型 |

核心能力：

- 流式中间结果 + 句子定稿（`sentence_begin` / `sentence_end`），字级时间戳 `words`。
- 预编译热词（`vocabulary_id`）与即时热词（`vocabulary`）、上下文增强（`input.context`）。
- VAD 断句控制、方言保留、语种提示、敏感词过滤、静音心跳保活。
- 下一句预览 `stash`（仅用于实时预览，不可直接拼进正文）。

目录与子文档入口见 [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md)。同组还有非流式的 Qwen-Audio-ASR-Message（`qwen-audio-3.1-asr-flash-message`，仅支持 16000 Hz）与 Fun-ASR-Realtime，多数 SDK 三者共用同一套接口，仅切换 `model`。

## 事件协议

交互顺序（WebSocket 与 AOQ 一致）：

1. 建连（WebSocket 握手 / AOQ 连接成功）。
2. 发送 `run-task` → 收到 `task-started`。
3. **收到 `task-started` 后**才开始上行音频；持续接收 `result-generated`。
4. 音频发完后发送 `finish-task`，继续接收剩余 `result-generated`。
5. 收到 `task-finished` 表示任务结束；失败时收到 `task-failed`（读 `header.error_code` / `header.error_message`）。
6. 关闭连接。

`run-task` 关键字段：`header.action=run-task`、`header.task_id`（UUID）、`header.streaming=duplex`；`payload.task_group=audio`、`task=asr`、`function=recognition`、`model`、`parameters`、`input`（无上下文时传 `{}`）。

```json
{
  "header": { "action": "run-task", "task_id": "3756efcf-8388-41c8-832a-9a70bf046f55", "streaming": "duplex" },
  "payload": {
    "task_group": "audio", "task": "asr", "function": "recognition",
    "model": "qwen-audio-3.1-asr-flash-streaming",
    "parameters": { "format": "pcm", "sample_rate": 16000 },
    "input": {}
  }
}
```

音频**不通过 `run-task` 携带**：WebSocket 用二进制帧（必须单声道），AOQ 用 Audio Track。字段全量说明见 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) 与 [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)。

结果读取要点：

- 正文取 `payload.output.sentence.text`；`payload.output.text` 为字词+标点拼接，`payload.output.output` 是兼容结构，不要重复处理。
- `heartbeat=true` 的结果直接跳过（此时 `sentence_id=0`）。
- `sentence_end=true` 只代表**当前句**结束，任务结束以 `task-finished` 为准；`words[].fixed` 不能替代 `sentence_end`。
- 按 `sentence_id` 覆盖更新同一句文本；`stash` 仅做下一句预览。
- `usage` 是**任务累计值**，不要逐事件相加；优先读 `payload.usage`。3.0 看 `duration`（秒），3.1 看 `input_tokens` / `output_tokens` / `total_tokens`。

## 关键参数

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | `pcm` / `wav` / `mp3` / `opus` / `speex` / `aac` / `amr`；Opus/Speex 需 Ogg 封装，WAV 需 PCM 编码，AMR 仅 AMR-NB |
| `sample_rate` | int | 必填 | 采样率（Hz），需与实际音频一致 |
| `max_sentence_silence` | int | 800 | VAD 断句静音阈值（ms），范围 [200, 6000] |
| `multi_threshold_mode_enabled` | bool | false | 多阈值模式，防止断句过长 |
| `speech_noise_threshold` | float | — | VAD 灵敏度，[-1.0, 1.0]；越接近 -1 噪音更易被当作语音，越接近 +1 语音更易被过滤。建议以 0.1 步长小幅调整并充分测试 |
| `vad_model` | string | `far_field_meeting_16k` | 近场 `near_meeting_16k`（耳麦、手持手机）/ 远场（音箱、会议室、车载）。**仅 3.1** |
| `keep_dialect` | bool | false | 保留方言表达；false 时转写为普通话。**仅 3.1** |
| `vocabulary_id` | string | — | 预编译热词表 ID，需事先创建，适合跨请求复用 |
| `vocabulary` | object | — | 即时热词 `{词: 权重}`，权重 [1,5] 或 50（超级热词，最多 50 个） |
| `language_hints` | array[string] | 自动识别 | `zh`/`en`/`ja`/`ko`/`vi`/`th`/`id`/`ms`/`tl`/`hi`/`ar`/`fr`/`de`/`es`/`pt`/`ru`/`it` 等 30 种 |
| `heartbeat` | bool | false | 开启后持续发送静音音频可保活；关闭时长时间静音会超时断连 |
| `special_word_filter` | string | — | 敏感词规则的 **JSON 字符串**，最多 32 个词 |
| `input.context` | array | — | 对话上下文，`role` 为 `user`（`content.type=input_text`）或 `assistant`（`type=text`） |

热词与上下文限制：

- 预编译 + 即时热词合并后超过 2000 个时，随机保留 2000 个。
- 上下文：`input_text` 与 `text` 类型各最多 5 条（超出保留最近 5 条）；每轮 user+assistant 文本总长不超过 400 字符，超出从末尾截断；同一轮中 `user` 必须排在 `assistant` 之前。

敏感词过滤示例：

```json
{
  "special_word_filter": "{\"filter_with_signed\":{\"word_list\":[\"项目\"]},\"filter_with_empty\":{\"word_list\":[\"报告\"]},\"system_reserved_filter\":false}"
}
```

> **注意**：上下文长度限制的表述在不同文档中不一致——客户端事件文档为「每轮 user 与 assistant 的 text 总长度不超过 400 字符」，而 Node.js SDK 文档写作「每种角色最多 5 条，文本共少于 400 字符」。以客户端事件文档的协议定义为准，并在实现时按更严格的口径截断。

## 使用方式

### 1. WebSocket 直连

接口地址（`{WorkspaceId}` 为业务空间 ID，API Key 需与地域匹配）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`
- 德国（法兰克福）：`wss://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 HTTP 401/403）、`user-agent`（可选）、`X-DashScope-WorkSpace`（可选）、`X-DashScope-DataInspection`（可选，非必要不启用）。详见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。

### 2. AOQ 接入（移动端）

Audio 轨上行音频、Data 轨收发任务事件，流程见 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)：

1. **AppServer 获取凭证**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference?model=qwen-audio-3.1-asr-flash-streaming`，带 `Authorization: Bearer ...` 与 `x-dashscope-rtc-transport: moq`。API Key 只保存在 AppServer，客户端只拿 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`extraInfo.workspaceIdHash`。使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`。
2. **初始化并建连**：`AoqClientEngine.createEngine`，设置音频编码（示例 16 kHz / 单声道 / Opus / 24 kbps），publish Audio+Data 轨、subscribe Data 轨；建连时先 `enableSendMediaStream(Audio, false)`。
3. **启动任务**：连接状态为 `AoqConnectionStatusConnected` 后，通过 Data 轨发送 `run-task`；收到 `task-started` 再 `enableSendMediaStream(Audio, true)`。
4. 在 `onDataMsg` 中解析事件；`task-failed` 时停止上行并读取错误码。重连需重新获取凭证。

> **注意**：`sidExpiresInSecs` 仅在请求指定 `tokenExpiresInSecs` 时返回，表示**建连 Token 有效期**，不是会话时长。另外 AOQ 文档只列出北京与新加坡两个接入点，WebSocket 文档还包含法兰克福；跨地域部署前请确认目标模型的地域支持范围。

### 3. SDK

覆盖 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter，入口见 [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md)。

**Python**（`client.audio.asr`，`recognize_file` 用于本地文件，`recognize` 用于双向流式）：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
for event in client.audio.asr.recognize_file(
        'asr_example.wav',
        model='qwen-audio-3.1-asr-flash-streaming',
        format='wav', sample_rate=16000):
    sentence = ((event.get('payload') or {}).get('output') or {}).get('sentence') or {}
    if sentence.get('text') and not sentence.get('heartbeat'):
        print(sentence['text'])
```

**Java**：`Recognition` + `RecognitionParam`，初始化前设置 `Constants.baseWebsocketApiUrl`；`recognizer.call(param, file)` 为非流式，`Flowable` / 回调方式为双向流式；结束后 `recognizer.getDuplexApi().close(1000, "bye")`。

**Node.js**（需 Node.js 18+，`dashscope-sdk-nodejs/asr`）：

```javascript
import { RecognitionClient } from 'dashscope-sdk-nodejs/asr'
const asr = new RecognitionClient({ model: 'qwen-audio-3.1-asr-flash-streaming', format: 'pcm', sampleRate: 16000 })
asr.on('sentenceEnd', s => console.log(s.text))
await asr.start()
for (let i = 0; i < pcm.length; i += 3200) { asr.sendAudio(pcm.subarray(i, i + 3200)); await sleep(100) }
await asr.finish(); asr.close()
```

事件：`started` / `result` / `sentenceEnd` / `finished` / `failed`|`error` / `close`；`result` 已过滤心跳。超时由 `connectTimeoutMs`（默认 10000）与 `taskTimeoutMs`（默认 60000，0 表示不限制）控制。

**C# / Ruby**：`FunAsrSpeechTranscriber`（类名沿用 Fun-ASR，通过 `Model` 指定本系列模型）。C# 流程为 `StartAsync` → `SendAudioAsync` → `StopAsync` → `DisposeAsync`，事件 `PartialResult` / `SentenceEnd` / `Completed`；Ruby 用 `transcribe_pcm_file` 或 `start`/`send_audio`/`stop`，回调 `on_sentence_end`、`on_failed`。

**Android / iOS / HarmonyOS / Flutter**：统一 NUI 风格接口——`initialize`（连接参数 JSON：`url`、`apikey`、`device_id`、`service_mode="1"`）→ `setParams`（模型与识别效果参数）→ `startDialog` → `onNuiNeedAudioData` / `updateAudio` 供音频 → `onNuiEventCallback` 取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。Flutter 对应 `nuiInitialize` / `dialogSetParams` / `dialogStart` / `sendAudio` / `dialogStop` / `nuiRelease`，任务参数放在 `nls_config`（`model`、`sample_rate`、`sr_format`），事件从 `eventStream` 读取。

## 限制与注意事项

- **时序**：必须等到 `task-started` 才能上行音频；`finish-task` 后仍会继续收到结果，不要提前关闭连接。
- **音频**：WebSocket 二进制帧须为单声道；`format` / `sample_rate` 必须与实际音频严格一致，否则识别异常。示例常用 16 kHz、16-bit、单声道 PCM，分块 3200 字节 + 100 ms 间隔模拟实时节奏。
- **移动端安全**：不要硬编码长期 API Key，由应用服务端签发临时 API Key 下发；AOQ 场景 API Key 只留在 AppServer。
- **参数适用范围**：`vad_model`、`keep_dialect` 仅 3.1 支持；`multi_threshold_mode_enabled`、`special_word_filter` 仅 Streaming 系列；`intermediate_result_enabled`、`disfluency_removal_enabled` 仅 Message 系列（Streaming 默认持续返回中间结果）。
- **热词**：超级热词（权重 50）最多 50 个；合并热词上限 2000 个。
- **用量统计**：`usage` 为累计值，切勿逐事件累加，也不要同时统计 `payload.usage` 与 `payload.output.usage`。
- **静音保活**：默认 `heartbeat=false` 时长时间静音会超时断连，需要长连接空闲请开启并持续发送静音音频。

> **注意**：域名存在新旧两套写法。Python / Java SDK 文档明确建议从 `dashscope.aliyuncs.com`（北京）、`dashscope-intl.aliyuncs.com`（新加坡）迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`；但 Node.js SDK 的 `baseUrl` 默认值、Android / iOS / HarmonyOS 的示例 JSON 仍使用旧域名 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。新接入建议直接使用专属域名，并保证 API Key、WorkspaceId 与地域三者一致。

> **注意**：示例中的默认模型不统一。HarmonyOS 文档「快速开始」称使用 `qwen-audio-3.1-asr-flash-streaming`，但同页模型表与代码片段使用 `qwen-audio-3.0-asr-flash-streaming`；Python / Java 的麦克风与 Flowable 示例也使用 3.0。由于 `keep_dialect`、`vad_model`、`continue-task` 仅 3.1 支持，且 3.0 与 3.1 计费口径不同（时长 vs Token），复制示例时请显式确认 `model` 取值。

> **注意**：采样率描述存在差异。客户端事件文档称 `sample_rate` 支持任意采样率，但 Flutter 包内示例固定采集 16 kHz（使用 8k 模型需同时改录音采样率与 `nls_config.sample_rate`），Qwen-Audio-ASR-Message 仅支持 16000 Hz。实际可用采样率以所选模型与 SDK 采集能力为准。

> **注意**：`task_id` 协议要求 UUID 格式，而 WebSocket 文档的 Java 示例用 `UUID.randomUUID().toString().replace("-","").substring(0,32)` 生成 32 位无连字符 ID。两种写法示例中均出现，建议统一使用标准 UUID，并保证同一轮任务的所有事件复用同一个 `task_id`。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)



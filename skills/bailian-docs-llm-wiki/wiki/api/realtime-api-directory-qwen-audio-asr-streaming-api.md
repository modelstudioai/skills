# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼平台的实时流式语音识别服务，支持通过 WebSocket 或 AOQ（基于 WebRTC/MoQ）协议接入，实现边说边出字的低延迟转写。本文汇总该服务的模型能力、事件协议、关键参数与多语言 SDK 用法，供开发者快速集成参考。完整的接口目录见 [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md)。

## 支持的模型与功能

| 模型 ID | 计费方式 | 说明 |
| --- | --- | --- |
| `qwen-audio-3.1-asr-flash-streaming` | 按 Token（`input_tokens` / `output_tokens` / `total_tokens`） | 支持方言保留、VAD 模型选择、运行中更新上下文（`continue-task`） |
| `qwen-audio-3.0-asr-flash-streaming` | 按音频时长（`duration`，秒） | 基础流式识别能力 |

核心功能：

- **双向流式识别**：持续上行音频，实时返回句子开始、中间结果和句子定稿。
- **多语种自动识别**：不设置 `language_hints` 时自动检测；可指定最多 4 个语种提示（zh、en、ja、ko、vi、th、id、ms、tl、hi、ar、fr、de、es、pt、ru 等约 30 种）。
- **热词增强**：预编译热词表（`vocabulary_id`，跨请求复用）与即时热词（`vocabulary`，会话级键值对）。
- **上下文增强**：传入历史对话文本辅助专有词汇识别。
- **字级时间戳**：结果中的 `words` 数组包含每个字的起止时间与标点。
- **敏感词过滤**：替换为星号或从结果中移除。

> **注意**：`keep_dialect`、`vad_model` 以及运行期间的 `continue-task` 上下文更新仅适用于 `qwen-audio-3.1-asr-flash-streaming`，在 3.0 模型上传入无效。同组的 Qwen-Audio-ASR-Message（`qwen-audio-3.1-asr-flash-message`）仅支持 16000 Hz 采样率，且部分参数（如 `IntermediateResultEnabled`、`DisfluencyRemovalEnabled`）仅对 Message 系列生效，不要混用。

## 事件协议与交互流程

任务采用 duplex 双工事件模型，客户端与服务端事件字段详见 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) 和 [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)。

标准流程：

1. 建立连接后发送 `run-task`（携带模型、格式、采样率等配置，**不携带音频**）。
2. 收到 `task-started` 后才开始发送音频：WebSocket 走二进制帧，AOQ 走 Audio Track。
3. 持续接收 `result-generated`：`sentence_begin=true` 表示句子开始，`sentence_end=false` 为中间结果，`sentence_end=true` 为该句定稿；`heartbeat=true` 的心跳包直接跳过。
4. （仅 3.1）任务运行期间可通过 `continue-task` 更新对话上下文，音频仍走音频通道。
5. 音频发完后发送 `finish-task`，继续接收剩余结果，直到 `task-finished`；失败时收到 `task-failed`（读取 `header.error_code` / `error_message`）。

`run-task` 关键字段：`header.action="run-task"`、`header.task_id`（UUID）、`header.streaming="duplex"`；`payload.task_group="audio"`、`task="asr"`、`function="recognition"`、`model`、`parameters`、`input`（无上下文时传 `{}`）。

两个易错点：

- `sentence_end=true` 只表示当前句子结束，**不代表任务结束**，任务结束以 `task-finished` 为准。
- `usage` 是任务累计用量，**不要把各事件的 usage 相加**。

## 关键参数

以下参数在 `run-task` 的 `payload.parameters` 中设置：

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `format` | string | 必填 | `pcm` / `wav` / `mp3` / `opus` / `speex` / `aac` / `amr`。Opus/Speex 须 Ogg 封装，WAV 须 PCM 编码，AMR 仅 AMR-NB |
| `sample_rate` | integer | 必填 | 采样率（Hz），支持任意采样率，须与实际音频一致 |
| `max_sentence_silence` | integer | 800 | VAD 断句静音阈值（ms），范围 [200, 6000] |
| `multi_threshold_mode_enabled` | boolean | false | 多阈值模式，防止断句切割过长 |
| `speech_noise_threshold` | float | — | VAD 灵敏度，[-1.0, 1.0]；越接近 -1 噪音越易被判为语音，越接近 +1 语音越易被过滤。建议以 0.1 步长小幅调整并充分测试 |
| `vad_model` | string | `far_field_meeting_16k` | 仅 3.1。近场（耳麦、手持手机）用 `near_meeting_16k`，远场（音箱、会议室、车载）用默认值 |
| `keep_dialect` | boolean | false | 仅 3.1。true 保留方言表达，false 转写为普通话 |
| `vocabulary_id` | string | — | 预编译热词表 ID，需预先创建 |
| `vocabulary` | object | — | 即时热词，权重 [1,5] 或 50（超级热词，最多 50 个） |
| `language_hints` | array[string] | 自动识别 | 最多前 4 个生效 |
| `heartbeat` | boolean | false | true 时持续发送静音音频可保活连接；false 时静音超时断连 |
| `special_word_filter` | string | — | 敏感词规则 JSON 字符串，最多 32 个词，支持星号替换（`filter_with_signed`）与移除（`filter_with_empty`） |

上下文（`input.context`）限制：`input_text` 与 `text` 类型消息各最多 5 条（超出保留最近 5 条）；每轮 user + assistant 文本合计不超过 400 字符（超出从末尾截断）；user 消息须在对应 assistant 之前。热词合并后超过 2000 个时随机取 2000 个。

## 使用方式

### WebSocket 接入

接口地址与鉴权详见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

握手请求头必须携带 `Authorization: Bearer <api_key>`，鉴权在握手阶段完成，Key 无效返回 HTTP 401/403。可选头：`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（数据合规检测，非必要勿启用）。音频须为**单声道**。

> **注意**：官方建议从旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移至业务空间专属域名，但部分 SDK 文档（如 [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) 的 `baseUrl` 默认值、Android/iOS/HarmonyOS 示例中的 `url`）仍使用旧域名。新项目请直接使用专属域名，并确保 API Key 与地域匹配（北京和新加坡的 Key 不通用）。

### AOQ 接入

移动端低延迟场景可通过 AOQ 接入，流程见 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)：

1. AppServer 调用 `POST https://{endpoint}/api/v1/webrtc/inference?model=...`（携带 `x-dashscope-rtc-transport: moq` 头）获取建连凭证，API Key 只保存在服务端。
2. 客户端用凭证初始化 AOQ SDK，发布 Audio + Data 轨、订阅 Data 轨；建连时先关闭 Audio 上行。
3. 连接就绪后通过 Data 轨发送 `run-task`，收到 `task-started` 再开启音频上行（`enableSendMediaStream(..., true)`）。
4. 结束时发送 `finish-task`，等待 `task-finished` 后释放资源。重连需重新获取凭证。Token Plan 场景下域名中的 `WorkspaceId` 固定为 `token-plan`。

### SDK

官方提供 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter SDK，目录见 [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md)。

Python 最小示例（`recognize_file` 自动分块并驱动到任务结束；实时流用 `recognize` 会话）：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}", region="cn-beijing",
)
for event in client.audio.asr.recognize_file(
        'asr_example.wav',
        model='qwen-audio-3.1-asr-flash-streaming',
        format='wav', sample_rate=16000):
    sentence = ((event.get('payload') or {}).get('output') or {}).get('sentence') or {}
    if sentence.get('text') and not sentence.get('heartbeat'):
        print(sentence['text'])
```

各 SDK 要点：

- **Java**：`Recognition` + `RecognitionParam`，非流式 `call()` 或双向流式回调/Flowable；初始化前设置 `Constants.baseWebsocketApiUrl`；结束后 `getDuplexApi().close()`。
- **Node.js**：需 Node 18+，`RecognitionClient` 提供 `start()` / `sendAudio()` / `finish()` / `close()`，事件 `started` / `result` / `sentenceEnd` / `finished` / `failed`（已过滤心跳）。建连超时默认 10s，任务超时默认 60s。
- **C#**：`FunAsrSpeechTranscriber`，`StartAsync` → `SendAudioAsync` → `StopAsync`；Streaming 系列默认持续返回中间结果（`PartialResult`），无需额外开关。
- **Ruby**：`transcribe_pcm_file` 一键识别，或 `start` / `send_audio` / `stop` 手动控制。
- **Android / iOS / HarmonyOS**：NUI 风格接口（`initialize` / `setParams` / `startDialog` / `stopDialog` / `release`），在音频回调中供数，在事件回调中解析 `payload.output.sentence.text`，以 `EVENT_TRANSCRIBER_COMPLETE` 确认结束。
- **Flutter**：`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio`（PCM）→ `dialogStop` → `nuiRelease`，事件从 `eventStream` 读取；示例要求 Dart ≥3.4 <4.0。

> **注意**：各 SDK 示例使用的默认模型不一致——Python/Java 的麦克风示例与 HarmonyOS 示例使用 `qwen-audio-3.0-asr-flash-streaming`，其余多为 3.1。若需要方言保留、`vad_model` 或上下文更新，请显式指定 `qwen-audio-3.1-asr-flash-streaming`。

## 限制和注意事项

- **时序约束**：必须收到 `task-started` 后才能发送音频；`run-task` 不携带音频数据。
- **音频要求**：单声道；`format` / `sample_rate` 必须与实际输入一致；Opus/Speex 须 Ogg 封装，WAV 须 PCM 编码，AMR 仅 NB。移动端示例通常固定采集 16 kHz。
- **结果处理**：中间结果文本会变化，以 `sentence_end=true` 的定稿为准；按 `sentence_id` 更新同一句；跳过 `heartbeat=true` 的结果。
- **用量统计**：`usage` 为累计值，勿逐事件累加；3.0 看 `duration`，3.1 看 Token 字段。
- **安全**：API Key 配置到环境变量，勿硬编码；移动端由 AppServer 下发临时 API Key，AOQ 场景长期 Key 只留在服务端。
- **连接保活**：长时间静音需开启 `heartbeat=true` 并持续发送静音帧，否则连接会超时断开。
- **高级参数**：`speech_noise_threshold` 调整会显著影响识别效果，上线前务必在真实音频环境验证。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)



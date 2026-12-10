# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼平台的实时流式语音识别 API，通过 WebSocket 或 AOQ（WebRTC/MoQ）协议接收音频流并持续返回中间与最终转写结果。当前提供 `qwen-audio-3.1-asr-flash-streaming` 和 `qwen-audio-3.0-asr-flash-streaming` 两个模型，支持多语种、热词、上下文增强、VAD 调优等能力，并提供 Python、Java、Node.js、C#、Ruby 及 Android/iOS/HarmonyOS/Flutter 移动端 SDK。本页汇总接入方式、事件协议、关键参数与限制，便于开发者快速集成。

## 支持的模型与功能

| 模型 ID | 计费方式 | 特性差异 |
| --- | --- | --- |
| `qwen-audio-3.1-asr-flash-streaming` | 按 Token（`input_tokens` / `output_tokens` / `total_tokens`） | 支持 `continue-task` 运行中更新上下文、`keep_dialect` 方言保留、`vad_model` 近/远场选择 |
| `qwen-audio-3.0-asr-flash-streaming` | 按音频时长（`duration`，秒） | 不支持上述 3.1 专属参数 |

核心功能：

- **双向流式识别**：边发送音频边接收 `result-generated`，含句子开始、中间结果、句子定稿与字级时间戳（`words`）。
- **多语种**：`language_hints` 最多设置 4 个语言代码（zh、en、ja、ko、vi、th、id、ms、tl、hi、ar、fr、de、es、pt、ru、it 等约 30 种），不设置时自动识别。
- **热词**：预编译热词（`vocabulary_id`，跨请求复用）与即时热词（`vocabulary`，权重 1–5，权重 50 为超级热词且不超过 50 个）。两者合并后超过 2000 个时随机取 2000 个。
- **上下文增强**：`input.context` 传入历史对话或领域词表辅助识别；`input_text` 与 `text` 类型消息各最多 5 条，每轮 user/assistant 文本合计不超过 400 字符。
- **敏感词过滤**：`special_word_filter` 支持替换为等长星号或直接移除，最多 32 个自定义词。
- **静音保活**：`heartbeat=true` 时持续发送静音音频可保持连接不超时断开。

模型与协议的完整目录见 [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md)。

## 接入方式

### WebSocket

接口地址（需替换 `{WorkspaceId}` 为业务空间 ID）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

握手请求头必须携带 `Authorization: Bearer <your_api_key>`，鉴权在握手阶段完成，失败返回 HTTP 401/403。可选头包括 `X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（数据合规检测，非必要勿启用）。详见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍出现在部分移动端 SDK 示例（如 Android/iOS/HarmonyOS 的初始化 JSON）中，官方已建议迁移至业务空间专属域名以获得更好的性能与稳定性，新集成请直接使用新域名。

### AOQ（移动端低延迟接入）

客户端通过 Audio 轨上传音频、Data 轨收发任务事件。流程为：AppServer 调用 `POST https://{endpoint}/api/v1/webrtc/inference?model=...`（携带 `x-dashscope-rtc-transport: moq` 头）获取建连凭证 → 客户端用 AOQ SDK 建连 → 连接成功后经 Data 轨发送 `run-task` → 收到 `task-started` 后开启音频上行。API Key 只保存在 AppServer，不下发客户端。完整流程见 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)。

## 事件协议

交互顺序（WebSocket 与 AOQ 一致，仅传输通道不同）：

1. 发送 `run-task`（配置模型、格式、采样率等，**不携带音频**）。
2. 收到 `task-started` 后才开始发送音频：WebSocket 用二进制帧，AOQ 用 Audio Track。
3. 持续发送音频，同时接收 `result-generated`；3.1 模型可在运行期间发送 `continue-task` 更新上下文。
4. 音频发送完毕后发送 `finish-task`，继续接收剩余结果。
5. 收到 `task-finished` 表示任务结束；失败时收到 `task-failed`（读取 `header.error_code` / `error_message`）。

`run-task` 关键字段：`header.action="run-task"`、`header.task_id`（UUID）、`header.streaming="duplex"`；`payload.task_group="audio"`、`task="asr"`、`function="recognition"`、`model`、`parameters`、`input`（无上下文时传 `{}`）。字段全量定义见 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) 与 [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)。

结果处理要点：

- `sentence_end=false` 为中间结果（文本可能变化），`sentence_end=true` 为该句定稿；按 `sentence_id` 更新同一句文本。
- `heartbeat=true` 的结果为心跳包（`sentence_id=0`），直接跳过。
- `usage` 是**当前任务的累计用量**，不要将各事件的 usage 相加。

> **注意**：`sentence_end=true` 仅表示当前句子结束，不代表任务结束；任务是否结束以 `task-finished` 事件为准。

## 关键参数速查

| 参数 | 取值 / 默认 | 说明 |
| --- | --- | --- |
| `format` | `pcm` / `wav` / `mp3` / `opus` / `speex` / `aac` / `amr` | wav 须 PCM 编码；opus/speex 须 Ogg 封装；amr 仅 AMR-NB |
| `sample_rate` | 任意采样率（Hz） | 须与实际音频一致，常用 16000 |
| `max_sentence_silence` | [200, 6000] ms，默认 800 | VAD 断句静音阈值 |
| `multi_threshold_mode_enabled` | 默认 `false` | 防止 VAD 断句切割过长 |
| `speech_noise_threshold` | [-1.0, 1.0] | VAD 灵敏度，越接近 -1 越多噪音被判为语音；建议以 0.1 步长小幅调整并充分测试 |
| `vad_model` | `near_meeting_16k` / `far_field_meeting_16k`（默认） | 仅 3.1；近场适合耳麦/手持，远场适合音箱/会议室/车载 |
| `keep_dialect` | 默认 `false` | 仅 3.1；`true` 保留方言表达 |
| `language_hints` | 最多 4 个语言代码 | 超出仅前 4 个生效 |
| `heartbeat` | 默认 `false` | 静音保活开关 |

## SDK 使用

各语言 SDK 均封装了上述事件协议，入口见 [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md)。

**Python**（`client.audio.asr`）：`recognize_file` 自动分块发送本地文件并驱动到任务结束；`recognize` 创建双向流式会话，适合麦克风等实时输入。端点由 `Client` 的 `workspace` 与 `region` 决定：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}", region="cn-beijing",
)
for event in client.audio.asr.recognize_file(
        'audio.wav', model='qwen-audio-3.1-asr-flash-streaming',
        format='wav', sample_rate=16000):
    sentence = ((event.get('payload') or {}).get('output') or {}).get('sentence') or {}
    if sentence.get('text') and not sentence.get('heartbeat'):
        print(sentence['text'])
```

**Java**：使用 `Recognition` + `RecognitionParam`，初始化前设置 `Constants.baseWebsocketApiUrl`；非流式 `call(param, file)` 一次性返回结果，流式支持回调与 Flowable。任务结束后调用 `recognizer.getDuplexApi().close(1000, "bye")` 关闭连接。

**Node.js**（需 Node.js 18+）：`RecognitionClient` 提供 `start()` / `sendAudio()` / `finish()` / `close()`，事件包括 `started`、`result`、`sentenceEnd`、`finished`、`failed/error`。默认建连超时 10 s，任务超时 60 s（`taskTimeoutMs=0` 不限制）。

**C#**：`FunAsrSpeechTranscriber` 订阅 `PartialResult` / `SentenceEnd`，按 `StartAsync → SendAudioAsync → StopAsync → DisposeAsync` 顺序调用。

**Ruby**：`DashScope::Speech::FunAsrSpeechTranscriber`，`transcribe_pcm_file` 按实时节奏发送裸 PCM；手动控制时用 `start` / `send_audio` / `stop`。

**移动端（Android / iOS / HarmonyOS / Flutter）**：共用 NUI 风格接口——`initialize`（连接参数 JSON，`service_mode="1"`）→ `setParams`（模型与识别参数）→ `startDialog` → 在音频回调中供流或主动 `updateAudio` → 事件回调获取结果 → `stopDialog` 等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。Flutter 侧对应 `nuiInitialize` / `dialogSetParams` / `dialogStart` / `sendAudio` / `dialogStop` / `nuiRelease`，事件从 `eventStream` 读取。

> **注意**：各 SDK 文档示例中的默认模型不一致——Python/Java 的麦克风示例与 HarmonyOS 示例表使用 `qwen-audio-3.0-asr-flash-streaming`，其余快速开始使用 `qwen-audio-3.1-asr-flash-streaming`。集成时请显式指定模型 ID，并注意 3.0 不支持 `keep_dialect`、`vad_model`、`continue-task` 等 3.1 专属能力，且两者计费口径不同。

## 限制与注意事项

- **时序约束**：必须收到 `task-started` 后才能发送音频；`run-task` 仅用于启动配置，音频一律走二进制帧（WebSocket）或 Audio Track（AOQ）。
- **音频要求**：单声道；`format` 与 `sample_rate` 必须与实际输入一致。
- **热词上限**：超级热词（权重 50）最多 50 个；预编译 + 即时热词合并后最多使用 2000 个。
- **上下文限制**：每类消息最多 5 条（超出保留最近 5 条），每轮文本合计 ≤400 字符（超出从末尾截断），user 消息须在对应 assistant 之前。
- **敏感词**：`special_word_filter` 最多 32 个词，值为规则对象序列化后的 JSON 字符串。
- **计费统计**：`usage` 为累计值，禁止逐事件累加；3.0 看 `duration`，3.1 看 token 字段。
- **安全**：API Key 配置到环境变量，勿硬编码；移动端建议由服务端生成临时 API Key 下发，AOQ 场景 API Key 仅存于 AppServer。
- **地域匹配**：北京与新加坡的 API Key 不通用，服务地址须与 Key 同地域；AOQ 重连需重新获取建连凭证。
- **静音断连**：默认情况下持续发送静音音频也会因超时断连，长连接空闲场景请开启 `heartbeat` 并持续发送静音帧。

## 来源文档

- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)



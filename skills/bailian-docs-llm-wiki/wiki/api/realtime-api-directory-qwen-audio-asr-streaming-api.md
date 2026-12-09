# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼平台的实时流式语音识别服务，支持通过 WebSocket 或 AOQ 协议接入，边发送音频边返回中间结果与句子定稿。当前提供 `qwen-audio-3.1-asr-flash-streaming`（按 Token 计费）和 `qwen-audio-3.0-asr-flash-streaming`（按时长计费）两个模型，覆盖多语种识别、热词增强、上下文增强、VAD 调优等能力。本文汇总模型差异、关键参数、接入方式与常见限制，便于开发者快速选型和落地。

## 支持的模型与功能

| 模型 ID | 计费方式 | 主要特性 |
| --- | --- | --- |
| `qwen-audio-3.1-asr-flash-streaming` | 按 Token（`input_tokens` / `output_tokens` / `total_tokens`） | 支持 `keep_dialect`、`vad_model`、运行中 `continue-task` 更新上下文 |
| `qwen-audio-3.0-asr-flash-streaming` | 按音频时长（`usage.duration`，秒） | 基础流式识别；不支持方言保留与 VAD 模型选择 |

核心能力：

- **流式识别**：持续上行音频，实时返回 `sentence_begin`、中间结果和 `sentence_end=true` 的句子定稿，附带字级时间戳（`words`）。
- **多语种**：`language_hints` 最多指定 4 个语种（zh/en/ja/ko/vi/th/id/ms/tl/hi/ar/fr/de/es/pt/ru/it 等约 30 种），不设置时自动识别。
- **热词增强**：预编译热词（`vocabulary_id`）+ 即时热词（`vocabulary`，权重 1–5 或超级热词 50）。
- **上下文增强**：`input.context` 传入历史对话辅助识别；3.1 版本可在任务运行期间通过 `continue-task` 动态更新。
- **敏感词过滤**：`special_word_filter` 将指定词替换为星号或移除，最多 32 个词。
- **静音保活**：`heartbeat=true` 时持续发送静音音频可保持连接不断开。

完整事件字段见 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) 与 [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)。

## 关键参数

### run-task 必填项

```json
{
  "header": {
    "action": "run-task",
    "task_id": "<UUID>",
    "streaming": "duplex"
  },
  "payload": {
    "task_group": "audio",
    "task": "asr",
    "function": "recognition",
    "model": "qwen-audio-3.1-asr-flash-streaming",
    "parameters": { "format": "pcm", "sample_rate": 16000 },
    "input": {}
  }
}
```

- `format`：`pcm` / `wav` / `mp3` / `opus` / `speex` / `aac` / `amr`。注意：`opus`/`speex` 必须 Ogg 封装，`wav` 必须 PCM 编码，`amr` 仅支持 AMR-NB。
- `sample_rate`：支持任意采样率（Hz），须与实际音频一致；音频必须为**单声道**。

### 常用可选参数

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `max_sentence_silence` | 800 | VAD 断句静音阈值（ms），范围 [200, 6000] |
| `multi_threshold_mode_enabled` | false | 多阈值模式，防止断句切割过长 |
| `speech_noise_threshold` | — | VAD 灵敏度，[-1.0, 1.0]；越接近 -1 越多噪音被当作语音，建议以 0.1 步长小幅调整并充分测试 |
| `vad_model` | `far_field_meeting_16k` | 仅 3.1；近场场景（耳麦、手持手机）用 `near_meeting_16k` |
| `keep_dialect` | false | 仅 3.1；true 保留方言表达，false 转写为普通话文本 |
| `heartbeat` | false | true 时配合持续静音音频可保活连接 |
| `vocabulary` | — | 即时热词键值对；权重 50 的超级热词最多 50 个；与预编译热词合并后超 2000 个时随机取 2000 |
| `language_hints` | 自动识别 | 最多前 4 个生效 |

### 上下文约束（`input.context`）

- `input_text`（user）与 `text`（assistant）类型消息各最多 5 条，超出保留最近 5 条。
- 每轮 user + assistant 文本总长不超过 400 字符，超出从末尾截断。
- 按对话轮次排列，user 必须在对应 assistant 之前。

## 使用方式

### 事件交互流程

1. 建连后发送 `run-task`，**收到 `task-started` 后才能发送音频**（`run-task` 不携带音频数据）。
2. 持续发送音频（WebSocket 二进制帧 / AOQ Audio Track），同时接收 `result-generated`。
3. 音频发完后发送 `finish-task`，继续接收剩余结果，直到 `task-finished`；失败时返回 `task-failed`（读取 `header.error_code` / `error_message`）。

> **注意**：`sentence_end=true` 仅表示当前句子结束，不代表任务结束；任务是否结束以 `task-finished` 为准。`heartbeat=true` 的心跳结果（`sentence_id=0`）应跳过。`usage` 是任务累计用量，**不要将各事件的 usage 相加**。

### WebSocket 接入

接口地址（业务空间专属域名）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

握手请求头需带 `Authorization: Bearer <API_KEY>`，鉴权在握手阶段完成，Key 无效返回 HTTP 401/403。详见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。

> **注意**：部分 SDK 文档（如 Android/iOS/HarmonyOS/Node.js 示例）仍使用旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com`，官方已建议迁移至上述业务空间专属域名以获得更好的性能与稳定性，新接入请直接使用新域名。

### AOQ 接入

适用于移动端低延迟场景：Audio 轨上传音频，Data 轨收发任务事件。流程为：AppServer 调用 `/api/v1/webrtc/inference?model=...`（带 `x-dashscope-rtc-transport: moq` 头）获取连接凭证 → 客户端初始化 AOQ SDK 建连 → Data 轨发送 `run-task` → 收到 `task-started` 后开启 Audio 轨上行 → `finish-task` 收尾。API Key 只保存在 AppServer，不下发客户端。完整步骤见 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)。

### SDK 一览

官方提供 Python、Java、Node.js、C#、Ruby、Android、iOS、HarmonyOS、Flutter SDK（目录见 [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md)）。典型用法：

**Python**（`recognize_file` 非流式 / `recognize` 双向流式）：

```python
client = dashscope.Client(api_key=os.environ["DASHSCOPE_API_KEY"],
                          workspace="{WorkspaceId}", region="cn-beijing")
for event in client.audio.asr.recognize_file(
        "audio.wav", model="qwen-audio-3.1-asr-flash-streaming",
        format="wav", sample_rate=16000):
    sentence = (event.get("payload", {}).get("output") or {}).get("sentence") or {}
    if sentence.get("text") and not sentence.get("heartbeat"):
        print(sentence["text"])
```

**Node.js**（需 Node.js ≥ 18）：

```javascript
const asr = new RecognitionClient({ model: 'qwen-audio-3.1-asr-flash-streaming',
                                    format: 'pcm', sampleRate: 16000 })
asr.on('sentenceEnd', s => console.log(s.text))
await asr.start()
// 循环 asr.sendAudio(chunk)，按播放节奏发送
await asr.finish(); asr.close()
```

**Java**：`Recognition.call(param, file)` 一次性识别本地文件，或使用回调 / Flowable 双向流式；结束后调用 `recognizer.getDuplexApi().close()` 释放连接。

**移动端（Android/iOS/HarmonyOS/Flutter）**：共用 NUI 会话接口，流程为 initialize → setParams → startDialog → 录音回调供数（或主动 `updateAudio`/`sendAudio`）→ stopDialog → 等待 `EVENT_TRANSCRIBER_COMPLETE` → release。

> **注意**：各 SDK 示例中的默认模型不一致——多数示例使用 `qwen-audio-3.1-asr-flash-streaming`，但 Java/Python 的麦克风示例及 HarmonyOS 示例代码使用 `qwen-audio-3.0-asr-flash-streaming`。两者计费方式和参数支持范围不同（3.0 不支持 `keep_dialect`、`vad_model`、`continue-task`），集成时请显式指定所需模型。

## 限制和注意事项

- **音频要求**：必须单声道；`format` 与 `sample_rate` 必须与实际输入严格一致，否则识别异常。推荐 16 kHz、16-bit PCM。
- **发送时序**：严禁在收到 `task-started` 前发送音频；按音频播放节奏分块发送（示例普遍为每 3200 字节间隔 100 ms）。
- **超时与保活**：默认情况下持续发送静音音频会因超时断连，长连接场景需开启 `heartbeat=true` 并持续送静音帧。Node.js SDK 默认建连超时 10 s、任务启动/收尾超时 60 s，可按需调整。
- **热词上限**：超级热词（权重 50）≤ 50 个；预编译 + 即时热词合并后 > 2000 个时随机保留 2000 个。
- **安全实践**：API Key 配置到环境变量而非硬编码；移动端务必由服务端签发临时 API Key 下发，不要在客户端保存长期 Key。
- **资源释放**：任务结束后关闭 WebSocket 连接 / 释放 SDK 实例；AOQ 重连需重新获取连接凭证（凭证有效期由 `sidExpiresInSecs` 指示，不是会话时长）。
- **中间结果处理**：中间文本可能被后续结果修正，展示层按 `sentence_id` 覆盖更新同一句，最终以 `sentence_end=true` 的定稿为准。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)



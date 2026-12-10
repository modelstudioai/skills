# realtime api directory qwen audio asr streaming api

Qwen-Audio-ASR-Streaming 是百炼实时 API 目录下的流式语音识别（ASR）服务，采用 duplex 双向流式协议：客户端通过 `run-task` 启动任务并配置音频参数，随后持续上行音频、实时接收中间与最终识别结果。支持 WebSocket 与 AOQ（Audio Track + Data Track）两种接入方式，并提供 Python、Java、Node.js、C#、Ruby 及 Android/iOS/HarmonyOS/Flutter 等 SDK。本页汇总模型能力、协议事件、关键参数与开发注意事项，细节以各原始文档为准。

## 支持的模型与功能

| 模型 ID | 说明 |
| --- | --- |
| `qwen-audio-3.1-asr-flash-streaming` | 主力模型，支持 `continue-task` 更新上下文、`keep_dialect`、`vad_model`；按 Token 计费 |
| `qwen-audio-3.0-asr-flash-streaming` | 早期版本，按音频时长计费；部分 SDK 的麦克风/Flowable 示例默认使用该模型 |

核心能力：实时中间结果与句子定稿、字级时间戳、VAD 断句调优、多语种自动识别与语种提示、预编译/即时热词、对话上下文增强、敏感词过滤、静音心跳保活。协议与事件定义见 [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md)。

> **注意**：`keep_dialect`、`vad_model`、运行期 `continue-task` 仅适用于 `qwen-audio-3.1-asr-flash-streaming`；`special_word_filter`、`multi_threshold_mode_enabled` 仅适用于 Streaming 系列（Message 系列不支持）。跨版本迁移时需逐项核对参数可用性。

## 接入方式

### 1. WebSocket

接口地址（需替换业务空间 ID，API Key 必须与地域匹配）：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

请求头：

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <your_api_key>`，握手阶段校验，失败返回 HTTP 401/403 |
| `user-agent` | 否 | 客户端标识 |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据合规检测，非必要勿启用 |

音频通过**二进制帧**发送，必须为单声道。完整流程与 Java 示例见 [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md)。

> **注意**：域名存在新旧两套写法。Java/Python SDK 文档明确建议从 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 迁移到业务空间专属域名；而 Node.js SDK 的 `baseUrl` 默认值、Android/iOS/HarmonyOS 的示例 JSON 仍写作 `wss://dashscope.aliyuncs.com/api-ws/v1/inference`。新接入建议直接使用 `{WorkspaceId}.<region>.maas.aliyuncs.com`。

### 2. AOQ

客户端通过 Audio 轨上传音频、Data 轨收发任务事件。流程为：AppServer 调用 `POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/webrtc/inference?model=<model>`（带 `x-dashscope-rtc-transport: moq`）获取连接凭证 → 下发 `token`/`sid`/`certFingerprint`/`relayEndpoints`/`workspaceIdHash` 给客户端 → 建连成功后发送 `run-task` → 收到 `task-started` 后调用 `enableSendMediaStream(..., true)` 开始上行。详见 [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md)。

要点：
- API Key 只保存在 AppServer，不下发客户端。
- Token Plan 场景下域名中的 `WorkspaceId` 固定为 `token-plan`。
- `sidExpiresInSecs` 是建连 Token 有效期，不是会话时长；重连需重新获取凭证。
- SDK 编码配置（如 Opus 16 kHz 单声道）用于媒体轨传输，模型输入格式由任务事件的 `parameters.format` 指定，两者含义不同。

### 3. SDK

| 语言/平台 | 入口 |
| --- | --- |
| Python | `dashscope.Client(...).audio.asr.recognize_file` / `recognize` |
| Java | `Recognition` + `RecognitionParam`，需先设置 `Constants.baseWebsocketApiUrl` |
| Node.js | `RecognitionClient`（`dashscope-sdk-nodejs/asr`），Node.js ≥ 18 |
| C# | `FunAsrSpeechTranscriber` + `FunAsrTranscriberOptions` |
| Ruby | `DashScope::Speech::FunAsrSpeechTranscriber` |
| Android / iOS / HarmonyOS / Flutter | NUI 系接口：`initialize` → `setParams` → `startDialog` → 音频回调 → `stopDialog` → `release` |

Python 最小示例（本地文件，SDK 自动分块并驱动到任务结束）：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.environ.get('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
for event in client.audio.asr.recognize_file(
        '{YOUR_AUDIO_FILE}',
        model='qwen-audio-3.1-asr-flash-streaming',
        format='wav', sample_rate=16000):
    sentence = ((event.get('payload') or {}).get('output') or {}).get('sentence') or {}
    if sentence.get('text') and not sentence.get('heartbeat'):
        print('识别结果：', sentence['text'])
```

参见 [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) 与 [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md)。

## 事件交互流程

1. 建立连接（WebSocket 握手 / AOQ 建连）。
2. 发送 `run-task`，等待 `task-started`。**收到 `task-started` 之前不得发送音频**，`run-task` 不携带音频数据。
3. 持续上行音频，同时接收 `result-generated`（句子开始 / 中间结果 / 句子定稿 / 心跳）。
4. 仅 3.1 模型：运行期可发送 `continue-task` 更新对话上下文，音频仍走音频通道。
5. 音频发送完毕后发送 `finish-task`，继续接收剩余结果。
6. 收到 `task-finished` 表示任务结束（失败为 `task-failed`），随后关闭连接。

### run-task 报文结构

```json
{
  "header": {
    "action": "run-task",
    "task_id": "3756efcf-8388-41c8-832a-9a70bf046f55",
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

固定值：`streaming=duplex`、`task_group=audio`、`task=asr`、`function=recognition`。`task_id` 由客户端生成并贯穿整个任务；不带上下文时 `input` 传 `{}`。字段全集见 [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md)。

> **注意**：协议要求 `task_id` 为 UUID 格式，但 WebSocket 文档的 Java 示例使用去掉连字符的 32 位随机串。建议统一使用标准 UUID，避免不同 SDK/网关校验差异。

## 关键参数

### 音频参数（必填）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `format` | string | `pcm` / `wav` / `mp3` / `opus` / `speex` / `aac` / `amr`。`opus`/`speex` 必须 Ogg 封装；`wav` 必须 PCM 编码；`amr` 仅 AMR-NB |
| `sample_rate` | integer | 采样率（Hz），Streaming 支持任意采样率，须与实际音频一致；音频必须单声道 |

### 识别调优参数（可选）

| 参数 | 默认值 | 取值/说明 |
| --- | --- | --- |
| `max_sentence_silence` | 800 | VAD 断句静音阈值（ms），范围 [200, 6000] |
| `multi_threshold_mode_enabled` | false | 多阈值模式，防止断句过长 |
| `speech_noise_threshold` | — | [-1.0, 1.0]，越接近 -1 越易把噪音判为语音，越接近 +1 越易过滤语音；建议以 0.1 步长小幅调整并充分测试 |
| `vad_model` | `far_field_meeting_16k` | 近场 `near_meeting_16k`（耳麦、手持手机）/ 远场 `far_field_meeting_16k`（音箱、会议室、车载），仅 3.1 |
| `keep_dialect` | false | true 保留方言表达，false 转写为普通话文本，仅 3.1 |
| `language_hints` | 无 | 语种代码数组（`zh`/`en`/`ja`/`ko`/`vi`/`th`/`ar`/`fr`/`de`/`es`/`ru` 等 30 种），不设置则自动识别 |
| `heartbeat` | false | true 时持续发送静音音频可保活；false 时静音会因超时断连 |
| `vocabulary_id` | — | 预编译热词表 ID，适合跨请求复用的稳定词表 |
| `vocabulary` | — | 即时热词键值对，权重 [1,5] 或 50（超级热词，最多 50 个） |
| `special_word_filter` | — | 规则对象序列化后的 JSON 字符串，最多 32 个敏感词 |

敏感词过滤示例（`filter_with_signed` 替换为等长星号，`filter_with_empty` 直接移除）：

```json
{
  "special_word_filter": "{\"filter_with_signed\":{\"word_list\":[\"项目\"]},\"filter_with_empty\":{\"word_list\":[\"报告\"]},\"system_reserved_filter\":false}"
}
```

### 上下文增强（input.context）

- `role`：`user`（历史用户识别结果或领域词表，`content.type=input_text`）/ `assistant`（历史模型回复，`content.type=text`）。
- 每类消息最多 5 条，超出保留最近 5 条；每轮 `user` + `assistant` 文本总长不超过 400 字符，超出从末尾截断。
- 按对话轮次排列，同一轮 `user` 必须在 `assistant` 之前。

> **注意**：热词合并上限为 2000 个（预编译 + 即时热词合并后超出则随机取 2000）。另外 Node.js SDK 文档将上下文限制描述为"每种角色最多 5 条、文本共少于 400 字符"，与客户端事件文档的"每类消息 5 条、每轮总长 ≤400 字符"表述不完全一致，实现时以更严格的客户端事件文档为准。

## 服务端事件与结果解析

| 事件 | 含义 |
| --- | --- |
| `task-started` | 任务启动成功，`payload` 为 `{}`，此后才可上行音频 |
| `result-generated` | 识别结果（句子开始 / 中间结果 / 定稿 / 心跳） |
| `task-finished` | 任务结束 |
| `task-failed` | 任务失败，读取 `header.error_code`、`header.error_message` |

`result-generated` 解析要点（详见 [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md)）：

- **正文只读 `payload.output.sentence.text`**；`payload.output.text` 为字词与标点拼接结果，可能与正文不同；`payload.output.output` 是兼容结构，不要重复处理。
- `sentence_id` 从 1 递增；心跳包（`heartbeat=true`）的 `sentence_id` 固定为 0，应跳过。
- `sentence_begin=true` 表示句子开始；`sentence_end=true` 表示**当前句子**定稿，**不代表任务结束**，任务结束以 `task-finished` 为准。
- `words[].fixed` 表示字词是否稳定，不能替代 `sentence_end`。
- `end_time` 在中间结果或心跳中可能为 `null`。
- `stash` 是下一句的暂存预览：按 `sentence_id` 覆盖、收到空内容时清除，**不要直接追加到最终正文**。
- 保留 `request_id` 便于排查问题。

### 用量与计费

`usage` 为**当前任务的累计值**，不要跨事件相加；优先读 `payload.usage`，不要与 `payload.output.usage` 重复计量。

- `qwen-audio-3.0-asr-flash-streaming`：按音频时长计费，读 `duration`（秒）。
- `qwen-audio-3.1-asr-flash-streaming`：按 Token 计费，读 `input_tokens` / `output_tokens` / `total_tokens`。

## SDK 差异速查

| 项 | 说明 |
| --- | --- |
| 中间结果 | Streaming 系列默认持续返回中间结果；C# 的 `IntermediateResultEnabled`、`DisfluencyRemovalEnabled` 仅对 Message 系列生效 |
| 运行期上下文更新 | C# `SendContextAsync` 面向 Message；Streaming 3.1 使用协议层 `continue-task` |
| 超时控制 | Node.js：`connectTimeoutMs`（默认 10000）、`taskTimeoutMs`（默认 60000，0 表示不限）；Ruby：`connect_timeout` / `start_timeout` / `stop_timeout` |
| 扩展参数 | C# `ExtraParametersJson`、Node.js `parameters` 可透传 `vad_model`、`keep_dialect`、`vocabulary` 等 |
| 移动端参数 | 通过 `initialize` 的 JSON 配置 `url`/`apikey`/`device_id`/`service_mode="1"`；识别效果参数通过 `setParams`（Flutter 为 `nls_config`）设置 |
| 移动端鉴权 | 禁止硬编码长期 API Key，由应用服务端签发临时 API Key 下发 |

> **注意**：各 SDK 示例的默认模型不统一——Java/Python 的麦克风与 Flowable 示例、HarmonyOS 的"示例中的模型 ID"表使用 `qwen-audio-3.0-asr-flash-streaming`，而多数快速开始使用 `qwen-audio-3.1-asr-flash-streaming`。复制示例时请显式指定目标模型，并同步确认计费口径与参数支持范围。

## 限制与注意事项

- **时序约束**：`task-started` 之前发送音频、或 `finish-task` 后立即断连，都会导致丢结果或任务失败。
- **音频一致性**：`format` 与 `sample_rate` 必须与实际输入完全一致；WebSocket 上行必须单声道。Flutter 示例固定采集 16 kHz，改用 8 kHz 模型时需同时修改录音采样率与 `nls_config.sample_rate`。
- **同系列模型差异**：Qwen-Audio-ASR-Message 仅支持 16000 Hz，且 `keep_dialect` 只在定稿生效；不要将 Message 的参数约束套用到 Streaming。
- **静音断连**：默认 `heartbeat=false` 时长时间静音会超时断开，长连接场景需开启心跳并持续发送静音帧。
- **AOQ 重连**：连接异常需清理本地任务状态并重新获取连接凭证，不能复用旧 Token。
- **地域与 Key**：北京与新加坡的 API Key 不通用，域名、WorkspaceId、Key 必须同地域。
- **结果展示**：中间结果文本会被后续结果修正，UI 应按 `sentence_id` 覆盖更新，以 `sentence_end=true` 的文本为最终值。

## 来源文档

- [Qwen-Audio-ASR-Streaming](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-api)
- [Qwen-Audio-ASR-Streaming客户端事件](../../raw/_short/qwen-audio-asr-streaming-client-events-3240c8efa3976e48.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-asr-streaming-websocket-api-779f1056a08e5525.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-api)
- [Qwen-Audio-ASR-Streaming服务端事件](../../raw/_short/qwen-audio-asr-streaming-server-events-4757090610f208c7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-server-events)
- [SDK 参考](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-d20b4697a2dff49e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk)
- [Qwen-Audio-ASR-Streaming AOQ 接入](../../raw/_short/qwen-audio-asr-streaming-aoq-access-7b2cf295190f6172.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-aoq-access)
- [Qwen-Audio-ASR-Streaming Java SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-java-923284a83b541f4a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-java)
- [Qwen-Audio-ASR-Streaming Python SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-python-d3f6f03216a64996.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-python)
- [Qwen-Audio-ASR-Streaming C# SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-csharp-d4cdd1f28e10e1ee.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-csharp)
- [Qwen-Audio-ASR-Streaming Node.js SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-nodejs-8175ebf0edea3f44.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-nodejs)
- [Qwen-Audio-ASR-Streaming Ruby SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ruby-b00af05d84fc3f60.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ruby)
- [Qwen-Audio-ASR-Streaming Android SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-android-a883b456b530c951.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-android)
- [Qwen-Audio-ASR-Streaming iOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-ios-5a7e89574b8cdbfe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-ios)
- [Qwen-Audio-ASR-Streaming Flutter SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-flutter-bae77e53068468b6.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-flutter)
- [Qwen-Audio-ASR-Streaming HarmonyOS SDK](../../raw/_short/qwen-audio-asr-streaming-websocket-sdk-harmonyos-c35c7ad324ec7afe.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-streaming-websocket-sdk-harmonyos)



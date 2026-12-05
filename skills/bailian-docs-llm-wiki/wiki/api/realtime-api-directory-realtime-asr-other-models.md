# realtime api directory realtime asr other models

本页汇总百炼实时语音识别（Realtime ASR）中「其他模型」目录下的三个模型系列：Fun-ASR-Realtime、Qwen-ASR-Realtime 和 Paraformer。三者均通过 WebSocket 提供双向流式识别，但事件协议、接入路径和 SDK 覆盖范围不同：Fun-ASR-Realtime 与 Paraformer 使用 `run-task`/`result-generated` 任务式协议，Qwen-ASR-Realtime 使用 `session.update` 会话式协议。选型时请先确认目标地域、采样率和音频格式约束，再选择对应协议与 SDK。

## 支持的模型与功能

| 模型系列 | 代表模型 ID | 协议风格 | 支持地域 | 特色能力 |
| --- | --- | --- | --- | --- |
| Fun-ASR-Realtime | `fun-asr-realtime`、`fun-asr-flash-8k-realtime` | 任务式（run-task / finish-task） | 华北2（北京）、新加坡 | 上下文增强（仅 `fun-asr-realtime`）、任意采样率（8k 型号除外）、AOQ 接入 |
| Qwen-ASR-Realtime | `qwen3-asr-flash-realtime` | 会话式（session.update） | 华北2（北京）、新加坡 | VAD / Manual 两种交互模式、多语种（zh/yue/en/ja/de/ko/ru/fr 等）、pcm/opus |
| Paraformer | `paraformer-realtime-v2`、`paraformer-realtime-8k-v2` | 任务式（run-task / finish-task） | 仅华北2（北京） | 中文方言、标点预测与 ITN 默认开启、定制热词、语义断句 |

各系列的文档入口分别为 [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md)、[Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) 和 [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md)，每个入口下均包含客户端事件、服务端事件、WebSocket 接入和 SDK 参考四类子文档。

> **注意**：Paraformer 的 [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) 明确写明「Paraformer 仅支持在华北2（北京）地域使用」，且其 SDK 文档只给出北京域名迁移提示；而 Fun-ASR-Realtime 与 Qwen-ASR-Realtime 同时提供新加坡端点。跨地域部署时不要假设三者可用区域一致。

### 采样率与音频格式

- **Fun-ASR-Realtime**：`fun-asr-realtime` 支持任意采样率；`fun-asr-flash-8k-realtime` 仅支持 8000 Hz。音频须为单声道。
- **Qwen-ASR-Realtime**：`session.sample_rate` 取 `16000`（默认）或 `8000`；设为 8000 时服务端先升采样到 16 kHz 再识别，会引入微小延迟，建议仅在源音频本身为 8 kHz（如电话线路）时使用。`session.input_audio_format` 支持 `pcm`（默认）和 `opus`。
- **Paraformer**：`paraformer-realtime-v2` 支持任意采样率，`paraformer-realtime-8k-v2` 仅支持 8 kHz。`format` 取值范围为 `pcm`、`wav`、`mp3`、`opus`、`speex`、`aac`、`amr`，其中 opus/speex 必须 Ogg 封装、wav 必须 PCM 编码、amr 仅支持 AMR-NB。

## 关键参数

### 任务式协议（Fun-ASR-Realtime / Paraformer）

客户端在建连后立即发送 `run-task`，收到 `task-started` 后才可上行音频。`run-task` 的固定字段见 [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md)：

- `header.action = run-task`、`header.task_id`（客户端生成的 UUID）、`header.streaming = duplex`
- `payload.task_group = audio`、`payload.task = asr`、`payload.function = recognition`、`payload.model = <模型 ID>`
- `payload.input`：Paraformer 固定为 `{}`；Fun-ASR-Realtime 不携带上下文时也传 `{}`
- `payload.parameters`：`format`、`sample_rate` 等识别参数

服务端事件共四类：`task-started`、`result-generated`、`task-finished`、`task-failed`。`result-generated` 中 `payload.output.sentence` 含 `begin_time`/`end_time`（ms）、`text`、`sentence_begin`、`sentence_end`、`heartbeat`。中间结果 `sentence_end=false`，最终结果 `sentence_end=true`；`heartbeat=true` 的结果为心跳包，可直接跳过。Paraformer 的 `usage.duration` 仅在 `sentence_end=true` 时有值，中间结果时为 `null`。

**上下文增强（仅 `fun-asr-realtime`）**：通过 `payload.input.context` 传入对话历史提升专有词汇准确率。限制为：`input_text` 与 `text` 类型消息各最多 5 条（超出保留最近 5 条）；每轮 `user` + `assistant` 文本总长不超过 400 字符（超出从末尾截断）；消息必须按对话轮次排列，每轮 `user`（`input_text`）在对应 `assistant` 之前。

### 会话式协议（Qwen-ASR-Realtime）

建连后服务端首先推送 `session.created`（含默认配置）。客户端应随后立即发送 `session.update` 作为交互第一步，否则沿用默认配置。主要字段（详见 [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md)）：

| 字段 | 说明 |
| --- | --- |
| `type` / `event_id` | 固定 `session.update` / 客户端事件 ID |
| `session.input_audio_format` | `pcm`（默认）或 `opus` |
| `session.sample_rate` | `16000`（默认）或 `8000` |
| `session.input_audio_transcription.language` | 源语言代码，如 `zh`、`yue`、`en`、`ja`、`ko` 等 |
| `session.input_audio_transcription.model` | 转写模型名 |

错误通过 `error` 事件返回，包含 `error.type`、`error.code`、`error.message`、`error.param`、`error.event_id`，按平台错误码文档处理。

### 常用识别效果参数（SDK 侧）

C# / Ruby / 移动端 SDK 暴露的常见可选项：`MaxSentenceSilence`（VAD 断句静音阈值，ms）、`MultiThresholdModeEnabled`（多阈值模式）、`SemanticPunctuationEnabled`（语义断句，Paraformer）。可选字段为 `null` 时不下发给服务端。

## 使用方式

### 接口地址与鉴权

所有模型统一使用 `wss://`，Authorization 在握手阶段校验，API Key 无效或缺失时握手失败并返回 HTTP 401/403。

| 模型系列 | 路径 | 模型指定方式 |
| --- | --- | --- |
| Fun-ASR-Realtime | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`（新加坡：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`） | `run-task` 的 `payload.model` |
| Paraformer | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference` | `run-task` 的 `payload.model` |
| Qwen-ASR-Realtime | `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<model_name>` | URL 查询参数 `model` |

请求头：`Authorization: Bearer <api_key>`（必选）；`user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（可选，非必要勿启用合规检测）。

> **注意**：Qwen-ASR-Realtime 走 `/api-ws/v1/realtime` 且模型由 URL 查询参数指定，与 Fun-ASR-Realtime、Paraformer 的 `/api-ws/v1/inference` + `payload.model` 不同。复用连接代码时必须同时改路径和模型传递位置，否则会鉴权通过但任务启动失败。

> **注意**：多篇文档仍保留旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 的示例。官方已建议迁移至业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`，旧域名目前仍可用但不再推荐；新代码请直接使用新域名并填入真实 Workspace ID。

### 交互流程（任务式）

1. 建立 WebSocket 连接。
2. 发送 `run-task`，等待 `task-started`。
3. 持续上行二进制音频（单声道），按播放节奏分块发送。
4. 在 `result-generated` 中读取中间/最终结果。
5. 音频送完后发送 `finish-task`，等待 `task-finished`；异常时收到 `task-failed`。

### AOQ 接入（Fun-ASR-Realtime）

除 WebSocket 外，Fun-ASR-Realtime 还支持 AOQ：Audio 轨上传音频，Data 轨收发任务事件。流程见 [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md)：

1. AppServer 用 `DASHSCOPE_API_KEY` 调用 `POST https://{endpoint}/api/v1/webrtc/inference?model=fun-asr-realtime`，带 `x-dashscope-rtc-transport: moq` 头获取连接凭证。
2. 将响应中的 `aoqTokenForClient`、`sid`、`clientRelayCertFingerprint`、`clientRelayEndpoints`、`extraInfo.workspaceIdHash` 映射为 `AoqConnectConfig` 的 `token`、`sid`、`certFingerprint`、`relayEndpoints`、`workspaceIdHash` 下发客户端。
3. 客户端 `AoqClientEngine.createEngine` 创建引擎，注册 `onConnectionStatusChange` / `onDataMsg` / `onError`，发布 Audio 与 Data 轨并订阅 Data 轨。

要点：API Key 只保存在 AppServer；`sidExpiresInSecs` 仅在请求指定 `tokenExpiresInSecs` 时返回，表示建连 Token 有效期而非会话时长；使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`；SDK 编码配置（如 16 kHz 单声道 Opus）用于媒体轨传输，模型实际输入格式仍由任务事件指定。

### SDK 覆盖

| 语言/平台 | Fun-ASR-Realtime | Qwen-ASR-Realtime | Paraformer |
| --- | --- | --- | --- |
| Python | ✅ | ✅（DashScope ≥ 2.0.1） | ✅ |
| Java | ✅ | ✅（DashScope ≥ 2.22.5） | ✅ |
| C# | ✅ | — | ✅ |
| Ruby | ✅ | — | ✅ |
| Android / iOS / HarmonyOS / Flutter | ✅ | — | ✅ |

Python 侧 Fun-ASR-Realtime 与 Streaming、Message 共用 `client.audio.asr`，`recognize_file` 识别本地文件、`recognize` 创建双向流式会话，端点由 `Client` 的 `workspace` 与 `region` 自动决定。Java 侧需在初始化前设置 `Constants.baseWebsocketApiUrl`。

C# 最小示例（Fun-ASR-Realtime，Paraformer 只需替换 `Model`）：

```csharp
await using var client = new FunAsrSpeechTranscriber(new FunAsrTranscriberOptions
{
    Model = "fun-asr-realtime",
    Url = "wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference",
    Format = "wav",
    SampleRate = 16000,
});
client.SentenceEnd += (_, e) => Console.WriteLine(e.Sentence.Text);
await client.StartAsync();          // 发送 run-task，等待 task-started
// 循环 SendAudioAsync 上行音频帧
await client.StopAsync();           // 等待 task-finished
```

移动端（Android/iOS/HarmonyOS/Flutter）统一遵循：初始化 → 设置连接参数与识别参数 → `startDialog` → 在音频状态回调中开启录音 → 持续提供/推送音频 → 在事件回调中取结果 → `stopDialog` 并等待 `EVENT_TRANSCRIBER_COMPLETE` → `release`。Flutter 通过 `nls_config.model` 切换模型，Qwen-Audio-ASR-Message/Streaming 与 Fun-ASR 共用会话与收音接口。

> **注意**：C# SDK 文档中 `FunAsrTranscriberOptions.Model` 的默认值标注为 `qwen-audio-3.1-asr-flash-streaming`，而非 Fun-ASR 或 Paraformer 系列模型。调用本目录下的模型时必须显式设置 `Model`，不要依赖默认值。

## 限制和注意事项

- **鉴权安全**：API Key 应配置到环境变量，禁止硬编码。移动端一律由应用服务端生成临时 API Key（有效期 60 秒）下发，不要在客户端保存长期 Key。
- **地域与 Key 匹配**：北京与新加坡的 API Key 不通用；使用业务空间专属域名时，API Key、Workspace ID 与服务地址必须同地域。
- **音频一致性**：`format` 与 `sample_rate` 必须与实际输入严格一致。非 PCM 源可用 ffmpeg 转换：`ffmpeg -i in.mp3 -ar 16000 -ac 1 -f s16le out.pcm`。
- **8 kHz 专用模型**：`fun-asr-flash-8k-realtime`、`paraformer-realtime-8k-v2` 仅接受 8000 Hz。Flutter/移动端示例默认采集 16 kHz，切换到 8k 模型时需同时修改录音采样率与 `nls_config.sample_rate`。
- **结果取舍**：中间结果（`sentence_end=false` / `PartialResult`）文本可能变化，落库或下游处理请以最终结果（`sentence_end=true` / `SentenceEnd`）为准；`heartbeat=true` 的心跳结果直接忽略。
- **上下文限制**：仅 `fun-asr-realtime` 支持 `input.context`，且受 5 条/400 字符/轮次顺序约束，超限会被截断或丢弃。
- **资源释放**：任务结束后务必调用 `StopAsync`/`stop`/`stopDialog` 等待完成事件，并在不再使用时 `DisposeAsync`/`release` 释放连接与 SDK 资源。
- **协议不可混用**：任务式与会话式的事件名、字段结构完全不同，切换模型系列时需同步更换事件处理逻辑，不能仅替换模型 ID。

## 来源文档

- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-other-models)
- [实时语音识别（Fun-ASR-Realtime）客户端事件](../../raw/_short/fun-asr-client-events-a037d05e99747fff.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-client-events)
- [Fun-ASR-Realtime](../../raw/_short/fun-asr-real-time-speech-recognition-api-referen-c1b5c2ef9baf2fd3.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-real-time-speech-recognition-api-reference)
- [实时语音识别（Fun-ASR-Realtime）服务端事件](../../raw/_short/fun-asr-server-events-83aa266f52f1f8c7.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-server-events)
- [Fun-ASR-Realtime AOQ 接入](../../raw/_short/fun-asr-realtime-aoq-access-18b59bd85ad6d915.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-aoq-access)
- [WebSocket 接入指南](../../raw/_short/fun-asr-realtime-websocket-api-ba4d50025cae8d1c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-api)
- [SDK 参考](../../raw/_short/fun-asr-realtime-websocket-sdk-5f401991e6aeddf0.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk)
- [Fun-ASR-Realtime Python SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-python-56ba4399a24fcf69.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-python)
- [Fun-ASR-Realtime Java SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-java-ec987af1c2fd19d4.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-java)
- [Fun-ASR-Realtime C# SDK 接入](../../raw/_short/fun-asr-realtime-csharp-sdk-cb1c36fb275d548c.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-csharp-sdk)
- [Fun-ASR-Realtime Ruby SDK](../../raw/_short/fun-asr-realtime-ruby-sdk-3bc80043ac3710fc.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-ruby-sdk)
- [Fun-ASR-Realtime Android SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-android-263995507ca5b758.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-android)
- [Fun-ASR-Realtime iOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-ios-1698818bdb0dee85.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-ios)
- [Fun-ASR-Realtime Flutter SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-flutter-237f299ab91e973a.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-flutter)
- [Fun-ASR-Realtime HarmonyOS SDK](../../raw/_short/fun-asr-realtime-websocket-sdk-harmonyos-4bd03211debbdd3f.md) · [官网](https://help.aliyun.com/zh/model-studio/fun-asr-realtime-websocket-sdk-harmonyos)
- [Qwen-ASR-Realtime](../../raw/_short/qwen-asr-realtime-api-8ffee6ce35d13bb5.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-api)
- [实时语音识别（Qwen-ASR-Realtime）服务端事件](../../raw/_short/qwen-asr-realtime-server-events-5dc40b9e8a313c98.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-server-events)
- [实时语音识别（Qwen-ASR-Realtime）客户端事件](../../raw/_short/qwen-asr-realtime-client-events-1496b1c0718012d4.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-client-events)
- [WebSocket 接入指南](../../raw/_short/qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-interaction-process)
- [Qwen-ASR-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-asr-realtime-281dee62f7074a94.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-asr-realtime)
- [SDK 参考](../../raw/_short/qwen-asr-realtime-websocket-sdk-218b06af3da6fd20.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-websocket-sdk)
- [Qwen-ASR-Realtime Java SDK](../../raw/_short/qwen-asr-realtime-java-sdk-d0faa50c48463b79.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk)
- [实时语音识别（Paraformer）客户端事件](../../raw/_short/paraformer-client-events-2ebe52755a401965.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-client-events)
- [实时语音识别（Paraformer）服务端事件](../../raw/_short/paraformer-server-events-19da1acc086012f9.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-server-events)
- [Paraformer](../../raw/_short/paraformer-real-time-speech-recognition-api-refe-fcf57d84158b854c.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-api-reference)
- [WebSocket 接入指南](../../raw/_short/websocket-for-paraformer-real-time-service-71905b8ff2bb55c1.md) · [官网](https://help.aliyun.com/zh/model-studio/websocket-for-paraformer-real-time-service)
- [SDK 参考](../../raw/_short/paraformer-realtime-websocket-sdk-11c8dfc9e0e12526.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-websocket-sdk)
- [Paraformer Python SDK](../../raw/_short/realtime-websocket-python-sdk-paraformer-48f2eb5035b28f23.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-paraformer)
- [Paraformer Java SDK](../../raw/_short/paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk)
- [Paraformer Ruby SDK](../../raw/_short/paraformer-realtime-ruby-sdk-5efba875275209ce.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-ruby-sdk)
- [Paraformer 实时语音识别 C# SDK 接入](../../raw/_short/paraformer-realtime-csharp-sdk-0af0d0018568b776.md) · [官网](https://help.aliyun.com/zh/model-studio/paraformer-realtime-csharp-sdk)
- [Paraformer Android SDK](../../raw/_short/android-sdk-for-paraformer-real-time-service-9e7815d0b3adcb41.md) · [官网](https://help.aliyun.com/zh/model-studio/android-sdk-for-paraformer-real-time-service)
- [Paraformer iOS SDK](../../raw/_short/ios-sdk-for-paraformer-real-time-service-28718b821c8d6e25.md) · [官网](https://help.aliyun.com/zh/model-studio/ios-sdk-for-paraformer-real-time-service)
- [Paraformer HarmonyOS SDK](../../raw/_short/harmonyos-sdk-for-paraformer-real-time-service-642577184b92b90f.md) · [官网](https://help.aliyun.com/zh/model-studio/harmonyos-sdk-for-paraformer-real-time-service)
- [Paraformer Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-paraformer-ce62061a08ebbb55.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-paraformer)



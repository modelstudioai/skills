# realtime api directory realtime tts model apis

百炼实时语音合成（Realtime TTS）目录下的模型 API 分为四类：Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 和 Sambert。前三者面向流式文本输入场景（边发文本边收音频），Sambert 为单向流式（一次提交完整文本、分片接收音频）。本页汇总各系列的协议、事件模型、关键参数、接入地址与 SDK 覆盖情况，便于快速选型和落地。

## 支持的模型与协议

| 系列 | 常见模型 ID | 输入方式 | 协议 | 地域 |
| --- | --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-plus` / `-flash`、`qwen-audio-3.0-tts-plus` / `-flash` | 双向流式（duplex） | WebSocket、AOQ | 北京、新加坡、法兰克福（法兰克福仅 WebSocket/AOQ 文档列出） |
| CosyVoice | `cosyvoice-v3-plus`、`cosyvoice-v3-flash` | 双向流式（duplex） | WebSocket、AOQ | 北京、新加坡 |
| Qwen-TTS-Realtime | Qwen-TTS-Realtime 系列 | 流式，`server_commit` / `commit` 两种模式 | WebSocket（Realtime 事件协议） | 北京、新加坡 |
| Sambert | `sambert-zhichu-v1`、`sambert-zhinan-v1`、`sambert-zhiqi-v1`、`sambert-zhijia-v1` 等 | 单向流式（`streaming: out`） | WebSocket | 仅北京 |

Qwen-Audio-TTS 与 CosyVoice 共用同一套 `run-task` / `continue-task` / `finish-task` 事件协议与 SDK 入口（Python 均为 `client.audio.tts`，C#/Ruby 均为 `CosyVoiceSpeechSynthesizer`），差别主要在模型 ID、音色和取值范围。目录结构见 [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) 与 [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md)。

## 事件模型

### Qwen-Audio-TTS / CosyVoice（duplex）

1. 建连后立即发送 `run-task`（仅用于启动与配置，**不携带待合成文本**），等待 `task-started`。
2. 收到 `task-started` 后才能发送 `continue-task` 逐段发送文本；同时接收 `result-generated`（句子元信息）与音频。
3. 文本发送完毕发送 `finish-task`，继续接收剩余音频直到 `task-finished`；失败返回 `task-failed`。

音频不在 JSON 事件中：WebSocket 走二进制帧，AOQ 走 Audio Track。字段定义见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 与 [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md)。

### Qwen-TTS-Realtime

采用 `session.update` → `session.updated` 的会话式协议，音频通过 `response.audio.delta`（Base64）增量下发，`response.done` / `session.finished` 标记结束。`mode` 取 `server_commit`（默认，服务端判断合成时机）或 `commit`（客户端手动提交，延迟最低但需自行保证句子完整性）；`language_type` 默认 `Auto`，单一语种场景显式指定（`Chinese`、`English`、`Japanese` 等）质量更好。详见 [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md)。

### Sambert

只有 `run-task`（`streaming: out`），文本一次性放在 `payload.input.text`，**不支持 `continue-task` / `finish-task`**。`result-generated` 的 `output.sentence` 直接返回句级、字级（`words`）和音素级（`phonemes`）时间戳。见 [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md)。

## 关键参数

`run-task.payload` 固定字段：`task_group=audio`、`task=tts`、`function=SpeechSynthesizer`、`parameters.text_type=PlainText`；`header.task_id` 为客户端生成的 UUID，三个客户端事件必须一致。

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，决定可用音色与取值范围 |
| `voice` | 必填（Sambert 除外）。系统音色 / 复刻音色 / 音色设计音色；必须与模型匹配，如 `longanhuan_v3.1`、`longanfengyue_v3.1`（Qwen 3.1），`longanyang`、`longanhuan_v3`（CosyVoice v3） |
| `format` | `pcm` / `wav` / `mp3`（默认）/ `opus`；Qwen-TTS-Realtime 默认 `pcm` |
| `sample_rate` | 8000 / 16000 / 22050（默认）/ 24000 / 44100 / 48000 |
| `volume` | 0–100，默认 50 |
| `rate` / `pitch` | 语速、语调倍率 |
| 时间戳开关 | `WordTimestampEnabled`、`PhonemeTimestampEnabled`（Sambert 音素级需同时开启字级） |
| C# 其他开关 | `EnableSsml`、`EnableAigcTag`、`EnableMarkdownFilter`；为 `null` 时 SDK 仍按 `false` 发送 |

Sambert 通过 `model` 选择发音人，没有独立的 `voice` 参数。

> **注意**：[Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 中 `sample_rate` 取值列表在 44100 后被截断，而 [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) 明确包含 48000。实际取值请以所选模型规格为准。

> **注意**：Sambert 默认采样率描述不一致——[Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) 的模型列表与 HarmonyOS SDK 均按 48 kHz，而 C# SDK 的 `SampleRate` 默认值为 16000。跨端播放时请显式设置采样率并与播放器一致。

## 使用方式

### 接入地址

- WebSocket（Qwen-Audio-TTS / CosyVoice / Sambert）：`wss://{WorkspaceId}.<region>.maas.aliyuncs.com/api-ws/v1/inference`，region 为 `cn-beijing` / `ap-southeast-1` / `eu-central-1`。
- WebSocket（Qwen-TTS-Realtime）：`wss://dashscope.aliyuncs.com/api-ws/v1/realtime`（新加坡 `dashscope-intl.aliyuncs.com`）。
- AOQ 建连凭证：`POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/webrtc/inference?model=<modelId>`，需带 `x-dashscope-rtc-transport: moq`。Token Plan 场景 `{WorkspaceId}` 固定为 `token-plan`；`clientIp` 可选，用于网关选择 Relay。

请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 401/403）、`user-agent`（可选）、`X-DashScope-WorkSpace`（可选）、`X-DashScope-DataInspection`（Sambert，非必要勿启用）。

> **注意**：域名口径不统一。[WebSocket 接入指南（Qwen-Audio-TTS）](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) 等推荐迁移到业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，但 [Qwen-TTS-Realtime WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) 与 Node.js SDK 默认 `baseUrl` 仍使用 `dashscope.aliyuncs.com`。旧域名可用，新接入建议优先专属域名（Realtime 协议路径为 `/api-ws/v1/realtime`，不要与 `/inference` 混用）。

### SDK 覆盖

| 语言/平台 | Qwen-Audio-TTS | CosyVoice | Qwen-TTS-Realtime | Sambert |
| --- | --- | --- | --- | --- |
| Python | ✅ `client.audio.tts` | ✅ 同入口 | ✅ `client.audio.realtime.connect`（SDK ≥ 2.0.1） | ✅ |
| Java | ✅ `ttsv2.SpeechSynthesizer` | ✅ 同类 | ✅ `audio.qwen_tts_realtime`（SDK ≥ 2.22.7） | ✅ |
| Node.js | ✅ `dashscope-sdk-nodejs/tts`（Node ≥ 18） | — | — | — |
| C# / Ruby | ✅ | ✅ | — | ✅ |
| Android / iOS / HarmonyOS / Flutter | ✅ | ✅ | — | ✅ |

Java 需在初始化前设置 `Constants.baseWebsocketApiUrl`；Python 通过 `Client(workspace=..., region=...)` 决定地址；C#/Ruby 直接在构造参数传 `Url`。移动端 SDK 以整合包形式分发（Android AAR、iOS `nuisdk.xcframework`、HarmonyOS `neonui.har`、Flutter 本地包 `aliyun_neonui`），流式接口为 `startStreamInputTts` → `sendStreamInputTts` → `stopStreamInputTts`，一次性接口为 `playStreamInputTts`。

> **注意**：[CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) 的参数表把 `Model` 默认值写为 `qwen-audio-3.1-tts-flash`、`Voice` 写为 `longanfengyue_v3.1`，与其示例中的 `cosyvoice-v3-flash` / `longanhuan_v3` 矛盾（疑为文档复用残留）。调用 CosyVoice 时请显式指定模型与匹配音色，不要依赖默认值。

## 限制与注意事项

- **时序约束**：未收到 `task-started` 就发送 `continue-task` 会失败；`run-task` 不承载文本（Sambert 相反，文本必须在 `run-task` 中一次发完）。
- **SSML**：仅一次性输入方式支持 SSML，流式输入不支持。
- **音色匹配**：`voice` 必须属于所选模型系列，跨系列复用（如把 `longanyang` 用于 qwen-audio 3.1）会报错。
- **地域与 Key**：API Key 按地域隔离，域名地域必须与 Key 一致；Sambert 仅北京可用；Qwen-Audio-TTS 的 Python/Java SDK 文档只列出北京与新加坡地址，法兰克福需自行拼接 URL 验证。
- **移动端安全**：不要硬编码长期 API Key，由应用服务端签发临时 API Key 下发。
- **AOQ**：需额外导入对应平台 AOQ SDK 与 Opus 插件；纯文本合成无需麦克风/摄像头权限；`sidExpiresInSecs` 表示建连 Token 有效期，不是会话时长。
- **音频落盘**：分片音频需按追加模式写入同一文件；`wav` 之外的裸流（pcm/opus/mp3）播放时需自行匹配采样率与声道参数。

## 来源文档

- [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-api)
- [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events)
- [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-server-events)
- [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis)
- [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access)
- [SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-python)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-java-ec88c8d98488df37.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-api)
- [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)



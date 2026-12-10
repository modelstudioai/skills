# realtime api directory realtime tts model apis

本页面汇总百炼实时语音合成（Realtime TTS）目录下各模型的 API 结构：Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 与 Sambert。四类模型分别采用「双向流式任务事件」「会话事件」「单向流式任务事件」三种协议形态，接入方式包括 WebSocket、AOQ（Data/Audio 轨）以及多语言 SDK。本文按模型能力、关键参数、接入方式与限制组织，便于快速选型和实现。

## 支持的模型与协议形态

| 模型系列 | 常见模型 ID | 协议形态 | 接入通道 |
| --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash`、`qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.0-tts-plus` | 双向流式任务（`run-task` / `continue-task` / `finish-task`） | WebSocket、AOQ、SDK |
| CosyVoice | `cosyvoice-v3-plus`、`cosyvoice-v3-flash` | 双向流式任务（同上） | WebSocket、AOQ、SDK |
| Qwen-TTS-Realtime | Qwen-TTS-Realtime 系列 | 会话事件（`session.update` / `input_text` / `response.*`） | WebSocket（`/api-ws/v1/realtime`）、Python/Java SDK |
| Sambert | `sambert-zhichu-v1`、`sambert-zhinan-v1`、`sambert-zhijia-v1` 等 | 单向流式：一次提交完整文本，分片接收音频 | WebSocket、SDK |

目录索引见 [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md)。Qwen-Audio-TTS 与 CosyVoice 的事件字段几乎完全一致，多数 SDK（Python `client.audio.tts`、C# `CosyVoiceSpeechSynthesizer`、Ruby、Flutter、移动端 NUI）为两者共用，只需切换 `model` 与匹配的 `voice`。

## 事件流程与关键参数

### 1. 任务式双向流式（Qwen-Audio-TTS / CosyVoice）

交互顺序（详见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 与 [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md)）：

1. 建连后立即发送 `run-task`（仅用于启动与配置），等待 `task-started`。
2. **收到 `task-started` 后**才能用 `continue-task` 持续发送文本；同时接收 `result-generated`（句子元信息）与音频。
3. 文本发送完毕发送 `finish-task`，继续接收剩余音频直到 `task-finished`；失败时返回 `task-failed`。

`run-task` 关键字段：

| 字段 | 取值 / 说明 |
| --- | --- |
| `header.action` | `run-task` |
| `header.task_id` | 客户端生成的 UUID，后续 `continue-task`/`finish-task` 必须一致 |
| `header.streaming` | 固定 `duplex` |
| `payload.task_group` / `task` / `function` | `audio` / `tts` / `SpeechSynthesizer` |
| `payload.model` | 模型 ID |
| `parameters.text_type` | 固定 `PlainText` |
| `parameters.voice` | 必填，系统音色 / 复刻音色 / 音色设计音色，必须与模型匹配 |
| `parameters.format` | `pcm`、`wav`、`mp3`（默认）、`opus` |
| `parameters.sample_rate` | 8000 / 16000 / 22050（默认）/ 24000 / 44100 / 48000 |
| `parameters.volume` | 默认 50，范围 [0, 100]（CosyVoice 文档明确列出） |
| `parameters.rate` | 语速倍率 |

请求示例（CosyVoice）：

```json
{
  "header": {"action": "run-task", "task_id": "24a2157d-...", "streaming": "duplex"},
  "payload": {
    "input": {}, "task_group": "audio", "task": "tts", "function": "SpeechSynthesizer",
    "model": "cosyvoice-v3-plus",
    "parameters": {"text_type": "PlainText", "voice": "longanyang", "format": "mp3", "sample_rate": 22050}
  }
}
```

音频与元信息分离传输：`result-generated` 只返回句子元信息，音频走 WebSocket 二进制帧或 AOQ Audio Track。

### 2. 会话式（Qwen-TTS-Realtime）

- 建连后服务端先返回 `session.created`（携带默认配置）；客户端可发送 `session.update` 更新配置，服务端以 `session.updated` 确认；未发送则使用默认配置。
- `session` 关键参数：`voice`（必填）、`mode`（`server_commit` 默认 / `commit`）、`language_type`（默认 `Auto`，可指定 `Chinese`、`English`、`Japanese` 等 10 种语种）、`response_format`（默认 `pcm`，另支持 `wav` 等）。
- 两种模式：`server_commit` 由服务端判断分段与合成时机；`commit` 由客户端显式提交文本段，延迟最低但需自行保证句子完整性。
- 音频通过 `response.audio.delta` 的 base64 增量下发，`response.done` / `session.finished` 标记结束；任何客户端或服务端错误统一以 `error` 事件返回（含 `code`、`message`）。字段细节见 [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md)。

### 3. 单向流式（Sambert）

- `header.streaming` 固定为 `out`；待合成文本在 `run-task` 的 `payload.input.text` 中**一次性**提交，**不支持** `continue-task` / `finish-task`（见 [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md)）。
- 发音人由 `model` 决定（如 `sambert-zhichu-v1`），没有独立的 `voice` 参数。
- `result-generated` 的 `output.sentence` 直接返回完整时间戳：句级 `begin_time`/`end_time`、字级 `words[]`，开启相应参数后还可返回 `phonemes` 音素级时间戳（单位均为毫秒）。
- 各音色有各自的最佳默认采样率（如知楠/知琪为 48 kHz），支持降采样；升采样不会带来额外效果提升。

## 接入方式

### WebSocket 地址与鉴权

任务式模型（Qwen-Audio-TTS / CosyVoice / Sambert）统一使用推理端点 `/api-ws/v1/inference`：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`
- 德国（法兰克福）：`wss://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api-ws/v1/inference`（Qwen-Audio-TTS 文档列出；CosyVoice、Sambert 文档仅列北京/新加坡，Sambert 明确仅支持北京）

Qwen-TTS-Realtime 使用不同的路径与域名，见 [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md)：`wss://dashscope.aliyuncs.com/api-ws/v1/realtime`（北京）、`wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime`（新加坡）。

请求头：

| 参数 | 必选 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <your_api_key>`，在握手阶段校验，无效或缺失返回 HTTP 401/403 |
| `user-agent` | 否 | 客户端标识 |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据合规检测（Sambert 文档列出），非必要勿启用 |

`{WorkspaceId}` 为业务空间 ID，API Key 必须与所选地域一致。

### AOQ 接入

Qwen-Audio-TTS 与 CosyVoice 支持 AOQ：文本与任务事件走 Data 轨，音频走 Audio 轨。先 POST 获取连接凭证：

```bash
curl -X POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference?model=cosyvoice-v3-plus" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "x-dashscope-rtc-transport: moq" \
  -d '{}'
```

要点（见 [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md)）：

- 支持 AOQ 的 Qwen 型号：`qwen-audio-3.1-tts-plus/flash`、`qwen-audio-3.0-tts-plus/flash`；具体范围以「模型与协议支持范围」为准。
- 使用 Token Plan 时，域名中的 `WorkspaceId` 固定为 `token-plan`。
- 请求体 `clientIp` 可选，用于网关选择 Relay 接入点；未填写时使用请求来源 IP。
- API Key 只保存在 AppServer，客户端仅拿到连接参数；只有请求指定 `tokenExpiresInSecs` 时响应才返回 `sidExpiresInSecs`，它表示**建连 Token 有效期**，不是会话时长。
- 需导入对应平台 AOQ SDK；使用 Opus 传输时同时导入 Opus 插件。纯文本合成无需麦克风/摄像头权限。

### SDK 覆盖

| 语言/平台 | Qwen-Audio-TTS | CosyVoice | Qwen-TTS-Realtime | Sambert |
| --- | --- | --- | --- | --- |
| Python | ✅ | ✅ | ✅（SDK ≥ 2.0.1） | ✅ |
| Java | ✅ | ✅ | ✅（SDK ≥ 2.22.7） | ✅ |
| Node.js | ✅（Node ≥ 18，本地 tgz 安装 0.1.0） | — | — | — |
| C# / Ruby | ✅ | ✅ | — | ✅ |
| Android / iOS / HarmonyOS | ✅ | ✅ | — | ✅ |
| Flutter | ✅ | ✅ | — | ✅ |

典型调用形态：

- Python：`dashscope.Client(api_key=..., workspace="{WorkspaceId}", region="cn-beijing")`，任务式走 `client.audio.tts`，会话式走 `client.audio.realtime.connect(...)`，在 `session.events()` 中迭代事件并对 `response.audio.delta` 做 base64 解码。
- Java：初始化前设置 `Constants.baseWebsocketApiUrl`，使用 `SpeechSynthesisParam` + `SpeechSynthesizer`（`com.alibaba.dashscope.audio.ttsv2`）。
- C#：`CosyVoiceSpeechSynthesizer` + `CosyVoiceSynthesizerOptions`；`StartAsync` → `SendTextAsync` → `StopAsync`，或直接 `StreamAudioAsync` / `SynthesizeAsync`；`CancelSynthesisKeepConnectionAsync` 可中断任务但保留连接。Sambert 用 `SambertSpeechSynthesizer`，一次 `SynthesizeAsync` 提交完整文本。
- Ruby：`synthesize([...])` 返回完整音频；边发边收时注册 `on_audio` 后依次 `start` / `send_text` / `stop`；完成后可读 `usage` / `usage_text`。
- 移动端 NUI：一次性输入用 `playStreamInputTts` / `asyncPlayStreamInputTts`（支持 SSML）；流式输入用 `startStreamInputTts` → `sendStreamInputTts` → `stopStreamInputTts`（**不支持 SSML**），音频在 `onStreamInputTtsDataCallback` 中获取。Sambert 走 `tts_initialize` → `setparamTts` → `startTts` → `tts_release`。
- Flutter：先订阅 `streamTtsEventStream` / `streamTtsAudioStream`（Sambert 为 `ttsEventStream` / `ttsAudioStream`）再调用方法；SDK 以本地路径依赖 `packages/aliyun_neonui` 引入，示例要求 Dart ≥ 3.4 且 < 4.0。

## 限制与注意事项

- **时序约束**：任务式模型必须等到 `task-started` 才能发送 `continue-task`；`task_id` 全程保持一致。
- **音色匹配**：`voice` 必须适用于所选模型（如 `qwen-audio-3.1-tts-flash` 配 `longanhuan_v3.1`/`longanfengyue_v3.1`，`cosyvoice-v3-plus` 配 `longanyang`，`cosyvoice-v3-flash` 配 `longanhuan_v3`）。Sambert 无 `voice`，发音人由 `model` 决定。
- **地域限制**：Sambert 仅支持华北2（北京）。各地域 API Key 不通用。
- **SSML**：仅移动端「一次性输入」方式支持 SSML，流式输入不支持。
- **时间戳**：Sambert 的音素级时间戳需同时开启字级时间戳（`PhonemeTimestampEnabled` 依赖 `WordTimestampEnabled`）。C# SDK 中 `EnableSsml`、`WordTimestampEnabled`、`EnableAigcTag`、`EnableMarkdownFilter` 等为 `null` 时仍会按 `false` 发送。
- **移动端密钥安全**：不要硬编码长期 API Key，由应用服务端生成临时 API Key 下发客户端。
- **音频播放采样率**：HarmonyOS 用 `AudioRenderer` 播放时，Sambert 需将播放器采样率设为 48000（示例 `AudioPlayer` 默认 16000）。

> **注意**：域名存在新旧两套写法。任务式模型文档推荐迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`（旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用），但 [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) 的 `baseUrl` 默认值仍为 `dashscope.aliyuncs.com`，而 Qwen-TTS-Realtime 的 WebSocket 文档也只给出旧域名（其 Python SDK 示例却已使用 `workspace` + `region` 构造）。新接入建议显式指定业务空间专属域名，不要依赖 SDK 默认值。

> **注意**：默认采样率描述不一致。客户端事件文档标注 `sample_rate` 默认 22050，但 Node.js SDK 示例使用 24000、Qwen-TTS-Realtime 默认输出 PCM 24 kHz、Sambert 多数音色默认 48 kHz 而 C#/Ruby 示例分别用 16000/48000。请以所选模型规格显式设置 `sample_rate`，并保证播放器采样率与之一致。

> **注意**：部分 SDK 文档存在系列间复制残留。[CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) 的参数表把 `Model` 默认值写为 `qwen-audio-3.1-tts-flash`、`Voice` 默认值写为 `longanfengyue_v3.1`（示例代码却用 `cosyvoice-v3-flash` + `longanhuan_v3`）；Qwen-Audio-TTS 的 Ruby/C# 文档也复用 `CosyVoiceSpeechSynthesizer` 类名。这些是共用类实现，默认值请显式覆盖，不要照抄。

> **注意**：Qwen-Audio-TTS 客户端事件文档中 `sample_rate` 取值列表被截断（末尾缺 48000），且未列出 `volume`/`rate` 等参数；CosyVoice 对应文档更完整。另外 Qwen-Audio-TTS 服务端事件文档在 `task-started` 小节下贴出的第一段 JSON 实际是 `run-task` 请求示例，阅读时注意区分请求与响应。

## 来源文档

- [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis)
- [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-api)
- [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events)
- [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-api)
- [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access)
- [SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-python)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-java-ec88c8d98488df37.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java)
- [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)



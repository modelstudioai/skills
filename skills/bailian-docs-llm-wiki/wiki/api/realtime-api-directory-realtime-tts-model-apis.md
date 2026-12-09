# realtime api directory realtime tts model apis

百炼实时语音合成（Realtime TTS）目录汇总了四类模型的 API 参考：Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 和 Sambert。前三者支持双向流式文本输入与音频输出，Sambert 仅支持一次性文本提交；接入方式分为 WebSocket 与 AOQ（WebRTC/MoQ）两条链路。本页整理各模型的协议差异、关键参数、接入地址与 SDK 选型要点，便于快速定位对应文档。

## 支持的模型与能力矩阵

| 模型系列 | 代表模型 ID | 流式文本输入 | 接入协议 | 地域 |
| --- | --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash` / `-plus`、`qwen-audio-3.0-tts-flash` / `-plus` | 支持（duplex） | WebSocket、AOQ | 北京、新加坡 |
| CosyVoice | `cosyvoice-v3-plus`、`cosyvoice-v3-flash` | 支持（duplex） | WebSocket、AOQ | 北京、新加坡 |
| Qwen-TTS-Realtime | `qwen3-tts-flash-realtime` | 支持（session 事件流） | WebSocket（realtime 路径） | 北京、新加坡 |
| Sambert | `sambert-zhichu-v1`、`sambert-zhijia-v1` 等 | **不支持** | WebSocket | 仅北京 |

目录入口见 [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md)，其中「其他模型」分支收录 Qwen-TTS-Realtime 与 Sambert。

音色来源分三类：系统音色（各模型有独立音色列表）、音色复刻定制音色、音色设计定制音色。**音色必须与所选模型匹配**，例如 `longanhuan_v3.1` 属于 Qwen-Audio-TTS，`longanyang` / `longanhuan_v3` 属于 CosyVoice，跨模型使用会报错。Sambert 例外：发音人由 `model` 本身决定，没有独立的 `voice` 参数。

## 两套事件协议

### 1. task 协议（Qwen-Audio-TTS / CosyVoice / Sambert）

交互顺序固定为三步，详见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 与 [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md)：

1. 连接建立后立即发送 `run-task`，配置模型、音色、格式、采样率，等待 `task-started`。
2. **收到 `task-started` 后**才能发送 `continue-task` 逐段送文本；期间接收 `result-generated`（句子元信息）与音频数据。
3. 文本发完后发送 `finish-task`，继续接收剩余音频直到 `task-finished`；失败返回 `task-failed`。

`run-task` 的固定字段：`header.action=run-task`、`header.streaming=duplex`、`payload.task_group=audio`、`payload.task=tts`、`payload.function=SpeechSynthesizer`、`parameters.text_type=PlainText`。`task_id` 由客户端生成 UUID，三个指令须保持一致。

音频与元信息走不同通道：WebSocket 用二进制帧传音频，AOQ 用 Audio Track；`result-generated` 只携带句子级/字级时间戳等元数据。服务端字段说明见 [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md)。

> **注意**：Sambert 虽同属 task 协议，但 `header.streaming` 固定为 `out`（非 `duplex`），待合成文本必须在 `run-task` 的 `payload.input.text` 中一次性提交，**不支持 `continue-task` 和 `finish-task`**。参见 [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md)。

### 2. session 协议（Qwen-TTS-Realtime）

采用 OpenAI Realtime 风格的事件命名，与 task 协议不通用：

- 连接后服务端先下发 `session.created`（携带默认配置）。
- 客户端发送 `session.update` 更新会话配置（可选，不发则用默认值），服务端回 `session.updated`。
- 音频通过 `response.audio.delta` 增量下发（Base64 编码），一轮结束为 `response.done`，会话结束为 `session.finished`，异常统一为 `error`（含 `code` / `message`）。

关键字段（见 [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md)）：

- `event_id`：客户端生成的唯一 ID，单次连接内不可重复，建议 UUID。
- `session.voice`：必填，系统音色。
- `session.mode`：`server_commit`（默认，服务端自动判断合成时机，延迟与质量平衡）或 `commit`（客户端手动触发，延迟最低但需自行保证句子完整性）。
- `session.language_type`：默认 `Auto`；单一语种场景显式指定（`Chinese`、`English`、`Japanese`、`Korean`、`French`、`German`、`Italian`、`Portuguese`、`Spanish`、`Russian`）可显著提升质量。
- `session.response_format`：默认 `pcm`，另支持 `wav` 等。

## 关键参数

Qwen-Audio-TTS 与 CosyVoice 的 `parameters` 基本一致：

| 参数 | 类型 | 默认 | 取值 |
| --- | --- | --- | --- |
| `voice` | string | 必填 | 与模型匹配的音色 ID |
| `format` | string | `mp3` | `pcm` / `wav` / `mp3` / `opus` |
| `sample_rate` | integer | 22050 | 8000 / 16000 / 22050 / 24000 / 44100 / 48000 |
| `volume` | integer | 50 | 0–100 |
| `rate` | float | — | 语速倍率 |

> **注意**：[Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 中 `sample_rate` 取值列表在 44100 处截断，而 CosyVoice 文档明确列出 48000。实际可用采样率以所选模型规格为准，不要假定两系列完全一致。

Sambert 侧参数为 `volume`、`rate`、`pitch`，并支持 `word_timestamp_enabled` / `phoneme_timestamp_enabled`（音素时间戳需同时开启字级时间戳）。各音色默认采样率不同（多数 48 kHz，部分 16 kHz），升采样不会带来额外质量提升，详见 [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) 的模型列表。

## 接入方式

### WebSocket

Qwen-Audio-TTS、CosyVoice、Sambert 使用 inference 路径：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference
wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference   # 新加坡，Sambert 不支持
```

Qwen-TTS-Realtime 使用 realtime 路径，模型通过查询参数指定：

```
wss://dashscope.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime
wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime?model=qwen3-tts-flash-realtime
```

请求头（各模型通用）：

| 头 | 必选 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <api_key>`，握手阶段校验，失败返回 HTTP 401/403 |
| `user-agent` | 否 | 客户端标识 |
| `X-DashScope-WorkSpace` | 否 | 业务空间 ID |
| `X-DashScope-DataInspection` | 否 | 数据合规检测，非必要勿启用（Qwen-TTS-Realtime 文档未列出该头） |

细节参见 [WebSocket 接入指南（Qwen-Audio-TTS）](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md)、[WebSocket 接入指南（CosyVoice）](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md)、[WebSocket 接入指南（Qwen-TTS-Realtime）](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) 与 [WebSocket 接入指南（Sambert）](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md)。

> **注意**：域名迁移状态在各文档间表述不一致。Qwen-Audio-TTS / CosyVoice / Sambert 文档已统一推荐业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`（旧域名仍可用）；而 Qwen-TTS-Realtime 的 WebSocket 文档仍写死 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com`，[Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) 的 `baseUrl` 默认值也仍是 `dashscope.aliyuncs.com`。新项目建议直接使用专属域名并显式传入 `workspaceId`。

### AOQ（WebRTC / MoQ）

仅 Qwen-Audio-TTS 与 CosyVoice 支持。客户端通过 Data 轨提交文本与任务事件，通过 Audio 轨接收音频。流程：

1. **AppServer 换取连接凭证**（API Key 只保存在服务端）：

```bash
curl -X POST \
  "https://{endpoint}/api/v1/webrtc/inference?model=cosyvoice-v3-plus" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "x-dashscope-rtc-transport: moq" \
  -d '{}'
```

2. 将网关响应映射为 `AoqConnectConfig`：`aoqTokenForClient→token`、`sid→sid`、`clientRelayCertFingerprint→certFingerprint`、`clientRelayEndpoints→relayEndpoints`、`extraInfo.workspaceIdHash→workspaceIdHash`。
3. 用 `AoqCreateConfig` 初始化 SDK，`AoqClientEngine.createEngine` 建连，在 `onConnectionStatusChange` / `onDataMsg` / `onError` 中处理状态、模型事件与错误。

要点：`sidExpiresInSecs` 仅在请求带 `tokenExpiresInSecs` 时返回，表示**建连 Token 有效期，不是会话时长**；`clientIp` 可选，用于网关选择 Relay 接入点；使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`；纯文本合成无需麦克风/摄像头权限；Opus 传输需额外导入 Opus 插件。完整流程见 [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) 与 [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md)。

## SDK 选型

| 语言/平台 | Qwen-Audio-TTS | CosyVoice | Qwen-TTS-Realtime | Sambert |
| --- | --- | --- | --- | --- |
| Python | ✅ | ✅ | ✅（SDK ≥ 2.0.1） | ✅ |
| Java | ✅ | ✅ | ✅（SDK ≥ 2.22.7） | ✅ |
| Node.js | ✅（Node ≥ 18） | — | — | — |
| C# / Ruby | ✅ | ✅ | — | ✅ |
| Android / iOS / HarmonyOS / Flutter | ✅ | ✅ | — | ✅ |

- Python：Qwen-Audio-TTS 与 CosyVoice 共用 `client.audio.tts`，支持一次性合成、流式输出、双向流式会话；Qwen-TTS-Realtime 走 `client.audio.realtime.connect(...)`，在 `session.events()` 中迭代事件。参见 [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md)、[CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md)、[Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md)。
- Java：`SpeechSynthesisParam` + `SpeechSynthesizer`（`com.alibaba.dashscope.audio.ttsv2`），地域通过 `Constants.baseWebsocketApiUrl` 切换；Qwen-TTS-Realtime 使用 `com.alibaba.dashscope.audio.qwen_tts_realtime` 包。
- C# / Ruby：类名沿用 `CosyVoiceSpeechSynthesizer`，但同时用于调用 Qwen-Audio-TTS，只需改 `Model` 与 `Voice`。C# 提供 `StartAsync` / `SendTextAsync` / `StopAsync` 双向流式接口，以及 `StreamAudioAsync` / `SynthesizeAsync` 简化接口，并可用 `CancelSynthesisKeepConnectionAsync` 中断当前任务而保留连接。
- 移动端（Android / iOS / HarmonyOS / Flutter）：Qwen-Audio-TTS 与 CosyVoice 共用同一套 NativeNui 双向流式接口（`startStreamInputTts` → `sendStreamInputTts` → `stopStreamInputTts`），切换模型只需改 `model` 与 `voice`；Sambert 使用独立的 `tts_initialize` / `setparamTts` / `startTts` / `tts_release` 流程。

> **注意**：[CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) 的参数表把 `Model` 默认值写成 `qwen-audio-3.1-tts-flash`、`Voice` 默认写成 `longanfengyue_v3.1`，与其示例代码中的 `cosyvoice-v3-flash` / `longanhuan_v3` 不一致。调用 CosyVoice 时请显式指定模型与音色，不要依赖默认值。

## 限制与注意事项

- **时序约束**：task 协议下未收到 `task-started` 就发送 `continue-task` 会失败；`run-task` 只负责启动与配置，不承载待合成文本（Sambert 除外）。
- **SSML**：移动端一次性输入方式支持 SSML；流式输入方式**不支持 SSML**。
- **地域限制**：Sambert 仅北京可用；API Key 与调用地域、业务空间必须匹配，北京与新加坡的 Key 不通用。
- **移动端安全**：不要在 App 中硬编码长期 API Key，应由服务端签发临时 API Key 下发。
- **采样率与播放**：HarmonyOS 播放 Sambert 音频需将 `AudioRenderer` 采样率设为 48000（示例工具类默认 16000）；Qwen-TTS-Realtime 默认输出 PCM，Java 示例使用 `PCM_24000HZ_MONO_16BIT`。
- **音频落盘**：流式回调收到的音频分片需按追加模式写入同一文件；WAV 场景注意头部与实际数据长度的一致性。
- **用量统计**：Ruby/C# 等 SDK 在合成完成后可读取 `usage` / `usage_text`；Node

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
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)



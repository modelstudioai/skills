# realtime api directory realtime tts model apis

百炼实时语音合成（Realtime TTS）提供 Qwen-Audio-TTS、CosyVoice、Qwen-TTS-Realtime 和 Sambert 四类模型接口，均基于长连接（WebSocket 或 AOQ）实现低延迟的流式文本输入与音频输出。除 Sambert 为单向输出、Qwen-TTS-Realtime 采用会话式事件外，Qwen-Audio-TTS 与 CosyVoice 共用同一套 `run-task / continue-task / finish-task` 双向流式协议和大部分 SDK 接口。本页汇总模型选型、事件流程、关键参数、接入地址与常见限制。

## 支持的模型与协议

目录结构见 [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md)，分为 Qwen-Audio-TTS、CosyVoice 与「其他模型」（Qwen-TTS-Realtime、Sambert）三支。

| 模型系列 | 典型模型 ID | 事件协议 | 流式文本输入 | 接入通道 |
| --- | --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash`、`qwen-audio-3.1-tts-plus`、`qwen-audio-3.0-tts-flash`、`qwen-audio-3.0-tts-plus` | `run-task`/`continue-task`/`finish-task`（`streaming: duplex`） | 支持 | WebSocket、AOQ |
| CosyVoice | `cosyvoice-v3-plus`、`cosyvoice-v3-flash` | 同上 | 支持 | WebSocket、AOQ |
| Qwen-TTS-Realtime | 见用户指南 | `session.update` / `session.created` / `response.audio.delta` 等会话事件 | 支持（`server_commit` / `commit`） | WebSocket（`/api-ws/v1/realtime`） |
| Sambert | `sambert-zhichu-v1`、`sambert-zhijia-v1` 等 | 仅 `run-task`（`streaming: out`） | **不支持** | WebSocket |

音色来源包括系统音色、音色复刻与音色设计音色；`voice` 必须与所选模型匹配（如 `qwen-audio-3.1-*` 配 `longanhuan_v3.1`、`longanfengyue_v3.1`，`cosyvoice-v3-plus` 配 `longanyang`）。Sambert 无独立 `voice` 参数，发音人由 `model` 决定。

## 事件交互流程

### 双向流式（Qwen-Audio-TTS / CosyVoice）

参见 [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 与 [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md)：

1. 建连后立即发送 `run-task`，配置 `model`、`voice`、`format`、`sample_rate` 等，等待 `task-started`。
2. **收到 `task-started` 后**才能用 `continue-task` 分段发送文本；期间持续接收 `result-generated`（句子元信息）与音频。
3. 文本发送完毕后发送 `finish-task`，继续接收剩余音频，直到 `task-finished`；失败时返回 `task-failed`。

`task_id` 由客户端生成（UUID），三个指令必须保持一致。音频不在 JSON 事件中返回：WebSocket 走二进制帧，AOQ 走 Audio Track。服务端事件字段见 [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md)。

`run-task` 请求示例：

```json
{
  "header": { "action": "run-task", "task_id": "<uuid>", "streaming": "duplex" },
  "payload": {
    "task_group": "audio", "task": "tts", "function": "SpeechSynthesizer",
    "model": "qwen-audio-3.1-tts-flash",
    "input": {},
    "parameters": {
      "text_type": "PlainText", "voice": "longanhuan_v3.1",
      "format": "mp3", "sample_rate": 22050
    }
  }
}
```

### Qwen-TTS-Realtime（会话式）

连接建立后服务端先返回 `session.created`（携带默认配置）；客户端可发送 `session.update` 配置 `voice`、`mode`、`language_type`、`response_format`，服务端以 `session.updated` 确认。音频通过 `response.audio.delta` 的 base64 增量下发，`response.done` / `session.finished` 标记结束，出错统一返回 `error`（含 `code`、`message`）。详见 [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md)。

- `mode=server_commit`（默认）：服务端自动判断分段与合成时机，平衡延迟与质量。
- `mode=commit`：客户端手动提交，延迟最低，但需自行保证句子完整性。
- `language_type` 默认 `Auto`；单一语种场景显式指定（`Chinese`、`English`、`Japanese` 等）可显著提升质量。

### Sambert（单向输出）

`run-task` 中通过 `payload.input.text` **一次性**提交全部文本，`streaming` 固定为 `out`，不支持 `continue-task` / `finish-task`。服务端返回 `task-started`、`result-generated`（含句级/字级/音素级时间戳）与音频。见 [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md)。

## 关键参数

| 参数 | 适用 | 说明 |
| --- | --- | --- |
| `model` | 全部 | 模型 ID；Sambert 同时决定发音人 |
| `voice` | Qwen-Audio-TTS / CosyVoice / Qwen-TTS-Realtime | 必填，需与模型匹配 |
| `text_type` | duplex / Sambert | 固定 `PlainText` |
| `format` | 全部 | `pcm` / `wav` / `mp3`（duplex 默认）/ `opus`；Qwen-TTS-Realtime 默认 `pcm`；Sambert SDK 默认 `wav` |
| `sample_rate` | 全部 | 8000/16000/22050（默认）/24000/44100/48000 |
| `volume` | CosyVoice / Sambert | 默认 50，范围 [0,100] |
| `rate` / `pitch` | CosyVoice / Sambert | 语速、语调倍率 |
| `word_timestamp` / `phoneme_timestamp` | Sambert、部分 SDK | 音素级时间戳需同时开启字级时间戳 |
| `mode` / `language_type` | Qwen-TTS-Realtime | 见上节 |

> **注意**：[Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) 中 `sample_rate` 取值列表被截断（止于 44100），而 CosyVoice 文档完整列出至 48000；同时 Node.js SDK 示例使用 24000，与文档标注的默认值 22050 不一致。实际可用采样率请以所选模型的用户指南为准，不要依赖默认值。

## 接入方式

### WebSocket 地址与鉴权

Qwen-Audio-TTS、CosyVoice、Sambert 使用推理端点 `/api-ws/v1/inference`，推荐业务空间专属域名：

- 华北2（北京）：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`
- 新加坡：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`
- 德国（法兰克福）：`wss://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api-ws/v1/inference`（Qwen-Audio-TTS）

请求头：`Authorization: Bearer <api_key>`（必填，握手阶段校验，失败返回 HTTP 401/403）、`user-agent`（可选）、`X-DashScope-WorkSpace`（可选）；Sambert 另支持 `X-DashScope-DataInspection`（非必要勿启用）。详见 [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md)。

Qwen-TTS-Realtime 使用独立路径：`wss://dashscope.aliyuncs.com/api-ws/v1/realtime`（北京）、`wss://dashscope-intl.aliyuncs.com/api-ws/v1/realtime`（新加坡）。

> **注意**：域名口径在不同文档中不统一。[Qwen-TTS-Realtime WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) 与 Node.js SDK 的 `baseUrl` 默认值仍为 `dashscope.aliyuncs.com`，而 Python/Java SDK 文档建议迁移至 `{WorkspaceId}.<region>.maas.aliyuncs.com`。旧域名仍可用，新接入建议直接使用专属域名，并保证 API Key、WorkspaceId 与地域三者一致。

### AOQ 接入

AOQ 下客户端通过 Data 轨提交文本与任务事件，通过 Audio 轨接收音频。先 POST 获取连接凭证：

```bash
curl -X POST \
  "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/inference?model=qwen-audio-3.0-tts-flash" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "x-dashscope-rtc-transport: moq" \
  -d '{}'
```

要点：API Key 只保存在 AppServer，由 AppServer 下发连接参数；`tokenExpiresInSecs` 对应响应中的 `sidExpiresInSecs`，表示建连 Token 有效期而非会话时长；使用 Token Plan 时域名中的 `WorkspaceId` 固定为 `token-plan`；Opus 传输需额外导入 Opus 插件；纯文本合成无需麦克风/摄像头权限。详见 [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) 与 [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md)。

> **注意**：AOQ 地域覆盖不一致——Qwen-Audio-TTS 文档列出北京、新加坡、法兰克福三地，CosyVoice 文档仅列出北京与新加坡。跨地域部署前请核对「模型与协议支持范围」。

### SDK

| 语言/平台 | Qwen-Audio-TTS | CosyVoice | Qwen-TTS-Realtime | Sambert |
| --- | --- | --- | --- | --- |
| Python | ✅ | ✅ | ✅（≥2.0.1） | ✅ |
| Java | ✅ | ✅ | ✅（≥2.22.7） | ✅ |
| Node.js | ✅（≥Node 18，SDK 0.1.0） | — | — | — |
| C# / Ruby | ✅ | ✅ | — | ✅ |
| Android / iOS / HarmonyOS / Flutter | ✅ | ✅ | — | ✅ |

- Python：统一入口 `client.audio.tts`，通过 Client 的 `workspace` / `region` 决定地址；支持一次性合成、流式输出、双向流式会话。Qwen-TTS-Realtime 走 `client.audio.realtime.connect(...)`。
- Java：初始化前设置 `Constants.baseWebsocketApiUrl`；TTS 使用 `com.alibaba.dashscope.audio.ttsv2.SpeechSynthesizer`，Qwen-TTS-Realtime 使用 `audio.qwen_tts_realtime` 包。
- C# / Ruby：Qwen-Audio-TTS 与 CosyVoice **共用** `CosyVoiceSpeechSynthesizer` 类，仅 `Model`/`Voice` 不同；典型流程为 `StartAsync` → `SendTextAsync` → `StopAsync`，或直接用 `StreamAudioAsync` / `SynthesizeAsync`；`CancelSynthesisKeepConnectionAsync` 可中断任务但保留连接。
- 移动端：Android/iOS/HarmonyOS/Flutter 共用 NUI 系整合包，一次性输入用 `playStreamInputTts`（支持 SSML），流式输入用 `startStreamInputTts` → `sendStreamInputTts` → `stopStreamInputTts`（**不支持 SSML**）。

> **注意**：SDK 列表口径不一致。[Qwen-Audio-TTS SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) 含 C#、Ruby、Flutter，但 WebSocket 接入指南的「可用的 SDK」未列出；CosyVoice 侧同样存在缺漏。以 SDK 参考页为准。

> **注意**：[CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) 的参数表把 `Model` 默认值写成 `qwen-audio-3.1-tts-flash`、`Voice` 写成 `longanfengyue_v3.1`，与同页示例（`cosyvoice-v3-flash` + `longanhuan_v3`）矛盾，疑为文档复用残留。调用 CosyVoice 时请显式指定模型与音色，勿依赖默认值。

## 限制与注意事项

- **地域**：Sambert 仅支持华北2（北京）；其他模型的地域覆盖以用户指南为准。API Key 按地域独立，跨地域调用会鉴权失败。
- **时序**：duplex 协议下未收到 `task-started` 就发送 `continue-task` 会失败；`run-task` 只负责启动与配置，不携带待合成文本（Sambert 除外）。
- **文本长度与分段**：Sambert 必须一次性提交完整文本；需要「边说边合」的实时对话场景请使用 Qwen-Audio-TTS / CosyVoice / Qwen-TTS-Realtime 的流式输入。
- **SSML**：仅一次性输入模式支持，流式输入模式不支持。
- **时间戳**：字级/音素级时间戳需显式开启；C# SDK 中 `EnableSsml`、`WordTimestampEnabled`、`EnableAigcTag`、`EnableMarkdownFilter` 为 `null` 时仍会按 `false` 发送。
- **密钥安全**：移动端不要硬编码长期 API Key，应由服务端签发临时 API Key 下发；API Key 建议通过环境变量 `DASHSCOPE_API_KEY` 注入。
- **音频落盘**：流式回调得到的音频分片需按顺序追加写入同一文件；PCM 需自行按采样率/位深播放，编码格式（mp3/wav/opus）可直接播放或解码。
- **用量统计**：Ruby 等 SDK 在合成完成后可读取 `usage` / `usage_text`；Node.js SDK 通过事件获取字级时间戳与用量。

> **注意**：各移动端与 Flutter 示例默认使用 `qwen-audio-3.0-tts-flash`，而 Node.js SDK 默认模型为 `qwen-audio-3.1-tts-flash`。示例模型不代表推荐模型，选型请参照实时语音合成用户指南。

## 来源文档

- [实时语音合成](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-model-apis)
- [Qwen-Audio-TTS客户端事件](../../raw/_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-client-events)
- [Qwen-Audio-TTS服务端事件](../../raw/_short/qwen-audio-tts-server-events-e9137ffe8f4e3d2c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-server-events)
- [WebSocket 接入指南](../../raw/_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-api)
- [Qwen-Audio-TTS AOQ 接入](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api/qwen-audio-tts-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-aoq-access)
- [SDK 参考](../../raw/_short/qwen-audio-tts-websocket-sdk-24e813da7063b567.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-python-74a72caa32997dec.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-python)
- [Qwen-Audio-TTS Node.js SDK](../../raw/_short/qwen-audio-tts-nodejs-sdk-e49b9390f1cc4802.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-nodejs-sdk)
- [Qwen-Audio-TTS C# SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-csharp-4b86003f8b25dbbd.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-csharp)
- [Qwen-Audio-TTS](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-api)
- [Qwen-Audio-TTS Ruby SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ruby-eaed62e195a747d3.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ruby)
- [Qwen-Audio-TTS iOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-ios-20133baf35bd9806.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-ios)
- [Qwen-Audio-TTS Android SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-android-deab75c7b0d9709a.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-android)
- [Qwen-Audio-TTS HarmonyOS SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-harmonyos-3937eb409e9f327d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-harmonyos)
- [Qwen-Audio-TTS Flutter SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-flutter-44fc29e41055a783.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-flutter)
- [CosyVoice](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/cosyvoice-large-model-for-speech-synthesis.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-large-model-for-speech-synthesis)
- [CosyVoice客户端事件](../../raw/_short/cosyvoice-client-events-480a8821d2d60e18.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-client-events)
- [CosyVoice服务端事件](../../raw/_short/cosyvoice-server-events-81793da4414e2646.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-server-events)
- [WebSocket 接入指南](../../raw/_short/cosyvoice-websocket-api-5929268331632771.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-api)
- [CosyVoice AOQ 接入](../../raw/_short/cosyvoice-aoq-access-c0e8e4035486f433.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-aoq-access)
- [SDK 参考](../../raw/_short/cosyvoice-websocket-sdk-69fd9f290b78f6ab.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-websocket-sdk-java-ec88c8d98488df37.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-websocket-sdk-java-a4920147be4869ef.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-java)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-websocket-sdk-python-47e109e34183e539.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-python)
- [CosyVoice Ruby SDK](../../raw/_short/cosyvoice-websocket-sdk-ruby-9f29de15d4e9afe5.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ruby)
- [CosyVoice Android SDK](../../raw/_short/cosyvoice-websocket-sdk-android-a3c227256eefa5f2.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-android)
- [CosyVoice C# SDK](../../raw/_short/cosyvoice-websocket-sdk-csharp-c2c2b009e6d5a87f.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-csharp)
- [CosyVoice Flutter SDK](../../raw/_short/cosyvoice-websocket-sdk-flutter-14e4f441e1c1f2d6.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-flutter)
- [CosyVoice iOS SDK](../../raw/_short/cosyvoice-websocket-sdk-ios-906cc4f70118010a.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-ios)
- [CosyVoice HarmonyOS SDK](../../raw/_short/cosyvoice-websocket-sdk-harmonyos-340ad797fa66e3f1.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-websocket-sdk-harmonyos)
- [其他模型](../../raw/model-api-reference/realtime-api-directory/realtime-tts-model-apis/realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-tts-other-models)
- [客户端事件](../../raw/_short/qwen-tts-realtime-client-events-3c4f9162971ee712.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-client-events)
- [服务端事件](../../raw/_short/qwen-tts-realtime-server-events-a0bed3a00638ceea.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-server-events)
- [WebSocket 接入指南](../../raw/_short/interactive-process-of-qwen-tts-realtime-synthes-4a35095f0ac8788f.md) · [官网](https://help.aliyun.com/zh/model-studio/interactive-process-of-qwen-tts-realtime-synthesis)
- [SDK 参考](../../raw/_short/qwen-tts-realtime-websocket-sdk-ecc39c1158de3168.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-websocket-sdk)
- [Qwen-TTS-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-tts-realtime-3dc71548ffc651f8.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-tts-realtime)
- [Qwen-TTS-Realtime Java SDK](../../raw/_short/qwen-tts-realtime-java-sdk-9494aeb08ebf2190.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk)
- [Sambert](../../raw/_short/sambert-speech-synthesis-32c5c56b36543707.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-speech-synthesis)
- [Qwen-TTS-Realtime](../../raw/_short/qwen-tts-realtime-api-reference-d4cd30fb5f0577aa.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-api-reference)
- [WebSocket 接入指南](../../raw/_short/sambert-websocket-api-dee43b9c55be6f2c.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-api)
- [SDK 参考](../../raw/_short/sambert-websocket-sdk-b2558e4acf6f703e.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-websocket-sdk)
- [Sambert服务端事件](../../raw/_short/sambert-server-events-f5ea1a6346a23743.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-server-events)
- [Sambert Python SDK](../../raw/_short/realtime-websocket-python-sdk-sambert-74c648d694dcfd04.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-sambert)
- [Sambert客户端事件](../../raw/_short/sambert-client-events-5cb2642604d71e01.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-client-events)
- [Sambert C# SDK 接入](../../raw/_short/sambert-csharp-sdk-3727135a614c5624.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-csharp-sdk)
- [Sambert Java SDK](../../raw/_short/sambert-java-sdk-79ed7a3fed2f3f90.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-java-sdk)
- [Sambert Android SDK](../../raw/_short/sambert-android-sdk-8827dfd4fba2386d.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-android-sdk)
- [Sambert iOS SDK](../../raw/_short/sambert-ios-sdk-3a58fd71fde42af6.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ios-sdk)
- [Sambert Ruby SDK](../../raw/_short/sambert-ruby-sdk-159a1bb3affdaf99.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-ruby-sdk)
- [Sambert Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-sambert-d02804b097bac96d.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-sambert)
- [Sambert HarmonyOS SDK](../../raw/_short/sambert-harmonyos-sdk-6ffde1be395ffb11.md) · [官网](https://help.aliyun.com/zh/model-studio/sambert-harmonyos-sdk)



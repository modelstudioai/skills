# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 是百炼平台的实时语音/音视频翻译模型系列，可实时输出目标语种译文，部分目标语种还支持输出译音，并可结合画面辅助理解。该系列支持 WebSocket、WebRTC、AOQ（AI over QUIC）三种接入协议，事件协议以 WebSocket 定义为基准，WebRTC/AOQ 通过各自的数据通道收发同样的模型事件。本页汇总模型清单、关键会话参数、各协议与 SDK 的调用方式，以及版本差异和常见坑点，完整目录见 [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md)。

## 支持的模型与协议

### 模型清单

| 模型 ID | 说明 |
| --- | --- |
| `qwen3.8-livetranslate-flash-realtime` | 支持音频 + 图片输入；ASR 始终开启且不可关闭（识别结果免费） |
| `qwen3.5-livetranslate-flash-realtime` | 仅音频输入；ASR 可关闭；配置字段与 3.8 不同 |
| `qwen3.5-livetranslate-flash-realtime-2026-05-19` | 快照版，当前能力与 `qwen3.5-livetranslate-flash-realtime` 相同 |

> **注意**：3.8 与 3.5 的会话字段和事件名**不兼容**（如 `output_modalities` vs `modalities`、`.delta` vs `.text`），切换模型时必须同步改造客户端，详见下文对照表。型号与协议选型见 [实时音视频翻译（概述）](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)。

### 协议选型

| 协议 | 媒体传输 | 事件传输 | 适用场景 |
| --- | --- | --- | --- |
| WebSocket | `input_audio_buffer.append` / `input_image_buffer.append` 事件 | 同一连接 | 服务端集成、浏览器（需服务端保管 API Key） |
| WebRTC | 音频轨道（上行原声、下行译音） | DataChannel | 浏览器原生 API，低延迟；百炼不提供专用 WebRTC SDK |
| AOQ | SDK 分轨传输，SDK 负责采集/编解码/播放 | Data 轨 | Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux |

三种协议均可用于 Token Plan（此时接入域名中的 `WorkspaceId` 固定为 `token-plan`）。WebRTC 与 AOQ 的画面输入能力取决于型号与场景。

## 接入地址与鉴权

- 北京：`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- API Key 必须与地域、业务空间匹配；**长期 API Key 只保存在服务端**，客户端使用临时 API Key。

| 协议 | 端点 | 鉴权方式 |
| --- | --- | --- |
| WebSocket | `wss://{Host}/api-ws/v1/realtime?model=<模型ID>` | 握手头 `Authorization: Bearer <API_KEY>` |
| WebRTC | `POST https://{Host}/api/v1/webrtc/realtime?model=<模型ID>` | 头 `Authorization` + `Content-Type: application/sdp`，请求体为 Offer SDP，响应体为 Answer SDP |
| AOQ | `POST https://{Host}/api/v1/webrtc/realtime?model=<模型ID>` | 头 `Authorization`、`Content-Type: application/json`、`x-dashscope-rtc-transport: moq` |

WebSocket 可选头：`user-agent`、`X-DashScope-WorkSpace`、`X-DashScope-DataInspection`（按模型要求使用）。

AOQ 由业务 AppServer 申请建连凭证，响应中的 `sid`、`aoqTokenForClient`、`clientRelayEndpoints`（`endpoint`/`port`/`route_index`）、`clientRelayCertFingerprint`、`extraInfo.workspaceIdHash` 传给 Client SDK；请求体可选 `clientIp`（客户端真实公网 IP，用于分配最佳 Relay 接入点），`tokenExpiresInSecs` 设置后响应才返回 `sidExpiresInSecs`。完整流程见 [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md)。

> **注意**：WebRTC 在 SDP 交换时完成鉴权，**不需要**先申请 AOQ Token；示例中的 `/api/realtime/sdp` 是业务自建接口，不是百炼提供的 URL。

## 关键会话参数

连接建立后收到 `session.created`，先发送 `session.update`，收到 `session.updated` 后再发送输入。以下为 3.8 的示例（详见 [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)）：

```json
{
  "type": "session.update",
  "session": {
    "input_modalities": ["audio", "video"],
    "output_modalities": ["text", "audio"],
    "audio": {
      "input": {
        "turn_detection": { "type": "speaker_detection", "threshold": 0.5 }
      },
      "output": { "voice": "default" }
    },
    "enable_voice_clone": true,
    "voice_clone_options": { "frequency": "once" },
    "translation": {
      "language": "en",
      "corpus": { "phrases": { "人工智能": "Artificial Intelligence" } }
    }
  }
}
```

### 3.8 与 3.5 字段对照

| 能力 | 3.8 | 3.5 |
| --- | --- | --- |
| 输入模态 | `input_modalities`：`["audio"]`（默认）/ `["audio","video"]` | 不支持图片输入 |
| 输出模态 | `output_modalities`：`["text"]` / `["text","audio"]`（默认） | 顶层 `modalities`，取值同上 |
| 音色 | `audio.output.voice`（也兼容顶层 `voice`） | 顶层 `voice` |
| 输入格式/采样率 | `audio.input.format.type`（`pcm` 默认 / `opus`）、`sample_rate`（默认 16000） | `input_audio_format`、`sample_rate`（8000 / 16000） |
| 输出格式 | `audio.output.format`：`pcm` / 24000 Hz | `output_audio_format`：仅 `pcm` |
| 断句 | `audio.input.turn_detection.type`：`speaker_detection`（默认，实时说话人分离）/ `server_vad`；`speaker_detection` 的 `threshold` 固定 `0.5` | 顶层 `turn_detection`：`server_vad`（`threshold` 默认 0.2，范围 [-1.0,1.0]；`silence_duration_ms` 默认 1000，范围 [200,6000]）；设为 `null` 进入 Manual 模式，需手动 `input_audio_buffer.commit` |
| ASR | 始终开启，不可关闭，识别结果免费 | `input_audio_transcription.model`：`qwen3-asr-flash-realtime`（默认）/ `null`（关闭） |
| 源语种 | 自动识别 | `input_audio_transcription.language`，省略则自动识别 |
| 原文增量事件 | `conversation.item.input_audio_transcription.delta` | `conversation.item.input_audio_transcription.text` |
| 译文增量（纯文本） | `response.text.delta` | `response.text.text` |
| 译文增量（文本+音频） | `response.audio_transcript.delta` | `response.audio_transcript.text` |
| 同语种跳过 | **不支持** `same_language_skip_options` | 支持 `skip_text` / `skip_audio`，仅目标语种为 `zh`/`en` 时生效 |

公共翻译参数：`translation.language`（目标语种，默认 `en`）、`translation.corpus.phrases`（热词映射，key 为源语言词、value 为目标语言译文）。

> **注意**：默认音色在文档中表述不一致——参数说明称 3.8/3.5 默认均为 `Tina`，但 [服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) 的 3.5 `session.created` 示例返回 `Cherry`。建议显式指定 `voice`，不要依赖默认值。

## 音色与声音复刻

在 `session.update` 中通过 `enable_voice_clone`（默认 `false`）、`voice_clone_options.frequency` 与 `voice` 组合配置：

| 方式 | `frequency` | `voice` | 说明 |
| --- | --- | --- | --- |
| 实时复刻一次 | `once` | `default` | 会话开始时提取一次输入音色并复用，适合单人演讲 |
| 持续实时复刻 | `always` | `default` | 每次输出前提取，音色跟随输入变化，适合多人对话 |
| 使用预建音色 | `never` | 预建音色 ID | 使用事先创建的固定音色 |

约束：
- `frequency` 为 `once`/`always` 时 `voice` **必须**为 `default`；为 `never` 时必须为预建音色 ID，设为系统预设音色会返回错误。
- 预建音色创建时的 `target_model` 必须与翻译会话使用的模型一致。
- 实时复刻不额外收取复刻费用，预建音色创建另行计费；模型调用按 Token 用量计费。

配置示例与预建音色 API 入口见 [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md)。

## 使用方式

### 通用会话时序

1. 建立连接（WebSocket 握手 / SDP 交换 / AOQ 建连）。
2. 收到 `session.created` → 发送 `session.update` → 等待 `session.updated`。
3. 发送音频（`input_audio_buffer.append`）；3.8 开启 `video` 后可发送图片帧。WebRTC/AOQ 在配置确认后再挂载上行媒体轨道。
4. 消费服务端事件：原文识别、译文增量/定稿、`response.audio.delta`（Base64 PCM，24 kHz 播放）、`error`。
5. 输入结束发送 `session.finish`，**保持连接**继续接收剩余结果，收到 `session.finished` 且本地译音播放完毕后再关闭连接。

> **注意**：实时翻译使用本模型的翻译配置与事件，**不要套用 Omni 的 `response.create` 对话流程**；连接建立成功仅代表传输通道就绪，不代表模型初始化完成或业务请求完成。

### WebSocket 裸协议

浏览器原生支持 WebSocket，但鉴权头需由服务端代理或使用临时 API Key。输入 PCM 默认 16 kHz、16 bit、单声道；译音按 24 kHz 播放。握手失败时依次核对域名、地域、业务空间、API Key、模型名与开通状态；连接后按 `error` 事件定位问题并保留 `event_id`。详见 [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。

### WebRTC

浏览器创建 `RTCPeerConnection`，添加音频 transceiver 与 DataChannel（示例名 `oai-events`），先不挂载上行轨道；由 AppServer 转发 Offer/Answer SDP；连接与事件通道就绪并完成 `session.update` 后再挂载麦克风轨道。需处理安全上下文、麦克风权限与浏览器自动播放限制（示例保留 `audio.controls` 供手动播放）。完整浏览器示例见 [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md)。

### SDK

| SDK | 最低版本/环境 | 入口 API |
| --- | --- | --- |
| Python | DashScope ≥ 2.0.1 | `client.audio.realtime.connect(...)`，`session.update_session()`、`append_audio()`、迭代 `session.events()`、`end_session()` |
| Java | DashScope ≥ 2.22.5 | `OmniRealtimeParam` + `OmniRealtimeCallback` + `OmniRealtimeConversation`；需设置 `Constants.baseHttpApiUrl` 与 `url` |
| C# | .NET 10（随包示例） | `DashScope.Qwen.QwenLiveTranslator` + `QwenLiveTranslateOptions`；`AppendAudioAsync` / `AppendImageAsync` / `FinishAsync` / `SendRawEventAsync` |
| Ruby | 见 Ruby SDK 安装说明 | `DashScope::Qwen::Translator`，`connect` → `pump` 等待 `session.updated` → `append_audio` → `finish` |
| Flutter | Dart ≥ 3.4 且 < 4.0 | `NativeNui()`：`nuiInitialize` → `dialogSetParams` → `dialogStart` → `sendAudio` → `dialogStop` → `nuiRelease`；事件读 `eventStream`，音频读 `ttsAudioStream` |

Python 示例（麦克风实时翻译，节选）：

```python
client = dashscope.Client(api_key=os.environ["DASHSCOPE_API_KEY"],
                          workspace="{WorkspaceId}", region="cn-beijing")
with client.audio.realtime.connect(model="qwen3.5-livetranslate-flash-realtime") as session:
    session.update_session(
        output_modalities=["text", "audio"],
        input_audio_transcription_model="qwen3-asr-flash-realtime",
        voice="Tina",
        translation_params={"language": "en",
                            "corpus": {"phrases": {"人工智能": "Artificial Intelligence"}}},
    )
    # 接收线程迭代 session.events()，主线程 session.append_audio(mic.read(1600))
```

C# 关键选项：`Model`（默认 `qwen3.5-livetranslate-flash-realtime`）、`Modalities`、`Voice`、`EnableVoiceClone` / `VoiceCloneFrequency`、`SampleRate`、`InputAudioFormat`、`TranscriptionModel`、`SourceLanguage` / `TargetLanguage`、`CorpusPhrases`、`VadThreshold` / `VadSilenceMs`、`ConnectTimeout` / `StartTimeout` / `StopTimeout` / `FinishMode`。SDK 未封装的字段用 `SendRawEventAsync` 发送原始客户端事件。参见 [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md)。

Flutter 使用 NUI 风格参数：连接 JSON 含 `url`（带 `model` 查询参数）、`device_id`、`service_mode`；任务 JSON 的 `nls_config` 含 `sample_rate`、`sr_format`、`modalities`、`source_language`、`translation`（JSON 字符串）、`turn_detection`（JSON 字符串）。事件名为 `EVENT_ASR_PARTIAL_RESULT`、`EVENT_RESULT_TRANSLATED`、`EVENT_RESULT_TRANSLATED_END`、`EVENT_TRANSCRIBER_COMPLETE`、`EVENT_ASR_ERROR`，与 WebSocket 原生事件名不同。

> **注意**：SDK 封装层的参数名与裸协议字段不完全一致（例如 Python SDK 对 3.5 模型仍使用 `output_modalities` 形参，Flutter 使用 `nls_config` + 字符串化 JSON）。以 SDK 文档为准构造调用，以客户端/服务端事件参考为准解析事件。

## 限制与注意事项

- **域名迁移**：推荐从 `wss://dashscope.aliyuncs.com` / `wss://dashscope-intl.aliyuncs.com` 迁移到业务空间专属域名 `{WorkspaceId}.<region>.maas.aliyuncs.com`；旧域名仍可用。
  > **注意**：[C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) 的 `Url` 默认值仍为旧域名 `wss://dashscope.aliyuncs.com/api-ws/v1/realtime`，使用专属域名时需显式传入完整 `Url`（此时不要仅依赖 `WorkspaceId` 选项）。
- **SDK 清单不一致**：
  > **注意**：[WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) 页内两处 SDK 列表分别只列出 Python/Java 与 Python/Java/C#，而 [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) 目录还包含 Ruby 与 Flutter。以目录页为准。
- **参数适用范围**：`same_language_skip_options`（对应 C# 的 `SkipSameLanguageText` / `SkipSameLanguageAudio`）在 3.8 上不支持；`input_audio_transcription`、`input_audio_format`、`output_audio_format`、顶层 `turn_detection` 仅适用于 3.5。跨版本复用配置会触发 `invalid_value` 类错误（`error.param` 会指出具体字段，如 `session.modalities`）。
- **VAD 阈值语义不同**：3.8 `speaker_detection` 的 `threshold` 固定为 `0.5`（用于过滤静音/非人声）；3.5 `server_vad` 的 `threshold` 可调，默认 0.2。C# 的 `VadThreshold` 默认 0.5 且标注范围 [-1.0,1.0]，需按所选型号核对。
- **Manual 模式**：仅 3.5 可通过 `turn_detection: null` 关闭服务端 VAD，此时必须自行发送 `input_audio_buffer.commit`。
- **音频规格**：输入默认 16 kHz 单声道 16 bit 裸 PCM（WAV 需先剥离头部）；译音统一 24 kHz PCM。按实时节奏分帧发送（如 20 ms/640 字节），文件回放场景可在末尾补约 1 秒静音以触发收尾。
- **收尾与丢数据**：提前 `abort`/直接关闭连接会丢失未返回的译文和未播放的译音；正常路径为 `session.finish` → `session.finished` → 播放完成 → 关闭。
- **移动端**：iOS 上需先启动麦克风再启动播放器（若播放器已启动需重启），否则回复语音可能无声；麦克风权限需按平台申请。
- **计费**：3.8 的源语音识别结果免费；实时音色复刻不额外收费，预建音色创建单独计费；模型调用按 Token 用量计费。

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)



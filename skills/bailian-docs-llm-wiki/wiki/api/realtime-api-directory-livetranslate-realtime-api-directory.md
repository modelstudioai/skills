# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 是百炼平台的实时语音/音视频翻译模型系列，支持将输入语音实时翻译为目标语言的文本和音频，并可结合画面辅助理解。该系列提供 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入协议，覆盖服务端到移动端的全场景需求。本文汇总模型能力、关键参数、接入方式及注意事项，帮助开发者快速完成集成。

---

## 支持的模型

| 模型 ID | 说明 |
| --- | --- |
| `qwen3.8-livetranslate-flash-realtime` | 最新版本，支持音频+图片输入，ASR 始终开启且免费 |
| `qwen3.5-livetranslate-flash-realtime` | 稳定版本，配置和事件字段与 3.8 不同 |
| `qwen3.5-livetranslate-flash-realtime-2026-05-19` | 快照版，当前能力与 3.5 主线相同 |

> **注意**：3.8 与 3.5 的会话配置结构和事件字段存在显著差异（如输出模态字段名、音色设置位置、增量事件命名等），切换模型时务必按所选型号查阅对应的[客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)和[服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md)参考。

### 核心功能

- **实时语音翻译**：输入语音流式翻译为目标语种文本，部分目标语种支持译音输出
- **画面辅助理解**：3.8 支持同时发送图片帧，模型结合视觉信息提升翻译准确性
- **声音复刻**：实时提取说话人音色用于译音输出，或使用预建固定音色
- **热词配置**：通过 `translation.corpus.phrases` 指定专业术语映射，提升特定词汇翻译准确性
- **源语言自动识别**：省略源语种设置时模型自动检测

---

## 接入协议选型

详细协议对比参见 [实时音视频翻译概述](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)。

| 协议 | 适用场景 | 媒体传输 | 事件传输 | SDK 支持 |
| --- | --- | --- | --- | --- |
| **WebSocket** | 服务端集成、浏览器端 | 音频事件（Base64 PCM） | 同一连接 JSON 消息 | Python / Java / C# / Ruby / Flutter |
| **WebRTC** | 浏览器低延迟场景 | 媒体轨道 | DataChannel | 无专用 SDK，使用浏览器原生 API |
| **AOQ** | 移动端、桌面端 | SDK 分轨传输 | Data 轨 | Android / iOS / HarmonyOS / Windows / macOS / Electron / Linux |

三种协议均可用于 Token Plan。

---

## 关键参数

### 会话配置（session.update）

以下为 `qwen3.8-livetranslate-flash-realtime` 的核心参数，完整字段见[客户端事件参考](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)。

| 参数路径 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `input_modalities` | array | `["audio"]` | 输入模态，可设为 `["audio", "video"]` 开启图片输入 |
| `output_modalities` | array | `["text", "audio"]` | 输出模态，仅需译文时设为 `["text"]` |
| `audio.input.format.type` | string | `pcm` | 输入格式，可选 `pcm` / `opus` |
| `audio.input.format.sample_rate` | int | `16000` | 输入采样率（Hz） |
| `audio.input.turn_detection.type` | string | `speaker_detection` | 断句方式：`speaker_detection`（说话人分离）或 `server_vad` |
| `audio.output.voice` | string | `Tina` | 译音音色；启用实时复刻时设为 `default` |
| `enable_voice_clone` | bool | `false` | 是否启用声音复刻 |
| `voice_clone_options.frequency` | string | — | `once`（单次提取）/ `always`（逐句提取）/ `never`（使用预建音色） |
| `translation.language` | string | `en` | 目标语种 |
| `translation.corpus.phrases` | object | — | 热词映射表，key 为源词，value 为目标译词 |

> **注意**：`qwen3.5-livetranslate-flash-realtime` 使用 `modalities`（非 `output_modalities`）、顶层 `session.voice`（非嵌套在 `audio.output` 中）、`input_audio_transcription.language` 指定源语种。3.5 的 VAD 类型为 `server_vad`，阈值默认 `0.2`；3.8 的 `speaker_detection` 阈值固定为 `0.5`。

### 音频格式要求

- **输入**：PCM 16 kHz、单声道、16 bit 小端（默认），也支持 Opus
- **输出译音**：PCM 24 kHz、单声道、16 bit 小端
- 3.5 额外支持 8000 Hz 输入采样率

### 声音复刻配置

详见 [音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md)。

| 方式 | `frequency` | `voice` | 适用场景 |
| --- | --- | --- | --- |
| 实时复刻一次 | `once` | `default` | 单人演讲，会话开始时提取一次音色 |
| 持续实时复刻 | `always` | `default` | 多人对话，音色跟随输入动态变化 |
| 使用预建音色 | `never` | 预建音色 ID | 固定品牌音色，需提前通过声音复刻 API 创建 |

实时复刻不额外收费；预建音色另行计费。预建音色的 `target_model` 须与会话使用的模型一致。

---

## 使用方式

### WebSocket 接入

连接地址（以北京为例）：

```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-livetranslate-flash-realtime
```

握手请求头设置 `Authorization: Bearer <API_KEY>`。基本流程：

1. 建立 WebSocket 连接，收到 `session.created`
2. 发送 `session.update` 配置会话参数
3. 收到 `session.updated` 确认后，通过 `input_audio_buffer.append` 发送音频
4. 处理服务端返回的翻译结果事件
5. 输入结束后发送 `session.finish`，等待 `session.finished` 后关闭连接

完整接入说明见 [WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。

### WebRTC 接入

通过业务 AppServer 转发 SDP 完成鉴权，音频走媒体轨道，事件走 DataChannel。AppServer 向以下地址 POST Offer SDP：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=qwen3.8-livetranslate-flash-realtime
```

请求头：`Authorization: Bearer <API_KEY>`、`Content-Type: application/sdp`。成功返回 Answer SDP。

连接建立后仍需完成 `session.update` → `session.updated` 流程，确认后再挂载上行媒体轨道。详见 [WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md)。

### AOQ 接入

由 AppServer 请求连接凭证（同一 URL，增加请求头 `x-dashscope-rtc-transport: moq`），获取 `aoqTokenForClient`、Relay 接入点等信息后传给 Client SDK。SDK 负责媒体采集、编解码和播放，应用通过 Data 轨收发模型事件。详见 [AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md)。

### SDK 快速参考

| 语言 | 最低版本要求 | 入口类/方法 |
| --- | --- | --- |
| Python | DashScope ≥ 2.0.1 | `client.audio.realtime.connect(model=...)` |
| Java | DashScope ≥ 2.22.5 | `OmniRealtimeConversation(param, callback)` |
| C# | .NET 10 | `QwenLiveTranslator(options)` |
| Ruby | — | `DashScope::Qwen::Translator.new(...)` |
| Flutter | Dart ≥ 3.4 | `NativeNui()` → `nuiInitialize` → `dialogStart` |

Python 示例核心片段：

```python
client = dashscope.Client(api_key=os.environ["DASHSCOPE_API_KEY"], workspace="{WorkspaceId}", region="cn-beijing")

with client.audio.realtime.connect(model="qwen3.5-livetranslate-flash-realtime") as session:
    session.update_session(
        output_modalities=["text", "audio"],
        voice="Tina",
        translation_params={"language": "en"},
    )
    # 接收线程迭代 session.events()
    # 主线程循环调用 session.append_audio(pcm_data)
    # 结束时调用 session.end_session()
```

---

## 限制和注意事项

### 安全要求

- **长期 API Key 禁止放入前端**：浏览器和移动端必须通过业务 AppServer 中转鉴权，或使用临时 API Key
- 新加坡地域域名：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

### 协议与生命周期

- 连接建立 ≠ 业务就绪：必须等到 `session.updated` 确认后才能发送输入数据
- 结束流程：发送 `session.finish` → 继续接收剩余结果 → 收到 `session.finished` → 完成本地译音播放 → 关闭连接。提前断开可能丢失未返回的翻译结果
- 实时翻译使用本模型专用的翻译事件，**不要套用 Omni 的 `response.create` 对话流程**

### 模型差异要点

| 差异项 | 3.8 | 3.5 |
| --- | --- | --- |
| 输出模态字段 | `output_modalities` | `modalities` |
| 音色设置位置 | `audio.output.voice` | 顶层 `session.voice` |
| 原文识别增量事件 | `conversation.item.input_audio_transcription.delta` | `conversation.item.input_audio_transcription.text` |
| 译文增量事件（纯文本） | `response.text.delta` | `response.text.text` |
| 译文增量事件（含音频） | `response.audio_transcript.delta` | `response.audio_transcript.text` |
| ASR 控制 | 始终开启，不可关闭 | 可通过 `input_audio_transcription.model` 设为 `null` 关闭 |
| `same_language_skip_options` | 不支持 | 支持（仅目标语种为 zh/en 时生效） |

### 其他限制

- 图片输入仅在 `input_modalities` 包含 `video` 时生效（3.8 WebSocket）
- WebRTC 和 AOQ 的画面输入取决于所用型号和场景
- 浏览器采集音频需安全上下文（HTTPS），并处理自动播放限制
- 错误处理：握手失败核对域名/地域/API Key/模型开通状态；连接后根据 `error` 事件的 `code` 和 `param` 定位问题

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)



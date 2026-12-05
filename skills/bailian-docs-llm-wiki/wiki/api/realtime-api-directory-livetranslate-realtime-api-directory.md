# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 是百炼平台的实时音视频翻译模型系列，支持将输入语音实时翻译为目标语种的文本和音频，并可结合画面辅助理解。该系列提供 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入协议，覆盖服务端与多端客户端场景。本页汇总模型选型、关键参数、接入方式及注意事项，帮助开发者快速集成。

## 支持的模型

当前系列包含以下模型：

| 模型 ID | 说明 |
|---|---|
| `qwen3.8-livetranslate-flash-realtime` | 最新版本，支持音频+图片输入，ASR 始终开启且免费 |
| `qwen3.5-livetranslate-flash-realtime` | 稳定版本，配置和事件字段与 3.8 不同 |
| `qwen3.5-livetranslate-flash-realtime-2026-05-19` | 3.5 的快照版，当前能力与滚动版相同 |

> **注意**：3.8 与 3.5 的会话配置字段和事件名称存在显著差异（如输出模态字段名、译文增量事件名等），切换模型时务必按所选型号查阅 [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) 和 [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md)。

### 3.8 与 3.5 主要差异速查

| 维度 | qwen3.8 | qwen3.5 |
|---|---|---|
| 输出模态字段 | `session.output_modalities` | `session.modalities` |
| 音色设置位置 | `session.audio.output.voice` | `session.voice` |
| 原文识别增量事件 | `conversation.item.input_audio_transcription.delta` | `conversation.item.input_audio_transcription.text` |
| 纯文本译文增量 | `response.text.delta` | `response.text.text` |
| 含音频译文增量 | `response.audio_transcript.delta` | `response.audio_transcript.text` |
| ASR 控制 | 始终开启，不可关闭 | 可通过 `input_audio_transcription.model` 设为 `null` 关闭 |
| 同语种跳过 | 不支持 `same_language_skip_options` | 支持（目标语种为 zh/en 时） |

## 接入协议选型

根据 [实时音视频翻译概述](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md)，三种协议的适用场景如下：

- **WebSocket**：通过音频事件发送语音，可添加图像辅助翻译。浏览器原生支持，适合 Web 和服务端场景。提供 Python、Java、C#、Ruby、Flutter SDK。
- **WebRTC**：通过媒体轨道传输音频，DataChannel 收发模型事件。适合浏览器端低延迟场景，百炼不提供专用 WebRTC SDK，使用浏览器原生 API。
- **AOQ（AI over QUIC）**：Client SDK 分轨传输媒体和事件，支持 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。适合对延迟和弱网有更高要求的移动端/桌面端场景。

三种协议均可用于 Token Plan。

## 关键参数

### 连接地址与鉴权

所有协议均需使用业务空间专属域名：

- 北京：`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
- 新加坡：`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

WebSocket 地址示例：
```
wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=qwen3.8-livetranslate-flash-realtime
```

鉴权方式：请求头 `Authorization: Bearer <API_KEY>`。**长期 API Key 必须保存在服务端**，移动端和浏览器应使用临时 API Key。

### 会话配置核心字段（以 3.8 为例）

通过 `session.update` 事件配置会话，收到 `session.updated` 确认后再发送输入。

```json
{
  "type": "session.update",
  "session": {
    "input_modalities": ["audio", "video"],
    "output_modalities": ["text", "audio"],
    "audio": {
      "input": {
        "format": { "type": "pcm", "sample_rate": 16000 },
        "turn_detection": { "type": "speaker_detection", "threshold": 0.5 }
      },
      "output": { "voice": "Tina" }
    },
    "translation": {
      "language": "en",
      "corpus": {
        "phrases": { "人工智能": "Artificial Intelligence" }
      }
    }
  }
}
```

关键参数说明：

| 参数 | 说明 |
|---|---|
| `input_modalities` | `["audio"]`（默认）或 `["audio", "video"]`（含图片输入） |
| `output_modalities` | `["text"]` 仅文本，`["text", "audio"]` 文本+音频（默认） |
| `audio.input.format.type` | `pcm`（默认）或 `opus` |
| `audio.input.format.sample_rate` | 输入采样率，默认 16000 Hz |
| `audio.input.turn_detection.type` | `speaker_detection`（默认，说话人分离）或 `server_vad` |
| `audio.output.voice` | 译音音色，默认 `Tina`；启用声音复刻时设为 `default` |
| `translation.language` | 目标语种，默认 `en` |
| `translation.corpus.phrases` | 热词映射表，提升特定词汇翻译准确性 |

输出音频格式固定为 PCM 24 kHz。

### 声音复刻

根据 [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md)，通过 `enable_voice_clone` 和 `voice_clone_options.frequency` 控制：

| frequency | voice 取值 | 场景 |
|---|---|---|
| `once` | `default` | 会话开始时提取一次输入音色，适合单人演讲 |
| `always` | `default` | 每次输出前实时提取音色，适合多人对话 |
| `never` | 预建音色 ID | 使用事先通过声音复刻 API 创建的固定音色 |

实时复刻不额外收费；预建音色另行计费。预建音色的 `target_model` 须与会话模型一致。

## 使用方式

### WebSocket 接入流程

参考 [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)：

1. 建立 WebSocket 连接，收到 `session.created`
2. 发送 `session.update` 配置会话，等待 `session.updated`
3. 通过 `input_audio_buffer.append` 持续发送音频（Base64 编码的 PCM）
4. 处理服务端返回的识别结果、译文增量和译音数据
5. 输入结束后发送 `session.finish`，保持连接接收剩余结果
6. 收到 `session.finished` 后关闭连接

> **注意**：不要套用 Omni 模型的 `response.create` 对话流程。实时翻译使用专用的翻译配置和事件体系。

### WebRTC 接入流程

1. 业务 AppServer 持有 API Key，负责 SDP 转发
2. 浏览器创建 `RTCPeerConnection`，生成 Offer SDP
3. 通过 AppServer 向百炼 POST SDP，获取 Answer SDP
4. 连接就绪后通过 DataChannel 发送 `session.update`，收到确认后挂载上行音频轨道
5. 结束时发送 `session.finish`，播放完译音后断开

### AOQ 接入流程

1. AppServer 向百炼请求连接凭证（带 `x-dashscope-rtc-transport: moq` 头）
2. 将返回的 `aoqTokenForClient`、`sid`、Relay 端点等传给客户端 SDK
3. SDK 建连后通过 Data 轨发送模型事件，媒体轨自动处理音频采集和播放

### SDK 支持

[WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) 提供以下语言：

| SDK | 最低版本要求 | 备注 |
|---|---|---|
| Python | DashScope ≥ 2.0.1 | 使用 `client.audio.realtime.connect()` |
| Java | DashScope ≥ 2.22.5 | 使用 `OmniRealtimeConversation` |
| C# | .NET 10 | 使用 `QwenLiveTranslator` |
| Ruby | — | 使用 `DashScope::Qwen::Translator` |
| Flutter | Dart ≥ 3.4 | 使用 `NativeNui()` + `aliyun_neonui` 包 |

Python 快速示例（麦克风实时翻译）：

```python
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

with client.audio.realtime.connect(
    model="qwen3.5-livetranslate-flash-realtime",
) as session:
    session.update_session(
        output_modalities=["text", "audio"],
        voice="Tina",
        translation_params={"language": "en"},
    )
    # 在接收线程中迭代 session.events() 处理结果
    # 在主线程中持续调用 session.append_audio(pcm_data)
    # 结束时调用 session.end_session()
```

## 限制和注意事项

1. **输入音频格式**：PCM 16 kHz 单声道 16 bit 小端，或 Opus。输出音频固定 PCM 24 kHz。
2. **图片输入**：仅 `qwen3.8` 在 `input_modalities` 包含 `video` 时支持，通过 `input_image_buffer.append` 发送。
3. **VAD 阈值**：3.8 的 `speaker_detection` 阈值固定为 0.5；3.5 的 `server_vad` 阈值范围 [-1.0, 1.0]，默认 0.2。
4. **静音判定时长**：`silence_duration_ms` 范围 [200, 6000]，默认 1000 ms。
5. **连接 ≠ 就绪**：WebSocket/WebRTC/AOQ 连接建立仅表示传输通道就绪，必须完成 `session.update` → `session.updated` 后才能发送输入。
6. **优雅结束**：发送 `session.finish` 后需保持连接，等待 `session.finished` 并完成本地译音播放后再断开，否则可能丢失未返回的翻译结果。
7. **安全**：长期 API Key 禁止放入浏览器或移动端代码，应使用临时 API Key 或由服务端代理鉴权。
8. **地域与域名**：API Key 须与接入域名同地域。旧域名 `dashscope.aliyuncs.com` 仍可用，但建议迁移至业务空间专属域名以获得更好的性能和稳定性。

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



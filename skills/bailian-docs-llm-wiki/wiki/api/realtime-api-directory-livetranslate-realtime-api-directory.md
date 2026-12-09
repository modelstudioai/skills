# realtime api directory livetranslate realtime api directory

Qwen-LiveTranslate-Realtime 是百炼平台的实时音视频翻译模型系列，可实时翻译语音并结合画面辅助理解，输出目标语种的译文文本，部分语种还支持译音输出。该系列支持 WebSocket、WebRTC 和 AOQ（AI over QUIC）三种接入协议，覆盖浏览器、移动端和桌面端场景。本页汇总模型清单、协议选型、核心配置参数、SDK 列表及关键注意事项，供开发者快速定位所需文档。

---

## 支持的模型

| 模型 ID | 说明 |
| --- | --- |
| `qwen3.8-livetranslate-flash-realtime` | 最新版本，支持音频+图片输入，ASR 始终开启且免费 |
| `qwen3.5-livetranslate-flash-realtime` | 稳定版本，当前能力与快照版一致 |
| `qwen3.5-livetranslate-flash-realtime-2026-05-19` | 3.5 的快照版 |

> **注意**：3.8 与 3.5 的会话配置字段和服务端事件名称存在差异（如输出模态字段名、增量事件后缀等），不可混用。具体差异见下文"关键参数"一节及 [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)。

---

## 接入协议选型

### WebSocket

通过音频事件发送语音，可附加图像辅助翻译。浏览器原生支持 WebSocket，适合服务端集成和 Web 应用。提供 Python、Java、C#、Ruby、Flutter SDK。

- 地址格式：`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型ID>`
- 新加坡地域：`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime?model=<模型ID>`
- 鉴权：握手请求头 `Authorization: Bearer <API_KEY>`

详见 [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md)。

### WebRTC

通过媒体轨道传输音频，DataChannel 收发模型事件和文本。Web 端使用浏览器原生 API，百炼不提供专用 WebRTC SDK。

- SDP 交换地址：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/webrtc/realtime?model=<模型ID>`
- 鉴权在 SDP 交换时完成，无需先获取 AOQ Token
- 浏览器通过业务 AppServer 转发 SDP，长期 API Key 不进入前端

详见 [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md)。

### AOQ（AI over QUIC）

使用 Client SDK 分轨传输媒体和模型事件，SDK 负责采集、编解码、传输和播放。支持 Android、iOS、HarmonyOS、Windows、macOS、Electron、Linux。

- 由业务 AppServer 发起鉴权请求，获取 `aoqTokenForClient`、Relay 接入点等信息后传给客户端 SDK
- 请求头需包含 `x-dashscope-rtc-transport: moq`
- 可选传入 `clientIp` 以获得最佳 Relay 接入点

详见 [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md)。

三种协议均可用于 Token Plan，可用模型和地域以 Token Plan 个人版及团队版说明为准。

---

## 关键参数

### 会话配置（session.update）

连接建立并收到 `session.created` 后，发送 `session.update` 配置会话，收到 `session.updated` 确认后再发送输入。

#### 3.8 与 3.5 的主要字段差异

| 配置项 | qwen3.8 | qwen3.5 |
| --- | --- | --- |
| 输入模态 | `session.input_modalities`：`["audio"]` 或 `["audio","video"]` | 无此字段 |
| 输出模态 | `session.output_modalities`：`["text"]` 或 `["text","audio"]` | `session.modalities`：同值 |
| 音色设置 | `session.audio.output.voice` 或顶层 `session.voice` | 顶层 `session.voice` |
| 输入音频格式 | `session.audio.input.format.type`（`pcm`/`opus`） | `session.input_audio_format`（`pcm`/`opus`） |
| 输入采样率 | `session.audio.input.format.sample_rate`（默认 16000） | `session.sample_rate`（8000/16000） |
| 语音检测 | `session.audio.input.turn_detection`（`speaker_detection`/`server_vad`） | `session.turn_detection`（`server_vad`/`null`） |
| ASR 控制 | 始终开启，不可关闭，识别结果免费 | `session.input_audio_transcription.model` 设为 `null` 可关闭 |
| 源语种指定 | 自动识别 | `session.input_audio_transcription.language` |
| 原文增量事件 | `conversation.item.input_audio_transcription.delta` | `conversation.item.input_audio_transcription.text` |
| 译文增量事件（纯文本） | `response.text.delta` | `response.text.text` |
| 译文增量事件（含音频） | `response.audio_transcript.delta` | `response.audio_transcript.text` |
| 同语种跳过 | 不支持 `same_language_skip_options` | 支持（仅目标语种为 `zh`/`en` 时生效） |

#### 翻译配置

```json
{
  "translation": {
    "language": "en",
    "corpus": {
      "phrases": {
        "人工智能": "Artificial Intelligence",
        "机器学习": "Machine Learning"
      }
    }
  }
}
```

- `language`：目标语种，默认 `en`
- `corpus.phrases`：热词映射表，提升特定词汇翻译准确性

#### 声音复刻

通过 `enable_voice_clone`、`voice_clone_options.frequency` 和 `voice` 三个字段控制：

| 方式 | `frequency` | `voice` | 适用场景 |
| --- | --- | --- | --- |
| 实时复刻一次 | `once` | `default` | 单人演讲 |
| 持续实时复刻 | `always` | `default` | 多人对话 |
| 使用预建音色 | `never` | 预建音色 ID | 固定音色输出 |

- 未启用声音复刻时，默认音色为 `Tina`
- 实时复刻不额外收费；预建音色另行计费
- 预建音色的 `target_model` 须与会话模型一致

详见 [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md)。

### 音频规格

| 方向 | 格式 | 采样率 | 位深 | 声道 |
| --- | --- | --- | --- | --- |
| 输入 | PCM（默认）或 Opus | 16000 Hz（默认），3.5 另支持 8000 | 16 bit | 单声道 |
| 输出（译音） | PCM | 24000 Hz | 16 bit | 单声道 |

---

## 使用方式

### 基本流程

1. **建立连接**：通过所选协议连接到服务端
2. **配置会话**：发送 `session.update`，等待 `session.updated`
3. **发送音频**：通过 `input_audio_buffer.append`（WebSocket）或媒体轨道（WebRTC/AOQ）持续发送音频；3.8 可通过 `input_image_buffer.append` 附加图片
4. **接收结果**：处理服务端事件中的原文识别、译文增量、译音数据
5. **结束会话**：发送 `session.finish`，保持连接接收剩余结果，收到 `session.finished` 后再关闭连接

> **注意**：实时翻译使用本模型的翻译配置和事件流程，不套用 Omni 的 `response.create` 对话流程。连接建立不代表模型已完成初始化，必须等到 `session.updated` 后再发送输入。

### WebSocket SDK 列表

| 语言 | 最低 SDK 版本 | 文档 |
| --- | --- | --- |
| Python | DashScope ≥ 2.0.1 | [Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) |
| Java | DashScope ≥ 2.22.5 | [Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) |
| C# | Bailian.DashScope（.NET 10） | [C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) |
| Ruby | dashscope gem | [Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) |
| Flutter | Dart ≥ 3.4, < 4.0 | [Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) |

### Python 快速示例（核心片段）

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
    # 接收线程迭代 session.events()
    # 发送线程调用 session.append_audio(pcm_bytes)
    # 结束时调用 session.end_session()
```

### C# 快速示例（核心片段）

```csharp
await using var client = new QwenLiveTranslator(new QwenLiveTranslateOptions
{
    Model = "qwen3.8-livetranslate-flash-realtime",
    Voice = "Serena",
    Modalities = ["text", "audio"],
    SourceLanguage = "zh",
    TargetLanguage = "en",
    SampleRate = 16000,
});
await client.ConnectAsync(ct);
// 按 20ms 一帧发送 PCM，末尾补约 1 秒静音
await client.FinishAsync(ct);
```

---

## 限制和注意事项

### 安全

- **长期 API Key 只保存在服务端**，不放入浏览器或移动端应用。移动端应使用临时 API Key。
- WebRTC 和 AOQ 的鉴权均由业务 AppServer 代理完成。

### 域名迁移

> **注意**：百炼推荐使用业务空间专属域名（`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），旧域名（`dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com`）仍可使用但建议迁移。C# SDK 默认 URL 仍指向旧域名，使用时需显式设置 `Url` 为新域名。

### 协议差异

- WebRTC 的画面输入取决于所用型号和场景，并非所有型号都支持视频轨道。
- AOQ 的 `sidExpiresInSecs` 仅在请求中设置了 `tokenExpiresInSecs` 时才返回。
- Flutter SDK 包内示例仅提供 `qwen3.5-livetranslate-flash-realtime`，使用 3.8 需自行调整参数。

### 会话收尾

- 输入结束后发送 `session.finish`，**不要立即关闭连接**——需等待 `session.finished` 并播放完剩余译音后再断开。
- 提前断开会丢失尚未返回的翻译结果或未播放的译音。

### 错误处理

- 握手失败：核对域名、地域、业务空间、API Key、模型名称及开通状态。
- 连接建立后：根据 `error` 事件中的 `code`、`message`、`param` 定位问题。
- 保留 `event_id` 便于排查，不以无响应判定协议不支持。

## 来源文档

- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-api-directory)
- [实时音视频翻译](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-api.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-api)
- [Qwen-LiveTranslate-Realtime WebSocket 接入](../../raw/_short/livetranslate-realtime-websocket-access-c83c6ed44456849c.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-websocket-access)
- [Qwen-LiveTranslate-Realtime WebRTC 接入](../../raw/_short/livetranslate-realtime-webrtc-access-ddb4e390439cd632.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-webrtc-access)
- [Qwen-LiveTranslate-Realtime AOQ 接入](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/livetranslate-realtime-aoq-access.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-aoq-access)
- [Qwen-LiveTranslate-Realtime 客户端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-client-events)
- [Qwen-LiveTranslate-Realtime 服务端事件](../../raw/model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md) · [官网](https://help.aliyun.com/zh/model-studio/live-translator-server-events)
- [Qwen-LiveTranslate-Realtime 音色配置](../../raw/_short/livetranslate-realtime-voice-cloning-api-508d4787359474b9.md) · [官网](https://help.aliyun.com/zh/model-studio/livetranslate-realtime-voice-cloning-api)
- [WebSocket SDK](../../raw/_short/qwen-livetranslate-realtime-websocket-sdk-4ac723c0c50cd913.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-realtime-websocket-sdk)
- [Qwen-LiveTranslate-Realtime Python SDK](../../raw/_short/realtime-websocket-python-sdk-qwen-livetranslate-8af00207378f749b.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-python-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Java SDK](../../raw/_short/qwen-livetranslate-java-sdk-7300d52ae3d2839e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk)
- [Qwen-LiveTranslate-Realtime C# SDK](../../raw/_short/qwen-livetranslate-csharp-sdk-7dc0bd18d993e44e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-csharp-sdk)
- [Qwen-Livetranslate-Realtime Flutter SDK](../../raw/_short/realtime-websocket-flutter-sdk-qwen-livetranslat-ed4e5a3a77d23fdf.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-websocket-flutter-sdk-qwen-livetranslate-realtime)
- [Qwen-LiveTranslate-Realtime Ruby SDK](../../raw/_short/qwen-livetranslate-ruby-sdk-5e0dd38691026c3e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-livetranslate-ruby-sdk)



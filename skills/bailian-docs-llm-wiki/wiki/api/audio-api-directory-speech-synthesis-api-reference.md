# audio api directory speech synthesis api reference

百炼平台的非实时语音合成 API 将文本转换为音频，支持一次性返回完整音频文件链接或通过 SSE 流式接收音频块。当前提供 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 和 MiniMax 四类模型系列，均通过 HTTP API 或 DashScope SDK（Java / Python）调用。本文汇总各系列的接入方式、关键参数与差异点，便于开发者选型和集成。

## 支持的模型与接口入口

| 模型系列 | 模型 ID 示例 | 接口文档 |
| --- | --- | --- |
| Qwen-Audio-TTS | qwen-audio-3.1-tts-flash 等 | [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md)（HTTP / Java SDK / Python SDK） |
| CosyVoice | cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-plus、cosyvoice-v3-flash、cosyvoice-v2 | [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md)（HTTP / Java SDK / Python SDK） |
| Qwen-TTS | qwen3-tts-flash | [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) |
| MiniMax | MiniMax/speech-2.8-hd、speech-02-hd、speech-2.8-turbo、speech-02-turbo | [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) |

音色来源分三类：系统音色（见各系列音色列表）、声音复刻音色、声音设计音色。使用自定义音色时，`model` 必须与创建音色时指定的目标模型一致。注意 CosyVoice 的限制：v3.5-plus / v3.5-flash 不支持系统音色；v2 不支持音色设计，只能用音色复刻。

## 使用方式

### 请求地址与鉴权

Qwen-Audio-TTS 与 CosyVoice 使用业务空间专属域名（详见 [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) 与 [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md)）：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
```

Qwen-TTS 与 MiniMax 走多模态生成端点：

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

> **注意**：Qwen-Audio-TTS / CosyVoice 的 SDK 文档明确建议从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 专属域名，且功能仅在华北2（北京）地域可用；而 Qwen-TTS 与 MiniMax 的示例仍使用旧域名 `dashscope.aliyuncs.com`。集成时请以对应模型的文档为准，不要混用端点。

通用请求头：

- `Authorization: Bearer <API Key>`（必填，API Key 需与地域匹配，建议配置到环境变量 `DASHSCOPE_API_KEY`）
- `Content-Type: application/json`（必填）
- `X-DashScope-SSE: enable`（可选，启用后以 SSE 流式返回；省略则合成结束后一次返回 JSON）

### SDK 调用

- **Python**（DashScope SDK ≥ 2.0.1）：通过 `client.audio.tts.http` 资源调用，`synthesize()` 为非流式（返回音频 URL），`stream()` 为流式（逐片返回音频字节）。`model`、`text`、`voice`、`format`、`sample_rate` 为具名参数，其余参数经 `extra_input` 字典传入。参见 [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md)。
- **Java**（DashScope SDK ≥ 2.22.15）：使用 `com.alibaba.dashscope.audio.http_tts.HttpSpeechSynthesizer`，三种调用方式：
  - `callAndReturnAudio(param)`：非流式，返回 `ByteBuffer` 音频数据；
  - `call(param)`：非流式，返回结果对象，经 `getAudioInfo().getUrl()` 获取下载 URL（有效期有限，`getExpiresAt()` 可查过期时间）；
  - `streamCall(param, callback)`：异步流式，回调实现 `onEvent` / `onComplete` / `onError`。
  参数对象 `HttpSpeechSynthesisParam` 用 Builder 构建，无专用方法的参数通过 `parameter(key, value)` 设置。

> **注意**：Qwen-TTS 的 Java 示例使用的是 `MultiModalConversation` 类（SDK ≥ 2.19.0），与 Qwen-Audio-TTS / CosyVoice 的 `HttpSpeechSynthesizer` 不是同一套接口，不能直接套用。

## 关键参数（Qwen-Audio-TTS / CosyVoice）

两者请求结构基本一致：顶层 `model` + `input` 对象。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `input.text` | string，必填 | 待合成文本。支持纯文本、SSML（需 `enable_ssml=true`）、LaTeX 公式（用一对 `$` 包裹，如 `$\frac{2}{7}$`，JSON 中反斜杠写成 `\\`，无需额外开关） |
| `input.voice` | string，必填 | 音色 ID（系统 / 复刻 / 设计） |
| `format` | string | `mp3`（默认）/ `pcm` / `wav` / `opus` |
| `sample_rate` | int | 默认 22050；可选 8000、12000、16000、22050、24000、44100、48000。`opus` 格式仅支持 8000/12000/16000/24000/48000 |
| `bit_rate` | int | 仅 `opus` 生效，[6, 510] kbps，默认 32 |
| `volume` | int | [0, 100]，默认 50 |
| `rate` / `pitch` | float | 语速 / 音调，均为 [0.5, 2.0]，默认 1.0 |
| `seed` | int | [0, 65535]，默认 0；其他条件相同时可复现合成结果 |
| `language_hints` | array[string] | 指定目标语言（zh/en/ja/ko 等），仅第一个元素生效；用于纠正数字、符号读法或提升小语种效果 |
| `word_timestamp_enabled` | bool | 字级时间戳，**仅流式输出可用**，默认 false；复刻音色支持，系统音色需查音色列表 |
| `instruction` | string | 方言 / 情感 / 角色控制指令，适用模型和音色见指令控制文档 |
| `enable_aigc_tag` | bool | 在 WAV/MP3/Opus 中嵌入 AIGC 隐性标识，配套 `aigc_propagator`、`aigc_propagate_id` |
| `enable_markdown_filter` | bool | 合成前将 Markdown 转为适合朗读的文本，默认 false |
| `hot_fix` | object | 仅 Qwen-Audio-TTS 文档列出：`pronunciation` 指定词语拼音、`replace` 合成前替换文本 |

> **注意**：采样率取值范围在不同文档间不一致——HTTP API 文档包含 12000 Hz，而 Java / Python SDK 文档的取值列表未列出 12000。以 HTTP API 文档为准，SDK 侧如遇报错请核对最新文档。

> **注意**：CosyVoice 的部分能力有模型级限制：`enable_aigc_tag` 及相关字段仅 v3-flash / v3-plus / v2 支持；`enable_markdown_filter` 在 v2 上不支持；`language_hints` 的 `other` 扩展语种仅 Qwen-Audio-TTS（qwen-audio-3.1-tts-flash）支持。

### 响应结构

- `request_id`：请求唯一标识。
- `output.finish_reason`：`"null"` 进行中，`"stop"` 正常结束（流式收到后即可停止读取）。
- `output.type`（仅流式句子事件）：`sentence-begin` / `sentence-synthesis` / `sentence-end`。
- `output.audio.data`：流式时为 Base64 编码音频块，按接收顺序解码追加写入同一文件；非流式为空，改用 `output.audio.url` 下载（**有效期 24 小时**，`expires_at` 为过期时间戳）。
- `output.sentence.words`：开启时间戳后返回每字的 `begin_time` / `end_time`（毫秒）及位置索引。
- `usage.characters`：累计计费字符数。**流式以最后一个事件为准，不要将各事件用量相加**。

## MiniMax 的差异点

MiniMax 请求体结构与上述系列不同（`input.voice_setting` / `input.audio_setting`），关键差异：

- 文本长度须小于 10000 字符；超过 3000 字符建议流式输出。
- 语速 `speed` [0.5, 2.0]；音量 `vol` (0.0, 10.0]，默认 1.0；音高 `pitch` 为整数 [-12, 12]，默认 0——量纲与 Qwen/CosyVoice 完全不同。
- `emotion` 可指定 happy/sad/angry 等情感；speech-2.8 系列不支持 `whisper`。
- 采样率默认 32000（可选 8000/16000/22050/24000/32000/44100）；`bitrate` 仅 mp3 生效，默认 128000。
- LaTeX 朗读需显式开启 `latex_read=true`，公式用 `$$` 包裹，且仅支持中文（会强制 `language_boost=Chinese`）。
- 流式可通过 `stream_options.exclude_aggregated_audio=true` 让结束帧不携带整段拼接音频，减小尾包体积。
- 计费：hd 系列 3.5 元/万字符，turbo 系列 2 元/万字符；复刻音色 9.9 元（首次使用复刻音色合成时收取），无免费额度。

## 限制与注意事项汇总

1. **地域**：Qwen-Audio-TTS / CosyVoice 的非实时 HTTP 合成功能仅在华北2（北京）可用；各地域 API Key 不通用。
2. **URL 时效**：非流式返回的音频 URL 有效期 24 小时，需及时下载或转存。
3. **流式处理**：音频块为 Base64 编码，须按序解码拼接；`sentence-end` 不代表整体结束，应持续接收直到 `finish_reason="stop"`。
4. **SSML / 时间戳 / opus 码率**等能力均有模型、音色或输出模式的前置条件，集成前先核对对应模型的约束表。
5. **音色一致性**：自定义音色的目标模型必须与合成时的 `model` 一致，否则无法使用。

## 来源文档

- [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-api-reference)
- [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-qwen-audio-tts-api)
- [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-java-sdk)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-python-sdk)
- [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-cosyvoice-api)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-python-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-other-models)
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)
- [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)



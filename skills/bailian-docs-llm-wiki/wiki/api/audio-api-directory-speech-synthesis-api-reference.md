# audio api directory speech synthesis api reference

本页汇总百炼平台非实时语音合成（TTS）API 的模型分类、请求参数、调用方式与使用限制。当前目录下的语音合成能力分为三条主线：Qwen-Audio-TTS、CosyVoice，以及其他模型（Qwen-TTS、MiniMax）。前两者共用同一套 `audio/tts/SpeechSynthesizer` 接口与参数体系，后两者走 `multimodal-generation/generation` 接口，参数结构各不相同。

## 支持的模型与接口

| 模型系列 | 模型 ID 示例 | HTTP 路径 | 参考文档 |
| --- | --- | --- | --- |
| Qwen-Audio-TTS | `qwen-audio-3.1-tts-flash` 等 | `/api/v1/services/audio/tts/SpeechSynthesizer` | [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) |
| CosyVoice | `cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3-plus`、`cosyvoice-v3-flash`、`cosyvoice-v2` | `/api/v1/services/audio/tts/SpeechSynthesizer` | [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) |
| Qwen-TTS | `qwen3-tts-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) |
| MiniMax | `MiniMax/speech-2.8-hd`、`MiniMax/speech-02-hd`、`MiniMax/speech-2.8-turbo`、`MiniMax/speech-02-turbo` | `/api/v1/services/aigc/multimodal-generation/generation` | [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) |

目录入口见 [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md)。

## 使用方式

### 域名与鉴权

- 业务空间专属域名：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`（北京）、`{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`（新加坡）、`{WorkspaceId}.eu-central-1.maas.aliyuncs.com`（法兰克福，仅 Qwen-Audio-TTS 列出）。`{WorkspaceId}` 为业务空间 ID。
- 请求头：`Authorization: Bearer <API Key>`、`Content-Type: application/json`。API Key 与地域一一对应，建议配置到环境变量 `DASHSCOPE_API_KEY`。
- `X-DashScope-SSE: enable` 开启 SSE 流式返回；省略该头则合成结束后一次性返回 JSON（含音频 URL）。

> **注意**：Qwen-Audio-TTS / CosyVoice 的 HTTP API 文档列出了北京、新加坡（及法兰克福）多个地域，但对应的 Java/Python SDK 文档均声明"仅在华北2（北京）地域可用"。跨地域调用请以 HTTP API 为准，SDK 场景优先按北京地域验证。

> **注意**：Qwen-TTS 与 MiniMax 文档中的 curl / Java 示例仍使用旧域名 `dashscope.aliyuncs.com`，而 Qwen-Audio-TTS / CosyVoice 文档已建议迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。新接入建议直接使用业务空间专属域名。

### SDK

Qwen-Audio-TTS 与 CosyVoice 的 SDK 接口完全一致：

- **Java**（SDK ≥ 2.22.15）：`com.alibaba.dashscope.audio.http_tts.HttpSpeechSynthesizer`
  - `callAndReturnAudio(param)` → `ByteBuffer`，直接拿到完整音频字节。
  - `call(param)` → `HttpSpeechSynthesisResult`，通过 `getAudioInfo().getUrl()` / `getExpiresAt()` 获取下载地址与过期时间。
  - `streamCall(param, callback)` → 异步流式，回调实现 `onEvent` / `onComplete` / `onError`；用 `result.hasAudioData()` 判断分片是否含音频。
  - 参数用 `HttpSpeechSynthesisParam` Builder 构建；无专用 Builder 方法的参数通过 `parameter(key, value)` 或 `parameters(Map)` 设置。
- **Python**（SDK ≥ 2.0.1）：`client.audio.tts.http`
  - `synthesize(...)` 非流式，返回音频 URL；`stream(...)` 流式，SSE 逐片返回。
  - 具名参数：`text`、`model`、`voice`、`format`、`sample_rate`（Qwen-Audio-TTS 另含 `language_type`）；其余参数通过 `extra_input` 字典传入。

详见 [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) 与 [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md)。

Qwen-TTS 的 Python 调用同样走 `client.audio.tts.http.synthesize/stream`，但 Java 侧使用 `MultiModalConversation` + `MultiModalConversationParam`（`voice(AudioParameters.Voice.CHERRY)`、`parameter("language_type", "English")`）。

## 关键参数

### Qwen-Audio-TTS / CosyVoice 通用参数

| 参数 | 类型 | 必填 | 默认 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 是 | — | 模型 ID |
| `input.text` | string | 是 | — | 待合成文本，支持纯文本 / SSML / LaTeX |
| `voice` | string | 是 | — | 系统音色 ID，或音色复刻 / 音色设计返回的自定义音色 ID |
| `format` | string | 否 | `mp3` | `mp3` / `pcm` / `wav` / `opus` |
| `sample_rate` | int | 否 | `22050` | 8000、12000、16000、22050、24000、44100、48000 |
| `bit_rate` | int | 否 | `32` | kbps，[6, 510]，仅 `format=opus` 生效 |
| `volume` | int | 否 | `50` | [0, 100] |
| `rate` | float | 否 | `1.0` | 语速 [0.5, 2.0] |
| `pitch` | float | 否 | `1.0` | 音调 [0.5, 2.0] |
| `enable_ssml` | bool | 否 | `false` | 文本为 SSML 时置 `true` |
| `word_timestamp_enabled` | bool | 否 | `false` | 字级时间戳，**仅流式输出可用** |
| `seed` | int | 否 | `0` | [0, 65535]，同参数同 seed 可复现结果 |
| `language_hints` | array[string] | 否 | — | 目标语言提示，仅第一个元素生效 |
| `instruction` | string | 否 | — | 方言 / 情感 / 角色等指令控制 |
| `enable_markdown_filter` | bool | 否 | `false` | 合成前将 Markdown 转为可朗读文本 |
| `enable_aigc_tag` | bool | 否 | `false` | 在 WAV/MP3/Opus 中嵌入 AIGC 隐性标识 |
| `aigc_propagator` / `aigc_propagate_id` | string | 否 | UID / Request ID | 仅 `enable_aigc_tag=true` 时生效 |
| `hot_fix` | object | 否 | — | 仅 Qwen-Audio-TTS：`pronunciation` 指定拼音、`replace` 合成前替换词 |

文本处理要点：

- **LaTeX**：用一对 `$` 包裹公式即可，无需额外参数，例如 `$\frac{2}{7}$` 读作"七分之二"；JSON 中反斜杠需写成 `\\`。
- **SSML**：必须同时设置 `enable_ssml=true`，且受模型、音色、接口三重限制。
- **`language_hints`**：用于纠正数字、缩写、符号读法或提升小语种自然度（如英文文本中的 `@` 读 "at" 传 `["en"]`）。支持 `zh/en/fr/de/ja/ko/ru/pt/th/id/vi/es/it/ms/fil/ar`；Qwen-Audio-TTS 额外支持 `other`（覆盖 50+ 小语种，适用于 `qwen-audio-3.1-tts-flash`）。该参数与复刻样本音频的语种无关。

> **注意**：HTTP API 文档的 `sample_rate` 可选值包含 **12000**，但 Java/Python SDK 文档的取值列表中未列出 12000。使用 SDK 时如需 12000 Hz，请实测验证或改用 HTTP 调用。

### Qwen-TTS 参数

- `input.text`：最大 **600 字符**，支持多语种混合。
- `input.voice`：系统音色（如 `Cherry`）。
- `input.language_type`：默认 `Auto`；单一语种建议显式指定（`Chinese`、`English`、`German`、`Italian`、`Portuguese`、`Spanish`、`Japanese`、`Korean`、`French`、`Russian`），效果优于 `Auto`。

> **注意**：Qwen-TTS 使用 `language_type`（语种英文名），而 Qwen-Audio-TTS / CosyVoice 使用 `language_hints`（ISO 风格语言代码数组），两者不可混用。

### MiniMax 参数

- `input.text`：长度 **< 10000 字符**；超过 3000 字符建议流式输出。
- `input.voice_setting`（必选）：`voice_id`（混合音色时置空并改用 `timbre_weights`）、`speed` [0.5, 2.0] 默认 1.0、`vol` (0.0, 10.0] 默认 1.0、`pitch` 整数 [-12, 12] 默认 0、`emotion`（`happy/sad/angry/fearful/disgusted/surprised/calm/whisper`）、`text_normalization`、`latex_read`。
- `input.audio_setting`：`sample_rate` 默认 32000（8000/16000/22050/24000/32000/44100）、`bitrate` 默认 128000。
- `input.stream_options.exclude_aggregated_audio`：默认 `false`，结束帧返回拼接后的完整 hex 音频；设为 `true` 则结束帧 `audio` 为空串，需客户端自行拼接，可显著减小尾包体积。仅在 `X-DashScope-SSE: enable` 时生效。

> **注意**：MiniMax 的音量/音高量纲与 Qwen-Audio-TTS、CosyVoice 完全不同（`vol` 浮点 (0,10] vs `volume` 整数 [0,100]；`pitch` 整数 [-12,12] vs `pitch` 浮点 [0.5,2.0]），迁移代码时不能直接复用数值。

## 响应结构（Qwen-Audio-TTS / CosyVoice）

- `request_id`：请求唯一标识。
- `output.finish_reason`：`"null"` 表示进行中，`"stop"` 表示正常结束；流式收到 `stop` 即可停止读取。
- `output.type`（仅流式句子事件）：
  - `sentence-begin`：句子开始，`output.original_text` 为切分后的句子文本；
  - `sentence-synthesis`：返回一个 Base64 音频块，位于 `output.audio.data`，同句可能多次返回；
  - `sentence-end`：句子结束，返回句子文本与累计 `usage`，此时仍需继续接收直到 `finish_reason="stop"`。
- `output.sentence.words[]`：`text`、`begin_index`（从 0 起）、`end_index`（从 1 起）、`begin_time` / `end_time`（毫秒）。
- `output.audio.url`：非流式的完整音频下载地址，**有效期 24 小时**，`expires_at` 为过期时间戳；流式响应该字段为空，需按序解码拼接 `audio.data`。

## 限制与注意事项

- **音色与模型必须匹配**：自定义音色的 `model` 必须与创建音色时指定的目标模型一致。
- **CosyVoice 特有限制**：`cosyvoice-v3.5-plus` / `cosyvoice-v3.5-flash` 不支持系统音色；`cosyvoice-v2` 不支持音色设计（只能用音色复刻），也不支持 `enable_markdown_filter`；`enable_aigc_tag` 及其配套字段仅 `cosyvoice-v3-flash`、`cosyvoice-v3-plus`、`cosyvoice-v2` 支持。
- **字级时间戳**：仅流式输出可用；复刻音色支持，系统音色需查对应音色列表确认。
- **Opus 采样率**：`format=opus` 时仅支持 8000、12000、16000、24000、48000 Hz。
- **MiniMax 情感限制**：`speech-2.8-hd` / `speech-2.8-turbo` 不支持 `whisper`；`latex_read` 仅支持中文，开启后 `language_boost` 被强制为 `Chinese`，公式需用 `$$` 包裹且反斜杠转义为 `\\`。
- **音频 URL 时效**：非流式返回的 URL 有效期 24 小时，需及时下载或转存，不要作为长期资源链接分发。
- **计费**：MiniMax 系列按字符计费（hd 3.5 元/万字符，turbo 2 元/万字符），无免费额度；音色复刻 9.9 元，在首次使用复刻音色合成时收取。

## 来源文档

- [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-api-reference)
- [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-qwen-audio-tts-api)
- [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-java-sdk)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-python-sdk)
- [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-cosyvoice-api)
- [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-python-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-other-models)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)



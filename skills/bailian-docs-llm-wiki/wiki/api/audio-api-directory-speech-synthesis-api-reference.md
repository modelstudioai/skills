# audio api directory speech synthesis api reference

本页汇总百炼平台非实时语音合成（TTS）API 的模型目录、接入方式与关键参数，覆盖 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 与 MiniMax 四条模型线。所有模型均支持"一次性返回完整音频"与"SSE 流式返回音频块"两种输出模式，但请求路径、参数结构和地域支持范围存在差异。开发前请先确认所选模型对应的接口族，避免混用参数。

## 模型与接口目录

语音合成入口按模型族划分为三类，详见 [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md)。

| 模型族 | 典型模型 ID | 接口路径 | 文档 |
| --- | --- | --- | --- |
| Qwen-Audio-TTS | qwen-audio-3.1-tts-flash 等 | `/api/v1/services/audio/tts/SpeechSynthesizer` | [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md)（HTTP / Java / Python） |
| CosyVoice | cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-plus、cosyvoice-v3-flash、cosyvoice-v2 | `/api/v1/services/audio/tts/SpeechSynthesizer` | [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md)（HTTP / Java / Python） |
| Qwen-TTS | qwen3-tts-flash 等 | `/api/v1/services/aigc/multimodal-generation/generation` | [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) |
| MiniMax | MiniMax/speech-2.8-hd、speech-02-hd、speech-2.8-turbo、speech-02-turbo | `/api/v1/services/aigc/multimodal-generation/generation` | [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) |

Qwen-Audio-TTS 与 CosyVoice 共用同一套请求/响应结构（`input.text` + `voice` + 音频参数），Qwen-TTS 与 MiniMax 走多模态生成接口，参数结构完全不同。

## 接入方式

### HTTP 端点

Qwen-Audio-TTS 支持三个地域，CosyVoice 目前仅列出北京：

```
# Qwen-Audio-TTS
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
POST https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer

# CosyVoice
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
```

`{WorkspaceId}` 为业务空间 ID，API Key 必须与请求地域匹配。

请求头：

| 头 | 必填 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <API Key>` |
| `Content-Type` | 是 | `application/json` |
| `X-DashScope-SSE` | 否 | 省略＝合成结束后一次性返回 JSON；`enable`＝SSE 流式返回 |

最小请求示例（Qwen-Audio-TTS / CosyVoice）：

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "cosyvoice-v3-flash",
    "input": {"text": "今天天气不错。"},
    "voice": "<voice_id>",
    "format": "mp3",
    "sample_rate": 24000
  }'
```

### SDK

- **Python**：DashScope SDK ≥ 2.0.1，资源路径 `client.audio.tts.http`。`synthesize()` 为非流式（返回音频 URL），`stream()` 为流式（SSE 逐片返回）。`model`、`text`、`voice`、`format`、`sample_rate` 为具名参数，其余参数通过 `parameters` / `extra_input` 字典传入。参见 [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md)、[CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md)。
- **Java**：DashScope SDK ≥ 2.22.15，类 `com.alibaba.dashscope.audio.http_tts.HttpSpeechSynthesizer`，参数用 `HttpSpeechSynthesisParam` Builder 构建；无专用 Builder 方法的参数用 `parameter(key, value)` / `parameters(Map)` 设置。
  - `callAndReturnAudio(param)` → `ByteBuffer`（完整音频字节，`remaining()` 取大小）
  - `call(param)` → `HttpSpeechSynthesisResult`，`getAudioInfo().getUrl()` / `getExpiresAt()`
  - `streamCall(param, callback)` → 异步，回调实现 `onEvent` / `onComplete` / `onError`；`result.hasAudioData()` 判断分片是否含音频。参见 [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md)。
- **Qwen-TTS 的 Java 调用**走 `MultiModalConversation` + `MultiModalConversationParam`（`voice(AudioParameters.Voice.CHERRY)`、`parameter("language_type", "English")`），与上述 TTS 专用类不同。

## 关键参数

### Qwen-Audio-TTS / CosyVoice 通用参数

| 参数 | 类型 | 必填 | 默认 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 是 | — | 模型 ID |
| `input.text` | string | 是 | — | 待合成文本，支持纯文本 / SSML / `$...$` 包裹的 LaTeX |
| `voice` | string | 是 | — | 系统音色 ID 或复刻/设计音色 ID；`model` 必须与创建音色时的目标模型一致 |
| `format` | string | 否 | `mp3` | `mp3` / `pcm` / `wav` / `opus` |
| `sample_rate` | int | 否 | 22050 | 8000/12000/16000/22050/24000/44100/48000；`opus` 仅支持 8000/12000/16000/24000/48000 |
| `bit_rate` | int | 否 | 32 | kbps，[6, 510]，**仅 `opus` 生效** |
| `volume` | int | 否 | 50 | [0, 100] |
| `rate` | float | 否 | 1.0 | 语速 [0.5, 2.0] |
| `pitch` | float | 否 | 1.0 | 音调 [0.5, 2.0] |
| `enable_ssml` | bool | 否 | false | 文本为 SSML 时须置 `true` |
| `word_timestamp_enabled` | bool | 否 | false | 字级时间戳，**仅流式**；读 `output.sentence.words` |
| `seed` | int | 否 | 0 | [0, 65535]，同参数同 seed 可复现结果 |
| `language_hints` | array[string] | 否 | — | 目标语言提示，仅第一个元素生效 |
| `instruction` | string | 否 | — | 方言 / 情感 / 角色指令控制 |
| `enable_aigc_tag` | bool | 否 | false | 在 WAV/MP3/Opus 中嵌入 AIGC 隐性标识 |
| `aigc_propagator` / `aigc_propagate_id` | string | 否 | 阿里云 UID / Request ID | 仅 `enable_aigc_tag=true` 时生效 |
| `enable_markdown_filter` | bool | 否 | false | 合成前将 Markdown 转为可朗读文本 |
| `hot_fix` | object | 否 | — | 仅 Qwen-Audio-TTS：`pronunciation`（拼音纠音）、`replace`（文本替换） |

`language_hints` 支持 `zh/en/fr/de/ja/ko/ru/pt/th/id/vi/es/it/ms/fil/ar`；Qwen-Audio-TTS 的 qwen-audio-3.1-tts-flash 额外支持 `other`（覆盖荷兰语、土耳其语、乌克兰语等 50 余种小语种）。

`hot_fix` 示例：

```json
{
  "hot_fix": {
    "pronunciation": [{"天气": "tian1 qi4"}],
    "replace": [{"今天": "金天"}]
  }
}
```

### Qwen-TTS 参数

- `input.text`：最大 **600 字符**，支持多语种混合。
- `input.voice`：系统音色（如 `Cherry`）。
- `input.language_type`：默认 `Auto`；单一语种文本建议显式指定 `Chinese`/`English`/`German`/`Italian`/`Portuguese`/`Spanish`/`Japanese`/`Korean`/`French`/`Russian`，效果优于 `Auto`。

### MiniMax 参数

- `input.text`：< 10000 字符；> 3000 字符建议流式。
- `input.voice_setting`（必填）：`voice_id`（混合音色时置空并改用 `timbre_weights`）、`speed` [0.5, 2.0]、`vol` (0.0, 10.0]、`pitch` [-12, 12]、`emotion`（`happy/sad/angry/fearful/disgusted/surprised/calm/whisper`）、`text_normalization`、`latex_read`。
- `input.audio_setting`：`sample_rate` 默认 32000（8000/16000/22050/24000/32000/44100）、`bitrate` 默认 128000。
- `input.stream_options.exclude_aggregated_audio`：默认 `false`（结束帧返回拼接后的完整 hex 音频）；置 `true` 可显著减小尾包体积，需客户端自行拼接分块。仅流式生效。
- 计费：hd 系列 3.5 元/万字符，turbo 系列 2 元/万字符；复刻音色 9.9 元（首次使用复刻音色合成时收取），无免费额度。

## 响应与流式处理

非流式响应中 `output.audio.data` 为空，通过 `output.audio.url` 下载完整音频，**URL 有效期 24 小时**，`expires_at` 为过期时间戳。

流式（`X-DashScope-SSE: enable`）时，逐条解析 SSE `data:` 行为 JSON，按 `output.type` 处理：

| `type` | 含义 | 处理要点 |
| --- | --- | --- |
| `sentence-begin` | 句子开始 | 从 `output.original_text` 取句子文本 |
| `sentence-synthesis` | 音频块 | `output.audio.data` 为 Base64，解码后按序追加到同一文件 |
| `sentence-end` | 句子结束 | 返回句子文本与累计 `usage`，**不要在此停止读取** |

终止条件是 `output.finish_reason == "stop"`（进行中为 `"null"`）。开启 `word_timestamp_enabled` 后，`output.sentence.words[]` 提供 `text`、`begin_index`（从 0）、`end_index`（从 1）、`begin_time`/`end_time`（毫秒）。

## 限制与注意事项

**地域与域名**

> **注意**：Qwen-Audio-TTS / CosyVoice 的 Java、Python SDK 文档均标注"仅在华北2（北京）地域可用"，而 [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) 同时提供新加坡、法兰克福端点。跨地域部署请以 HTTP API 与"非实时语音合成"用户指南中的地域支持表为准，SDK 侧需自行验证。

> **注意**：官方建议从 `dashscope.aliyuncs.com` 迁移到业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，但 Qwen-TTS 的 Java/curl 示例与 MiniMax 文档仍使用旧域名。新代码请统一使用专属域名。

**参数一致性**

> **注意**：HTTP API 的 `sample_rate` 可选值包含 12000 Hz，而 Java/Python SDK 文档的取值列表未列出 12000。若需 12000 Hz，建议直接走 HTTP 或先实测 SDK 行为。

- `language_hints` 虽为数组，但当前仅第一个元素生效，只传一个值。该参数指定的是**合成目标语言**，与复刻样本音频的语种无关（后者在创建复刻音色时设置）。
- Qwen-TTS 使用 `language_type`（`Chinese`/`English`/`Auto` 等），与 Qwen-Audio-TTS/CosyVoice 的 `language_hints`（`zh`/`en` 等）不通用。
- `bit_rate` 仅对 `opus` 生效；`opus` 的采样率集合与其他格式不同。
- `word_timestamp_enabled` 仅在流式下有效；复刻音色普遍支持，系统音色需查对应音色列表确认。
- LaTeX：Qwen-Audio-TTS/CosyVoice 用单 `$` 包裹且无需额外开关；MiniMax 需 `latex_read=true`、用 `$$` 包裹，且开启后 `language_boost` 会被强制为 `Chinese`（仅支持中文）。JSON 中反斜杠需转义为 `\\`。

**模型能力差异（CosyVoice）**

- `cosyvoice-v3.5-plus` / `cosyvoice-v3.5-flash` **不支持系统音色**，必须使用自定义音色。
- `cosyvoice-v2` **不支持音色设计**，自定义音色只能用音色复刻；同时 **不支持 `enable_markdown_filter`**。
- `enable_aigc_tag` 及 `aigc_propagator` / `aigc_propagate_id` 仅 `cosyvoice-v3-flash`、`cosyvoice-v3-plus`、`cosyvoice-v2` 支持，v3.5 系列不支持。

**其他**

- MiniMax `speech-2.8-hd` / `speech-2.8-turbo` 不支持 `emotion=whisper`。
- 自定义音色的 `model` 必须与创建音色时指定的目标模型严格一致，否则调用失败。
- 音频 URL 有效期有限，需长期保存的场景应在获取后立即下载落盘，或改用流式/字节返回方式。

## 来源文档

- [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-api-reference)
- [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api)
- [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-qwen-audio-tts-api)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-java-sdk)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-python-sdk)
- [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)
- [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-cosyvoice-api)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-python-sdk)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-other-models)
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)



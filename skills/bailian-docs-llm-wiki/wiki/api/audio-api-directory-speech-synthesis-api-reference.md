# audio api directory speech synthesis api reference

百炼平台的非实时语音合成 API 将文本转换为音频，支持一次性返回完整音频文件链接或通过 SSE 流式接收音频分片。当前提供 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 和 MiniMax 四类模型系列，其中前两者共用同一套 HTTP 端点与 DashScope SDK 接口（`client.audio.tts.http` / `HttpSpeechSynthesizer`），后两者走多模态生成端点且参数结构不同。本文汇总各系列的接入方式、关键参数与已知限制，便于选型和快速集成。

## 支持的模型与功能矩阵

| 模型系列 | 代表模型 ID | 调用入口 | SSML | LaTeX | 字级时间戳 | 声音复刻/设计 |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen-Audio-TTS | qwen-audio-3.1-tts-flash 等 | `/api/v1/services/audio/tts/SpeechSynthesizer` | ✅ | ✅（`$...$`） | ✅（仅流式） | ✅ |
| CosyVoice | cosyvoice-v3.5-plus / v3.5-flash / v3-plus / v3-flash / v2 | 同上 | ✅ | ✅ | ✅（仅流式） | ✅（v2 不支持音色设计） |
| Qwen-TTS | qwen3-tts-flash | `/api/v1/services/aigc/multimodal-generation/generation` | — | — | — | — |
| MiniMax | MiniMax/speech-2.8-hd、speech-02-hd、speech-2.8-turbo、speech-02-turbo | 同 Qwen-TTS 端点 | — | ✅（`$$...$$` + `latex_read`） | — | ✅（独立复刻 API） |

目录结构与各模型的子页面见 [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) 与 [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md)。

主要能力差异：

- **Qwen-Audio-TTS**：支持 `instruction` 指令控制（方言/情感/角色）、`hot_fix` 发音纠正与文本替换、`enable_markdown_filter` Markdown 过滤、AIGC 隐性标识；`language_hints` 额外支持 `other` 代码覆盖 50+ 小语种（限 qwen-audio-3.1-tts-flash）。详见 [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md)。
- **CosyVoice**：参数集与 Qwen-Audio-TTS 基本一致，但无 `hot_fix`；cosyvoice-v3.5-plus / v3.5-flash **不支持系统音色**，必须使用自定义音色；cosyvoice-v2 不支持 Markdown 过滤和 AIGC 标识以外的部分新特性。详见 [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md)。
- **MiniMax**：参数命名不同（`voice_setting.speed/vol/pitch/emotion`、`audio_setting`），支持混合音色（`timbre_weights`）、情感枚举（happy/sad/angry/fearful/disgusted/surprised/calm/whisper）、`text_normalization` 数字规范化。文本上限 10000 字符，超过 3000 字符建议流式。详见 [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md)。

## 关键参数（Qwen-Audio-TTS / CosyVoice 通用）

请求体核心字段位于 `input` 对象内：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `model` | string | 是 | — | 模型 ID，须与音色的目标模型一致 |
| `text` | string | 是 | — | 待合成文本，支持纯文本 / SSML / LaTeX |
| `voice` | string | 是 | — | 系统音色或复刻/设计返回的音色 ID |
| `format` | string | 否 | mp3 | mp3 / pcm / wav / opus |
| `sample_rate` | int | 否 | 22050 | 8000–48000；opus 仅支持 8000/12000/16000/24000/48000 |
| `bit_rate` | int | 否 | 32 | kbps，[6, 510]，仅 opus 生效 |
| `volume` | int | 否 | 50 | [0, 100] |
| `rate` | float | 否 | 1.0 | 语速 [0.5, 2.0] |
| `pitch` | float | 否 | 1.0 | 音调 [0.5, 2.0] |
| `enable_ssml` | bool | 否 | false | text 为 SSML 时须置 true |
| `word_timestamp_enabled` | bool | 否 | false | 仅流式；从 `output.sentence.words` 读取起止毫秒 |
| `seed` | int | 否 | 0 | [0, 65535]，相同条件可复现结果 |
| `language_hints` | array | 否 | — | 仅第一个元素生效，如 `["en"]` |
| `instruction` | string | 否 | — | 方言/情感/角色指令，适用模型有限制 |
| `enable_aigc_tag` | bool | 否 | false | WAV/MP3/Opus 嵌入隐性标识 |
| `enable_markdown_filter` | bool | 否 | false | 合成前将 Markdown 转为朗读文本 |

> **注意**：HTTP API 文档中 `sample_rate` 可选值包含 12000 Hz，但 [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md)、Python SDK 及 CosyVoice SDK 的参数表均未列出 12000。通过 SDK 设置该值前请先验证，或以 HTTP API 文档为准。

MiniMax 参数对照（易混淆项）：

- 音量 `vol` 为 float，范围 (0.0, 10.0]，默认 1.0 —— 与百炼系的 0–100 整数完全不同。
- 音高 `pitch` 为整数 [-12, 12]，默认 0 —— 不是 0.5–2.0 的倍率。
- 采样率默认 32000 Hz，可选 8000/16000/22050/24000/32000/44100。
- `bitrate` 单位为 bps（32000/64000/128000/256000），仅 mp3 生效；百炼系 `bit_rate` 单位 kbps 且仅 opus 生效。
- speech-2.8 系列不支持 `whisper` 情感；`latex_read` 开启后强制 `language_boost=Chinese`，公式须用 `$$` 包裹。

## 使用方式

### HTTP 调用

Qwen-Audio-TTS 与 CosyVoice 共用端点：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
Authorization: Bearer <API Key>
Content-Type: application/json
X-DashScope-SSE: enable   # 可选，启用流式
```

- 不带 `X-DashScope-SSE`：合成结束后一次返回 JSON，音频通过 `output.audio.url` 下载，**URL 有效期 24 小时**（`expires_at` 给出过期时间戳）。
- 带 `X-DashScope-SSE: enable`：按句子返回 `sentence-begin` → 多个 `sentence-synthesis`（Base64 音频块位于 `output.audio.data`，按序追加写入同一文件）→ `sentence-end`，直到 `output.finish_reason == "stop"`。
- `usage.characters` 为累计计费字符数，流式以最后一个事件为准，**不要累加各事件用量**。

Qwen-TTS 与 MiniMax 使用 `POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`，请求体结构见各自文档。

### Python SDK（DashScope ≥ 2.0.1）

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# 非流式：返回音频 URL
result = client.audio.tts.http.synthesize(
    "你好，百炼。", model="qwen3-tts-flash", voice="Cherry"
)
print(result.audio_url, result.expires_at)

# 流式：逐块返回已解码的音频字节
for chunk in client.audio.tts.http.stream(text, model=..., voice=...):
    ...  # chunk.audio 为 bytes；chunk.is_final 为 True 时携带整段 URL
```

`volume`、`rate`、`enable_ssml`、`seed` 等非具名参数通过 `extra_input` 字典传入。接口详情见 [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) 与 [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md)。

### Java SDK（DashScope ≥ 2.22.15）

核心类 `com.alibaba.dashscope.audio.http_tts.HttpSpeechSynthesizer`，参数经 `HttpSpeechSynthesisParam` Builder 构建：

| 方法 | 模式 | 返回 |
| --- | --- | --- |
| `callAndReturnAudio(param)` | 非流式 | `ByteBuffer` 完整音频数据 |
| `call(param)` | 非流式 | `HttpSpeechSynthesisResult`，`getAudioInfo().getUrl()` 取下载链接 |
| `streamCall(param, callback)` | 流式（异步） | 回调 `onEvent` / `onComplete` / `onError` |

无专用 Builder 方法的参数（如 `enable_ssml`、`seed`）用 `parameter(key, value)` 或 `parameters(Map)` 设置。详见 [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md)。

> **注意**：Qwen-TTS 的 Java 示例走的是 `MultiModalConversation` 类（流式要求 SDK ≥ 2.19.0），与 Qwen-Audio-TTS/CosyVoice 的 `HttpSpeechSynthesizer`（≥ 2.22.15）不是同一套接口，迁移时不要混用。参见 [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md)。

## 限制和注意事项

1. **地域**：Qwen-Audio-TTS 与 CosyVoice 的非实时合成功能仅在华北2（北京）可用，API Key 需使用该地域的 Key（与新加坡地域不通用）。
2. **域名迁移**：官方建议从 `dashscope.aliyuncs.com` 迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，以获得更好的性能与稳定性。Qwen-TTS / MiniMax 文档目前仍使用旧域名。
3. **音色与模型绑定**：自定义音色的 `model` 必须与创建音色时指定的目标模型一致；cosyvoice-v3.5 系列只能用自定义音色，cosyvoice-v2 只能用复刻（不支持音色设计）。
4. **LaTeX 转义**：JSON 中反斜杠须写成 `\\`；百炼系用单 `$` 包裹公式且无需开关，MiniMax 用双 `$$` 且需 `latex_read=true`。
5. **字级时间戳**：仅流式输出可用；复刻音色普遍支持，系统音色需查对应音色列表确认。
6. **language_hints**：虽为数组但仅首元素生效；它指定的是合成目标语言，与复刻样本音频的语种设置无关。
7. **计费**：MiniMax 按每万字符计价（hd 系列 3.5 元、turbo 系列 2 元），复刻音色 9.9 元在首次使用时收取，无免费额度；百炼系模型按 `usage.characters` 累计计费字符统计。
8. **长文本**：MiniMax 硬限制 10000 字符；所有模型对长文本都建议流式以降低首包延迟。流式场景可通过 MiniMax 的 `stream_options.exclude_aggregated_audio=true` 省去尾包中的完整音频拼接数据。

## 来源文档

- [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-qwen-audio-tts-api)
- [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-api-reference)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-java-sdk)
- [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-python-sdk)
- [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-cosyvoice-api)
- [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-other-models)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-python-sdk)



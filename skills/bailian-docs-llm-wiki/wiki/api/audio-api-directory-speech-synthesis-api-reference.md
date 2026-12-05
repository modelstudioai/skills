# audio api directory speech synthesis api reference

百炼平台非实时语音合成 API 将文本转换为音频，支持一次性返回完整音频文件链接或通过 SSE 流式接收音频块。当前提供 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 和 MiniMax 四类模型系列，均支持 HTTP API 调用，其中 Qwen-Audio-TTS 与 CosyVoice 另提供 Java / Python SDK。本文汇总各模型的接入方式、通用参数与差异点，便于开发者快速选型和集成。

## 支持的模型与接口

| 模型系列 | 模型 ID（示例） | 可用接口 |
| --- | --- | --- |
| Qwen-Audio-TTS | qwen-audio-3.1-tts-flash 等 | HTTP API、Java SDK、Python SDK |
| CosyVoice | cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-plus、cosyvoice-v3-flash、cosyvoice-v2 | HTTP API、Java SDK、Python SDK |
| Qwen-TTS | qwen3-tts-flash | HTTP API（含 SDK 示例） |
| MiniMax | MiniMax/speech-2.8-hd、speech-02-hd、speech-2.8-turbo、speech-02-turbo | HTTP API |

完整的目录结构见 [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md)，各系列的子页面分别为 [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md)、[CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) 和 [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md)。

### 音色来源

所有模型均支持三类音色：

- **系统音色**：从对应模型的音色列表中选择，`voice` 必须与 `model` 匹配。
- **声音复刻音色**：通过声音复刻 API 创建后填入返回的音色 ID。
- **声音设计音色**：通过声音设计 API 创建。

> **注意**：CosyVoice 系列存在限制——cosyvoice-v3.5-plus 和 cosyvoice-v3.5-flash 不支持系统音色；cosyvoice-v2 不支持音色设计，只能使用音色复刻创建自定义音色。使用自定义音色时，`model` 必须与创建音色时指定的目标模型一致。

## 接入端点与鉴权

Qwen-Audio-TTS 与 CosyVoice 使用统一的 TTS 端点：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
```

Qwen-TTS 与 MiniMax 使用多模态生成端点：

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

请求头统一为：

| Header | 说明 |
| --- | --- |
| `Authorization` | `Bearer <API Key>`，必填 |
| `Content-Type` | `application/json`，必填 |
| `X-DashScope-SSE` | 设为 `enable` 时启用 SSE 流式输出；省略则合成结束后一次返回 JSON |

> **注意**：Qwen-Audio-TTS 和 CosyVoice 的功能仅在华北2（北京）地域可用，官方建议从 `dashscope.aliyuncs.com` 迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 以获得更好的性能与稳定性。而 [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) 与 [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) 的示例仍使用旧域名 `dashscope.aliyuncs.com`，且提及新加坡地域的 API Key 配置，接入时请以对应文档为准。

## 关键参数

### Qwen-Audio-TTS / CosyVoice 通用参数

两者的请求体结构一致（`model` + `input.text` + `input.voice` + 可选参数），详见 [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) 与 [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md)。

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `model` | string | — | 必填，模型 ID |
| `text` | string | — | 必填，待合成文本，支持纯文本、SSML、LaTeX |
| `voice` | string | — | 必填，音色 ID |
| `format` | string | mp3 | mp3 / pcm / wav / opus |
| `sample_rate` | int | 22050 | 8000 / 12000 / 16000 / 22050 / 24000 / 44100 / 48000 Hz |
| `bit_rate` | int | 32 | 仅 opus 生效，范围 [6, 510] kbps |
| `volume` | int | 50 | [0, 100] |
| `rate` | float | 1.0 | 语速，[0.5, 2.0] |
| `pitch` | float | 1.0 | 音调，[0.5, 2.0] |
| `enable_ssml` | bool | false | text 为 SSML 格式时须设为 true |
| `word_timestamp_enabled` | bool | false | 字级时间戳，仅流式输出可用 |
| `seed` | int | 0 | [0, 65535]，相同参数下可复现合成结果 |
| `language_hints` | array[string] | — | 指定目标语言，仅第一个元素生效 |
| `instruction` | string | — | 控制方言、情感、角色的指令 |
| `enable_aigc_tag` | bool | false | 在 WAV/MP3/Opus 中嵌入 AIGC 隐性标识 |
| `enable_markdown_filter` | bool | false | 合成前将 Markdown 转为适合朗读的文本 |

> **注意**：HTTP API 文档中 `sample_rate` 支持 12000 Hz，但 Java SDK 与 Python SDK 文档列出的取值范围不含 12000（仅 8000/16000/22050/24000/44100/48000）。此外 opus 格式的采样率仅支持 8000、12000、16000、24000、48000 Hz。SDK 文档可能滞后于 HTTP API，以实际接口行为为准。

模型间的功能差异：

- `enable_aigc_tag` 及配套的 `aigc_propagator`、`aigc_propagate_id`：CosyVoice 侧仅 cosyvoice-v3-flash、cosyvoice-v3-plus、cosyvoice-v2 支持。
- `enable_markdown_filter`：cosyvoice-v2 不支持。
- `hot_fix`（拼音纠音 / 文本替换）：仅 Qwen-Audio-TTS 文档中列出。
- `language_hints`：Qwen-Audio-TTS 额外支持 `other` 代码（覆盖 50+ 小语种，适用于 qwen-audio-3.1-tts-flash）；CosyVoice 支持 zh/en/ja/ko 等 16 种语言代码。

### MiniMax 参数差异

MiniMax 的请求体结构与上述模型不同，音色和音频配置分别放在 `voice_setting` 与 `audio_setting` 对象中：

- `voice_setting.voice_id`：必填；混合音色时置空并设置 `timbre_weights`。
- `voice_setting.speed`：[0.5, 2.0]，默认 1.0；`vol`：(0.0, 10.0]，默认 1.0；`pitch`：整数 [-12, 12]，默认 0。
- `voice_setting.emotion`：happy / sad / angry / fearful / disgusted / surprised / calm / whisper（speech-2.8 系列不支持 whisper）。
- `voice_setting.latex_read`：开启 LaTeX 朗读，公式需用 `$$` 包裹，仅支持中文。
- `audio_setting.sample_rate`：默认 32000 Hz；`bitrate` 默认 128000，仅 mp3 生效。
- `stream_options.exclude_aggregated_audio`：流式结束帧是否省略完整拼接音频，设为 true 可减小尾包体积。
- 文本长度须小于 10000 字符，超过 3000 字符推荐流式输出。

计费方面，hd 系列 3.5 元/万字符，turbo 系列 2 元/万字符，无免费额度；复刻音色 9.9 元（首次使用复刻音色合成时收取）。

## 使用方式

### HTTP 调用

非流式：省略 `X-DashScope-SSE` 头，响应中通过 `output.audio.url` 下载完整音频（URL 有效期 24 小时，`expires_at` 为过期时间戳）。

流式：设置 `X-DashScope-SSE: enable`，逐个解析 SSE 事件的 `data:` JSON：

- `type=sentence-begin`：句子开始，读取 `output.original_text`。
- `type=sentence-synthesis`：音频块位于 `output.audio.data`（Base64），解码后按序追加到同一文件。
- `type=sentence-end`：句子结束，继续接收直到 `output.finish_reason` 为 `"stop"`。
- `usage.characters` 为累计计费字符数，以最后一个事件为准，**不要**将各事件用量相加。

### Java SDK

Qwen-Audio-TTS 与 CosyVoice 共用 `com.alibaba.dashscope.audio.http_tts.HttpSpeechSynthesizer` 类（SDK ≥ 2.22.15），通过 `HttpSpeechSynthesisParam` Builder 构建参数：

- `callAndReturnAudio(param)`：非流式，返回 `ByteBuffer` 音频数据。
- `call(param)`：非流式，返回结果对象，经 `getAudioInfo().getUrl()` 获取下载链接。
- `streamCall(param, callback)`：流式异步，实现 `ResultCallback` 的 `onEvent` / `onComplete` / `onError`。

无专用 Builder 方法的参数（如 `enable_ssml`）通过 `parameter(String key, Object value)` 设置。详见 [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) 与 [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md)。

> **注意**：Qwen-TTS 的 Java 示例使用的是 `MultiModalConversation` 类而非 `HttpSpeechSynthesizer`，且流式调用要求 SDK ≥ 2.19.0，与 Qwen-Audio-TTS/CosyVoice 的 ≥ 2.22.15 要求不同，请勿混用调用路径。

### Python SDK

DashScope Python SDK ≥ 2.0.1，通过 `client.audio.tts.http` 资源调用：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# 非流式：返回音频 URL
result = client.audio.tts.http.synthesize(text, model="qwen3-tts-flash", voice="Cherry")
print(result.audio_url, result.expires_at)

# 流式：chunk.audio 为已解码的音频字节
for chunk in client.audio.tts.http.stream(text, model="qwen3-tts-flash", voice="Cherry"):
    ...  # chunk.is_final 为 True 时携带整段音频 URL
```

`synthesize()` 为非流式（URL 返回），`stream()` 为流式（SSE 逐片返回）。`model`、`text`、`voice`、`format`、`sample_rate` 为具名参数，其余参数通过 `extra_input` 字典传入。详见 [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) 与 [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md)。

## 限制与注意事项

1. **地域限制**：Qwen-Audio-TTS 与 CosyVoice 仅华北2（北京）可用；API Key 按地域区分，北京与新加坡的 Key 不通用。
2. **SSML**：需显式设置 `enable_ssml=true`，且受模型、音色和接口范围限制，使用前查阅 SSML 使用限制文档。
3. **LaTeX**：Qwen-Audio-TTS / CosyVoice 用单 `$` 包裹公式即可自动朗读，无需额外参数；JSON 中反斜杠需转义为 `\\`。MiniMax 则需开启 `latex_read` 并用 `$$` 包裹。
4. **字级时间戳**：仅流式输出可用；复刻音色普遍支持，系统音色需查音色列表确认。
5. **`language_hints` 语义**：指定的是本次合成的目标语言，与复刻样本音频的语种无关；数组仅第一个元素生效，建议只传一个值。
6. **音频 URL 时效**：非流式返回的 URL 有效期 24 小时，需及时下载或转存。
7. **结果复现**：固定 `seed` 且模型版本、文本、音色及其他参数完全一致时才能复现相同合成结果。

## 来源文档

- [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-api-reference)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-java-sdk)
- [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-qwen-audio-tts-api)
- [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-python-sdk)
- [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-cosyvoice-api)
- [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-python-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-other-models)
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)



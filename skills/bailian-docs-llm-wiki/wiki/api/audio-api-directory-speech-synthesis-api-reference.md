# audio api directory speech synthesis api reference

百炼平台的非实时语音合成 API 将文本转换为音频，支持一次性返回完整音频文件链接或通过 SSE 流式接收音频块。当前提供 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 和 MiniMax 四类模型系列，均通过 HTTP API 调用，其中 Qwen-Audio-TTS 与 CosyVoice 另提供 Java / Python SDK 封装。本文汇总各系列的接入方式、关键参数与差异点，便于开发者选型和集成。

## 支持的模型与功能

根据 [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) 目录，非实时语音合成分为三个分支：

| 模型系列 | 代表模型 | 接入方式 | 主要特点 |
| --- | --- | --- | --- |
| Qwen-Audio-TTS | qwen-audio-3.1-tts-flash 等 | HTTP API、Java SDK、Python SDK | 多语种与方言音色、指令控制（`instruction`）、热词纠音（`hot_fix`） |
| CosyVoice | cosyvoice-v3.5-plus / v3.5-flash / v3-plus / v3-flash / v2 | HTTP API、Java SDK、Python SDK | 音色复刻与设计、字级时间戳、AIGC 隐性标识 |
| Qwen-TTS | qwen3-tts-flash | HTTP API（multimodal-generation 接口） | 轻量接入，支持 `language_type` 指定语言 |
| MiniMax | MiniMax/speech-2.8-hd、speech-02-hd、speech-2.8-turbo、speech-02-turbo | HTTP API | 情感控制（`emotion`）、混合音色（`timbre_weights`）、文本规范化 |

各系列均支持系统音色；Qwen-Audio-TTS 与 CosyVoice 还支持通过音色复刻或音色设计创建自定义音色，且合成时的 `model` 必须与创建音色时指定的目标模型一致。

> **注意**：cosyvoice-v3.5-plus 和 cosyvoice-v3.5-flash 不支持系统音色，只能使用自定义音色；cosyvoice-v2 不支持音色设计，创建自定义音色需使用音色复刻。详见 [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md)。

## 使用方式

### HTTP 端点

Qwen-Audio-TTS 与 CosyVoice 共用同一端点（业务空间专属域名）：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
```

Qwen-TTS 与 MiniMax 使用 multimodal-generation 端点：

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

请求头统一要求：

- `Authorization: Bearer <API Key>`（必填，API Key 需与地域匹配）
- `Content-Type: application/json`（必填）
- `X-DashScope-SSE: enable`（可选，启用后以 SSE 流式返回；省略则合成结束后一次返回 JSON）

> **注意**：Qwen-Audio-TTS 与 CosyVoice 的 SDK 文档明确说明功能仅在华北2（北京）地域可用，并建议从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 专属域名；而 [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) 与 MiniMax 的示例仍使用旧域名，且提及新加坡地域。不同模型的域名与地域支持范围不一致，接入前请以对应模型的文档为准。

### SDK 调用

Qwen-Audio-TTS 与 CosyVoice 的 SDK 接口完全一致：

**Java**（DashScope SDK ≥ 2.22.15），核心类 `com.alibaba.dashscope.audio.http_tts.HttpSpeechSynthesizer`：

- `callAndReturnAudio(param)`：非流式，返回 `ByteBuffer` 完整音频数据
- `call(param)`：非流式，返回结果对象，通过 `getAudioInfo().getUrl()` 获取音频下载 URL（有效期有限，`getExpiresAt()` 可查过期时间）
- `streamCall(param, callback)`：流式异步调用，回调需实现 `onEvent` / `onComplete` / `onError`

参数通过 `HttpSpeechSynthesisParam` Builder 构建；无专用 Builder 方法的参数用 `parameter(String key, Object value)` 设置。

**Python**（DashScope SDK ≥ 2.0.1），核心资源 `client.audio.tts.http`：

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# 非流式：返回音频 URL
result = client.audio.tts.http.synthesize(text, model="qwen3-tts-flash", voice="Cherry")
print(result.audio_url, result.expires_at)

# 流式：逐块返回已解码音频字节
for chunk in client.audio.tts.http.stream(text, model="qwen3-tts-flash", voice="Cherry"):
    ...  # chunk.audio 为 bytes；chunk.is_final 为 True 时携带整段音频 URL
```

`model`、`text`、`voice`、`format`、`sample_rate` 为具名参数，其余输入参数通过 `extra_input` 字典传入。

> **注意**：Qwen-TTS 的 Java 示例使用的是 `MultiModalConversation` 类而非 `HttpSpeechSynthesizer`，与 Qwen-Audio-TTS / CosyVoice 的 SDK 用法不同，不要混用。

## 关键参数

### Qwen-Audio-TTS / CosyVoice 通用参数

以下参数在两个系列的 HTTP API 中定义一致（详见 [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `model` | string | 是 | 模型 ID |
| `input.text` | string | 是 | 待合成文本，支持纯文本、SSML、LaTeX |
| `voice` | string | 是 | 音色 ID（系统音色或自定义音色） |
| `format` | string | 否 | `mp3`（默认）/ `pcm` / `wav` / `opus` |
| `sample_rate` | integer | 否 | 采样率，默认 22050 Hz |
| `bit_rate` | integer | 否 | 码率 [6, 510] kbps，默认 32，仅 `opus` 生效 |
| `volume` | integer | 否 | 音量 [0, 100]，默认 50 |
| `rate` | float | 否 | 语速 [0.5, 2.0]，默认 1.0 |
| `pitch` | float | 否 | 音调 [0.5, 2.0]，默认 1.0 |
| `enable_ssml` | boolean | 否 | 传入 SSML 文本时设为 `true` |
| `word_timestamp_enabled` | boolean | 否 | 字级时间戳，仅流式输出可用，默认 `false` |
| `seed` | integer | 否 | 随机种子 [0, 65535]，相同条件下可复现结果 |
| `language_hints` | array[string] | 否 | 目标语言提示，仅第一个元素生效 |
| `instruction` | string | 否 | 方言、情感、角色等指令控制 |
| `enable_aigc_tag` | boolean | 否 | 在 WAV/MP3/Opus 中嵌入 AIGC 隐性标识 |
| `enable_markdown_filter` | boolean | 否 | 合成前将 Markdown 转为适合朗读的文本 |

Qwen-Audio-TTS 额外支持 `hot_fix` 对象，用于纠正发音（`pronunciation` 指定拼音）或替换文本（`replace`）：

```json
{
  "hot_fix": {
    "pronunciation": [{"天气": "tian1 qi4"}],
    "replace": [{"今天": "金天"}]
  }
}
```

LaTeX 公式用一对 `$` 嵌入文本即可朗读（如 `$\frac{2}{7}$` 读作"七分之二"），JSON 中反斜杠需写成 `\\`，无需额外参数。

### MiniMax 参数差异

MiniMax 的参数结构与上述系列不同，采用 `voice_setting` / `audio_setting` 分组：

- `voice_setting.voice_id`（必填）；混合音色时置空并设置 `timbre_weights`
- `speed` [0.5, 2.0]、`vol` (0.0, 10.0]、`pitch` [-12, 12]（整数，语义与 Qwen 系列的浮点倍率不同）
- `emotion`：happy / sad / angry / fearful / disgusted / surprised / calm / whisper（speech-2.8 系列不支持 whisper）
- `audio_setting.sample_rate` 默认 32000 Hz；`bitrate` 默认 128000，仅 mp3 生效
- `latex_read`：开启后仅支持中文，公式需用 `$$` 包裹
- `stream_options.exclude_aggregated_audio`：流式结束帧是否省略完整拼接音频，设为 `true` 可减少尾包体积

计费方面，hd 系列 3.5 元/万字符，turbo 系列 2 元/万字符，无免费额度；音色复刻 9.9 元（首次使用复刻音色合成时收取）。

## 响应结构（Qwen-Audio-TTS / CosyVoice）

- 非流式：`output.audio.url` 为完整音频下载链接，**有效期 24 小时**，`expires_at` 为过期时间戳。
- 流式：每个 SSE 事件的 `data:` 行解析为 JSON，按 `output.type` 处理：
  - `sentence-begin`：句子开始，`original_text` 为句子文本
  - `sentence-synthesis`：`output.audio.data` 返回 Base64 编码音频块，解码后按顺序追加到同一文件
  - `sentence-end`：句子结束，返回累计 `usage`；继续接收直到 `finish_reason` 为 `"stop"`
- `usage.characters` 为累计计费字符数，**以最后一个事件为准，不要将各事件用量相加**。
- 开启 `word_timestamp_enabled` 后，`output.sentence.words` 包含每个字的 `begin_time` / `end_time`（毫秒）及位置索引。

## 限制和注意事项

1. **地域限制**：Qwen-Audio-TTS 与 CosyVoice 仅在华北2（北京）地域可用，API Key 需使用该地域的 Key。
2. **采样率约束**：`format` 为 `opus` 时，采样率仅支持 8000、12000、16000、24000、48000 Hz。
3. **文本长度**：MiniMax 单次请求文本须小于 10000 字符，超过 3000 字符推荐流式输出。
4. **功能支持范围因模型而异**：
   - AIGC 隐性标识：CosyVoice 仅 v3-flash、v3-plus、v2 支持；
   - Markdown 过滤：cosyvoice-v2 不支持；
   - 字级时间戳：仅流式可用，复刻音色普遍支持，系统音色需查对应音色列表确认。
5. **`language_hints` 只取数组第一个元素**，建议只传一个语言代码；该参数指定的是合成目标语言，与复刻样本音频的语种设置无关。
6. **自定义音色与模型绑定**：合成时的 `model` 必须与创建音色时的目标模型一致，否则无法使用。

> **注意**：HTTP API 文档中 `sample_rate` 可选值包含 12000 Hz，但 Java / Python SDK 文档列出的取值范围为 8000、16000、22050、24000、44100、48000（不含 12000）。两处描述不一致，使用 12000 Hz 时建议先以 HTTP API 实测验证。

> **注意**：Qwen-Audio-TTS 的 `language_hints` 支持 `other` 代码（覆盖保加利亚语、荷兰语等 50 余种小语种，适用于 qwen-audio-3.1-tts-flash），而 CosyVoice 的语言代码列表仅含 16 种主要语言，不含 `other`。跨模型迁移时需注意语言能力差异。

## 来源文档

- [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-api-reference)
- [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-qwen-audio-tts-api)
- [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-java-sdk)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-python-sdk)
- [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)
- [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-cosyvoice-api)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-other-models)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-python-sdk)
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)



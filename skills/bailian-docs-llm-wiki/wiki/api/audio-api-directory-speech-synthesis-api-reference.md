# audio api directory speech synthesis api reference

百炼非实时语音合成（TTS）提供 Qwen-Audio-TTS、CosyVoice、Qwen-TTS、MiniMax 四类模型接口，均支持"一次返回完整音频"与"SSE 流式分片返回"两种模式。Qwen-Audio-TTS 与 CosyVoice 共用同一套 HTTP 端点与 DashScope SDK 资源（`client.audio.tts.http` / `HttpSpeechSynthesizer`），Qwen-TTS 与 MiniMax 走多模态生成端点、参数结构不同。本页汇总各接口的模型清单、参数差异、调用方式与限制，便于选型和排错。

## 模型与接口总览

| 模型系列 | 模型 ID（示例） | HTTP 端点 | 调用文档 |
| --- | --- | --- | --- |
| Qwen-Audio-TTS | 如 `qwen-audio-3.1-tts-flash` | `/api/v1/services/audio/tts/SpeechSynthesizer` | [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) |
| CosyVoice | `cosyvoice-v3.5-plus`、`cosyvoice-v3.5-flash`、`cosyvoice-v3-plus`、`cosyvoice-v3-flash`、`cosyvoice-v2` | 同上 | [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) |
| Qwen-TTS | `qwen3-tts-flash` | `/api/v1/services/aigc/multimodal-generation/generation` | [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) |
| MiniMax | `MiniMax/speech-2.8-hd`、`MiniMax/speech-02-hd`、`MiniMax/speech-2.8-turbo`、`MiniMax/speech-02-turbo` | 同 Qwen-TTS | [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) |

目录入口见 [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) 与 [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md)。

## 使用方式

### HTTP

请求地址（以北京为例，`{WorkspaceId}` 为业务空间 ID）：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
```

Qwen-Audio-TTS 另提供新加坡（`ap-southeast-1`）、法兰克福（`eu-central-1`）端点；CosyVoice HTTP 文档仅列出北京端点。

请求头：

- `Authorization: Bearer <API Key>`（必填，API Key 需与地域匹配）
- `Content-Type: application/json`（必填）
- `X-DashScope-SSE: enable`（可选）：开启后按 SSE 逐块返回；省略则合成结束后一次性返回 JSON

### Java SDK（Qwen-Audio-TTS / CosyVoice）

包路径 `com.alibaba.dashscope.audio.http_tts.HttpSpeechSynthesizer`，SDK 版本需 ≥ 2.22.15。参数用 `HttpSpeechSynthesisParam` 的 Builder 构建，无专用 Builder 方法的参数通过 `parameter(key, value)` / `parameters(Map)` 设置。

| 方法 | 返回 | 说明 |
| --- | --- | --- |
| `callAndReturnAudio(param)` | `ByteBuffer` | 非流式，直接返回音频字节，`remaining()` 取大小 |
| `call(param)` | `HttpSpeechSynthesisResult` | 非流式，`getAudioInfo().getUrl()` 取下载链接，`getExpiresAt()` 取过期时间 |
| `streamCall(param, callback)` | void（异步） | 流式，回调 `onEvent` / `onComplete` / `onError`；`result.hasAudioData()`、`getAudioDataSize()` 判断分片 |

详见 [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) 与 [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md)。

### Python SDK

DashScope Python SDK ≥ 2.0.1，资源路径 `client.audio.tts.http`：`synthesize()` 非流式（返回 URL），`stream()` 流式（SSE 分片）。`model`、`text`、`voice`、`format`、`sample_rate` 为具名参数，其余参数通过 `extra_input` 字典传入。

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
result = client.audio.tts.http.synthesize(text, model="qwen3-tts-flash", voice="Cherry")
print(result.audio_url, result.audio_id, result.expires_at)
```

参考 [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md)。

## 关键参数

### Qwen-Audio-TTS / CosyVoice 公共参数

| 参数 | 类型 | 必填 | 默认 / 取值 |
| --- | --- | --- | --- |
| `model` | string | 是 | 模型 ID |
| `input.text` | string | 是 | 纯文本；SSML 需配 `enable_ssml`；LaTeX 用一对 `$` 包裹（JSON 中 `\` 写作 `\\`） |
| `input.voice` | string | 是 | 系统音色或复刻/设计音色 ID，须与 `model` 匹配 |
| `format` | string | 否 | `mp3`（默认）/ `pcm` / `wav` / `opus` |
| `sample_rate` | int | 否 | 22050（默认）；8000/12000/16000/22050/24000/44100/48000 |
| `bit_rate` | int | 否 | 32，范围 [6, 510]，**仅 `opus` 生效** |
| `volume` | int | 否 | 50，范围 [0, 100] |
| `rate` | float | 否 | 1.0，范围 [0.5, 2.0] |
| `pitch` | float | 否 | 1.0，范围 [0.5, 2.0] |
| `enable_ssml` | bool | 否 | false |
| `word_timestamp_enabled` | bool | 否 | false，**仅流式**，读取 `output.sentence.words` |
| `seed` | int | 否 | 0，范围 [0, 65535]，同参数同 seed 可复现 |
| `language_hints` | array[string] | 否 | 目标语言提示，如 `["en"]`；**仅第一个元素生效** |
| `instruction` | string | 否 | 方言/情感/角色等指令控制 |
| `enable_aigc_tag` | bool | 否 | false，在 WAV/MP3/Opus 中嵌入 AIGC 隐性标识 |
| `aigc_propagator` / `aigc_propagate_id` | string | 否 | 仅 `enable_aigc_tag=true` 生效，默认阿里云 UID / 本次 Request ID |
| `enable_markdown_filter` | bool | 否 | false，合成前将 Markdown 转为可朗读文本 |

Qwen-Audio-TTS 额外支持 `hot_fix`（`pronunciation` 指定拼音、`replace` 替换原词）：

```json
{"hot_fix": {"pronunciation": [{"天气": "tian1 qi4"}], "replace": [{"今天": "金天"}]}}
```

### Qwen-TTS

`input.text`（最长 600 字符）、`input.voice`（如 `Cherry`）、`input.language_type`（默认 `Auto`，可指定 `Chinese`/`English`/`German`/`Italian`/`Portuguese`/`Spanish`/`Japanese`/`Korean`/`French`/`Russian`；单一语种指定后质量优于 `Auto`）。

### MiniMax

参数按对象分组，与上述模型不通用：

- `input.text`：长度 < 10000 字符，> 3000 字符建议流式。
- `input.voice_setting`：`voice_id`（混合音色时置空并配 `timbre_weights`）、`speed` [0.5, 2.0]、`vol` (0.0, 10.0]、`pitch` 整数 [-12, 12]、`emotion`（`happy`/`sad`/`angry`/`fearful`/`disgusted`/`surprised`/`calm`/`whisper`）、`text_normalization`、`latex_read`（公式首尾加 `$$`，开启后强制 `language_boost=Chinese`）。
- `input.audio_setting`：`sample_rate` 默认 32000（8000/16000/22050/24000/32000/44100）、`bitrate` 默认 128000。
- `input.stream_options.exclude_aggregated_audio`：默认 false（结束帧返回拼接后的完整 hex 音频）；设为 true 则结束帧 `audio` 为空，需客户端自行拼接，可减小尾包体积。仅流式生效。

## 响应结构（Qwen-Audio-TTS / CosyVoice）

- `request_id`：请求唯一标识。
- `output.finish_reason`：`"null"` 进行中，`"stop"` 正常结束（流式收到后可停止读取）。
- `output.type`（仅流式句子事件）：`sentence-begin`（读 `output.original_text`）、`sentence-synthesis`（音频块在 `output.audio.data`）、`sentence-end`（返回句子文本与累计 `usage`，需继续接收直到 `finish_reason="stop"`）。
- `output.audio.data`：Base64 音频块，按接收顺序解码追加写入同一文件；非流式为空。
- `output.audio.url` / `id` / `expires_at`：完整音频 URL，**有效期 24 小时**。
- `output.sentence.words[]`：`text`、`begin_index`（从 0）、`end_index`（从 1）、`begin_time` / `end_time`（毫秒）。

## 限制与注意事项

**地域与域名**

> **注意**：Java/Python SDK 文档均标注"仅在华北2（北京）地域可用"，而 [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) 已列出新加坡与法兰克福端点。跨地域调用请以 HTTP 文档及"非实时语音合成"用户指南中的模型-地域对照为准，SDK 文档的地域说明可能滞后。

> **注意**：官方建议从 `dashscope.aliyuncs.com` 迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，但 Qwen-TTS 的 Java/curl 示例与 MiniMax 文档仍使用旧域名。新代码建议直接使用专属域名，并保证 API Key 与地域一致（北京与新加坡的 Key 不通用）。

**参数取值差异**

> **注意**：HTTP 文档的 `sample_rate` 包含 12000 Hz，而 Java/Python SDK 文档的取值列表未列出 12000。使用 SDK 传 12000 前请实测；`format=opus` 时采样率仅支持 8000、12000、16000、24000、48000 Hz。

> **注意**：音量/音调语义在不同模型间不一致：Qwen-Audio-TTS/CosyVoice 为 `volume` [0,100]、`pitch` [0.5,2.0]；MiniMax 为 `vol` (0,10]、`pitch` 整数 [-12,12]。切换模型时不能直接复用数值。

**模型能力约束**

- `cosyvoice-v3.5-plus` / `cosyvoice-v3.5-flash` 不支持系统音色，必须使用自定义音色。
- `cosyvoice-v2` 不支持音色设计（需用音色复刻），也不支持 `enable_markdown_filter`。
- AIGC 隐性标识（`enable_aigc_tag` 及相关字段）在 CosyVoice 侧仅 `cosyvoice-v3-flash`、`cosyvoice-v3-plus`、`cosyvoice-v2` 支持。
- `word_timestamp_enabled` 仅流式可用；复刻音色支持，系统音色需查对应音色列表；其他模型的复刻音色不支持。
- MiniMax `speech-2.8-hd` / `speech-2.8-turbo` 不支持 `emotion=whisper`。
- 自定义音色的 `model` 必须与创建音色时指定的目标模型一致；`language_hints` 只影响本次合成语言，与复刻样本音频语种无关。
- SSML 需 `enable_ssml=true`，且受模型、音色、接口范围限制；LaTeX 无需额外开关（MiniMax 例外，需 `latex_read=true`）。

**计费与额度（MiniMax）**

- `speech-2.8-hd` / `speech-02-hd`：3.5 元/万字符；`speech-2.8-turbo` / `speech-02-turbo`：2 元/万字符。
- 复刻音色 9.9 元/个，在首次使用该复刻音色合成时收取；无免费额度。

**工程建议**

- 对首包延迟敏感的场景使用流式（`X-DashScope-SSE: enable` 或 `streamCall` / `stream()`）。
- 非流式返回的 URL 有效期有限（24 小时），需长期保存的音频应及时下载落盘。
- 需要可复现结果时固定 `seed`，并保证模型版本、文本、音色及其他参数完全一致。

## 来源文档

- [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-api-reference)
- [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-qwen-audio-tts-api)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-java-sdk)
- [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-python-sdk)
- [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-cosyvoice-api)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk)
- [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-python-sdk)
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-other-models)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)



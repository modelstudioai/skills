# audio api directory speech synthesis api reference

百炼平台的非实时语音合成 API 将文本转换为音频，支持一次性返回完整音频文件链接或通过 SSE 逐块接收音频数据。当前提供 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 和 MiniMax 四类模型系列，均通过 HTTP API 或 DashScope SDK（Java / Python）调用。本文汇总各模型的接入方式、关键参数与使用限制，便于开发者快速选型和集成。

## 支持的模型与功能概览

| 模型系列 | 代表模型 ID | 调用接口 | SDK 支持 | 特色能力 |
|---|---|---|---|---|
| **Qwen-Audio-TTS** | qwen-audio-3.1-tts-flash 等 | 专属 TTS HTTP 端点 | Java ≥2.22.15 / Python ≥2.0.1 | SSML、LaTeX、热词纠音（hot_fix）、Markdown 过滤、多语种/方言 language_hints、AIGC 隐性标识 |
| **CosyVoice** | cosyvoice-v3.5-plus / v3.5-flash / v3-plus / v3-flash / v2 | 专属 TTS HTTP 端点 | Java ≥2.22.15 / Python ≥2.0.1 | SSML、LaTeX、指令控制（instruction）、字级时间戳、AIGC 隐性标识（部分模型） |
| **Qwen-TTS** | qwen3-tts-flash | multimodal-generation 端点 | Java ≥2.19.0 / Python ≥2.0.1 | 轻量调用，支持流式与非流式 |
| **MiniMax** | MiniMax/speech-2.8-hd / speech-02-hd / speech-2.8-turbo / speech-02-turbo | multimodal-generation 端点 | HTTP API | 情感控制（emotion）、混合音色（timbre_weights）、LaTeX 朗读、文本规范化 |

详细模型目录见 [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md)。

## 接入端点与地域

### Qwen-Audio-TTS / CosyVoice

这两类模型共用相同的 HTTP 端点路径：

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
```

> **注意**：Qwen-Audio-TTS 和 CosyVoice 的 HTTP API 及 SDK 文档均标注**仅在华北2（北京）地域可用**。建议从旧域名 `dashscope.aliyuncs.com` 迁移至业务空间专属域名 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，以获得更好的性能和稳定性。

### Qwen-TTS / MiniMax

这两类模型使用 multimodal-generation 通用端点：

```
POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
```

> **注意**：Qwen-TTS 的 curl 示例仍使用 `dashscope.aliyuncs.com`，而 Qwen-Audio-TTS / CosyVoice 已迁移至业务空间专属域名。两类模型的端点路径不同（`audio/tts/SpeechSynthesizer` vs `aigc/multimodal-generation/generation`），请勿混用。

### 请求头

所有模型均需设置以下请求头：

| Header | 值 | 说明 |
|---|---|---|
| `Authorization` | `Bearer <API Key>` | 必填，使用对应地域的 API Key |
| `Content-Type` | `application/json` | 必填 |
| `X-DashScope-SSE` | `enable`（可选） | 设置后启用 SSE 流式输出；省略则同步返回完整结果 |

## 关键参数

### 通用必填参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `model` | string | 模型 ID，如 `cosyvoice-v3.5-plus`、`qwen-audio-3.1-tts-flash` |
| `input.text` | string | 待合成文本。支持纯文本、SSML（需开启 `enable_ssml`）和 LaTeX（用 `$...$` 包裹公式） |
| `input.voice` | string | 音色 ID。可使用系统音色或通过声音复刻/声音设计创建的自定义音色。**自定义音色的目标模型必须与 `model` 一致** |

### 音频输出参数（Qwen-Audio-TTS / CosyVoice）

| 参数 | 默认值 | 取值范围 | 备注 |
|---|---|---|---|
| `format` | mp3 | mp3 / pcm / wav / opus | — |
| `sample_rate` | 22050 | 8000, 12000, 16000, 22050, 24000, 44100, 48000 | opus 格式仅支持 8000/12000/16000/24000/48000 |
| `bit_rate` | 32 | [6, 510] kbps | 仅 opus 格式生效 |
| `volume` | 50 | [0, 100] | — |
| `rate` | 1.0 | [0.5, 2.0] | 语速 |
| `pitch` | 1.0 | [0.5, 2.0] | 音调 |

> **注意**：Java SDK 文档中 `sampleRate` 的取值列表未包含 12000 Hz，但 HTTP API 文档明确列出该值。以 [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) 和 [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) 中的完整列表为准。

### 高级功能参数

| 参数 | 适用模型 | 说明 |
|---|---|---|
| `enable_ssml` | Qwen-Audio-TTS / CosyVoice | 设为 `true` 时 text 需传入 SSML 格式 |
| `word_timestamp_enabled` | Qwen-Audio-TTS / CosyVoice | 仅流式输出可用，返回字级起止时间戳 |
| `seed` | Qwen-Audio-TTS / CosyVoice | [0, 65535]，相同参数+seed 可复现结果 |
| `language_hints` | Qwen-Audio-TTS / CosyVoice | 指定目标语言代码（数组，仅首元素生效） |
| `instruction` | Qwen-Audio-TTS / CosyVoice | 控制方言、情感、角色的自然语言指令 |
| `hot_fix` | Qwen-Audio-TTS | 热词纠音：`pronunciation`（拼音）和 `replace`（文本替换） |
| `enable_markdown_filter` | Qwen-Audio-TTS / CosyVoice（v2 除外） | 合成前将 Markdown 转为适合朗读的文本 |
| `enable_aigc_tag` | Qwen-Audio-TTS / CosyVoice（v3-flash/v3-plus/v2） | 在音频中嵌入 AIGC 隐性标识 |

### MiniMax 特有参数

MiniMax 的请求体结构与上述模型不同，核心参数嵌套在 `voice_setting` 和 `audio_setting` 中：

- **`voice_setting.voice_id`**（必填）：音色 ID
- **`voice_setting.speed`**：语速 [0.5, 2.0]，默认 1.0
- **`voice_setting.vol`**：音量 (0.0, 10.0]，默认 1.0
- **`voice_setting.pitch`**：音高 [-12, 12]，默认 0
- **`voice_setting.emotion`**：情感标签（happy / sad / angry / fearful / disgusted / surprised / calm / whisper）。speech-2.8 系列不支持 whisper
- **`audio_setting.sample_rate`**：默认 32000 Hz
- **`audio_setting.format`**：默认 mp3
- **文本长度限制**：< 10000 字符；超过 3000 字符建议使用流式输出

详见 [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md)。

## 使用方式

### HTTP API 调用

非流式调用省略 `X-DashScope-SSE` 头，响应中通过 `output.audio.url` 获取完整音频下载链接（有效期 24 小时）。流式调用设置 `X-DashScope-SSE: enable`，通过 SSE 事件逐块接收 Base64 编码的音频数据（`output.audio.data`），解码后按顺序拼接即可得到完整音频。

流式响应中的句子事件类型：
- `sentence-begin`：句子开始，携带 `original_text`
- `sentence-synthesis`：返回音频块
- `sentence-end`：句子结束，携带累计用量

当 `output.finish_reason` 为 `"stop"` 时表示合成完成。**用量以最后一个事件为准，不要累加各事件的 usage。**

### Java SDK

Qwen-Audio-TTS 和 CosyVoice 共用 `HttpSpeechSynthesizer` 类（包路径 `com.alibaba.dashscope.audio.http_tts`），SDK 版本需 ≥2.22.15：

```java
HttpSpeechSynthesizer synthesizer = new HttpSpeechSynthesizer();
HttpSpeechSynthesisParam param = HttpSpeechSynthesisParam.builder()
    .model("cosyvoice-v3.5-plus")
    .text("你好，世界")
    .voice("your-voice-id")
    .build();

// 非流式 - 返回音频字节
ByteBuffer audio = synthesizer.callAndReturnAudio(param);

// 非流式 - 返回音频 URL
HttpSpeechSynthesisResult result = synthesizer.call(param);
String url = result.getAudioInfo().getUrl();

// 流式 - 回调接收音频分片
synthesizer.streamCall(param, new ResultCallback<HttpSpeechSynthesisResult>() {
    public void onEvent(HttpSpeechSynthesisResult r) { /* 处理音频分片 */ }
    public void onComplete() { /* 合成完成 */ }
    public void onError(Exception e) { /* 错误处理 */ }
});
```

Qwen-TTS 的 Java SDK 使用 `MultiModalConversation` 类，接口不同，详见 [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md)。

### Python SDK

Qwen-Audio-TTS 和 CosyVoice 通过 `client.audio.tts.http` 资源调用，SDK 版本需 ≥2.0.1：

```python
import dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# 非流式
result = client.audio.tts.http.synthesize(
    "你好，世界", model="cosyvoice-v3.5-plus", voice="your-voice-id"
)
print(result.audio_url)

# 流式
for chunk in client.audio.tts.http.stream(
    "你好，世界", model="cosyvoice-v3.5-plus", voice="your-voice-id"
):
    # chunk.audio 为已解码的音频字节
    pass
```

## 限制与注意事项

### 模型与音色约束

- **cosyvoice-v3.5-plus / v3.5-flash** 不支持系统音色，必须使用自定义音色（复刻或设计）。
- **cosyvoice-v2** 不支持音色设计，创建自定义音色时请使用音色复刻。
- **cosyvoice-v2** 不支持 Markdown 过滤（`enable_markdown_filter`）。
- 自定义音色的目标模型必须与请求中的 `model` 一致，否则合成会失败。

### 地域与域名

> **注意**：Qwen-Audio-TTS 和 CosyVoice 的所有 SDK 文档均声明功能仅在华北2（北京）地域可用，且推荐使用业务空间专属域名。而 Qwen-TTS 和 MiniMax 的示例仍使用 `dashscope.aliyuncs.com`。开发者应根据所选模型确认正确的端点地址。

### 采样率差异

> **注意**：HTTP API 文档列出的采样率包含 12000 Hz，但 Java SDK 和 Python SDK 的参数表中均未列出该值。如需使用 12000 Hz（例如 opus 格式），建议直接通过 HTTP API 调用或确认 SDK 版本是否已支持。

### 其他要点

- `language_hints` 虽为数组类型，但当前仅处理第一个元素，建议只传入一个语言代码。
- `word_timestamp_enabled` 仅在流式输出模式下生效；系统音色是否支持需查阅对应音色列表。
- MiniMax 文本长度上限为 10000 字符，超过 3000 字符推荐流式输出以降低延迟。
- MiniMax 的 `latex_read` 功能仅支持中文，开启后会自动将 `language_boost` 设为 Chinese。
- 非流式返回的音频 URL 有效期为 24 小时，请及时下载。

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



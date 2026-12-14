# audio api directory speech synthesis api reference

百炼平台提供多种非实时语音合成（TTS）模型，包括 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 及 MiniMax 等，支持 HTTP API、Java SDK 和 Python SDK 调用。开发者可通过配置音色、语速、情感指令及 SSML/LaTeX 格式，实现高质量的多语种文本转音频服务，并支持流式与非流式两种输出模式。

## 支持的模型与功能

目前主要支持以下三类语音合成模型系列，各模型在音色支持、地域可用性及特定功能上存在差异：

1.  **Qwen-Audio-TTS**：
    *   支持系统音色、声音复刻及声音设计音色。
    *   支持多语种与方言（通过 `language_hints` 指定），部分模型如 `qwen-audio-3.1-tts-flash` 支持更广泛的语种。
    *   支持 SSML 标签控制停顿、发音，以及 LaTeX 公式朗读。
    *   参考文档：[Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md)

2.  **CosyVoice**：
    *   包含 `cosyvoice-v3.5-plus/flash`、`v3-plus/flash` 及 `v2` 等版本。
    *   **注意**：`cosyvoice-v3.5-plus` 和 `cosyvoice-v3.5-flash` **不支持**系统音色，仅支持自定义音色；`cosyvoice-v2` **不支持**音色设计功能，仅支持声音复刻。
    *   参考文档：[CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md)

3.  **其他模型 (Qwen-TTS & MiniMax)**：
    *   **Qwen-TTS**：主要使用 `qwen3-tts-flash` 等模型，支持多语种混合输入，最大输入长度通常为 600 字符。
    *   **MiniMax**：支持 `speech-2.8-hd/turbo` 等模型，具备情感控制（happy, sad, angry 等）及文本规范化功能。
    *   参考文档：[其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md)

## 关键参数说明

所有模型均通过 `model`、`input.text` 和 `input.voice` 进行基础配置，但具体可选参数因模型而异。以下是通用及核心参数：

| 参数 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `model` | string | 是 | 模型 ID，如 `qwen-audio-tts`, `cosyvoice-v3-plus`, `qwen3-tts-flash` 等。 |
| `text` | string | 是 | 待合成文本。支持纯文本、SSML（需开启 `enable_ssml`）或 LaTeX 公式。 |
| `voice` | string | 是 | 音色 ID。可填系统音色名或自定义音色 ID。**注意**：自定义音色的目标模型必须与创建时一致。 |
| `format` | string | 否 | 音频编码格式。可选 `mp3` (默认), `pcm`, `wav`, `opus`。 |
| `sample_rate` | integer | 否 | 采样率 (Hz)。常见值：8000, 16000, 22050 (默认), 24000, 44100, 48000。<br>**限制**：若 `format` 为 `opus`，仅支持 8000, 12000, 16000, 24000, 48000 Hz。 |
| `rate` / `speed` | float | 否 | 语速倍率。范围通常为 `[0.5, 2.0]`，默认 `1.0`。 |
| `volume` / `vol` | int/float | 否 | 音量。Qwen/CosyVoice 范围为 `[0, 100]` (默认 50)；MiniMax 范围为 `(0.0, 10.0]` (默认 1.0)。 |
| `pitch` | float/int | 否 | 音调。Qwen/CosyVoice 范围 `[0.5, 2.0]`；MiniMax 范围 `[-12, 12]`。 |
| `language_hints` | array | 否 | 指定目标语言代码（如 `zh`, `en`）。用于优化数字、符号或小语种的朗读效果。当前版本仅处理数组第一个元素。 |
| `instruction` | string | 否 | 控制方言、情感或角色的指令（主要适用于 Qwen-Audio-TTS 和 CosyVoice）。 |
| `enable_ssml` | boolean | 否 | 是否启用 SSML 解析。设为 `true` 时，`text` 需符合 SSML 规范。 |
| `word_timestamp_enabled` | boolean | 否 | 是否返回字级时间戳。**仅支持[流式输出](../concepts/streaming-output.md)**。 |

> **注意**：不同模型对参数的支持程度不同。例如，`bit_rate` 仅在 `format=opus` 时生效；`enable_aigc_tag` 在 CosyVoice 中仅部分版本支持，且需配合 `aigc_propagator` 使用。

## 使用方式

### 1. HTTP API 调用

所有模型均支持标准的 POST 请求。需根据地域选择正确的 Endpoint，并在 Header 中携带 API Key。

*   **Endpoint 示例**：
    *   华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer` (Qwen/CosyVoice)
    *   新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`
    *   Qwen-TTS/MiniMax 可能使用不同的路径，如 `/api/v1/services/aigc/multimodal-generation/generation`，请参照具体模型文档。
*   **Headers**：
    *   `Authorization`: `Bearer <API_KEY>`
    *   `Content-Type`: `application/json`
    *   `X-DashScope-SSE`: `enable` (可选，用于流式接收)

### 2. SDK 调用

推荐使用 DashScope SDK 简化开发。

*   **Python SDK**：
    *   安装版本需 ≥ 2.0.1。
    *   使用 `client.audio.tts.http.synthesize()` (非流式) 或 `.stream()` (流式)。
    *   参考文档：[Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md)

*   **Java SDK**：
    *   安装版本需 ≥ 2.22.15。
    *   使用 `HttpSpeechSynthesizer` 类。
    *   方法：`callAndReturnAudio()` (返回 ByteBuffer), `call()` (返回 URL), `streamCall()` (回调模式)。
    *   参考文档：[Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md)

## 限制与注意事项

1.  **地域可用性**：
    *   大部分高级功能（如声音复刻、特定音色）仅在 **华北2（北京）** 地域完全可用。
    *   新加坡和德国法兰克福地域支持部分模型，但功能集可能受限。
    *   **建议**：阿里云百炼已推出业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com`，相比通用的 `dashscope.aliyuncs.com` 具有更高的稳定性和性能，强烈建议迁移至专属域名。

2.  **音频 URL 有效期**：
    *   非流式调用返回的音频下载 URL 通常有效期为 **24 小时**。请在过期前完成下载或转存。

3.  **SSML 与 LaTeX**：
    *   使用 SSML 时必须显式设置 `enable_ssml=true`。
    *   LaTeX 公式可直接嵌入文本（如 `$\frac{2}{7}$`），无需额外参数，但在 JSON 字符串中反斜杠需转义为 `\\`。

4.  **[流式输出](../concepts/streaming-output.md)特性**：
    *   流式模式下，音频以 Base64 编码的分块形式返回。客户端需按顺序解码并拼接字节流。
    *   `word_timestamp_enabled` 仅在流式模式下有效。
    *   MiniMax 模型在流式结束时，可通过 `stream_options.exclude_aggregated_audio` 控制是否返回完整音频数据，以减少尾包体积。

5.  **AIGC 标识**：
    *   部分模型支持在 WAV/MP3/Opus 中嵌入 AIGC 隐性标识 (`enable_aigc_tag`)，用于合规追踪。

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
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)



# audio api directory speech synthesis api reference

百炼平台提供多种非实时语音合成（TTS）模型，包括 Qwen-Audio-TTS、CosyVoice、Qwen-TTS 及 MiniMax，支持通过 HTTP API、Python SDK 和 Java SDK 进行调用。这些接口允许开发者将文本转换为音频文件，支持流式与非流式输出、SSML/LaTeX 格式解析、自定义音色复刻以及多语言混合朗读等功能。

## 支持的模型与功能概览

目前主要支持以下四类语音合成模型，各模型在音色支持、地域可用性及特定功能上存在差异：

1.  **Qwen-Audio-TTS**：
    *   支持系统音色与自定义音色（复刻/设计）。
    *   支持 SSML 标签控制、LaTeX 公式朗读、字级时间戳返回。
    *   支持 AIGC 隐性标识嵌入。
    *   详见 [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md)。

2.  **CosyVoice**：
    *   包含 `cosyvoice-v3.5-plus`、`v3.5-flash`、`v3-plus`、`v3-flash`、`v2` 等版本。
    *   **注意**：`cosyvoice-v3.5-plus` 和 `cosyvoice-v3.5-flash` **不支持**系统音色，仅支持自定义音色；`cosyvoice-v2` **不支持**音色设计功能，仅支持音色复刻。
    *   部分旧版本或特定模型对 Markdown 过滤、AIGC 标识的支持情况不同，需查阅具体文档。
    *   详见 [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md)。

3.  **Qwen-TTS (qwen3-tts-flash)**：
    *   属于“其他模型”类别，主要通过多模态生成接口调用。
    *   支持多语种混合输入，最大输入长度限制为 600 字符。
    *   详见 [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md)。

4.  **MiniMax**：
    *   支持 `speech-2.8-hd`、`speech-02-hd`、`speech-2.8-turbo`、`speech-02-turbo` 等模型。
    *   支持情感控制（happy, sad, angry 等）、语速、音量、音高调节。
    *   文本长度限制小于 10000 字符，超过 3000 字符推荐流式输出。
    *   详见 [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md)。

## 关键参数说明

尽管不同模型的底层实现略有差异，但核心请求参数具有高度一致性。以下是通用及关键参数的定义：

### 基础参数
*   **model** (string, 必填): 指定使用的模型 ID，如 `qwen-audio-tts`、`cosyvoice-v3-plus`、`qwen3-tts-flash` 或 `MiniMax/speech-2.8-hd`。
*   **text** (string, 必填): 待合成的文本内容。
    *   支持纯文本、SSML 标记语言（需设置 `enable_ssml=true`）以及 LaTeX 公式（直接嵌入 `$...$` 或 `$$...$$`，无需额外参数，但 JSON 中反斜杠需转义）。
*   **voice** (string, 必填): 音色 ID。
    *   系统音色：从对应模型的音色列表中选择。
    *   自定义音色：使用声音复刻或声音设计生成的 ID。**注意**：创建音色时指定的目标模型必须与合成时使用的 `model` 一致。

### 音频格式与控制参数
*   **format** (string, 可选): 音频编码格式。常见选项包括 `mp3`（默认）、`pcm`、`wav`、`opus`。
    *   **注意**：当 `format` 为 `opus` 时，采样率通常受限（如仅支持 8000, 12000, 16000, 24000, 48000 Hz），且 `bit_rate` 参数生效。
*   **sample_rate** (integer, 可选): 采样率（Hz）。常见值包括 8000, 16000, 22050（默认）, 24000, 44100, 48000。
*   **volume** (integer/float, 可选): 音量。Qwen/CosyVoice 通常为 `[0, 100]`，MiniMax 为 `(0.0, 10.0]`。
*   **rate** / **speed** (float, 可选): 语速。范围通常为 `[0.5, 2.0]`。
*   **pitch** (float/integer, 可选): 音调。Qwen/CosyVoice 通常为 `[0.5, 2.0]`，MiniMax 为 `[-12, 12]`。

### 高级功能参数
*   **language_hints** (array[string], 可选): 指定目标语言代码（如 `zh`, `en`, `ja` 等），用于优化数字、符号或小语种的朗读效果。当前版本通常仅处理数组中的第一个元素。
*   **word_timestamp_enabled** (boolean, 可选): 是否返回字级时间戳。**仅在流式输出模式下可用**。需确认所选音色是否支持此功能。
*   **seed** (integer, 可选): 随机种子 `[0, 65535]`。相同参数下使用相同 seed 可复现结果。
*   **enable_aigc_tag** (boolean, 可选): 是否在音频中嵌入 AIGC 隐性标识。
    *   **注意**：并非所有模型都支持此功能（例如 CosyVoice 的某些版本或 MiniMax 可能不支持或行为不同），请参照具体模型文档。
*   **instruction** (string, 可选): 用于控制方言、情感或角色风格的指令（主要适用于 Qwen-Audio-TTS 和 CosyVoice 的部分模型）。

## 使用方式

### 1. HTTP API 调用
所有模型均支持标准的 RESTful HTTP POST 请求。

*   **Endpoint**:
    *   Qwen-Audio-TTS / CosyVoice: `https://{WorkspaceId}.{Region}.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`
    *   Qwen-TTS / MiniMax: `https://{WorkspaceId}.{Region}.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation` (或 MiniMax 专用路径)
    *   **地域支持**: 华北2（北京）、新加坡、德国（法兰克福）等，具体取决于模型。SDK 调用建议迁移至业务空间专属域名以提升稳定性。
*   **Headers**:
    *   `Authorization`: `Bearer <API Key>`
    *   `Content-Type`: `application/json`
    *   `X-DashScope-SSE`: `enable` (若需流式返回)
*   **响应模式**:
    *   **非流式**: 返回完整 JSON，包含音频 URL（有效期通常 24 小时）或 Base64 数据。
    *   **流式**: 通过 SSE 事件逐步返回音频块（Base64 编码）及元数据（如句子开始/结束、时间戳）。

### 2. SDK 调用
推荐使用 DashScope SDK 简化开发。

*   **Python SDK**:
    *   资源路径：`client.audio.tts.http`
    *   方法：`synthesize()` (非流式), `stream()` (流式)
    *   版本要求：≥ 2.0.1
    *   示例参见 [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md)。
*   **Java SDK**:
    *   类：`HttpSpeechSynthesizer`
    *   方法：`callAndReturnAudio()`, `call()`, `streamCall()`
    *   版本要求：≥ 2.22.15
    *   示例参见 [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md)。

## 限制与注意事项

> **注意**：
> 1. **地域可用性差异**：部分 SDK 功能或特定模型（如 Qwen-Audio-TTS 的某些特性）可能仅在华北2（北京）地域完全可用，其他地域可能存在功能缺失或延迟差异。调用前请务必确认目标模型在当前地域的支持情况。
> 2. **音色兼容性**：自定义音色（复刻/设计）与模型强绑定。例如，为 `cosyvoice-v2` 创建的复刻音色不能用于 `qwen-audio-tts`。此外，`cosyvoice-v3.5` 系列不支持系统音色，必须使用自定义音色。
> 3. **参数冲突与约束**：
>    - `bit_rate` 仅在 `format=opus` 时生效。
>    - `word_timestamp_enabled` 仅在流式模式下有效，且依赖音色支持。
>    - MiniMax 模型中，开启 `latex_read` 后，`language_boost` 会被强制设置为 `Chinese`。
> 4. **文本长度限制**：
>    - Qwen-TTS (`qwen3-tts-flash`) 最大输入长度为 600 字符。
>    - MiniMax 文本长度限制小于 10000 字符，长文本建议使用流式输出以避免超时。
> 5. **AIGC 标识**：启用 `enable_aigc_tag` 时，仅部分模型（如 CosyVoice v3/v2 系列）支持，且需配合 `aigc_propagator` 和 `aigc_propagate_id` 使用。

## 来源文档

- [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/speech-synthesis-api-reference)
- [Qwen-Audio-TTS HTTP API](../../raw/_short/qwen-audio-tts-http-api-ee05f9b13900b687.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-api)
- [Qwen-Audio-TTS](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-qwen-audio-tts-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-qwen-audio-tts-api)
- [Qwen-Audio-TTS Python SDK](../../raw/_short/qwen-audio-tts-http-python-sdk-5de04c79426618ab.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-python-sdk)
- [Qwen-Audio-TTS Java SDK](../../raw/_short/qwen-audio-tts-http-java-sdk-e802adc41b79b00c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-tts-http-java-sdk)
- [CosyVoice](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-cosyvoice-api.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-cosyvoice-api)
- [CosyVoice HTTP API](../../raw/_short/cosyvoice-tts-http-api-63e05680db50f996.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-http-api)
- [CosyVoice Java SDK](../../raw/_short/cosyvoice-tts-java-sdk-b4e23dd3f27b95e0.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk)
- [CosyVoice Python SDK](../../raw/_short/cosyvoice-tts-python-sdk-01187ba238f52941.md) · [官网](https://help.aliyun.com/zh/model-studio/cosyvoice-tts-python-sdk)
- [Qwen-TTS](../../raw/_short/qwen-tts-non-realtime-api-1c364eb278c0a2e2.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-non-realtime-api)
- [其他模型](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference/non-realtime-tts-other-models.md) · [官网](https://help.aliyun.com/zh/model-studio/non-realtime-tts-other-models)
- [Qwen-TTS HTTP API](../../raw/_short/qwen-tts-api-3dac64d546223453.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-tts-api)
- [MiniMax](../../raw/_short/minimax-speech-synthesis-9ac5812df734fd8c.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-speech-synthesis)
- [MiniMax HTTP API](../../raw/_short/minimax-synchronous-speech-synthesis-api-cddb40af595ff320.md) · [官网](https://help.aliyun.com/zh/model-studio/minimax-synchronous-speech-synthesis-api)



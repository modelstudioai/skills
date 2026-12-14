# audio api directory

百炼平台提供丰富的非实时音频处理能力，涵盖语音识别、合成、理解、打标、生成及音视频翻译等场景。开发者可通过 HTTP API 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用相关模型，支持[流式输出](../concepts/streaming-output.md)与异步任务处理。音色定制类接口需参考独立的[音色定制](../voice-customization-api-directory.md)文档，实时交互场景则请查阅 [Realtime API 概述](../realtime-api-directory/realtime-api-overview.md)。

## 支持的模型与功能

本目录主要包含以下非实时音频 API 能力：

*   **语音识别 (ASR)**：将音频转换为文本。
*   **语音合成 (TTS)**：将文本转换为音频。
*   **音频理解**：基于 Qwen-Audio 模型对音频内容进行语义分析、转写或问答。详见 [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md)。
*   **音频打标**：异步提交录音文件，获取按时间标注的语音、音效、背景声及场景描述，支持音轨分离。详见 [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md)。
*   **音频生成**：根据文本提示词和参考音频生成新的音频内容。详见 [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md)。
*   **音视频翻译**：通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)实现音视频内容的多语言翻译。详见 [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md)。

> **注意**：音色复刻和音色设计接口统一参见[音色定制](../voice-customization-api-directory.md)，不在本目录范围内。

## 关键参数说明

不同接口的核心参数有所差异，以下是各主要功能的配置要点：

### 1. 音频理解 (Qwen-Audio-Understanding)
*   **Endpoint**: `POST /api/v1/services/aigc/multimodal-generation/generation`
*   **Input**: `messages` 数组中仅支持一条 `user` 消息，`content` 必须恰好包含一个 `text`（提示词）和一个 `input_audio`（音频 URL 或 Base64）。
*   **Parameters**:
    *   `sample_rate`: 音频采样率，默认 16000 Hz。PCM 输入需显式设置。
    *   `incremental_output`: 仅在 SSE 模式下生效。设为 `true` 时返回增量文本片段，设为 `false` 时返回累积全文。
*   **Headers**: 使用 `X-DashScope-SSE: enable/disable` 控制是否开启[流式输出](../concepts/streaming-output.md)。

### 2. 音频打标 (Qwen-Audio-Captioner)
*   **Endpoint**: `POST /api/v1/services/audio/asr/transcription` (提交任务) -> `GET /api/v1/tasks/{task_id}` (查询结果)
*   **Mode**: 必须设置为异步模式，请求头需包含 `X-DashScope-Async: enable`。
*   **Parameters**:
    *   `channel_id`: 指定处理的声道编号。
    *   `audio_separation_enabled`: 设为 `true` 可开启音轨分离，将人声与背景音分离。
    *   `audio_separation_max_spk`: 启用分离时的最大说话人数上限。若检测人数超过此值，服务将跳过分离并返回普通标注结果。

### 3. 音频生成 (Audio Generation)
*   **Endpoint**: `POST /api/v1/services/audio/tts/SpeechSynthesizer`
*   **Input**:
    *   `text_prompt`: 待合成文本或描述。引用参考音频时使用 `@voice1`, `@voice2` 等占位符。
    *   `references`: 可选的参考音频列表。最多支持 3 条，每条最长 30 秒、不超过 10 MB。支持 WAV, MP3, OGG Opus 格式输入。
*   **Output Format**: 支持 `wav`, `mp3`, `pcm`。**不支持** Opus 格式输出。
*   **MP3 Settings**: 若输出为 MP3，可通过 `enable_cbr` 选择恒定码率或可变码率，并调整 `bit_rate` 或 `quality`。

### 4. 音视频翻译 (Qwen3-LiveTranslate)
*   **Interface**: 仅支持 **[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)** (`/compatible-mode/v1/chat/completions`)，不支持 DashScope 原生接口。
*   **Stream**: 必须设置为 `stream: true`，模型仅支持[流式输出](../concepts/streaming-output.md)。
*   **Translation Options**: 需在 `extra_body` (Python SDK) 或顶层参数 (HTTP/Node.js) 中传入 `translation_options`，包含 `source_lang` 和 `target_lang`。
*   **Modalities**: 可设置为 `["text", "audio"]` 以同时输出翻译文本和配音音频。

## 使用方式与限制

### 通用接入准备
所有接口均需替换 `{WorkspaceId}` 为业务空间 ID，并使用对应地域的 API Key。建议迁移至业务空间专属域名以提升稳定性：
*   华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
*   新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

### 音频生成限制
*   **时长限制**：播客场景单次最多生成 240 秒；其他场景单次最多生成 120 秒。
*   **Prompt 长度**：当前模型 `qwen-audio-3.1-tts-next` 的 Prompt 上限为 3000 字符。
*   **参考音频**：须通过公网 URL 或 Base64 Data URI 提交，不支持直接使用系统音色 ID 或声音复刻 ID。

### 错误处理
常见错误包括：
*   `InvalidParameter`: 输入格式错误、URL/Base64 互斥关系冲突、Prompt 超长等。
*   `FILE_TOO_LARGE` / `AUDIO_DURATION_TOO_LONG`: 音频文件或时长超出限制。
*   `DataInspectionFailed`: 内容未通过安全审核。
*   `Throttling.RateQuota`: 请求频率过高，需降低并发。

> **注意**：在音视频翻译接口中，为了保障翻译准确性，官方不建议修改 `temperature`、`top_p`、`presence_penalty` 和 `repetition_penalty` 等采样参数，应保持默认值。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)



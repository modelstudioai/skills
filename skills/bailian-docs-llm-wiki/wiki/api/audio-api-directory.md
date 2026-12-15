# audio api directory

本目录汇总了百炼平台非实时音频处理相关的 API 参考，涵盖语音识别、合成、理解、打标、生成及音视频翻译等核心能力。开发者可通过 HTTP 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用这些服务，实现离线批处理或流式输出场景下的音频任务。请注意区分非实时与实时接口的适用场景，音色定制类功能需参见独立的音色定制文档。

## 支持的模型与功能

非实时音频 API 主要包含以下六大类功能模块，各模块对应特定的模型 ID 和接口路径：

*   **语音识别 (ASR)**：将音频转换为文本。
*   **语音合成 (TTS)**：将文本转换为音频。
*   **音频理解**：基于 Qwen-Audio 模型对音频内容进行语义分析、转写或问答。详见 [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md)。
*   **音频打标**：异步提交录音文件，获取按时间标注的语音、音效、背景声及场景描述，支持音轨分离。详见 [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md)。
*   **音频生成**：通过文本提示词和参考音频生成新的音频内容（如对话、播客）。详见 [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md)。
*   **音视频翻译**：支持输入音频或视频文件，输出翻译后的文本或音频。该功能仅支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用。详见 [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md)。

> **注意**：[音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 目录页中列出的“概述”链接指向 `audio-api-references.md`，而该文档明确指出“音色复刻和音色设计接口统一参见音色定制”，且实时多模态等功能需参见 Realtime API 目录。请勿在非实时文档中查找实时接口参数。

## 关键参数说明

不同功能的 API 参数结构存在差异，以下是核心接口的关键配置项：

### 1. 音频理解 (Qwen-Audio-Understanding)
*   **Endpoint**: `POST /api/v1/services/aigc/multimodal-generation/generation`
*   **Input Structure**: `messages` 数组中仅支持一条 `user` 消息，`content` 必须恰好包含一个 `text` 块和一个 `input_audio` 块。
*   **Audio Input**: `input_audio.data` 支持公网 URL 或 Base64 Data URI；`format` 必须与实际音频格式一致。
*   **Streaming**: 通过 Header `X-DashScope-SSE: enable` 开启 SSE 流式输出，配合 `parameters.incremental_output` 控制是否增量返回文本片段。

### 2. 音频打标 (Captioner)
*   **Endpoint**: `POST /api/v1/services/audio/asr/transcription`
*   **Async Mode**: 必须设置 Header `X-DashScope-Async: enable`。
*   **Parameters**:
    *   `channel_id`: 指定处理的声道编号。
    *   `audio_separation_enabled`: 设为 `true` 可开启人声与背景音分离。
    *   `audio_separation_max_spk`: 限制最大说话人数，超过此值则跳过分离。
*   **Result Retrieval**: 提交后返回 `task_id`，需轮询查询任务状态，成功后通过 `transcription_url` 下载 JSON 结果文件。

### 3. 音频生成 (Generation)
*   **Endpoint**: `POST /api/v1/services/audio/tts/SpeechSynthesizer`
*   **Prompt Reference**: 使用 `@voice1`, `@voice2` 等在 `text_prompt` 中引用 `references` 列表中的音频槽位。
*   **References**: 最多支持 3 条参考音频，每条最长 30 秒、不超过 10 MB。支持 WAV, MP3, OGG Opus 输入，但不支持裸 PCM。
*   **Output Format**: 支持 `wav`, `mp3`, `pcm`。MP3 模式下可通过 `enable_cbr` 和 `bit_rate`/`quality` 精细控制编码。

### 4. 音视频翻译 (LiveTranslate)
*   **Interface**: 仅支持 OpenAI 兼容模式 (`/compatible-mode/v1/chat/completions`)，不支持 DashScope 原生接口。
*   **Stream Requirement**: `stream` 参数必须设为 `true`，模型仅支持流式输出。
*   **Translation Options**: 需在请求体顶层或 `extra_body` 中传入 `translation_options`，指定 `source_lang` 和 `target_lang`。
*   **Modalities**: 可设置为 `["text", "audio"]` 以同时获取翻译文本和配音音频。

## 使用方式与地域配置

所有非实时音频 API 均建议迁移至业务空间专属域名以获得更高稳定性。

*   **域名格式**:
    *   华北2（北京）: `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
    *   新加坡: `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
*   **认证方式**: 在 Header 中使用 `Authorization: Bearer <API Key>`。
*   **SDK 调用**:
    *   **音频理解/打标/生成**: 通常使用标准 HTTP Client 或阿里云 SDK。
    *   **音视频翻译**: 推荐使用 OpenAI Python/Node.js SDK，配置 `base_url` 为上述兼容模式地址。

## 限制与注意事项

1.  **文件大小与时长限制**:
    *   **音频理解**: 若音频过大或时长超限，会返回 `FILE_TOO_LARGE` 或 `AUDIO_DURATION_TOO_LONG` 错误。具体上限取决于模型版本。
    *   **音频生成**: 播客场景单次最多生成 240 秒，其他场景最多 120 秒。Prompt 长度上限通常为 3000 字符。
    *   **参考音频**: 音频生成中的参考音频单条不得超过 10 MB 且时长不超过 30 秒。

2.  **格式兼容性**:
    *   **音频生成**: 输入参考音频支持 OGG Opus，但输出格式不支持 Opus。
    *   **PCM 处理**: 在音频理解中，若输入 PCM 格式，必须显式设置 `sample_rate` 参数，否则默认 16000 Hz 可能导致解码错误。

3.  **异步任务管理**:
    *   音频打标是异步接口，提交任务后需自行实现轮询逻辑查询 `task_status`。结果文件 URL 有效期仅为 24 小时，请及时下载并持久化存储。

4.  **内容安全**:
    *   所有接口均经过内容安全审核。若输入或输出违规，将返回 `DataInspectionFailed` 错误。

5.  **Token 计费**:
    *   响应中的 `usage` 字段提供了详细的 Token 消耗统计（包括音频 Token 和文本 Token），用于成本核算。注意音频生成接口的 `usage.duration` 仅表示时长，不直接等同于 Token 费用计算依据，具体计费请参照模型定价页面。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)



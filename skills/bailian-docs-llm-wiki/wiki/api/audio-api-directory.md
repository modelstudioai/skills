# audio api directory

百炼平台的非实时音频 API 目录，涵盖语音识别、语音合成、音频理解、音频打标、音频生成和音视频翻译六类能力。各接口均通过 HTTPS 调用，支持华北2（北京）和新加坡地域，部分接口提供 SSE 流式输出或异步任务模式。本文汇总各接口的模型、端点、关键参数和使用限制，便于开发者快速定位所需 API。

## 功能与模型总览

| 功能 | 模型 ID | 调用方式 | 参考文档 |
|------|---------|----------|----------|
| 音频理解 | `qwen-audio-3.1-understanding` | 同步 / SSE 流式 | [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) |
| 音频打标 | `qwen-audio-3.1-captioner` | 异步任务 | [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) |
| 音频生成 | `qwen-audio-3.1-tts-next` | 同步 | [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) |
| 音视频翻译 | `qwen3-livetranslate-flash` | OpenAI 兼容 / 仅流式 | [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) |
| 语音识别 | — | 见子页面 | [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) |
| 语音合成 | — | 见子页面 | 同上 |

> **注意**：[音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 的标题为"音视频"，而 [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) 概述页标题为"音频"，两者指向同一组 API，以概述页内容为准。音色复刻和音色设计接口不在本目录内，统一参见音色定制 API。

## 通用接入准备

1. 在百炼控制台获取对应地域的 **API Key**，设为环境变量 `DASHSCOPE_API_KEY`。
2. 获取 **业务空间 ID**（WorkspaceId），用于拼接请求域名。
3. 端点格式：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/...`（北京）或 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/...`（新加坡）。
4. 所有请求须携带 `Authorization: Bearer <API Key>` 和 `Content-Type: application/json`。

> **注意**：音视频翻译接口**不支持 DashScope 原生协议**，仅可通过 OpenAI 兼容端点 `/compatible-mode/v1/chat/completions` 调用。其余音频理解、打标、生成接口使用 DashScope 原生端点。

## 各接口关键参数

### 音频理解

- **端点**：`POST .../api/v1/services/aigc/multimodal-generation/generation`
- **输入**：`messages` 中恰好包含一个 `text` 块和一个 `input_audio` 块；音频通过公网 URL 或 Base64 Data URI 传入，需指定 `format`。
- **流式控制**：请求头 `X-DashScope-SSE: enable` 开启 SSE；`parameters.incremental_output` 设为 `true` 时每个事件仅返回增量文本。
- **采样率**：`parameters.sample_rate` 默认 16000 Hz，PCM 输入须显式设置。
- **用量统计**：响应 `usage` 区分 `audio_tokens` 和 `text_tokens`。

### 音频打标

- **提交端点**：`POST .../api/v1/services/audio/asr/transcription`，请求头须设 `X-DashScope-Async: enable`。
- **查询端点**：`GET .../api/v1/tasks/{task_id}`，轮询至 `task_status` 为 `SUCCEEDED` 后从 `transcription_url` 下载结果（有效期 24 小时）。
- **音轨分离**：`parameters.audio_separation_enabled` 设为 `true`，`audio_separation_max_spk` 控制最大说话人数；超限时跳过分离但仍返回标注。音轨分离仅支持单声道输入（`channel_id: [0]`）。
- **标注内容**：结果 JSON 包含 `speech_segments`（人声转写 + 语速/音量/情绪）、`sound_segments`（音效标签）、`background_segments`（背景声描述）及 `global`（场景/情绪概览）。

### 音频生成

- **端点**：`POST .../api/v1/services/audio/tts/SpeechSynthesizer`
- **核心输入**：`input.text_prompt`（上限 3000 字符），可含 `@voice1`/`@voice2`/`@voice3` 引用参考音频。
- **参考音频**：`input.references` 数组，最多 3 条，每条 ≤30 秒 / ≤10 MB；支持 WAV、MP3、OGG Opus，不支持裸 PCM。通过 `audio_url` 或 `audio_data`（Base64）二选一提交。
- **输出格式**：`wav`（默认）、`mp3`、`pcm`；不支持 Opus 输出。采样率可选 8000/16000/24000/44100/48000 Hz。
- **时长限制**：播客场景单次最多 240 秒，其他场景最多 120 秒。
- **结果获取**：响应 `output.audio.url` 为下载地址，有效期 24 小时。

### 音视频翻译

- **端点**：OpenAI 兼容 `POST .../compatible-mode/v1/chat/completions`
- **强制流式**：`stream` 必须为 `true`。
- **翻译参数**：`translation_options.target_lang` 必填（目标语言英文全称），`source_lang` 可选（不填则自动识别）。Python SDK 中须放入 `extra_body`。
- **多模态输出**：`modalities` 设为 `["text","audio"]` 可同时输出译文音频，需指定 `audio.voice` 和 `audio.format`（仅 `wav`）。
- **输入类型**：`input_audio`（音频 URL/Base64）或 `video_url`（视频 URL/Base64）。
- **采样参数**：`temperature` 默认接近 0，`top_p` 默认 0.8，官方建议不修改以保证翻译准确性。

## 限制与注意事项

- **消息数量**：音频理解和音视频翻译均仅支持单条 `user` 消息，不支持多轮对话。
- **内容安全**：所有接口均会进行内容审核，不合规时返回 `DataInspectionFailed`（HTTP 400）。
- **文件限制**：音频理解对文件大小和时长有上限（超限返回 `FILE_TOO_LARGE` / `AUDIO_DURATION_TOO_LONG`）；音频生成参考音频每条 ≤10 MB / ≤30 秒。
- **地域隔离**：北京与新加坡的 API Key 不互通，须使用对应地域的 Key 和端点。
- **实时场景**：本目录仅覆盖非实时调用。实时语音识别、实时语音合成、实时语音对话等请参见 Realtime API 目录。
- **错误排查**：所有响应均包含 `request_id`，联系技术支持时请保留该值。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)



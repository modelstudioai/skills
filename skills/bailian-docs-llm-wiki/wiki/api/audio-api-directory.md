# audio api directory

本页面汇总百炼平台非实时音频类 API 的入口、模型与调用方式，覆盖语音识别、语音合成、音频理解、音频打标、音频生成和音视频翻译六类能力。所有接口均基于 HTTPS，按业务空间（WorkspaceId）划分域名，支持华北2（北京）与新加坡地域。实时多模态、实时语音识别/合成/对话等能力不在本目录范围内，请参见 Realtime API 概述；音色复刻与音色设计统一参见音色定制目录。

## 功能与模型总览

| 能力 | 代表模型 | 调用协议 | 输出方式 |
| --- | --- | --- | --- |
| 语音识别 | — | DashScope HTTP | 同步 / SSE |
| 语音合成 | — | DashScope HTTP | 同步 / SSE |
| 音频理解 | `qwen-audio-3.1-understanding` | DashScope HTTP | 同步 / SSE |
| 音频打标 | `qwen-audio-3.1-captioner` | DashScope HTTP | 异步任务 + 结果文件 |
| 音频生成 | `qwen-audio-3.1-tts-next` | DashScope HTTP | 同步返回下载 URL |
| 音视频翻译 | `qwen3-livetranslate-flash`、`qwen3-livetranslate-flash-2025-12-01` | OpenAI 兼容 | 仅流式 |

完整子目录见 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 与 [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md)。

> **注意**：两篇目录文档标题不一致（"音视频（非实时）" vs "音频（非实时）"），且概述中列举的能力清单未包含"音频理解"，但子目录链接中存在该项。以实际子文档列表为准。

## 接入准备

1. 在百炼控制台获取对应地域的 API Key，配置为环境变量 `DASHSCOPE_API_KEY`。北京与新加坡的 API Key 不通用。
2. 获取业务空间 ID，替换请求地址中的 `{WorkspaceId}`。
3. 端点格式：
   - 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
   - 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
4. 公共请求头：`Authorization: Bearer <API Key>`、`Content-Type: application/json`。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至业务空间专属域名以获得更好的性能与稳定性。

## 音频理解

通过多模态生成接口输入一段音频和一条文字提示词，返回文本回答（转写、摘要、问答等）。详见 [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md)。

```
POST /api/v1/services/aigc/multimodal-generation/generation
```

关键约束与参数：

- `input.messages` 当前**仅支持一条 `user` 消息**，`content` 必须恰好包含一个 `text` 块和一个 `input_audio` 块。
- `input_audio.data`：公网 HTTP(S) URL 或 `data:audio/...;base64,...` Data URI；`format` 必须与实际音频一致。
- `parameters.sample_rate`：默认 `16000`，PCM 输入需显式指定真实采样率。
- 流式：请求头 `X-DashScope-SSE: enable`；`parameters.incremental_output` 为 `true` 时每个事件只返回新增文本片段，为 `false` 时返回累积全文（仅 SSE 模式生效）。
- 用量字段区分 `audio_tokens` 与 `text_tokens`，SSE 下各事件携带累计用量。

常见错误码：`FILE_DOWNLOAD_FAILED`、`FILE_TOO_LARGE`、`AUDIO_DURATION_TOO_LONG`、`NO_VALID_AUDIO_ERROR`、`DataInspectionFailed`（内容安全）、`ASR_RESPONSE_ERROR`（500）。

## 音频打标

提交录音文件，异步获取带时间戳的语音、音效、背景声标注及整段场景描述，可选开启音轨分离。详见 [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md)。

调用流程分三步：

```bash
# 1. 提交任务（必须带 X-DashScope-Async: enable）
curl -X POST "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{"model":"qwen-audio-3.1-captioner","input":{"file_url":"https://.../a.wav"},"parameters":{"channel_id":[0]}}'

# 2. 轮询任务状态
curl "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/${TASK_ID}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 3. 下载结果（transcription_url 有效期 24 小时，需保留查询字符串）
curl --fail "$TRANSCRIPTION_URL" -o annotation.json
```

关键参数：

| 参数 | 说明 |
| --- | --- |
| `input.file_url` | 单个音频或视频文件的 HTTP(S) 地址 |
| `parameters.channel_id` | 声道编号数组，从 0 开始 |
| `parameters.audio_separation_enabled` | 是否分离人声与背景音，默认 `false` |
| `parameters.audio_separation_max_spk` | 允许的最大说话人数；超出则跳过分离但仍返回标注 |

任务状态：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED`。结果文件中 `transcripts[].text` 是 JSON 字符串，需二次解析后读取 `speech_segments`、`sound_segments`、`background_segments`、`speech_globals`、`global`。开启分离后额外返回 `stems_wav`（多声道 WAV，每声道一条音轨）、`assignment`、`noise_stem`。

> **注意**：音轨分离仅支持单声道输入（`channel_id` 为 `[0]`），多声道录音无法启用该功能。

## 音频生成

输入文本提示词与可选参考音频，同步返回生成音频的下载地址。详见 [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md)。

```
POST /api/v1/services/audio/tts/SpeechSynthesizer
```

`model` 位于请求体顶层，其余参数全部放在 `input` 内：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `input.text_prompt` | — | 必填，用 `@voice1`/`@voice2`/`@voice3` 按顺序引用参考音频 |
| `input.references[]` | — | 最多 3 条，每条 ≤30 秒且 ≤10 MB；`audio_url` 与 `audio_data` 二选一 |
| `input.format` | `wav` | `wav` / `mp3` / `pcm` |
| `input.sample_rate` | `48000` | 8000 / 16000 / 24000 / 44100 / 48000 |
| `input.channels` | `2` | 1 或 2 |
| `input.volume` | `50` | [0, 100] |
| `input.rate` | `1.0` | 语速 [0.5, 2.0] |
| `input.enable_cbr` / `bit_rate` / `quality` | `false` / `128` / `5` | 仅 MP3 生效，CBR 与 VBR 互斥 |
| `input.seed` | `42` | 随机种子 |
| `input.enable_aigc_tag` | `false` | AIGC 水印标识 |

限制要点：

- 参考音频支持 WAV、MP3、OGG Opus，**不支持裸 PCM**；输出**不支持 Opus**。输入与输出格式是两套独立限制。
- 参考音频只能通过 URL 或 Base64 提交，**不支持系统音色或声音复刻音色 ID**。
- `qwen-audio-3.1-tts-next` 的 Prompt 上限 3000 字符；播客场景单次最长 240 秒，其他场景 120 秒。
- MP3 CBR 码率受采样率约束（8000 Hz：8–64 kbps；16000/24000 Hz：8–160 kbps；44100/48000 Hz：32–320 kbps），超范围值会被截断到边界。
- 响应中 `output.audio.data` 为空字符串，须通过 `output.audio.url` 下载，URL 有效期 24 小时。`usage.duration` 按秒四舍五入，不用于 Token 计费。

## 音视频翻译

将音频或视频文件翻译为目标语言，可同时输出译文文本与译制语音。详见 [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md)。

```
POST /compatible-mode/v1/chat/completions
```

该模型**仅支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，不支持 DashScope 接口**。SDK 的 `base_url` 为上述地址去掉 `/chat/completions`。

关键参数：

- `messages`：仅支持一条 User Message，`content` 中 `type` 取 `input_audio`（需 `data` + `format`）或 `video_url`（需 `url`）。
- `stream`：**必须为 `true`**，模型仅支持流式调用。
- `translation_options.target_lang`：必填，目标语言英文全称；`source_lang` 可选，不填则自动识别。
- `modalities`：`["text"]`（默认）或 `["text","audio"]`；后者需配 `audio.voice` 与 `audio.format`（仅支持 `wav`）。
- `speech_rate`：[0.5, 2.0]，默认 1.0。
- `stream_options.include_usage`：设为 `true` 时最后一个 chunk 携带用量，`choices` 为空数组。
- `temperature`（默认 0.000001）、`top_p`（0.8）、`top_k`（1）、`presence_penalty`（0）、`repetition_penalty`（1.05）为保证翻译准确性不建议修改。

非 OpenAI 标准参数（`translation_options`、`top_k`、`repetition_penalty`）在 Python SDK 中须放入 `extra_body`；Node.js SDK 与 HTTP 调用作为顶层参数传递。

> **注意**：`stream` 字段的文档描述存在自相矛盾——标注默认值为 `false`，但同时说明"仅可设为 `true`"。实际调用请始终显式传 `stream=True`。

## 通用注意事项

- **地域隔离**：API Key、业务空间 ID 与端点域名必须属于同一地域，跨地域调用会返回鉴权或模型不存在错误。
- **结果时效**：音频打标的 `transcription_url`、音轨分离的 `stems_wav`、音频生成的 `output.audio.url` 均为临时签名地址，有效期 24 小时，请及时下载转存。
- **内容安全**：各接口均可能返回 `DataInspectionFailed`（HTTP 400），表示输入或输出未通过审核。
- **限流**：音频生成返回 `Throttling.RateQuota`（HTTP 429）时需降低请求频率；5xx 错误请保留 `request_id` 后重试或联系技术支持。
- **用量口径差异**：音频理解与打标按 Token 计量（区分 audio/text），音频生成按音频时长计量，音视频翻译按 OpenAI 风格 `prompt_tokens`/`completion_tokens` 计量（含 `audio_tokens`、`video_tokens` 明细）。对接计费系统时不要混用字段。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)



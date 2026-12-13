# audio api directory

本页汇总百炼平台**非实时音频类 API** 的入口、通用调用约定与各接口的关键参数，覆盖语音识别、语音合成、音频理解、音频打标、音频生成和音视频翻译。非实时接口指以完整文件/文本为单位提交请求，部分接口仍可通过 SSE 或流式响应返回增量结果；实时语音对话、实时识别/合成等能力请参见 Realtime API 目录。音色复刻与音色设计不在本目录内，统一参见「音色定制」。

## 能力与接口一览

目录结构见 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 与 [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md)。

| 能力 | 调用形态 | 参考文档 |
| --- | --- | --- |
| 语音识别 | 见子目录 | `speech-recognition-api-reference` |
| 语音合成 | 见子目录 | `speech-synthesis-api-reference` |
| 音频理解 | HTTP 同步 / SSE | [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) |
| 音频打标 | HTTP 异步任务（提交 + 轮询 + 下载） | [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) |
| 音频生成 | HTTP 同步，返回音频下载 URL | [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) |
| 音视频翻译 | OpenAI 兼容 `chat/completions`，仅流式 | [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) |

> **注意**：两篇目录页标题不一致（「音视频（非实时）」与「音频（非实时）」），且后者的摘要句列举能力时遗漏了「音频理解」，但其目录列表中包含该条目。以目录列表为准。

## 通用接入约定

- **域名**：华北2（北京）`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`；新加坡 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。`{WorkspaceId}` 为业务空间 ID。
- **鉴权**：`Authorization: Bearer $DASHSCOPE_API_KEY`，API Key 按地域和业务空间区分；`Content-Type: application/json`。
- **旧域名**：`dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，官方建议迁移至业务空间专属域名。
- **地域差异**：音频理解、音频生成、音视频翻译提供北京与新加坡两个地域；音频打标文档仅给出北京地域端点。

## 音频理解（qwen-audio-3.1-understanding）

`POST /api/v1/services/aigc/multimodal-generation/generation`

关键参数：

| 参数 | 说明 |
| --- | --- |
| `model` | 如 `qwen-audio-3.1-understanding` |
| `instruction` | 可选人设描述 |
| `input.messages` | **仅支持一条 `user` 消息** |
| `messages[].content` | **恰好一个 `text` + 一个 `input_audio`** |
| `input_audio.data` | 公网 HTTP(S) URL 或 `data:audio/...;base64,...` |
| `input_audio.format` | 必填，须与实际音频一致 |
| `parameters.sample_rate` | 默认 16000；PCM 输入必须显式设置真实采样率 |
| `parameters.incremental_output` | 默认 `false`（累积全文）；`true` 为增量片段，仅 SSE 下生效 |

流式通过请求头 `X-DashScope-SSE: enable` 开启，返回 `event: result`；`disable`（默认）为一次性 JSON。响应文本位于 `output.choices[].message.content[].text`，用量在 `usage`（含 `audio_tokens` / `text_tokens` 明细，SSE 下为累计值）。

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: enable" \
  -d '{"model":"qwen-audio-3.1-understanding","input":{"messages":[{"role":"user","content":[
        {"type":"text","text":"请准确转写这段音频中的说话内容。"},
        {"type":"input_audio","input_audio":{"data":"https://example.com/a.wav","format":"wav"}}]}]},
       "parameters":{"sample_rate":16000,"incremental_output":true}}'
```

常见错误码（HTTP 400）：`InvalidParameter`、`FILE_DOWNLOAD_FAILED`、`FILE_TOO_LARGE`、`FILE_NORMALIZE_FAILED`、`NO_VALID_AUDIO_ERROR`、`AUDIO_DURATION_TOO_LONG`、`DataInspectionFailed`；HTTP 500：`ASR_RESPONSE_ERROR`。

## 音频打标（qwen-audio-3.1-captioner）

三步式异步流程：

1. **提交**：`POST /api/v1/services/audio/asr/transcription`，必须带 `X-DashScope-Async: enable`；`input.file_url` 为单个音频或视频文件的 HTTP(S) 地址。返回 `output.task_id`。
2. **查询**：`GET /api/v1/tasks/{task_id}`。`task_status` 取值 `PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED`；成功后需同时确认 `subtask_status` 为 `SUCCEEDED`，再取 `transcription_url`（**有效期 24 小时，下载时保留完整查询字符串**）。
3. **下载解析**：结果 JSON 含 `properties`（格式、声道、原始采样率与时长）、`transcripts[]`（按声道）与 `usage`。`transcripts[].text` 是**字符串形式的 JSON**，需二次 `json.loads` 后读取 `sound_segments`、`speech_segments`、`background_segments`、`speech_globals`、`global`。

可选参数：

- `channel_id`：数组，声道编号从 0 开始。
- `audio_separation_enabled`：默认 `false`；开启后可分离人声与背景音。
- `audio_separation_max_spk`：允许的最大说话人数；超出则跳过分离，仍返回标注（结果中 `separated=false` 并给出 `reason`）。

分离成功时返回 `stems_wav`（多声道 WAV 临时签名 URL）、`n_stems`、`noise_stem`、`assignment.SPK_x.stem`，片段中的 `stem` 指示其所在声道。时间字段格式为 `MM:SS.cc`，相对当前片段起点，跨段可为负值。

> **注意**：音轨分离**仅支持单声道输入**（`channel_id` 为 `[0]`），与 `channel_id` 支持多声道编号的通用说明存在适用条件差异，多声道录音不要开启分离。

## 音频生成（qwen-audio-3.1-tts-next）

`POST /api/v1/services/audio/tts/SpeechSynthesizer`。`model` 在请求体顶层，其余参数全部放在 `input` 内。

| 参数 | 默认 | 约束 |
| --- | --- | --- |
| `input.text_prompt` | — | 必填，上限 3000 字符；用 `@voice1/2/3` 引用参考音频 |
| `input.references[]` | — | 最多 3 条，每条 ≤30 秒且 ≤10 MB；`audio_url` 与 `audio_data`（data URI）**二选一** |
| `input.format` | `wav` | `wav` / `mp3` / `pcm`，**不支持 Opus 输出** |
| `input.sample_rate` | 48000 | 8000/16000/24000/44100/48000 |
| `input.channels` | 2 | 1 或 2 |
| `input.volume` | 50 | [0,100] |
| `input.rate` | 1.0 | [0.5,2.0] |
| `input.enable_cbr` | false | 仅 MP3；CBR 用 `bit_rate`，VBR 用 `quality`（[0,9]，0 最优） |
| `input.seed` | 42 | 请求级随机种子 |
| `input.enable_aigc_tag` | false | AIGC 水印标识 |

MP3 CBR 码率受采样率约束：8000 Hz → 8–64 kbps；16000/24000 Hz → 8–160；44100/48000 Hz → 32–320。超出范围会被截断到边界，且并非区间内任意整数都可用。

响应中 `output.audio.data` 为空字符串，须通过 `output.audio.url` 下载（有效期 24 小时，`expires_at` 为过期时间戳），`output.audio.duration` 为秒级时长。

> **注意**：`usage.duration` 为四舍五入到秒的时长，**不用于计算 Token 费用**，计费口径参见模型调用计费文档。

其他限制：参考音频支持 WAV/MP3/OGG Opus，不支持裸 PCM；**输入格式与输出格式是两套限制**（可输入 Opus，不能输出 Opus）。参考音频只能以 URL 或 Base64 提交，**不支持系统音色或声音复刻音色 ID**（传入 `voice` 字段会报 `CLIENT_ERROR`）。单次生成时长：播客场景 240 秒，其他场景 120 秒。

错误处理：400 `CLIENT_ERROR` / `DataInspectionFailed`、401 `InvalidApiKey`、403 `AccessDenied`、404 `InvalidParameter`（`Model not exist.` 时核对模型 ID、地域与账号可用范围）、429 `Throttling.RateQuota`、500 `InternalError`（保留 `request_id`）。

## 音视频翻译（qwen3-livetranslate-flash）

`POST /compatible-mode/v1/chat/completions`（OpenAI 兼容，SDK 的 `base_url` 去掉末尾 `/chat/completions`）。支持模型：`qwen3-livetranslate-flash`、`qwen3-livetranslate-flash-2025-12-01`。**不支持 DashScope 接口调用。**

关键参数：

- `messages`：仅一条 User Message，`content[].type` 为 `input_audio`（`data` + `format`）或 `video_url`（`url`），均支持公网 URL 或 Base64 Data URL。
- `translation_options`：必填，`target_lang` 必填，`source_lang` 不填则自动识别。
- `modalities`：默认 `["text"]`；需要译制音频时设为 `["text","audio"]`，并配 `audio.voice` 与 `audio.format`（**仅支持 `wav`**）。
- `stream_options.include_usage`：在最后一个 chunk 返回 `usage`（含 `audio_tokens`、`video_tokens` 明细）。
- `speech_rate`：[0.5,2.0]；`max_tokens`、`seed` 可选。
- `temperature`（默认 1e-6）、`top_p`（0.8）、`top_k`（1）、`presence_penalty`（0）、`repetition_penalty`（1.05）：为保证翻译准确性，**不建议修改**。

非 OpenAI 标准参数 `translation_options`、`top_k`、`repetition_penalty`：Python SDK 放入 `extra_body`，Node.js SDK 与 HTTP 作为顶层参数传递。

> **注意**：文档中 `stream` 标注默认值为 `false`，但同时说明模型**仅支持流式调用、只能设为 `true`**。实际调用请显式传 `stream=true`，否则请求不成立。

流式响应为标准 `chat.completion.chunk`：文本增量在 `choices[0].delta.content`，音频增量在 `choices[0].delta.audio.data`（Base64）；`finish_reason` 为 `stop` / `length` / `null`；`include_usage=true` 时最后一个 chunk 的 `choices` 为空数组。`reasoning_content`、`tool_calls`、`logprobs`、`service_tier`、`system_fingerprint` 等字段固定为 `null`。

## 选型与常见坑

- **同步 vs 异步**：只有音频打标是任务制（`X-DashScope-Async`），其余为单次请求；不要把打标接口当同步接口调用。
- **流式开关位置不同**：音频理解用请求头 `X-DashScope-SSE`，音视频翻译用请求体 `stream`，音频生成接口不提供流式。
- **结果 URL 均为临时地址**：打标的 `transcription_url`、分离的 `stems_wav`、生成的 `audio.url` 有效期 24 小时，需及时转存。
- **Base64 与 URL 互斥**：音频生成的 `audio_url` / `audio_data` 不可同时填写；引用编号不能超过 `references` 列表长度。
- **地域与 Key 必须匹配**：跨地域使用 API Key 会导致鉴权或模型不存在类错误。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)



# audio api directory

本页面汇总百炼平台**非实时**音视频类 API 的入口、模型、关键参数与调用约束，覆盖语音识别、语音合成、音频理解、音频打标、音频生成和音视频翻译六类能力。非实时指以完整文件/请求为单位提交，部分接口仍可通过 SSE 或流式 chunk 返回结果；实时语音对话、实时识别/合成等请转向 Realtime API 目录。目录结构见 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 与 [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md)。

## 能力与接口一览

| 能力 | 模型示例 | 协议 / 端点路径 | 调用形态 |
| --- | --- | --- | --- |
| 音频理解 | `qwen-audio-3.1-understanding` | DashScope `/api/v1/services/aigc/multimodal-generation/generation` | 同步，可选 SSE |
| 音频打标 | `qwen-audio-3.1-captioner` | DashScope `/api/v1/services/audio/asr/transcription` | 异步任务 + 轮询 |
| 音频生成 | `qwen-audio-3.1-tts-next` | DashScope `/api/v1/services/audio/tts/SpeechSynthesizer` | 同步，返回下载 URL |
| 音视频翻译 | `qwen3-livetranslate-flash`、`qwen3-livetranslate-flash-2025-12-01` | OpenAI 兼容 `/compatible-mode/v1/chat/completions` | 仅流式 |
| 语音识别 / 语音合成 | 见各子文档 | — | 见子目录 |

音色复刻与音色设计不在本目录，统一参见「音色定制」目录。

> **注意**：目录页标题为「音视频（非实时）」，概述页标题为「音频（非实时）」，且概述正文的能力枚举遗漏了「音频理解」，但其列表中包含该项。以列表为准，音频理解属于本目录。

## 关键参数

### 音频理解（Qwen-Audio-Understanding HTTP API）

- `input.messages`：**仅支持一条 `user` 消息**，`content` 必须恰好包含一个 `text` 块和一个 `input_audio` 块。
- `input_audio.data`：公网 HTTP(S) URL 或 `data:audio/...;base64,...`；`format` 必填且需与实际音频一致。
- `parameters.sample_rate`：默认 `16000`，**PCM 输入必须显式设置真实采样率**。
- `parameters.incremental_output`：默认 `false`（每个事件返回累积全文）；`true` 时仅返回增量片段，需按序拼接。仅在 SSE 模式生效。
- `instruction`：可选人设描述。
- 用量字段区分 `input_tokens_details.audio_tokens` / `text_tokens`，便于按模态核算成本。

### 音频打标（音频打标 HTTP API）

- `input.file_url`：单个音频或视频文件的 HTTP(S) 地址。
- `parameters.channel_id`：声道编号数组，从 0 开始；**音轨分离仅支持单声道 `[0]`**。
- `parameters.audio_separation_enabled`：默认 `false`；`true` 时分离人声与背景音。
- `parameters.audio_separation_max_spk`：允许的最大说话人数，超出则跳过分离但仍返回标注（结果中 `separated=false` 并给出 `reason`）。
- 结果文件 `transcripts[].text` 是 **JSON 字符串**，需二次 `json.loads` 后读取 `sound_segments` / `speech_segments` / `background_segments` / `speech_globals` / `global`。
- 分离成功时 `stems_wav` 为多声道 WAV 的临时签名 URL，`assignment.SPK_x.stem` 给出说话人到声道的映射，`noise_stem` 为背景音轨。

### 音频生成（音频生成 API参考）

`model` 在请求体顶层，其余参数全部位于 `input` 内。

| 参数 | 默认 | 约束 |
| --- | --- | --- |
| `text_prompt` | — | 必填，上限 3000 字符；用 `@voice1/2/3` 引用参考音频 |
| `references[]` | — | 最多 3 条，每条 ≤30 秒且 ≤10 MB；`audio_url` 与 `audio_data` 二选一 |
| `format` | `wav` | `wav` / `mp3` / `pcm` |
| `sample_rate` | 48000 | 8000 / 16000 / 24000 / 44100 / 48000 |
| `channels` | 2 | 1 或 2 |
| `volume` | 50 | [0, 100] |
| `rate` | 1.0 | [0.5, 2.0] |
| `enable_cbr` / `bit_rate` / `quality` | false / 128 / 5 | 仅 MP3；CBR 用 `bit_rate`，VBR 用 `quality`（0 最优） |
| `seed` | 42 | 请求级随机种子 |
| `enable_aigc_tag` | false | AIGC 水印 |

MP3 CBR 码率受采样率约束：8000 Hz → 8–64 kbps；16000/24000 Hz → 8–160 kbps；44100/48000 Hz → 32–320 kbps，超范围值会被截断到区间内。

### 音视频翻译（音视频翻译）

- `messages`：仅一个 User Message，`content.type` 为 `input_audio`（需 `data` + `format`）或 `video_url`（需 `url`）。
- `stream`：**必须为 `true`**；`stream_options.include_usage=true` 时最后一个 chunk 携带用量且 `choices` 为空数组。
- `modalities`：`["text"]`（默认）或 `["text","audio"]`；后者需配 `audio.voice` 与 `audio.format`（仅 `wav`）。
- `translation_options`：`target_lang` 必填，`source_lang` 可选（不填自动识别）。
- `speech_rate` [0.5, 2.0]、`max_tokens`、`seed`；`temperature`（默认 1e-6）、`top_p`、`top_k`、`presence_penalty`、`repetition_penalty` 为保证翻译准确性**不建议修改**。
- 非 OpenAI 标准参数（`translation_options`、`top_k`、`repetition_penalty`）：Python SDK 放入 `extra_body`，Node.js SDK / HTTP 作为顶层参数。

> **注意**：翻译文档文字描述 `source_lang`/`target_lang` 为「语言的英文全称」，但全部示例使用 `"zh"` / `"en"` 简码。以「支持的语种」列表为准，接入前先用示例简码验证。

## 使用方式

### 端点与鉴权

所有 DashScope 风格接口使用业务空间专属域名：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com      # 华北2（北京）
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com  # 新加坡
```

`{WorkspaceId}` 为业务空间 ID；请求头统一 `Authorization: Bearer $DASHSCOPE_API_KEY` + `Content-Type: application/json`，API Key 需与地域、业务空间匹配。OpenAI 兼容接口的 `base_url` 为端点去掉末尾 `/chat/completions`。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，建议迁移。

### 同步 + SSE（音频理解）

```bash
curl -N "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: enable" \
  -d '{"model":"qwen-audio-3.1-understanding","input":{"messages":[{"role":"user","content":[
        {"type":"text","text":"请准确转写这段音频中的说话内容。"},
        {"type":"input_audio","input_audio":{"data":"https://example.com/a.wav","format":"wav"}}]}]},
       "parameters":{"sample_rate":16000,"incremental_output":true}}'
```

`X-DashScope-SSE: disable`（默认）返回一次性 JSON；`enable` 时以 `event: result` 逐块返回，末块 `finish_reason=stop`。

### 异步三步（音频打标）

1. `POST /api/v1/services/audio/asr/transcription`，请求头必须带 `X-DashScope-Async: enable`，取回 `output.task_id`。
2. `GET /api/v1/tasks/{task_id}` 轮询，状态为 `PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED`；成功后还需确认 `subtask_status=SUCCEEDED`。
3. `curl --fail "$TRANSCRIPTION_URL" -o annotation.json` 下载结果，**必须使用完整 URL（含查询字符串）**。

### 生成后下载（音频生成）

响应中 `output.audio.data` 为空字符串，音频需通过 `output.audio.url` 下载；`expires_at` 为过期时间戳，`duration` 为音频秒数。参考音频按 `references` 列表顺序分配 `@voice1`、`@voice2`…，不能引用不存在的编号。

## 限制与注意事项

- **地域差异**：音频理解、音频生成、音视频翻译提供北京与新加坡端点；音频打标文档仅给出北京端点。跨地域部署前先确认模型可用地域。
- **协议差异**：音视频翻译**不支持 DashScope 接口**，只能走 OpenAI 兼容模式；其余接口为 DashScope 风格。
- **URL 有效期**：音频生成的 `output.audio.url`、音频打标的 `transcription_url` 与 `stems_wav` 均为 **24 小时**有效的临时地址，需及时转存。
- **时长上限**：音频生成播客场景单次 ≤240 秒，其他场景 ≤120 秒；`usage.duration` 按秒四舍五入，**不用于 Token 计费**。
- **格式限制**：音频生成参考音频支持 WAV / MP3 / OGG Opus，不支持裸 PCM；输出仅 wav / mp3 / pcm，**不支持 Opus 输出**。输入与输出是两套独立限制。
- **音色限制**：音频生成只接受 URL 或 Base64 参考音频，**不支持系统音色或声音复刻音色 ID**（传入 `voice` 字段会报 `CLIENT_ERROR`）。
- **常见错误码**：
  - 音频理解：`InvalidParameter`、`FILE_DOWNLOAD_FAILED`、`FILE_TOO_LARGE`、`FILE_NORMALIZE_FAILED`、`NO_VALID_AUDIO_ERROR`、`AUDIO_DURATION_TOO_LONG`、`DataInspectionFailed`（均 400），`ASR_RESPONSE_ERROR`（500）。
  - 音频生成：`CLIENT_ERROR`(400)、`InvalidParameter`(404，`Model not exist.` 时核对模型 ID/地域/账号权限)、`InvalidApiKey`(401)、`AccessDenied`(403)、`Throttling.RateQuota`(429)、`DataInspectionFailed`(400)、`InternalError`(500，保留 `request_id` 重试)。
- **时间戳语义**：音频打标标注内容中的 `start_time`/`end_time` 为相对当前片段起点的 `MM:SS.cc`，**跨段时可为负值**，不要直接当作绝对时间轴使用；绝对时间请用 `sentences[].begin_time/end_time`（毫秒）。

> **注意**：翻译接口 `stream` 的字段说明标注「默认值为 `false`」，但同段又明确「模型仅支持流式输出，仅可设为 `true`」。实际调用必须显式传 `stream=true`，否则请求失败。

> **注意**：翻译响应中 `delta.audio.expires_at` 的文档释义为「创建请求时的时间戳」，与音频生成中同名字段表示「过期时间」的语义不一致；不要依赖该字段判断音频有效期。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)



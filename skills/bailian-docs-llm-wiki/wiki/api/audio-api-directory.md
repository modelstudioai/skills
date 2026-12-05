# audio api directory

本页面汇总百炼平台非实时音频类 API 的入口、模型与关键参数，覆盖语音识别、语音合成、音频打标、音频生成和音视频翻译五类能力。所有接口均通过 HTTPS 调用，需先获取对应地域的 API Key 和业务空间 ID（WorkspaceId）。实时多模态、实时语音对话等能力不在本目录范围内，请参见 Realtime API 概述；音色复刻与音色设计统一参见音色定制目录。

## 功能与模型总览

| 能力 | 代表模型 | 调用方式 | 参考文档 |
| --- | --- | --- | --- |
| 语音识别 | — | DashScope HTTP | [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) 中的语音识别子页 |
| 语音合成 | — | DashScope HTTP | 同上，语音合成子页 |
| 音频打标 | `qwen-audio-3.1-captioner` | DashScope HTTP，异步任务 | [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) |
| 音频生成 | `qwen-audio-3.1-tts-next` | DashScope HTTP，同步返回下载 URL | [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) |
| 音视频翻译 | `qwen3-livetranslate-flash`、`qwen3-livetranslate-flash-2025-12-01` | [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，仅流式 | [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) |

> **注意**：目录页标题为「音视频（非实时）」，而概述页标题为「音频（非实时）」，两者指向同一组接口。另外，[音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 将音视频翻译列在非实时目录下，但该模型只支持流式输出（`stream` 必须为 `true`），"非实时"指文件级输入而非流式响应限制，接入时不要按非流式方式实现。

## 接入准备与端点

环境变量约定（不同文档命名不一致，按所调接口选择）：

- `DASHSCOPE_API_KEY`：对应地域的 API Key，北京与新加坡的 Key 不通用。
- 业务空间 ID：音频打标文档使用 `WORKSPACE_ID`，音频生成文档使用 `SFM_WORKSPACE_ID`，二者含义相同。

端点形式：

```text
# 音频打标（提交任务）
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription
# 音频打标（查询任务）
GET  https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}

# 音频生成
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer

# 音视频翻译（OpenAI 兼容，SDK base_url 去掉 /chat/completions）
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions
POST https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1/chat/completions
```

请求头统一为 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `Content-Type: application/json`；音频打标额外要求 `X-DashScope-Async: enable`。

> **注意**：音频打标文档仅给出华北2（北京）端点，音频生成与音视频翻译同时提供北京和新加坡端点。跨地域部署前请确认打标能力在目标地域是否可用。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但建议迁移到业务空间专属域名。

## 音频打标

提交录音文件后异步获取按时间标注的语音、音效、背景声及整段场景描述。流程为：提交任务 → 轮询 `task_id` → 下载 `transcription_url`。

关键参数：

| 参数 | 说明 |
| --- | --- |
| `model` | 如 `qwen-audio-3.1-captioner` |
| `input.file_url` | 单个音频/视频文件的 HTTP(S) 下载地址 |
| `parameters.channel_id` | 声道编号数组，从 0 开始；音轨分离仅支持 `[0]` |
| `parameters.audio_separation_enabled` | 默认 `false`；`true` 时分离人声与背景音 |
| `parameters.audio_separation_max_spk` | 允许的最大说话人数，超出则跳过分离但仍返回标注 |

任务状态：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED`。成功后需同时检查 `subtask_status`，再下载结果文件（URL 有效期 24 小时，须带完整查询字符串）。

结果结构要点：`properties` 为原始音频属性；`transcripts[].text` 是 JSON 字符串，需二次解析，内含 `sound_segments`、`speech_segments`、`background_segments`、`speech_globals`、`global`；开启分离后额外返回 `separated`、`stems_wav`、`assignment`、`noise_stem`、`n_stems`。片段内时间格式为 `MM:SS.cc`，相对当前片段起点，跨段可为负值。

```bash
curl -X POST "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-Async: enable" \
  -d '{"model":"qwen-audio-3.1-captioner","input":{"file_url":"https://example.com/a.wav"},"parameters":{"channel_id":[0]}}'
```

完整字段与解析示例见 [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md)。

## 音频生成

同步 POST，响应中 `output.audio.data` 为空字符串，音频通过 `output.audio.url` 下载（有效期 24 小时，`expires_at` 为过期时间戳）。

关键参数（`model` 在顶层，其余在 `input` 内）：

| 参数 | 默认值 | 约束 |
| --- | --- | --- |
| `input.text_prompt` | — | 必填，`qwen-audio-3.1-tts-next` 上限 3000 字符；用 `@voice1`~`@voice3` 引用参考音频 |
| `input.references[]` | — | 最多 3 条，每条 ≤30 秒且 ≤10 MB；`audio_url` 与 `audio_data`（data URI）二选一 |
| `input.format` | `wav` | `wav` / `mp3` / `pcm`，不支持 Opus 输出 |
| `input.sample_rate` | 48000 | 8000 / 16000 / 24000 / 44100 / 48000 |
| `input.channels` | 2 | 1 或 2 |
| `input.volume` | 50 | [0, 100] |
| `input.rate` | 1.0 | [0.5, 2.0] |
| `input.enable_cbr` / `bit_rate` / `quality` | false / 128 / 5 | 仅 MP3 生效，CBR 用 `bit_rate`，VBR 用 `quality`（0 最优） |
| `input.seed` | 42 | 请求级随机种子 |
| `input.enable_aigc_tag` | false | 添加 AIGC 标识水印 |

时长上限：播客场景单次 240 秒，其他场景 120 秒。MP3 CBR 码率受采样率约束（8000 Hz：8–64 kbps；16000/24000 Hz：8–160 kbps；44100/48000 Hz：32–320 kbps），超范围值会被截断到边界。

参考音频支持 WAV、MP3、OGG Opus，不支持裸 PCM；只能通过 URL 或 Base64 提交，**不支持系统音色或声音复刻音色 ID**。`references` 按列表顺序分配 `@voiceN` 槽位，不能引用不存在的编号。

常见错误码：`CLIENT_ERROR`(400)、`DataInspectionFailed`(400)、`InvalidApiKey`(401)、`AccessDenied`(403)、`InvalidParameter`(404，Model not exist)、`Throttling.RateQuota`(429)、`InternalError`(500)。排查时保留 `request_id`。详见 [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md)。

## 音视频翻译

仅支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，**不支持 DashScope 接口**。`messages` 只能包含一条 User Message，`content` 元素类型为 `input_audio`（需 `data` + `format`）或 `video_url`（需 `url`），均支持公网 URL 或 Base64 Data URL。

关键参数：

- `stream`：必须为 `true`；`stream_options.include_usage=true` 时最后一个 chunk 携带用量。
- `translation_options`：`target_lang` 必填，`source_lang` 可选（不填自动识别），取值为语种英文全称。
- `modalities`：`["text"]`（默认）或 `["text","audio"]`；后者需配 `audio.voice` 与 `audio.format`（仅 `wav`）。
- `speech_rate`：默认 1.0，范围 [0.5, 2.0]。
- `max_tokens`、`seed`（[0, 2³¹−1]）可选。
- `temperature`（默认 0.000001）、`top_p`（0.8）、`top_k`（1）、`presence_penalty`（0）、`repetition_penalty`（1.05）为保证翻译准确性不建议修改。

非 OpenAI 标准参数 `translation_options`、`top_k`、`repetition_penalty`：Python SDK 放入 `extra_body`，Node.js SDK 与 HTTP 作为顶层参数传递。

```python
completion = client.chat.completions.create(
    model="qwen3-livetranslate-flash",
    messages=messages,                      # input_audio 或 video_url
    modalities=["text", "audio"],
    audio={"voice": "Cherry", "format": "wav"},
    stream=True,
    stream_options={"include_usage": True},
    extra_body={"translation_options": {"source_lang": "zh", "target_lang": "en"}},
)
```

响应为 `chat.completion.chunk` 流：文本增量在 `choices[0].delta.content`，音频增量在 `choices[0].delta.audio.data`（Base64）；`finish_reason` 为 `stop` 或 `length`。用量中 `prompt_tokens_details` 区分 `audio_tokens`（视频中的音频也计入此项）、`video_tokens`，`text_tokens` 固定为 0。参数与响应细节见 [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md)。

## 限制与注意事项

- **下载 URL 时效**：音频打标的 `transcription_url`、`stems_wav` 与音频生成的 `output.audio.url` 均为 24 小时有效的临时地址，需及时转存。
- **计费口径**：音频生成的 `usage.duration` 为按秒四舍五入的时长，不用于计算 Token 费用；音频打标返回 `input_tokens` / `output_tokens` / `total_tokens`。
- **格式限制不对称**：音频生成可输入 OGG Opus 但不能输出 Opus；音视频翻译的输出音频只能是 `wav`。
- **异步 vs 同步**：音频打标必须带 `X-DashScope-Async: enable` 并轮询任务；音频生成为同步调用，示例设置 `--max-time 300`，长音频请求需放宽客户端超时。
- **内容安全**：文本与参考音频均会经过内容审核，命中时返回 `DataInspectionFailed`。
- **限流**：收到 429 `Throttling.RateQuota` 时降低请求频率并重试。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)



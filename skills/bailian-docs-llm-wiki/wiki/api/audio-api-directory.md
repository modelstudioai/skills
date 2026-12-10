# audio api directory

本页汇总百炼平台**非实时音频类 API** 的入口、模型、关键参数与调用方式，覆盖音频理解、音频打标、音频生成和音视频翻译四类能力。非实时指以文件或完整音频片段为输入的调用，部分接口仍支持流式输出；实时语音识别/合成/对话请使用 Realtime API。目录索引见 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 与 [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md)。

> **注意**：两篇目录文档标题不一致（"音视频（非实时）" vs "音频（非实时）"），且目录中列出的"语音识别""语音合成"子页在当前快照中未提供正文。音色复刻与音色设计已统一迁至"音色定制"目录，不在本目录内。

## 接口与模型一览

| 能力 | 模型 ID | 协议 | 路径（相对地域域名） | 可用地域 |
| --- | --- | --- | --- | --- |
| 音频理解 | `qwen-audio-3.1-understanding` | DashScope HTTP，支持 SSE | `/api/v1/services/aigc/multimodal-generation/generation` | 北京、新加坡 |
| 音频打标 | `qwen-audio-3.1-captioner` | DashScope 异步任务 | 提交 `/api/v1/services/audio/asr/transcription`；查询 `/api/v1/tasks/{task_id}` | 仅北京 |
| 音频生成 | `qwen-audio-3.1-tts-next` | DashScope HTTP 同步 | `/api/v1/services/audio/tts/SpeechSynthesizer` | 北京、新加坡 |
| 音视频翻译 | `qwen3-livetranslate-flash`、`qwen3-livetranslate-flash-2025-12-01` | 仅 OpenAI 兼容 | `/compatible-mode/v1/chat/completions` | 北京、新加坡 |

## 通用调用约定

- 域名：北京 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，新加坡 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`。`{WorkspaceId}` 为业务空间 ID。
- 鉴权：`Authorization: Bearer $DASHSCOPE_API_KEY`，API Key 与地域、业务空间一一对应，两地 Key 不通用。
- `Content-Type: application/json`。
- 旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，建议迁移至业务空间专属域名。

## 关键参数

### 音频理解

详见 [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md)。

- `input.messages`：**仅支持一条 `user` 消息**，`content` 必须恰好包含一个 `text` 块和一个 `input_audio` 块。
- `input_audio.data`：公网 HTTP(S) URL 或 `data:audio/...;base64,...`；`input_audio.format` 必填且需与实际音频一致。
- `instruction`（顶层，可选）：人设描述。
- `parameters.sample_rate`：默认 `16000`，**PCM 输入必须显式设置为实际采样率**。
- 流式：请求头 `X-DashScope-SSE: enable`；`parameters.incremental_output` 为 `true` 时每个 `result` 事件只返回新增文本，`false` 返回累积全文。
- 用量：`usage.input_tokens_details.audio_tokens` / `text_tokens` 区分音频与文本输入。

### 音频打标

详见 [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md)。

- 请求头 `X-DashScope-Async: enable` 必填；`input.file_url` 为单个音频或视频文件的 HTTP(S) 地址。
- `parameters.channel_id`：数组，声道编号从 0 开始。
- `parameters.audio_separation_enabled`：默认 `false`；开启后可分离人声与背景音，**仅支持单声道输入（`channel_id: [0]`）**。
- `parameters.audio_separation_max_spk`：允许的最大说话人数，检测人数超限时跳过分离但仍返回标注（结果中 `separated=false` 并给出 `reason`）。
- 结果结构：`transcripts[].text` 是 JSON 字符串，需二次解析，含 `speech_segments`、`sound_segments`、`background_segments`、`speech_globals`、`global`；分离结果含 `stems_wav`、`assignment`、`noise_stem`、`n_stems`。
- 时间字段格式为 `MM:SS.cc`，相对当前片段起点，跨段可为负值。

### 音频生成

详见 [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md)。`model` 在顶层，其余参数全部位于 `input` 内。

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `input.text_prompt` | 必填 | 描述或待合成文本，上限 3000 字符；用 `@voice1/2/3` 引用参考音频 |
| `input.references[]` | — | 最多 3 条，每条 ≤30 秒、≤10 MB；`audio_url` 与 `audio_data` 二选一 |
| `input.format` | `wav` | `wav`/`mp3`/`pcm`，不支持 Opus 输出 |
| `input.sample_rate` | 48000 | 8000/16000/24000/44100/48000 |
| `input.channels` | 2 | 1 或 2 |
| `input.volume` | 50 | [0,100] |
| `input.rate` | 1.0 | [0.5,2.0] |
| `input.enable_cbr` / `bit_rate` / `quality` | false / 128 / 5 | 仅 MP3 生效，CBR 用 `bit_rate`，VBR 用 `quality`（0 最优） |
| `input.seed` | 42 | 请求级随机种子 |
| `input.enable_aigc_tag` | false | 添加 AIGC 水印 |

参考音频支持 WAV/MP3/OGG Opus，不支持裸 PCM，也不支持系统音色或复刻音色 ID。MP3 CBR 码率受采样率约束：8 kHz 为 8–64 kbps，16/24 kHz 为 8–160 kbps，44.1/48 kHz 为 32–320 kbps，超范围会被截断到边界。

### 音视频翻译

详见 [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md)。

- `messages`：仅一条 user message，`content[].type` 为 `input_audio`（需 `data` + `format`）或 `video_url`（需 `url`）。
- `translation_options.target_lang` 必填，`source_lang` 可选（不填自动识别）。**非 OpenAI 标准参数**：Python SDK 放入 `extra_body`，Node.js/HTTP 作为顶层参数；`top_k`、`repetition_penalty` 同理。
- `modalities`：`["text"]`（默认）或 `["text","audio"]`；后者需配 `audio.voice` 与 `audio.format`（仅 `wav`）。
- `stream_options.include_usage: true` 时，最后一个 chunk 携带 `usage`，此时 `choices` 为空数组。
- `speech_rate` [0.5,2.0]；`temperature`（默认 1e-6）、`top_p`、`top_k`、`presence_penalty`、`repetition_penalty` 为翻译准确性考虑不建议修改。
- 用量细分：`prompt_tokens_details.audio_tokens`（视频中的音频也计入此项）、`video_tokens`；`text_tokens` 固定为 0。

## 使用方式

### 同步调用（音频理解 / 音频生成）

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer" \
  --max-time 300 \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen-audio-3.1-tts-next","input":{"text_prompt":"一位女性清晰地说：“你好。”","format":"wav","sample_rate":48000}}'
```

响应中 `output.audio.data` 为空字符串，需用 `output.audio.url` 下载完整音频。

### 异步三步流程（音频打标）

1. `POST .../services/audio/asr/transcription`（带 `X-DashScope-Async: enable`）→ 取 `output.task_id`。
2. 轮询 `GET .../api/v1/tasks/{task_id}`，状态为 `PENDING`/`RUNNING` 时继续等待，`SUCCEEDED` 后取 `output.transcription_url`。
3. `curl --fail "$TRANSCRIPTION_URL" -o annotation.json`，再用 `json.loads(channel["text"])` 解析标注内容。

### OpenAI 兼容调用（音视频翻译）

```python
client = OpenAI(api_key=os.getenv("DASHSCOPE_API_KEY"),
                base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1")
completion = client.chat.completions.create(
    model="qwen3-livetranslate-flash", messages=messages,
    modalities=["text", "audio"], audio={"voice": "Cherry", "format": "wav"},
    stream=True, stream_options={"include_usage": True},
    extra_body={"translation_options": {"source_lang": "zh", "target_lang": "en"}})
```

## 限制与注意事项

- **下载链接有效期 24 小时**：音频生成的 `output.audio.url`、音频打标的 `transcription_url` 与 `stems_wav` 均为临时签名 URL，需完整保留查询字符串并及时转存。
- **生成时长上限**：播客场景单次最多 240 秒，其他场景 120 秒；`usage.duration` 按秒四舍五入，不用于 Token 计费。
- **音频打标仅北京地域**，且必须走异步任务；音轨分离只支持单声道。
- **音视频翻译不支持 DashScope 接口**，只能走 OpenAI 兼容路径。

> **注意**：音视频翻译文档中 `stream` 标注"默认值为 `false`"，但同时说明"模型仅支持流式输出，仅可设为 `true`"。实际调用请显式传 `stream=True`，否则请求会失败。

> **注意**：非实时目录中的"语音识别""语音合成"与本页的"音频理解""音频生成"存在功能重叠，且前者正文缺失；新接入建议优先使用本页列出的 `qwen-audio-3.1-*` 系列接口，实时场景改用 Realtime API。

### 常见错误码

| 接口 | 状态码 / code | 排查方向 |
| --- | --- | --- |
| 音频理解 | 400 `InvalidParameter` / `FILE_DOWNLOAD_FAILED` / `FILE_TOO_LARGE` / `FILE_NORMALIZE_FAILED` / `NO_VALID_AUDIO_ERROR` / `AUDIO_DURATION_TOO_LONG` | 内容块结构、URL 可达性、文件大小与时长、音频格式与 `format` 是否一致 |
| 音频理解 | 400 `DataInspectionFailed`；500 `ASR_RESPONSE_ERROR` | 内容安全审核；服务端响应解析异常，可重试 |
| 音频生成 | 400 `CLIENT_ERROR` | Prompt 长度、参考音频数量/时长、`audio_url` 与 `audio_data` 互斥、`@voiceN` 编号是否存在 |
| 音频生成 | 404 `InvalidParameter`（"Model not exist."） | 模型 ID、地域与账号可用范围 |
| 通用 | 401 `InvalidApiKey` / 403 `AccessDenied` / 429 `Throttling.RateQuota` / 500 `InternalError` | Key 有效性、调用权限、降频、保留 `request_id` 重试 |

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)



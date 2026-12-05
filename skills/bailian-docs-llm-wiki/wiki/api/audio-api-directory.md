# audio api directory

百炼平台的非实时音频 API 目录，涵盖语音识别、语音合成、音频打标、音频生成和音视频翻译五大能力。各接口均通过 HTTPS 调用，支持华北2（北京）和新加坡地域的业务空间专属域名。本文汇总各接口的模型、关键参数、调用方式及限制，供开发者快速查阅。

## 功能概览

| 功能 | 说明 | 详细文档 |
|------|------|----------|
| 语音识别 | 将音频转为文本 | [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) |
| 语音合成 | 将文本合成为语音 | 同上 |
| 音频打标 | 对录音进行时间标注，输出语音、音效、背景声及场景描述 | [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) |
| 音频生成 | 基于文本提示词和参考音频生成音频文件 | [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) |
| 音视频翻译 | 对音频/视频内容进行跨语言翻译，可输出译文音频 | [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) |

> **注意**：音色复刻和音色设计不在本目录范围内，统一参见「音色定制」API 目录。实时多模态、实时语音识别/合成/对话等能力请参见 Realtime API 概述。

## 支持的模型

| 模型 ID | 用途 | Prompt / 输入上限 | 单次输出上限 |
|---------|------|-------------------|-------------|
| `qwen-audio-3.1-captioner` | 音频打标 | 单个音频或视频文件 URL | — |
| `qwen-audio-3.1-tts-next` | 音频生成 | 3000 字符；最多 3 条参考音频（每条 ≤30s / ≤10MB） | 播客场景 240s，其他 120s |
| `qwen3-livetranslate-flash` | 音视频翻译 | 单条 User Message（音频或视频） | 受 `max_tokens` 控制 |
| `qwen3-livetranslate-flash-2025-12-01` | 音视频翻译（快照版本） | 同上 | 同上 |

## 接入准备

1. 获取对应地域的 **API Key**（环境变量 `DASHSCOPE_API_KEY`）。
2. 获取 **业务空间 ID**（环境变量 `WORKSPACE_ID` 或 `SFM_WORKSPACE_ID`）。
3. 请求端点格式：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/...`
   - 北京：`cn-beijing`
   - 新加坡：`ap-southeast-1`

> **注意**：北京和新加坡地域的 API Key 不同，不可混用。旧域名 `dashscope.aliyuncs.com` 仍可用，但建议迁移至业务空间专属域名以获得更好的性能和稳定性。

## 各接口调用方式与关键参数

### 音频打标（异步任务模式）

采用**提交 → 轮询 → 下载**三步流程，详见 [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md)。

**提交任务**

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/asr/transcription
```

必须设置请求头 `X-DashScope-Async: enable`。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | `qwen-audio-3.1-captioner` |
| `input.file_url` | string | 是 | 音频/视频的 HTTP(S) 下载地址 |
| `parameters.channel_id` | array[int] | 否 | 声道编号，从 0 开始 |
| `parameters.audio_separation_enabled` | boolean | 否 | 开启音轨分离（默认 false） |
| `parameters.audio_separation_max_spk` | integer | 否 | 最大说话人数，超出则跳过分离 |

**查询任务**

```
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
```

任务状态：`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED` / `CANCELED`。成功后通过 `transcription_url` 下载结果 JSON（有效期 24 小时）。

**结果结构要点**：
- `transcripts[].text` 为 JSON 字符串，解析后包含 `speech_segments`（人声）、`sound_segments`（音效）、`background_segments`（背景声）、`speech_globals`（说话人画像）、`global`（场景/情绪）。
- 开启音轨分离时额外返回 `stems_wav`（多声道 WAV 下载地址）和 `assignment`（说话人-声道映射）。

### 音频生成（同步请求）

详见 [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md)。

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer
```

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `model` | string | 是 | — | `qwen-audio-3.1-tts-next` |
| `input.text_prompt` | string | 是 | — | 描述或待合成文本，用 `@voice1`~`@voice3` 引用参考音频 |
| `input.references` | array | 否 | — | 参考音频列表（URL 或 Base64），最多 3 条 |
| `input.format` | string | 否 | wav | 输出格式：wav / mp3 / pcm |
| `input.sample_rate` | integer | 否 | 48000 | 采样率：8000/16000/24000/44100/48000 |
| `input.channels` | integer | 否 | 2 | 1（单声道）或 2（双声道） |
| `input.rate` | float | 否 | 1.0 | 语速 [0.5, 2.0] |
| `input.volume` | integer | 否 | 50 | 音量 [0, 100] |
| `input.seed` | integer | 否 | 42 | 随机种子 |

响应中 `output.audio.url` 为生成音频的下载地址（有效期 24 小时），`output.audio.duration` 为时长（秒）。

### 音视频翻译（OpenAI 兼容接口，流式）

详见 [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md)。

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions
```

> **注意**：该接口**不支持 DashScope 协议**，仅支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，且 `stream` 必须设为 `true`。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `model` | string | 是 | `qwen3-livetranslate-flash` |
| `messages` | array | 是 | 仅一条 user message，content 类型为 `input_audio` 或 `video_url` |
| `stream` | boolean | 是 | 必须为 `true` |
| `modalities` | array | 否 | `["text"]`（默认）或 `["text","audio"]` |
| `audio.voice` | string | 条件必填 | 输出音频时需指定音色 |
| `audio.format` | string | 条件必填 | 仅支持 `wav` |
| `translation_options.target_lang` | string | 是 | 目标语言英文全称 |
| `translation_options.source_lang` | string | 否 | 源语言，不填则自动识别 |
| `speech_rate` | float | 否 | 输出语速 [0.5, 2.0]，默认 1.0 |

非 OpenAI 标准参数（`translation_options`、`top_k`、`repetition_penalty`）在 Python SDK 中需放入 `extra_body`，Node.js SDK / HTTP 中作为顶层参数传递。

## 限制与注意事项

| 项目 | 限制 |
|------|------|
| 音频生成 Prompt 长度 | ≤ 3000 字符 |
| 音频生成参考音频 | 最多 3 条，每条 ≤ 30s / ≤ 10MB；支持 WAV、MP3、OGG Opus，不支持裸 PCM |
| 音频生成输出格式 | wav / mp3 / pcm，**不支持 Opus 输出** |
| 音频生成单次时长 | 播客 240s，其他 120s |
| 音频打标音轨分离 | 仅支持单声道输入（channel_id=0）；检测说话人数超过 `max_spk` 时跳过分离 |
| 音视频翻译调用协议 | 仅 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，不支持 DashScope |
| 音视频翻译流式要求 | `stream` 必须为 `true` |
| 结果下载 URL 有效期 | 音频打标和音频生成均为 **24 小时** |
| 翻译准确性相关参数 | `temperature`、`top_p`、`presence_penalty`、`top_k`、`repetition_penalty` 不建议修改默认值 |

> **注意**：音频生成的参考音频须通过 URL 或 Base64 提交，**不支持使用系统音色或声音复刻音色 ID**。如需使用定制音色，请走语音合成接口。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)



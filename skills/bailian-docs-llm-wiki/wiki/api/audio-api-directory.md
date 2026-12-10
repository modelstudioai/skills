# audio api directory

百炼平台的非实时音频 API 目录，涵盖语音识别、语音合成、音频理解、音频打标、音频生成和音视频翻译六大能力。各接口均通过 HTTPS 调用，支持华北2（北京）和新加坡地域，部分接口提供 SSE 流式输出或异步任务模式。本文汇总各接口的模型、端点、关键参数和使用限制，帮助开发者快速定位所需 API。

## 支持的模型与功能概览

| 功能 | 模型 ID | 调用方式 | 详细文档 |
|------|---------|----------|----------|
| 音频理解 | `qwen-audio-3.1-understanding` | 同步 / SSE 流式 | [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) |
| 音频打标 | `qwen-audio-3.1-captioner` | 异步任务 | [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) |
| 音频生成 | `qwen-audio-3.1-tts-next` | 同步 | [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) |
| 音视频翻译 | `qwen3-livetranslate-flash` | OpenAI 兼容 / 仅流式 | [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) |
| 语音识别 | — | 见子页面 | [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) |
| 语音合成 | — | 见子页面 | 同上 |

> **注意**：音色复刻和音色设计接口不在本目录范围内，统一参见音色定制 API 目录。实时语音识别、实时语音合成等请参见 Realtime API 概述。

## API 端点与鉴权

所有接口使用业务空间专属域名，格式为：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/...
```

其中 `{WorkspaceId}` 为业务空间 ID，`<region>` 取 `cn-beijing` 或 `ap-southeast-1`。

**通用请求头：**

| Header | 值 | 说明 |
|--------|---|------|
| `Authorization` | `Bearer <API Key>` | 对应地域的 API Key |
| `Content-Type` | `application/json` | 固定值 |

音视频翻译接口走 OpenAI 兼容路径 `/compatible-mode/v1/chat/completions`，其余接口走 DashScope 原生路径。

> **注意**：音视频翻译（`qwen3-livetranslate-flash`）**不支持** DashScope 原生接口调用，只能通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)使用。

## 各接口关键参数

### 音频理解

- **端点**：`POST .../services/aigc/multimodal-generation/generation`
- **输入**：`messages` 数组，当前仅支持一条 `user` 消息，`content` 中恰好包含一个 `text` 块和一个 `input_audio` 块。
- **音频来源**：公网 URL 或 Base64 Data URI（`data:audio/...;base64,...`）。
- **流式控制**：请求头 `X-DashScope-SSE: enable`；`parameters.incremental_output` 设为 `true` 时每个事件仅返回增量文本。
- **采样率**：`parameters.sample_rate`，默认 16000 Hz，PCM 输入需显式设置。

### 音频打标

- **提交端点**：`POST .../services/audio/asr/transcription`，请求头须带 `X-DashScope-Async: enable`。
- **查询端点**：`GET .../tasks/{task_id}`。
- **输入**：`input.file_url`，单个音频或视频文件的 HTTP(S) 地址。
- **音轨分离**：`parameters.audio_separation_enabled: true`，可设 `audio_separation_max_spk` 限制最大说话人数。超出上限时跳过分离，仍返回标注。
- **结果获取**：任务成功后从 `output.transcription_url` 下载 JSON，URL 有效期 24 小时。
- **标注内容**：包含 `speech_segments`（人声转写 + 语速/音量/情绪）、`sound_segments`（音效标签）、`background_segments`（背景声描述）及全局场景/情绪摘要。

### 音频生成

- **端点**：`POST .../services/audio/tts/SpeechSynthesizer`
- **核心输入**：`input.text_prompt`（上限 3000 字符），可通过 `@voice1`、`@voice2`、`@voice3` 引用参考音频。
- **参考音频**：`input.references` 数组，最多 3 条，每条 ≤30 秒且 ≤10 MB。支持 WAV/MP3/OGG Opus，不支持裸 PCM。通过 `audio_url` 或 `audio_data`（Base64）二选一提交。
- **输出格式**：`wav`（默认）、`mp3`、`pcm`。**不支持 Opus 输出**。
- **输出参数**：采样率（8000–48000 Hz）、声道数（1/2）、音量（0–100）、语速（0.5–2.0）。
- **时长限制**：播客场景单次最多 240 秒，其他场景最多 120 秒。
- **结果**：通过 `output.audio.url` 下载，有效期 24 小时。

### 音视频翻译

- **端点**：OpenAI 兼容 `POST .../compatible-mode/v1/chat/completions`
- **必须流式**：`stream` 只能设为 `true`。
- **输入**：`messages` 中一条 user 消息，`content` 类型为 `input_audio` 或 `video_url`。
- **翻译参数**：`translation_options.target_lang`（必填），`source_lang`（可选，不填则自动识别）。Python SDK 中需放入 `extra_body`。
- **输出模态**：`modalities` 设为 `["text","audio"]` 可同时输出翻译文本和语音；设为 `["text"]` 仅输出文本。
- **音频输出**：需指定 `audio.voice` 和 `audio.format`（仅支持 `wav`）。

## 使用方式速查

### 同步调用（音频理解 / 音频生成）

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen-audio-3.1-understanding","input":{"messages":[{"role":"user","content":[{"type":"text","text":"转写音频"},{"type":"input_audio","input_audio":{"data":"https://example.com/audio.wav","format":"wav"}}]}]}}'
```

### 异步任务（音频打标）

1. **提交**：POST 请求带 `X-DashScope-Async: enable`，获取 `task_id`。
2. **轮询**：GET `/tasks/{task_id}`，等待 `task_status` 变为 `SUCCEEDED`。
3. **下载**：从 `transcription_url` 获取标注 JSON。

### OpenAI SDK（音视频翻译）

```python
from openai import OpenAI
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen3-livetranslate-flash",
    messages=[{"role":"user","content":[{"type":"input_audio","input_audio":{"data":"https://example.com/audio.wav","format":"wav"}}]}],
    modalities=["text","audio"],
    audio={"voice":"Cherry","format":"wav"},
    stream=True,
    extra_body={"translation_options":{"source_lang":"zh","target_lang":"en"}},
)
for chunk in completion:
    print(chunk)
```

## 限制与注意事项

| 约束项 | 说明 |
|--------|------|
| 音频理解消息数 | 仅支持单条 user 消息，content 中恰好一个 text + 一个 input_audio |
| 音频生成 Prompt 长度 | ≤ 3000 字符 |
| 参考音频数量/时长 | ≤ 3 条，每条 ≤ 30 秒、≤ 10 MB |
| 音频生成时长 | 播客 ≤ 240s，其他 ≤ 120s |
| 输出格式 | 音频生成不支持 Opus 输出；翻译音频输出仅支持 wav |
| 下载 URL 有效期 | 音频打标结果、音频生成文件均为 24 小时 |
| 音轨分离声道要求 | 仅支持单声道输入（channel_id=0） |
| 翻译接口协议 | 仅 OpenAI 兼容，不支持 DashScope 原生接口 |
| 翻译流式要求 | `stream` 必须为 `true` |
| 内容安全 | 所有接口均会进行内容审核，不合规返回 `DataInspectionFailed` |

> **注意**：[音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 目录页标题为"音视频（非实时）"，而 [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) 概述页标题为"音频（非实时）"，两者指向同一组 API，实际覆盖范围包含视频输入（如音视频翻译和音频打标均接受视频文件）。

### 常见错误码

| HTTP 状态码 | 错误码 | 处理建议 |
|-------------|--------|----------|
| 400 | `InvalidParameter` / `CLIENT_ERROR` | 检查输入格式、参数范围、URL 可达性 |
| 400 | `FILE_TOO_LARGE` / `AUDIO_DURATION_TOO_LONG` | 缩减文件大小或时长 |
| 400 | `DataInspectionFailed` | 输入或输出未通过内容安全审核 |
| 401 | `InvalidApiKey` | 核对 API Key 及所属地域 |
| 429 | `Throttling.RateQuota` | 降低请求频率 |
| 500 | `InternalError` / `ASR_RESPONSE_ERROR` | 保留 request_id，稍后重试 |

## 来源文档

- [音频（非实时）](../../raw/model-api-reference/audio-api-directory/audio-api-references.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-references)
- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-api-directory)
- [Qwen-Audio-Understanding HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-understanding-http-api)
- [音频打标 HTTP API](../../raw/model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-asr-captioner-http-api)
- [音频生成 API参考](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) · [官网](https://help.aliyun.com/zh/model-studio/audio-generation-api)
- [音视频翻译](../../raw/model-api-reference/audio-api-directory/qwen3-livetranslate-flash-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-livetranslate-flash-api)



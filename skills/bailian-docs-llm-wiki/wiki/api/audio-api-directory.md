# audio api directory

audio api directory 是百炼平台提供的非实时音视频处理能力的统一入口，涵盖语音识别、语音合成、音频打标、音频生成及音视频翻译等核心功能。所有 API 均采用标准 HTTP 接口设计，支持 JSON 请求与响应，适用于离线批量处理场景。开发者需通过 API Key 认证，并遵循各子服务的输入格式与计费规则。

## 支持的模型/功能

当前目录下包含以下五大能力模块：
- **语音识别（ASR）**：支持多语种、高噪环境下的转写，底层模型为 Qwen-Audio-ASR 系列；详见 [语音识别](audio-api-directory/speech-recognition-api-reference.md)。
- **语音合成（TTS）**：提供多音色、可调节语速/语调的高质量文本转语音服务；参考 [语音合成](audio-api-directory/speech-synthesis-api-reference.md)。
- **音频打标（Audio Captioning）**：对音频内容生成结构化描述标签（如场景、情绪、声源类型），基于 [音频打标](audio-api-directory/qwen-audio-asr-captioner-http-api.md) 实现。
- **音频生成（Audio Generation）**：支持文生音频（text-to-audio），适用于背景音、音效等生成任务；具体参数见 [音频生成](audio-api-directory/audio-generation-api.md)。
- **音视频翻译（A/V Translation）**：面向音视频文件的跨语言字幕生成与语音转译，当前以 [音视频翻译](audio-api-directory/qwen3-livetranslate-flash-api.md) 文档为准。

> **注意**：`qwen3-livetranslate-flash-api.md` 标题中含 “live” 字样，但其实际为**非实时批处理接口**，与实时流式翻译能力无关；该命名易引发误解，应以 [音视频翻译](audio-api-directory/qwen3-livetranslate-flash-api.md) 正文描述的功能边界为准。

## 关键参数

通用请求头需包含：
- `Authorization: Bearer <API_KEY>`
- `Content-Type: application/json`

核心请求体字段（各接口共性）：
- `model`: 必填，如 `"qwen-audio-asr-zh"`、`"qwen-tts-en"`，具体取值需查阅对应子文档；
- `input`: 为音频文件 Base64 编码字符串或 OSS URL（推荐），最大支持 100 MB；
- `parameters`: 可选对象，控制识别精度、合成风格等，详细字段请见 [语音识别](audio-api-directory/speech-recognition-api-reference.md) 和 [语音合成](audio-api-directory/speech-synthesis-api-reference.md)。

## 使用方式

1. 上传音频至百炼支持的存储（本地 Base64 或 OSS URL）；
2. 构造 POST 请求至对应子接口 endpoint（如 `/v1/audio/speech-recognition`）；
3. 解析 JSON 响应中的 `output` 字段获取结果；异步任务返回 `task_id`，需轮询 `/v1/tasks/{id}` 查询状态。

完整调用示例与错误码说明，请参阅 [概述](audio-api-directory/audio-api-references.md)。

## 限制和注意事项

- 单次请求音频时长上限为 60 分钟（ASR/TTS）或 30 秒（Audio Generation）；
- 音频格式仅支持 WAV、MP3、M4A、FLAC，采样率建议 16kHz/44.1kHz；
- 所有接口均不支持流式响应，**非实时**是本目录的根本约束，切勿用于低延迟场景；
- 多语种识别需显式指定 `language` 参数，未指定时默认为 `"auto"`（自动检测），但准确率低于显式指定；该行为在 [语音识别](audio-api-directory/speech-recognition-api-reference.md) 中明确定义。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)



# audio api directory

audio api directory 是百炼平台提供的非实时音视频处理能力的统一入口，涵盖语音识别、语音合成、音频打标、音频生成及音视频翻译等核心功能。所有 API 均采用标准 HTTP 接口设计，支持 JSON 请求与响应，适用于离线批量处理场景。开发者需通过 API Key 认证，并遵循各子服务的输入格式与计费规则。

## 支持的模型/功能

当前目录下包含以下五大能力模块：
- **语音识别（ASR）**：支持多语种、高噪环境下的转写，底层模型为 Qwen-Audio-ASR 系列；详见 [语音识别](audio-api-directory/speech-recognition-api-reference.md)  
- **语音合成（TTS）**：提供多音色、可调节语速/语调的文本到语音服务；详见 [语音合成](audio-api-directory/speech-synthesis-api-reference.md)  
- **音频打标（Audio Captioning）**：对音频内容生成结构化标签与简要描述，适用于媒资管理；详见 [音频打标](audio-api-directory/qwen-audio-asr-captioner-http-api.md)  
- **音频生成（Audio Generation）**：基于文本提示生成高质量背景音、音效或人声片段；详见 [音频生成](audio-api-directory/audio-generation-api.md)  
- **音视频翻译（Livetranslate Flash）**：支持音视频文件的跨语言字幕生成与语音替换（非实时模式），注意该能力在 [音视频翻译](audio-api-directory/qwen3-livetranslate-flash-api.md) 中明确限定为离线批处理，不支持流式输入  

> **注意**：原始文档中 `qwen3-livetranslate-flash-api.md` 标题含 “flash”，但其实际功能描述与 `qwen-audio-asr-captioner-http-api.md` 存在接口字段重叠（如均要求 `audio_url` 且禁止 base64 内联），建议优先以 [音视频翻译](audio-api-directory/qwen3-livetranslate-flash-api.md) 的参数定义为准，后者更新于 2024-09，而前者最后更新为 2024-07。

## 关键参数

所有子 API 共享以下基础参数：
- `model`: 必填，值为具体模型标识（如 `qwen-audio-asr-v1`, `qwen-tts-v2`），不可省略或泛用 `qwen-audio`  
- `input.audio_url`: 必填（除 TTS 外），支持 HTTPS 公网可访问 URL，暂不支持本地文件或 base64 编码；[音频打标](audio-api-directory/qwen-audio-asr-captioner-http-api.md) 明确禁止 `input.audio_data` 字段  
- `input.text`: TTS 和音视频翻译必填，ASR 和音频打标忽略  
- `response_format`: 可选，支持 `json`（默认）或 `srt`（仅限翻译与 ASR）

## 使用方式

1. 构造 POST 请求至 `https://dashscope.aliyuncs.com/api/v1/services/aigc/audio`  
2. Header 中设置 `Authorization: Bearer <api_key>` 与 `Content-Type: application/json`  
3. Body 按目标能力选择对应 schema（参考各子文档的 `Request Body Example`）  
4. 同步返回结果（非 webhook 回调），超时阈值为 300 秒；大文件建议预检 `HEAD` 请求校验 `audio_url` 可达性  

## 限制和注意事项

- 单次请求音频时长上限为 60 分钟（ASR/TTS/打标）或 30 秒（音频生成），超出将返回 `400 InvalidInput`  
- 所有音频必须为 PCM/WAV/MP3/M4A 格式，采样率建议 16kHz–48kHz，单声道优先；[语音识别](audio-api-directory/speech-recognition-api-reference.md) 特别指出双声道可能降低准确率  
- 不支持实时流式传输（WebSocket 或 chunked transfer），请勿尝试分片上传或长连接保活  
- 错误码统一遵循 [概述](audio-api-directory/audio-api-references.md) 中定义的 `code` 与 `message` 结构，调试时应优先检查 `request_id` 并结合控制台日志定位

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)



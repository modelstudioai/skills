# audio api directory

百炼平台的 Audio API Directory 提供了一组面向非实时场景的音视频处理能力，涵盖语音识别、语音合成、音频打标、音频生成及音视频翻译等核心功能。所有接口均通过 HTTP RESTful 方式调用，支持标准 JSON 请求与响应格式。开发者需关注各模型的输入约束、计费粒度及地域可用性，具体细节请参阅对应子文档。

## 支持的模型/功能

当前目录下包含以下 5 类非实时音视频处理能力：
- **语音识别（ASR）**：支持多语种、长音频转写，适用于会议记录、访谈整理等场景  
- **语音合成（TTS）**：提供多种音色与语速调节能力，输出 WAV/MP3 格式音频  
- **音频打标（Audio Captioning）**：对无文本音频生成结构化描述标签（如“背景有键盘敲击声”“男性普通话，语速中等”），详见 [音频打标](../../raw/audio-api-directory/qwen-audio-asr-captioner-http-api.md)  
- **音频生成（Audio Generation）**：基于文本提示生成高质量音频片段，支持音效、旁白等类型，详见 [音频生成](../../raw/audio-api-directory/audio-generation-api.md)  
- **音视频翻译（LiveTranslate Flash）**：虽命名含 “Live”，但该接口实际为**非实时批量翻译**，适用于预录制音视频文件的跨语言转译，详见 [音视频翻译](../../raw/audio-api-directory/qwen3-livetranslate-flash-api.md)

> **注意**：原始文档中将 `qwen3-livetranslate-flash-api.md` 归类于“非实时”目录，但其接口名与部分旧版实时流式文档存在命名混淆；实际该 API 不支持 WebSocket 或流式响应，仅接受完整音频文件上传后异步返回结果，因此按功能本质划入非实时范畴。

## 关键参数

通用请求头需包含 `Authorization: Bearer <api_key>` 与 `Content-Type: application/json`。各接口共性关键参数包括：
- `model`：必需，指定模型标识符（如 `qwen2-audio-asr`、`qwen2-tts-zh`），取值须严格匹配 [概述](../../raw/audio-api-directory/audio-api-references.md) 中所列模型列表  
- `audio_url` 或 `audio_base64`：二选一，用于传入音频数据；远程 URL 需可公开访问且响应头含 `Content-Length`  
- `response_format`：可选，控制返回格式（`json` 默认，部分接口支持 `srt`、`vtt`）  
- `language`：ASR/TTS 类接口必需，明确指定源/目标语言代码（如 `zh`、`en`、`ja`）

## 使用方式

1. 确认所需能力对应的具体子接口（如语音识别使用 `/v1/audio/transcriptions`）  
2. 构造 POST 请求，携带上述关键参数及音频数据  
3. 同步等待响应（所有接口均为同步调用，无 callback 或 webhook 机制）  
4. 解析返回的 `result` 字段（结构因功能而异，详见各子文档响应示例）

## 限制和注意事项

- 单次请求音频时长上限为 **30 分钟**（ASR/TTS）、**10 分钟**（音频生成）、**5 分钟**（打标与翻译）  
- 音频格式仅支持 `mp3`、`wav`、`flac`、`m4a`；采样率建议 16kHz 或 44.1kHz，位深 16bit  
- 所有接口均不支持分片上传或断点续传，超大文件请预先压缩或切分  
- 计费按实际处理时长（秒）或字符数（TTS）计量，空音频、静音段仍计入时长  
- 错误码统一遵循 RFC 7807，常见 `400 Bad Request` 多因 `audio_url` 不可达或 `model` 不在白名单内，可先验证 [概述](../../raw/audio-api-directory/audio-api-references.md) 中的模型可用性

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)



# audio api directory

audio api directory 是百炼平台提供的非实时音视频处理能力集合，涵盖语音识别、语音合成、音频打标、音频生成及音视频翻译等核心功能。所有接口均通过 HTTP RESTful 方式调用，适用于离线批量处理或低延迟要求不严格的场景。详细技术细节请参考 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)。

## 支持的模型与功能

当前目录下支持以下功能模块（均基于 `qwen-audio` 系列及 `qwen3-livetranslate-flash` 模型）：
- **语音识别（ASR）**：支持多语种、带标点和说话人分离的转写；  
- **语音合成（TTS）**：提供多种音色与语速控制；  
- **音频打标（Audio Captioning）**：对无文本音频生成结构化描述标签；  
- **音频生成（Audio Generation）**：根据文本提示生成高质量音频片段；  
- **音视频翻译（LiveTranslate Flash）**：支持源语种到目标语种的端到端音视频字幕/语音翻译。  
各功能的具体能力边界与模型版本详见 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)。

## 关键参数

通用请求头需包含 `Authorization: Bearer <api_key>`；所有接口均要求 `Content-Type: application/json`。关键参数包括：
- `model`: 必填，如 `"qwen-audio-asr"`、`"qwen-audio-tts"`、`"qwen3-livetranslate-flash"`；  
- `input`: 音频数据以 base64 编码字符串或 OSS URL 形式传入（部分接口支持二者之一）；  
- `parameters`: 控制行为的 JSON 对象，例如 `{"language": "zh", "enable_punctuation": true}`；  
- `response_format`: 可选 `"json"` 或 `"srt"`（仅限 ASR 和翻译接口）。  
参数定义与默认值以各子接口文档为准，例如 [语音识别](../../raw/model-api-reference/audio-api-directory/speech-recognition-api-reference.md) 中明确 `enable_diarization` 为布尔类型且默认 `false`。

## 使用方式

1. 上传音频至百炼支持的存储（本地 base64 或 OSS URL）；  
2. 构造 POST 请求至对应功能 endpoint（如 `/v1/audio/transcriptions`）；  
3. 解析响应体中的 `output` 字段（结构化 JSON 或 SRT 字符串）。  
完整调用示例见 [语音合成](../../raw/model-api-reference/audio-api-directory/speech-synthesis-api-reference.md)，其中包含 Python SDK 调用片段与错误码说明。

## 限制和注意事项

- 单次请求音频时长上限为 30 分钟（ASR/TTS）、5 分钟（音频生成），超长文件需分片；  
- 音频格式仅支持 `wav`、`mp3`、`m4a`、`flac`，采样率建议 16kHz/44.1kHz；  
- > **注意**：[音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 中列出的 `qwen-audio-asr-captioner-http-api.md` 已于 v2.3.0 版本起废弃，其功能已合并至统一 ASR 接口并启用新参数 `enable_captioning`，旧路径不再维护；  
- 所有接口均不支持流式响应，如需实时能力，请参阅 `realtime-audio-api` 目录；  
- 音频生成接口暂不支持中文语音克隆，该能力在 [音频生成](../../raw/model-api-reference/audio-api-directory/audio-generation-api.md) 中已明确标注为“仅限英文提示+预设音色”。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)



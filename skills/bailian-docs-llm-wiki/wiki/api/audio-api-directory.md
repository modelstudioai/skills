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
- `input`: 音频数据以 Base64 编码字符串或 OSS URL 形式传入（部分接口支持二者之一，具体见 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)）；  
- `parameters`: 可选对象，用于控制输出格式（如 `output_format="srt"`）、语言（`source_lang="zh"` / `target_lang="en"`）、采样率等。

> **注意**：`qwen-audio-asr-captioner-http-api.md` 中声明支持 `wav` 和 `mp3` 格式，但 `audio-generation-api.md` 明确限定仅接受 `wav` 作为输入格式——实际调用前请以最新 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 中的“兼容格式”表格为准。

## 使用方式

1. 上传音频至百炼支持的存储（如 OSS），获取可公开访问的 URL；或直接 Base64 编码音频二进制数据（≤25 MB）；  
2. 构造 POST 请求至对应功能 endpoint（例如 ASR 接口为 `/v1/audio/transcriptions`）；  
3. 解析 JSON 响应，检查 `status_code` 与 `error` 字段判断执行结果。  
完整示例与 SDK 调用方式参见各子模块文档，如 [语音识别](../../raw/audio-api-directory/speech-recognition-api-reference.md)。

## 限制和注意事项

- 单次请求音频时长上限为 600 秒（10 分钟），超长音频需分段处理；  
- 免费试用额度按调用次数与音频时长双重计费，超出后触发配额限制（HTTP 429）；  
- `qwen3-livetranslate-flash` 当前**不支持实时流式输入**，仅接受完整音视频文件，此限制与文档标题“音视频（非实时）”一致；  
- 所有音频输入必须为单声道（mono），立体声（stereo）将被静音左/右通道之一，建议预处理转换。  
如遇模型返回异常或字段缺失，请优先核对原始文档中各接口的 `response schema` 定义，例如 [音频打标](../../raw/audio-api-directory/qwen-audio-asr-captioner-http-api.md) 的输出结构。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)



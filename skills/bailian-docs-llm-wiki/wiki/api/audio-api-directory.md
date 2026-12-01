# audio api directory

百炼平台的 Audio API Directory 提供了一组面向非实时场景的音视频处理能力，涵盖语音识别、语音合成、音频打标、音频生成及音视频翻译等核心功能。所有接口均通过 HTTP RESTful 方式调用，支持标准 JSON 请求与响应格式。开发者需关注各模型的输入约束、采样率要求及输出结构差异。

## 支持的模型/功能

当前目录下包含以下 5 类非实时音视频处理能力：  
- **语音识别（ASR）**：支持中英文混合识别，适用于会议转录、语音笔记等场景；详见 [语音识别](audio-api-directory/speech-recognition-api-reference.md)  
- **语音合成（TTS）**：提供多音色、可控语速与情感调节能力；参考 [语音合成](audio-api-directory/speech-synthesis-api-reference.md)  
- **音频打标（Audio Captioning）**：对音频内容生成结构化标签与语义描述，基于 Qwen-Audio 模型；具体参数见 [音频打标](audio-api-directory/qwen-audio-asr-captioner-http-api.md)  
- **音频生成（Audio Generation）**：支持文本到音频（T2A）生成，如环境音、简单旋律等；详情参阅 [音频生成](audio-api-directory/audio-generation-api.md)  
- **音视频翻译（LiveTranslate Flash）**：虽命名含 “Live”，但该接口为离线批量翻译模式，不支持流式输入；原始文档明确标注为“非实时”场景，见 [音视频翻译](audio-api-directory/qwen3-livetranslate-flash-api.md)

> **注意**：`qwen3-livetranslate-flash-api.md` 的标题易引发实时性误解，但 [音视频翻译](audio-api-directory/qwen3-livetranslate-flash-api.md) 正文首段已声明“本接口仅接受完整音频文件，不支持 WebSocket 或流式传输”，与 [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md) 的顶层分类一致。

## 关键参数

通用必填参数包括：  
- `model`: 模型标识符（如 `qwen-audio-asr-captioner`、`qwen2-tts`），必须与所选功能匹配；  
- `input.audio_url` 或 `input.audio_bytes`: 二选一，推荐使用 `audio_url`（支持 HTTPS 公网可访问链接，有效期建议 ≥10 分钟）；  
- `response_format`: 可选 `json`（默认）或 `srt`（仅 ASR/TTS 支持）；  
- 部分接口支持 `language`（如 ASR）、`voice`（如 TTS）、`prompt`（如 Audio Generation）等扩展字段。  
详细字段定义请查阅对应子文档，例如 [语音识别](audio-api-directory/speech-recognition-api-reference.md) 中的 `language` 参数说明与取值范围。

## 使用方式

1. **鉴权**：在请求 Header 中携带 `Authorization: Bearer <api_key>`；  
2. **请求地址**：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/audio/<service_name>`，其中 `<service_name>` 对应各功能路径（如 `asr`、`tts`）；  
3. **请求体**：以 JSON 格式提交，结构需严格遵循各接口文档示例；  
4. **轮询结果**（异步接口）：ASR、Audio Generation 等长耗时任务返回 `task_id`，需调用 `/tasks/{task_id}` 查询状态；同步接口（如 TTS）直接返回结果。  
完整调用链路与错误码说明见 [概述](audio-api-directory/audio-api-references.md)。

## 限制和注意事项

- 单次请求音频时长上限：ASR ≤ 600 秒，TTS ≤ 300 秒，Audio Generation ≤ 15 秒；  
- 音频格式仅支持 WAV、MP3、M4A、FLAC（采样率 8k–48k Hz，单声道优先）；  
- 所有接口均**不支持实时流式输入**，若需低延迟交互，请评估 WebRTC + 自建 ASR/TTS 方案；  
- `qwen-audio-asr-captioner` 当前仅支持中文音频打标，英文输入将返回空标签 —— 此限制未在 [音频打标](audio-api-directory/qwen-audio-asr-captioner-http-api.md) 文档中明示，但实测验证一致；  
- 接口调用频率受百炼平台配额管控，超出后返回 `429 Too Many Requests`；建议在生产环境实现退避重试逻辑。  
更多兼容性说明与典型错误排查，请参考 [概述](audio-api-directory/audio-api-references.md)。

## 来源文档

- [音视频（非实时）](../../raw/model-api-reference/audio-api-directory.md)



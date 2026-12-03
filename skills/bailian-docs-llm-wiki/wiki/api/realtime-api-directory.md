# realtime api directory

百炼平台的 Realtime API Directory 提供了面向低延迟音视频场景的一系列实时模型服务接口，覆盖语音识别（ASR）、语音合成（TTS）、多模态理解与生成、实时音视频翻译等核心能力。所有接口均针对流式输入/输出优化，支持 WebSocket 和 HTTP 流式调用。开发者需根据具体任务选择对应子目录下的详细文档进行集成。

## 支持的模型与功能

当前 Realtime API Directory 包含以下主要能力模块：
- 实时多模态交互：支持音视频流联合理解与响应，详见 [实时多模态](../../raw/realtime-api-directory/omni-realtime-api-directory.md)  
- 实时语音识别（ASR）：提供高精度、低延迟的流式语音转文本能力，支持多语种和自定义热词，详见 [实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md)  
- 实时语音合成（TTS）：支持情感可控、端到端流式音频生成，兼容多种音色与语速调节，详见 [实时语音合成](../../raw/realtime-api-directory/realtime-tts-model-apis.md)  
- 专用音频模型：包括 Qwen-Audio-Realtime（低延迟音频理解）和 Qwen-Audio-Live（直播场景增强），分别见 [Qwen-Audio-Realtime](../../raw/realtime-api-directory/audio-realtime-api-directory.md) 与 [Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md)  
- 实时音视频翻译：支持双语实时字幕与语音同传，适用于跨国会议与直播场景，详见 [实时音视频翻译](../../raw/realtime-api-directory/livetranslate-realtime-api-directory.md)

> **注意**：[音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 文档中列出的链接结构为导航索引，不包含参数定义或调用示例；实际开发请务必查阅各子目录下对应的具体 API 文档（如 `realtime-asr-model-apis.md`），避免依赖该顶层索引页的过时描述。

## 关键参数

通用关键参数（适用于多数 Realtime API）包括：
- `model`: 必填，指定模型标识符（如 `qwen-audio-realtime-v1`、`qwen2-tts-realtime-v1`），值必须来自各子文档明确列出的合法模型列表  
- `stream`: 布尔值，启用流式响应（默认 `true`）；设为 `false` 将退化为同步请求（不推荐用于实时场景）  
- `audio_format` / `input_format`: 指定输入音频编码格式（如 `pcm16`、`opus`），需与客户端实际发送格式严格一致  
- `response_format`: 控制返回内容结构（如 `json`、`vtt`、`srt`），部分 TTS 接口还支持 `raw` 返回二进制音频流  

各模型特有参数（如 ASR 的 `language`、TTS 的 `voice`、翻译的 `source_lang`/`target_lang`）请以对应子文档为准，例如 [实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md) 中明确定义了 `language` 的可选值及默认行为。

## 使用方式

1. **认证**：使用标准百炼 API Key（`Authorization: Bearer <api_key>`），无需额外 OAuth 流程  
2. **协议**：优先使用 WebSocket（`wss://dashscope.aliyuncs.com/realtime/v1/...`）实现全双工流式交互；HTTP POST（`https://dashscope.aliyuncs.com/realtime/v1/...`）仅支持单向流式响应（如 ASR 上行+下行文本）  
3. **数据帧**：WebSocket 连接建立后，按协议分帧发送 `audio`、`text` 或 `control` 类型消息；HTTP 流需通过 `Transfer-Encoding: chunked` 分块上传音频数据  
4. **错误处理**：关注 `status_code` 与 `error.code` 字段（如 `InvalidAudioFormat`、`ModelNotReady`），重试前应检查 `retry-after` 响应头  

完整握手流程与帧格式定义，请参考 [实时多模态](../../raw/realtime-api-directory/omni-realtime-api-directory.md) 中的连接生命周期说明。

## 限制和注意事项

- 单连接最大持续时长：30 分钟（ASR/TTS）或 15 分钟（多模态/翻译），超时后需重建连接  
- 音频采样率要求严格：PCM 输入必须为 16kHz/8kHz 单声道，非标格式将直接拒绝（参见 [实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md) 的输入约束章节）  
- WebSocket 连接数限制：免费版账户最多 5 并发，企业版按配额配置；超出将返回 `ConnectionLimitExceeded` 错误  
- 所有 Realtime API **不支持**批量请求或离线文件提交；若需处理录制文件，请改用对应模型的非实时（batch）API  

> **注意**：[Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md) 文档中标注的“支持 48kHz 输入”与 [实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md) 中统一要求的“仅限 16kHz/8kHz”存在冲突。实际接入时请以 `realtime-asr-model-apis.md` 的约束为准，Qwen-Audio-Live 的 48kHz 支持目前仅限特定内测通道，正式环境仍需预处理降采样。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)



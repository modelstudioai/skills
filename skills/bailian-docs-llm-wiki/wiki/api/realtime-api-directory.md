# realtime api directory

实时 API 目录汇总了百炼平台支持的低延迟、流式交互类音视频模型能力，涵盖语音识别（ASR）、语音合成（TTS）、多模态理解与生成、实时翻译等场景。所有接口均面向流式请求设计，适用于通话助手、实时字幕、虚拟人交互等对端到端延迟敏感的应用。该目录结构化呈现各模型的接入路径、核心参数及约束条件，便于开发者快速选型与集成。

## 支持的模型/功能

当前实时 API 目录覆盖以下核心能力：
- 实时语音识别（ASR）：支持中文、英文及多语种流式识别，含标点恢复与说话人分离选项  
- 实时语音合成（TTS）：提供多音色、可控语速/语调的流式音频生成  
- 实时多模态（Omni-Realtime）：支持音视频输入下的联合理解与响应（如视觉辅助ASR、指令驱动TTS）  
- Qwen-Audio-Realtime 与 Qwen-Audio-Live：分别面向高精度离线推理与超低延迟在线推流场景  
- 实时音视频翻译（LiveTranslate）：支持双语实时互译+字幕同步输出  

完整能力列表详见 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)。

## 关键参数

通用关键参数（各子接口共用或按需扩展）包括：
- `model`: 必填，指定模型标识符（如 `qwen-audio-realtime-v1`, `qwen2-asr-streaming`），取值须严格匹配 [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md) 中定义的模型名  
- `stream`: 布尔值，必须设为 `true`，所有实时接口仅支持流式响应  
- `audio_format` / `video_format`: 指定输入媒体格式（如 `pcm`, `opus`, `h264`），需与实际传输一致  
- `sample_rate`: 音频采样率（ASR/TTS 场景必填），常见值为 `16000` 或 `48000`  
- `response_format`: 控制输出结构（如 `text`, `srt`, `json`），部分模型支持多格式切换  

> **注意**：`max_duration` 参数在 [实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md) 中定义为单次会话最大时长（秒），但在 [Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md) 文档中已被弃用，实际以连接存活时间为准；请以最新 SDK 示例为准。

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头  
2. **Endpoint**：统一基础路径为 `https://dashscope.aliyuncs.com/api/v1/realtime`，后接具体模型子路径（如 `/asr`, `/tts`, `/omni`）  
3. **请求体**：以 `application/json` 发送初始化配置，后续通过 WebSocket 或 HTTP/2 Server-Sent Events（SSE）持续推送二进制音频/视频帧  
4. **响应处理**：服务端以 chunked 方式返回结构化 JSON 流（含 `type`, `data`, `timestamp` 字段），客户端需按序解析并拼接  

详细协议细节与代码示例参见 [实时多模态](../../raw/realtime-api-directory/omni-realtime-api-directory.md)。

## 限制和注意事项

- 单连接最长存活时间为 30 分钟（含静默期），超时后需重连  
- 音频流要求恒定采样率与位深，变采样率或压缩格式（如 MP3）需客户端预解码  
- TTS 接口不支持实时中断重置，若需动态停顿，应使用 `pause`/`resume` 控制帧而非终止连接  
- 所有实时模型暂不支持跨区域部署，请求必须路由至模型所在地域（如 `cn-shanghai`）  

如遇流式断连或乱序问题，请首先核对客户端帧时间戳连续性，并参考 [实时语音合成](../../raw/realtime-api-directory/realtime-tts-model-apis.md) 中的调试建议。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)



# realtime api directory

实时 API 目录汇总了百炼平台支持的低延迟、流式交互类音视频模型能力，涵盖语音识别（ASR）、语音合成（TTS）、多模态理解与生成、实时翻译等场景。所有接口均面向流式输入/输出设计，适用于会议转录、智能客服、实时字幕、虚拟人驱动等对端到端延迟敏感的应用。开发者需结合具体模型文档确认能力边界与协议细节。

## 支持的模型/功能

当前目录覆盖以下核心能力模块：
- 实时语音识别（ASR）：支持中英文混合、带标点与说话人分离的流式识别  
- 实时语音合成（TTS）：提供多音色、可控语速与情感韵律的流式音频生成  
- 实时多模态（Omni-Realtime）：融合音频、文本、部分视觉信号的联合理解与响应（详见 [实时多模态](../../raw/realtime-api-directory/omni-realtime-api-directory.md)）  
- Qwen-Audio-Realtime 与 Qwen-Audio-Live：分别面向高精度离线增强型与超低延迟在线推断场景（参见 [Qwen-Audio-Realtime](../../raw/realtime-api-directory/audio-realtime-api-directory.md) 和 [Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md)）  
- 实时音视频翻译（LiveTranslate）：支持音视频流直译为目标语言文本或合成语音（见 [实时音视频翻译](../../raw/realtime-api-directory/livetranslate-realtime-api-directory.md)）

> **注意**：`Qwen-Audio-Live` 文档中声明的 WebSocket 心跳间隔（30s）与 `实时多模态` 文档中推荐的 15s 存在不一致，建议以各模型最新 SDK 示例为准，服务端实际容忍上限为 45s。

## 关键参数

通用关键参数（各模型共性）包括：
- `model`: 必填，模型标识符（如 `qwen-audio-live`, `qwen2-asr-realtime-zh`）  
- `stream`: 布尔值，必须设为 `true`  
- `response_format`: 可选，指定返回格式（`json` 或 `bytes`，TTS 默认 `bytes`）  
- `sample_rate`: 音频采样率（Hz），ASR/TTS 模型要求严格匹配（常见 16000 或 48000）  
- `language`: ASR/TTS 场景下必填，如 `"zh"`、`"en"`；多模态模型支持自动检测  

部分模型特有参数（如 `enable_punctuation`、`voice`、`translation_target`）请查阅对应模型文档，例如 [实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md) 中详细定义了标点恢复与热词增强参数。

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头  
2. **协议**：全部接口仅支持 WebSocket 连接（`wss://dashscope.aliyuncs.com/realtime/v1/...`）  
3. **消息流**：客户端按帧发送音频数据（Base64 编码 PCM）或控制指令（`{"type": "session.update", ...}`）；服务端以 `event` 字段区分消息类型（`input_audio_buffer.append`, `response.text.delta`, `response.audio.delta` 等）  
4. **会话管理**：首次连接需发送 `session.update` 初始化参数；会话超时默认 60 秒无数据即断连  

完整握手流程与事件解析示例见 [概述](../../raw/realtime-api-directory/realtime-api-overview.md)。

## 限制和注意事项

- 单次会话最长持续 10 分钟（含静音期），超时后需重建连接  
- 音频帧大小建议 20–200ms（对应 320–3200 字节 PCM @16kHz），过大将增加延迟并可能触发服务端截断  
- 不支持跨模型复用同一 WebSocket 连接；切换模型必须新建连接  
- 所有实时 API 均不支持重试机制，客户端需自行实现断线重连与上下文续传逻辑  
- `Qwen-Audio-Live` 的首包延迟（TTFT）承诺 ≤300ms（P95），但实际受网络抖动与客户端编码性能影响显著——该指标未在 [Qwen-Audio-Realtime](../../raw/realtime-api-directory/audio-realtime-api-directory.md) 文档中复现，开发者应按实际模型选型验证 SLA

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)



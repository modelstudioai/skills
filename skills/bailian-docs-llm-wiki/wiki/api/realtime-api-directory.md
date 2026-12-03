# realtime api directory

实时 API 目录汇总了百炼平台支持的低延迟、流式交互类音视频模型能力，适用于语音识别、语音合成、多模态理解与生成、实时翻译等场景。所有接口均面向流式请求设计，强调端到端延迟控制与会话状态管理。开发者需结合具体模型文档确认能力边界与协议细节。

## 支持的模型与功能

当前实时 API 覆盖以下核心能力类别：
- 实时语音识别（ASR）：支持多语种、带标点/说话人分离的流式转写  
- 实时语音合成（TTS）：支持情感韵律控制、低延迟音频流输出  
- 实时多模态交互（Omni）：融合语音、文本、图像输入的流式推理（参见 [实时多模态](../../raw/realtime-api-directory/omni-realtime-api-directory.md)）  
- Qwen-Audio-Realtime 与 Qwen-Audio-Live：分别面向高保真音频理解与强实时直播场景（详见 [Qwen-Audio-Realtime](../../raw/realtime-api-directory/audio-realtime-api-directory.md) 和 [Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md)）  
- 实时音视频翻译（LiveTranslate）：支持源语语音→目标语语音/文本的端到端流式翻译  

> **注意**：[实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md) 文档中列出的 `punctuation` 参数在 v2.3+ SDK 中已默认启用，但旧版 HTTP 接口仍需显式传入；请以 [实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md) 的最新参数说明为准。

## 关键参数

通用关键参数（各模型共用或按需扩展）：
- `model`: 必填，模型标识符（如 `qwen-audio-realtime`, `qwen2-asr-realtime-zh`）  
- `stream`: 布尔值，必须为 `true`（实时 API 不支持非流式调用）  
- `response_format`: 可选，指定返回格式（`json` 或 `wav`/`mp3` 等二进制音频格式）  
- `sample_rate`: 音频采样率（Hz），需与模型要求一致（常见为 16000 或 48000）  
- `language`: ASR/TTS 场景下必填语言代码（如 `zh`, `en`, `ja`）  

部分模型特有参数（如 Omni 模型的 `input_modalities`、LiveTranslate 的 `target_language`）请参考对应子目录文档，例如 [实时音视频翻译](../../raw/realtime-api-directory/livetranslate-realtime-api-directory.md)。

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头  
2. **Endpoint**：统一接入地址为 `https://dashscope.aliyuncs.com/api/v1/realtime`  
3. **协议**：仅支持 WebSocket（推荐）或 HTTP/2 Server-Sent Events（SSE）；HTTP/1.1 不支持  
4. **数据帧**：音频需按模型要求分块（通常 20–200ms PCM 帧），文本输入需封装为 JSON 消息体  
5. **会话管理**：每个连接对应一个独立会话，超时（默认 5 分钟无活动）后自动关闭  

完整握手流程与消息结构示例见 [概述](../../raw/realtime-api-directory/realtime-api-overview.md)。

## 限制和注意事项

- 单连接最大持续时间：30 分钟（硬限制，超时后连接强制关闭）  
- 音频输入总时长上限：单次会话不超过 2 小时（按累计解码时长计）  
- 并发连接数受 API Key 配额限制，详情见配额管理控制台  
- 所有实时 API **不支持重试机制**：网络中断需重建连接并重新初始化会话（状态不保留）  
- 模型加载延迟因实例调度可能波动，首次请求建议预留 ≤800ms 初始化时间  

> **注意**：[Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md) 文档中提及的“支持 1080p 视频流输入”为历史描述，当前版本仅接受音频流；视频相关能力尚未开放，实际使用请以 [Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md) 当前内容为准。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)



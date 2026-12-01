# realtime api directory

实时 API 目录汇总了百炼平台支持的低延迟、流式交互类音视频模型能力，适用于语音识别、语音合成、多模态理解与生成、实时翻译等场景。所有接口均面向流式请求设计，强调端到端延迟控制与会话状态管理。开发者需结合具体模型文档确认能力边界与协议细节。

## 支持的模型/功能

当前实时 API 覆盖以下核心能力类别：
- 实时语音识别（ASR）：支持多语种、带标点与说话人分离的流式转写  
- 实时语音合成（TTS）：提供低延迟音频流输出，支持情感与语速调节  
- 实时多模态（Omni）：融合语音、文本、视觉信号的端到端实时交互（详见 [实时多模态](../../raw/realtime-api-directory/omni-realtime-api-directory.md)）  
- Qwen-Audio-Realtime 与 Qwen-Audio-Live：分别面向高保真音频理解与强实时性直播场景（参见 [Qwen-Audio-Realtime](../../raw/realtime-api-directory/audio-realtime-api-directory.md) 和 [Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md)）  
- 实时音视频翻译（LiveTranslate）：支持源音视频流输入、目标语言字幕+语音双路输出  

> **注意**：[实时语音识别](../../raw/realtime-api-directory/realtime-asr-model-apis.md) 文档中列出的 `punctuation` 参数在 v2.3+ SDK 中已默认启用，但旧版 HTTP 接口仍需显式传入；该行为差异未在 [概述](../../raw/realtime-api-directory/realtime-api-overview.md) 中同步说明，请以各模型子文档为准。

## 关键参数

通用关键参数（各模型共用或按需扩展）：
- `model`: 必填，如 `qwen-audio-realtime`, `qwen2-asr-16k`  
- `stream`: 布尔值，必须为 `true`（实时 API 不支持非流式调用）  
- `input_format` / `output_format`: 指定音频编码格式（如 `pcm`, `wav`, `opus`），需与实际 payload 匹配  
- `sample_rate`: 音频采样率（Hz），常见值为 `16000` 或 `48000`，不同模型要求不同  
- `language`: ASR/TTS 场景下必填，如 `zh`, `en`, `ja`；部分多语种模型支持自动检测（见 [实时多模态](../../raw/realtime-api-directory/omni-realtime-api-directory.md)）

## 使用方式

1. **认证**：使用 `Authorization: Bearer <api_key>` 请求头  
2. **Endpoint**：统一为 `POST https://dashscope.aliyuncs.com/api/v1/realtime/<model>`  
3. **数据传输**：通过 WebSocket 或 HTTP/2 流式上传二进制音频帧（chunk），首帧需携带元数据（如 `sample_rate`, `channels`）  
4. **响应解析**：服务端按事件流（EventStream）返回 `text`, `audio`, `event` 等类型消息，需按 `data:` 行解析  

示例初始化请求体（JSON）：
```json
{
  "model": "qwen2-asr-16k",
  "stream": true,
  "language": "zh",
  "input_format": "pcm",
  "sample_rate": 16000
}
```

## 限制和注意事项

- 单次会话最大时长：30 分钟（ASR/TTS）、15 分钟（Omni 多模态）  
- 音频输入需严格满足格式与采样率要求，否则返回 `400 Bad Request`（错误码定义见 [概述](../../raw/realtime-api-directory/realtime-api-overview.md)）  
- WebSocket 连接空闲超时为 60 秒，需定期发送心跳帧（`{"type":"ping"}`）  
- 所有实时 API 均不支持重试机制，网络中断需重建会话并重新提交上下文（如 ASR 的 partial result 缓存需由客户端维护）  
- Qwen-Audio-Live 对输入音频信噪比（SNR）敏感，低于 10dB 时识别准确率显著下降（该限制未在 [Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md) 文档中明确标注，建议实测验证）

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)



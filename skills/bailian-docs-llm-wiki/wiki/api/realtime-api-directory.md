# realtime api directory

实时 API 目录汇总了百炼平台支持的低延迟、流式交互类音视频模型能力，涵盖语音识别（ASR）、语音合成（TTS）、多模态理解与生成、实时翻译等场景。所有接口均面向流式输入/输出设计，适用于通话助手、实时字幕、虚拟人交互等对端到端时延敏感的应用。该目录结构化呈现各模型的接入路径与能力边界，是开发者集成实时音视频能力的统一入口。

## 支持的模型与功能

当前实时 API 目录覆盖以下核心能力模块：
- 实时多模态交互：支持音频+文本联合输入与响应，如 [Qwen-Audio-Realtime](../../raw/realtime-api-directory/audio-realtime-api-directory.md)；
- 实时语音识别（ASR）：流式语音转文本，支持多语种与标点预测；
- 实时语音合成（TTS）：低延迟音频流生成，支持情感与语速调节；
- 实时音视频翻译：端到端语音→目标语言语音，含 [Qwen-Audio-Live](../../raw/realtime-api-directory/qwen-audio-live-api-directory.md) 等专用模型；
- 实时翻译增强能力：如 [livetranslate-realtime-api-directory.md](../../raw/realtime-api-directory/livetranslate-realtime-api-directory.md) 提供双语字幕同步与说话人分离。

> **注意**：`Qwen-Audio-Live` 与 `Qwen-Audio-Realtime` 在输入格式与会话生命周期管理上存在差异，前者要求显式 session 初始化与保活心跳，后者支持无状态短连接；具体行为请以各自文档为准。

## 关键参数

通用关键参数（适用于多数实时 API）包括：
- `model`: 必填，指定模型标识符（如 `qwen-audio-realtime-v1`），需严格匹配 [realtime-api-directory/omni-realtime-api-directory.md](../../raw/realtime-api-directory/omni-realtime-api-directory.md) 中定义的合法值；
- `stream`: 布尔值，必须为 `true`；
- `audio_format` / `sample_rate`: 音频编码格式与采样率，不同模型支持范围不同（如 ASR 要求 `pcm` + `16000`，TTS 可选 `mp3` 或 `wav`）；
- `response_format`: 控制返回结构（`text`、`detailed` 或 `vtt`），影响元数据字段（如时间戳、置信度）是否包含。

## 使用方式

1. **建立 WebSocket 连接**：使用 `/v1/realtime/{model}` 路径（如 `wss://dashscope.aliyuncs.com/api/v1/realtime/qwen-audio-realtime-v1`）；
2. **发送初始化帧**：包含 `type=init` 和配置参数（如 `language`, `voice`）；
3. **流式发送音频帧**：按模型要求分块推送二进制音频数据（通常 20–200ms/帧）；
4. **接收响应帧**：服务端以 `type=event` 推送增量结果（`partial` 或 `final`），需按序拼接处理。

完整协议细节与示例代码见 [realtime-api-overview.md](../../raw/realtime-api-directory/realtime-api-overview.md)。

## 限制和注意事项

- 单次会话最大时长：ASR/TTS 类模型默认 5 分钟，多模态模型为 3 分钟（可申请延长）；
- 音频输入必须连续，中断超 1.5 秒将触发会话自动关闭；
- 不支持跨模型复用同一 WebSocket 连接（例如不能在 `qwen-audio-realtime` 连接中调用 TTS 功能）；
- 所有实时 API 均不支持 `system` 消息或历史上下文回溯，状态管理需由客户端自行维护。

> **注意**：部分旧版文档（如 `realtime-asr-model-apis.md`）中提及的 `max_delay_ms` 参数已废弃，当前延迟控制完全由服务端动态调度，客户端无需设置。

## 来源文档

- [音视频（实时）](../../raw/model-api-reference/realtime-api-directory.md)



# realtime api directory realtime asr model apis

百炼平台提供了多种实时语音识别（ASR）模型 API，旨在满足开发者对低延迟、高准确率流式语音转文字的需求。这些接口支持不同的交互模式，包括基于流的音频输入和消息队列式的异步处理，适用于直播字幕、会议记录及智能客服等场景。

### 支持的模型与功能

目前，实时语音识别主要包含以下两类核心模型接口：

1.  **Qwen-Audio-ASR-Streaming**
    *   该模型专为流式音频数据设计，支持边传输边识别，能够实时返回中间结果和最终结果。
    *   详细的技术参数、请求格式及响应结构请参见 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 中链接的 `qwen-audio-asr-streaming-api.md` 文档。

2.  **Qwen-Audio-ASR-Message**
    *   此接口采用消息机制进行交互，适合非连续或批量处理的语音片段识别任务。
    *   具体的消息协议定义和使用示例可参考 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录下的 `qwen-asr-message-api.md` 文件。

此外，平台还维护了其他兼容性的 ASR 模型列表，开发者可根据具体业务需求查阅 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 中的 `realtime-asr-other-models.md` 部分以获取完整支持列表。

### 关键参数与使用方式

虽然不同模型的底层实现有所差异，但在调用实时 ASR API 时，通常需关注以下通用配置项：

*   **音频格式**：大多数实时模型要求输入为 PCM 编码的原始音频数据，采样率通常为 16kHz 或 8kHz，位深为 16bit。
*   **连接协议**：推荐使用 WebSocket 协议建立长连接，以确保音频流的高效传输和低延迟反馈。
*   **语言设置**：部分模型支持指定源语言以提高识别准确率，若未指定则默认启用自动检测。

> **注意**：由于 `Qwen-Audio-ASR-Streaming` 和 `Qwen-Audio-ASR-Message` 在数据封装格式上存在显著差异，请务必根据所选模型类型严格遵循对应的 API 文档规范，避免混用导致解析错误。

### 限制与注意事项

*   **并发限制**：实时语音识别服务对单账号的并发连接数有限制，超出阈值可能导致新连接被拒绝或现有连接中断。建议在生产环境中实施客户端限流策略。
*   **超时机制**：WebSocket 连接若长时间无数据传输，服务端可能会主动断开连接。开发者应实现心跳包（Heartbeat）机制以维持会话活跃状态。
*   **隐私合规**：上传的音频数据将用于模型推理，请确保已获得用户授权并符合相关数据隐私法规要求。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)



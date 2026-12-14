# realtime api directory realtime asr model apis

百炼平台提供了基于实时 API 的自动语音识别（ASR）服务，支持流式音频输入与即时文本转换。该目录汇总了当前可用的实时 ASR 模型接口文档，涵盖 Qwen-Audio 系列及其他兼容模型，旨在帮助开发者快速集成低延迟语音转文字功能。

### 支持的模型与接口

根据 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 的分类，目前主要提供以下两类核心接口及扩展支持：

1.  **Qwen-Audio-ASR-Streaming**
    *   适用于需要持续接收音频流并返回中间结果或最终结果的场景。
    *   详细参数配置请参见子文档 `qwen-audio-asr-streaming-api.md`。

2.  **Qwen-Audio-ASR-Message**
    *   适用于基于消息协议交互的场景，通常用于处理离散音频片段或特定会话模式下的识别任务。
    *   具体调用方式参考子文档 `qwen-asr-message-api.md`。

3.  **其他模型**
    *   除上述 Qwen 系列外，平台还维护了其他实时 ASR 模型的接口定义。
    *   相关兼容性说明及列表见 `realtime-asr-other-models.md`。

### 使用方式与关键参数

开发者需通过 Realtime API 网关接入上述服务。虽然具体的请求体结构因模型而异，但通用流程如下：

*   **建立连接**：初始化 WebSocket 或 HTTP/2 长连接。
*   **发送音频**：按照指定格式（如 PCM、Opus 等）分块发送音频数据。
*   **接收结果**：监听服务端推送的识别结果事件。

> **注意**：不同子模型（Streaming vs Message）在音频编码格式、采样率要求及超时设置上可能存在差异。请务必查阅对应的子文档以获取准确的参数定义，避免直接复用通用配置导致调用失败。

### 限制与注意事项

*   **模型选择**：建议优先使用 Qwen-Audio 系列以获得最佳效果和支持保障。若需使用“其他模型”，请确认其是否仍在维护状态。
*   **延迟优化**：对于对实时性要求极高的场景，推荐使用 Streaming 接口并合理设置分片大小。
*   **文档时效性**：所有接口细节均以 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录下最新的子文档为准。若发现主目录链接与子文档内容不一致，请以子文档的具体实现描述为最终依据。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)



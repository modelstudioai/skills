# realtime api directory realtime asr model apis

百炼平台的实时语音识别（Realtime ASR）API 目录汇总了支持流式音频输入的语音识别模型接口。开发者可通过该目录了解各模型的接入方式、适用场景及关键差异，选择适合业务需求的实时转写方案。

## 支持的模型与功能

根据 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 文档，当前平台提供以下三类实时 ASR 接口：

| 模型/接口 | 说明 |
|---|---|
| **Qwen-Audio-ASR-Streaming** | 基于 Qwen Audio 的流式语音识别，适用于持续音频流的实时转写场景 |
| **Qwen-Audio-ASR-Message** | 基于消息模式的语音识别，适用于按片段提交音频并获取识别结果的场景 |
| **其他模型** | 平台支持的其他实时 ASR 模型，具体能力参见对应子页面 |

### Streaming 与 Message 模式的区别

- **Streaming 模式**：客户端通过 WebSocket 等长连接持续推送音频帧，服务端实时返回中间结果和最终结果，延迟低，适合直播字幕、实时会议转写等场景。
- **Message 模式**：客户端以请求-响应方式提交音频片段，适合短语音指令、分段录音转写等场景。

## 使用方式

1. **选择模型**：根据业务对延迟、吞吐和交互模式的需求，从上述三类接口中选择合适的模型。详细参数和调用示例请参考 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 中各子页面的链接。
2. **获取 API Key**：在百炼控制台创建应用并获取 API Key。
3. **建立连接 / 发送请求**：
   - Streaming 模式通常使用 WebSocket 协议，按协议规范发送音频数据帧。
   - Message 模式通常使用 HTTP 或 WebSocket 的请求-响应交互。
4. **处理返回结果**：解析服务端返回的识别文本，注意区分中间结果（partial）与最终结果（final）。

## 限制和注意事项

- 各模型支持的音频格式、采样率、单次最大时长等约束不同，请以各子页面文档为准。
- 实时 ASR 接口通常有并发连接数限制，超出配额时需申请扩容。
- 流式模式下需注意心跳保活和断线重连机制，避免长时间无数据导致连接超时断开。

> **注意**：本目录页为索引性质，具体的参数定义、计费方式和错误码等信息需进入各模型子页面查阅。如子页面与本概述存在差异，以 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 所链接的最新子页面内容为准。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)



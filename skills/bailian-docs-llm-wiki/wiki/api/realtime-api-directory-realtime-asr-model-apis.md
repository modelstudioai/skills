# realtime api directory realtime asr model apis

百炼平台实时语音识别（Realtime ASR）API 目录页，汇总了当前可用的流式语音识别模型及其接入方式。开发者可根据业务场景选择合适的模型接口，实现低延迟的实时语音转文字能力。详细模型列表与入口参见 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md)。

## 支持的模型与功能

根据 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录，当前提供以下三类接口：

| 模型 / 分类 | 说明 |
|---|---|
| **Qwen-Audio-ASR-Streaming** | 基于 Qwen Audio 的流式语音识别接口，适用于需要持续输入音频并实时获取识别结果的场景 |
| **Qwen-Audio-ASR-Message** | 基于消息模式的语音识别接口，适用于按消息粒度提交音频并获取结果的场景 |
| **其他模型** | 平台支持的其他实时语音识别模型，具体列表及参数详见子页面 |

## 使用方式

1. **选择模型接口**：根据业务需求（流式 vs 消息式）从上述目录中选择对应的 API 文档。
2. **查阅子页面**：每个模型接口有独立的参数说明、请求示例和响应格式，需进入对应子页面获取完整的调用细节。
3. **接入协议**：实时语音识别通常基于 WebSocket 协议进行双向通信，具体的连接地址、鉴权方式和音频编码要求以各模型子页面为准。

> **注意**：本目录页仅列出模型入口索引，不包含具体的请求参数、音频格式要求或计费信息。开发前请务必阅读对应模型的完整 API 文档。

## 限制和注意事项

- **模型差异**：不同模型在支持的语言、音频采样率、最大并发数等方面可能存在差异，请以各模型文档中的说明为准。
- **接口演进**：模型列表可能随平台更新而变化，建议定期查阅 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录获取最新可用模型。
- **Streaming 与 Message 模式选择**：Streaming 模式适合长音频连续识别；Message 模式适合短音频片段或需要明确请求-响应边界的场景。两者不可混用，需根据实际场景选定。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)



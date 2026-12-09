# realtime api directory realtime asr model apis

百炼平台的实时语音识别（Realtime ASR）API 目录页，汇总了当前可用的流式语音识别模型接口入口。开发者可根据业务场景选择合适的模型 API，实现低延迟的语音转文字能力。详细的接口规范与参数说明请参见 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md)。

## 支持的模型

根据 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录，当前提供以下三类实时 ASR 接口：

| 模型 / 分类 | 说明 |
|---|---|
| **Qwen-Audio-ASR-Streaming** | 基于 Qwen Audio 的流式语音识别接口，适用于需要持续输入音频并实时获取识别结果的场景 |
| **Qwen-Audio-ASR-Message** | 基于消息模式的语音识别接口，适用于按消息粒度提交音频并获取结果的场景 |
| **其他模型** | 平台支持的其他实时语音识别模型，具体列表及能力详见子页面 |

## 使用方式

1. **选择模型**：根据延迟要求、交互模式（流式 vs 消息式）选择对应的 API。
2. **查阅子文档**：每个模型均有独立的 API 参考页，包含请求格式、鉴权方式、参数定义和返回结构。
3. **接入调用**：按照各子文档中的协议（通常为 WebSocket 或 HTTP）完成集成。

> **注意**：本目录页仅列出模型入口链接，具体的关键参数（如采样率、编码格式、语言设置等）、计费方式和并发限制需进入各模型的子文档查阅。建议开发前完整阅读 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 下对应模型的详细 API 文档。

## 限制和注意事项

- **模型差异**：不同模型在支持的语言、音频格式、最大时长等方面可能存在差异，请以各子文档为准。
- **接口演进**：实时 ASR 模型持续迭代中，新增模型会归入"其他模型"分类，建议定期关注目录更新。
- **流式 vs 消息式**：Streaming 接口适合长连接、持续推送音频的场景；Message 接口适合短音频、请求-响应式的场景，选型时需结合实际业务需求。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)



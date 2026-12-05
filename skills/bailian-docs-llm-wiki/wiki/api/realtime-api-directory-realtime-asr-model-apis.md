# realtime api directory realtime asr model apis

百炼平台实时语音识别（Realtime ASR）API 目录页，汇总了当前可用的流式语音识别模型接口入口。开发者可根据业务场景选择对应的模型 API，实现低延迟的实时语音转文字能力。本页作为导航索引，具体参数与调用细节请参阅各子文档。

## 支持的模型与功能

根据 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录，当前提供以下三类接口：

| 接口 | 说明 |
|------|------|
| **Qwen-Audio-ASR-Streaming** | 基于 Qwen-Audio 的流式语音识别接口，适用于需要持续输入音频并实时获取识别结果的场景 |
| **Qwen-Audio-ASR-Message** | 基于消息模式的语音识别接口，适用于按消息粒度提交音频并获取结果的场景 |
| **其他模型** | 除 Qwen-Audio 系列外的其他实时 ASR 模型接口 |

> **注意**：原始目录页仅列出接口名称与链接，未包含各接口的详细参数、协议格式及限制说明。开发者需进入对应子页面获取完整技术规格。

## 使用方式

1. **选择接口**：根据业务需求（流式 vs 消息模式）从上述三类接口中选择合适的模型。
2. **查阅子文档**：每个接口有独立的 API 参考页，包含请求格式、鉴权方式、参数定义及示例代码。
3. **集成调用**：按照子文档中的协议规范（通常为 WebSocket 或 HTTP）完成接入。

详细的接口列表与入口见 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md)。

## 限制和注意事项

- 本目录页为索引性质，**不包含**具体的请求参数、响应格式、计费规则或并发限制等信息，请务必参阅各子接口文档。
- Streaming 与 Message 两种模式的适用场景不同，选型时应关注延迟要求、音频输入方式（持续流 vs 分段提交）等差异。
- "其他模型"分类下可能包含非 Qwen 系列的 ASR 模型，其参数和行为可能与 Qwen-Audio 系列存在差异，需单独确认。

如需了解完整的模型列表及最新变更，请参考 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 原始页面。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)



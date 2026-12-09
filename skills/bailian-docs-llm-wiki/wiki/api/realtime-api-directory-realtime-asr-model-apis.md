# realtime api directory realtime asr model apis

百炼平台的实时语音识别（Realtime ASR）API 目录页，汇总了当前可用的流式语音识别模型接口入口。该目录本身不包含具体参数说明，而是作为导航索引，将开发者引导至各模型的独立 API 参考文档。根据交互模式的不同，平台提供了基于 WebSocket 流式传输和基于消息提交两类接入方式。

## 支持的模型与功能

根据 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录，当前实时 ASR 能力分为以下三类：

| 分类 | 对应文档 | 典型场景 |
|------|----------|----------|
| **Qwen-Audio-ASR-Streaming** | `qwen-audio-asr-streaming-api.md` | 持续音频流的实时转写，适用于直播字幕、会议记录等长连接场景 |
| **Qwen-Audio-ASR-Message** | `qwen-asr-message-api.md` | 以消息粒度提交音频片段并获取识别结果，适用于短语音指令、分段上传等场景 |
| **其他模型** | `realtime-asr-other-models.md` | 平台收录的第三方或历史版本 ASR 模型接口 |

> **注意**：目录页仅列出链接，未标注各模型的上线状态、计费方式或废弃计划。实际可用模型列表可能随平台迭代变化，请以各子文档及控制台模型广场为准。

## 使用方式

1. **确定交互模式**：根据业务需求选择 Streaming（长连接流式）或 Message（请求-响应式）接口。
2. **查阅子文档**：进入 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 中对应的模型链接，获取完整的鉴权方式、请求格式、响应结构及错误码定义。
3. **集成 SDK / HTTP 调用**：按照子文档中的示例代码完成接入；Streaming 类接口通常基于 WebSocket，Message 类接口通常基于 HTTPS POST。

## 关键参数（通用指引）

由于本页面为目录索引，具体参数需参照各子文档。以下为实时 ASR 接口的常见参数维度，供快速定位：

- **音频格式**：采样率、编码格式（PCM / WAV / Opus 等）、声道数
- **语言 / 方言**：支持的语言列表及是否自动检测
- **中间结果**：是否返回 partial transcript、时间戳粒度
- **VAD / 断句**：静音检测阈值、最大语句时长
- **热词 / 上下文偏置**：自定义词汇表传入方式

> **注意**：不同模型对上述参数的支持程度差异较大，切勿将某一模型的参数直接套用到另一模型。务必以目标模型的专属文档为准。

## 限制和注意事项

- **目录非规范文档**：本页仅为导航入口，不具备 API Contract 效力。所有字段定义、限流策略、SLA 均以子文档为准。
- **模型生命周期**："其他模型"分类下可能包含已下线或即将废弃的接口，集成前请确认模型状态。
- **并发与配额**：实时 ASR 通常有独立的 QPS / 并发连接数限制，与离线 ASR 配额不共享，详见各子文档的"使用限制"章节。
- **音频预处理**：部分模型对输入音频有严格的格式要求（如必须 16kHz 单声道 PCM），不符合要求的音频可能导致静默失败而非显式报错。

如需了解具体模型的完整接入细节，请从 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 目录中选择对应链接深入阅读。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)



# realtime api directory realtime asr model apis

本页面是百炼平台 Realtime API 中「实时语音识别（ASR）」模型接口的目录索引，汇总了当前可用的实时语音识别接口入口。原始文档 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 本身只包含指向各子接口文档的链接，具体的模型名称、请求参数与返回结构需进入对应子文档查阅。开发者可先通过本页确定应使用哪一类接口，再跳转到相应的 API 参考页。

## 支持的模型 / 接口分类

根据 [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 的目录结构，实时 ASR 接口分为三组：

| 目录条目 | 文档路径 | 适用场景（按命名归类） |
| --- | --- | --- |
| Qwen-Audio-ASR-Streaming | [qwen-audio-asr-streaming-api.md](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-audio-asr-streaming-api.md) | Qwen-Audio 系列 ASR 的流式（streaming）调用接口 |
| Qwen-Audio-ASR-Message | [qwen-asr-message-api.md](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/qwen-asr-message-api.md) | Qwen-Audio 系列 ASR 的消息（message）式调用接口 |
| 其他模型 | [realtime-asr-other-models.md](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis/realtime-asr-other-models.md) | 除 Qwen-Audio 系列之外的实时语音识别模型接口 |

> **注意**：目录中展示名为 `Qwen-Audio-ASR-Message`，但对应文件名为 `qwen-asr-message-api.md`（缺少 `audio` 段）。按名称检索文档时可能匹配不到，建议以上表中的文件路径为准。

## 关键参数

[实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) 为纯目录页，未列出任何参数定义。为避免与实际接口不一致，本页不复述参数取值；请在子文档中确认以下几类信息：

- **模型标识**：`model` 参数的可用取值及其版本后缀（是否带 `-latest`、快照日期等）。
- **音频输入约定**：编码格式（PCM/Opus 等）、采样率、声道数、单次发送的分片大小与时长。
- **会话/消息结构**：Streaming 与 Message 两种模式下的事件类型、消息字段与增量结果的返回方式。
- **识别控制项**：语种指定、标点与文本规整（ITN）、热词/定制词表、静音断句与时间戳等能力是否支持。
- **鉴权与地域**：API Key 的传递方式、服务接入地址（Endpoint）与可用地域。

## 使用方式

1. **确定接口形态**：需要边说边出字、低延迟返回中间结果时，选择 Streaming 目录下的接口；以消息为单位提交音频并获取结果时，选择 Message 目录下的接口；使用非 Qwen-Audio 系列模型时，查看「其他模型」文档。
2. **进入子文档核对协议细节**：包括连接方式、事件顺序、音频分片发送节奏与结束信号。
3. **按子文档示例实现客户端**：先完成鉴权与会话初始化，再持续推送音频并消费识别结果，最后发送结束指令并关闭连接。
4. **处理错误与重连**：以子文档中的错误码表为准实现重试与降级逻辑。

## 限制和注意事项

- 本页及原始目录页**不包含**参数表、示例代码、计费与限流说明，这些内容均位于子文档中，集成前必须逐一核对。
- 目录条目会随模型上下线而变化。若子文档链接失效或模型名称与控制台不一致，应以最新的官方 API 参考为准。
- Streaming 与 Message 属于不同的调用范式，参数与事件不可直接互换使用；切换接口时需同步调整客户端逻辑。
- 「其他模型」是聚合入口，其中不同模型的音频格式要求与能力差异较大，不要假设与 Qwen-Audio 系列一致。

> **注意**：目录页无法反映各接口的最新参数变更（如新增语种、废弃字段）。若子文档与本页的归类描述存在冲突，一律以子文档为准。

## 来源文档

- [实时语音识别](../../raw/model-api-reference/realtime-api-directory/realtime-asr-model-apis.md) · [官网](https://help.aliyun.com/zh/model-studio/realtime-asr-model-apis)



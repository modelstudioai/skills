# get started with models model list audio understanding

百炼平台的音频理解类模型用于将音频转换为文本理解结果，涵盖语音识别、分角色转写和通用音频（环境声、音乐）理解。当前该分类下收录的模型为 `qwen-audio-3.1-understanding`，输入支持文本与音频，输出为文本。本文汇总其能力边界、上下文限制与调用入口，便于快速接入选型。

## 支持的模型与能力

音频理解模型列表见 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md)，目前仅包含一个模型：

| 模型名称 | 推理服务供应商 | 输入模态 | 输出模态 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-understanding` | 阿里云百炼 | 文本、音频 | 文本 |

核心能力（详见 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md)）：

- **语音识别**：将语音内容转写为文本。
- **分角色转写**：支持多人录音场景下按说话人区分转写结果。
- **通用音频理解**：不限于语音，可理解环境声与音乐内容。

由于输出模态仅为文本，该模型不适用于语音合成或音频生成类需求。

## 关键参数

上下文限制按地域分别给出，两个地域的取值一致：

| 地域 | 最大输入长度 | 最大输出长度 | 上下文长度 |
| --- | --- | --- | --- |
| 华北 2（北京） | 64K | 64K | 64K |
| 新加坡 | 64K | 64K | 64K |

选型提示：

- 上下文长度为输入与输出共享的总预算，长音频转写时需为输出预留足够空间。
- 跨地域调用时，模型名称一致，但需使用对应地域的服务接入地址与 API Key。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key。
2. 选择模型 `qwen-audio-3.1-understanding`，按音频理解 HTTP API 规范构造请求，传入音频与文本指令。
3. 接口字段、音频传入形式与返回结构参见原文中给出的 HTTP API 参考入口：[qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 的「调用方式」章节。

> **注意**：原始文档仅给出 HTTP API 参考链接，未列出 SDK 调用示例、支持的音频格式、采样率与单文件时长/体积上限。这些约束需以 HTTP API 参考文档为准，不要按其他 Qwen 多模态模型的默认值假设。

## 限制与注意事项

- **限流**：该模型的 QPS/并发配额独立配置，参见原文「限流」章节指向的限流文档（`qwen-audio-understanding-rate-limit` 锚点）。批量转写任务建议做客户端排队与重试退避。
- **计费**：按音频理解模型独立的计费项结算，参见原文「模型价格」章节指向的模型调用计费文档（`qwen-audio-understanding-pricing` 锚点）。
- **地域可用性**：文档仅列出华北 2（北京）与新加坡两个地域的上下文规格，其他地域是否可用未在原文中说明。
- **模型列表时效性**：[音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) 当前只收录 `qwen-audio-3.1-understanding` 一个条目。

> **注意**：原文中的价格与限流链接为文档站内的相对路径，迁移到本 Wiki 后可能失效；查询实际配额与单价时请以百炼控制台的模型详情页和计费页面为准。

## 来源文档

- [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-understanding)
- [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-understanding)



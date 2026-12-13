# get started with models model list audio understanding

百炼平台的音频理解模型用于将音频转换为文本理解结果，覆盖语音识别、分角色转写以及环境声、音乐等通用音频内容理解。当前该分类下提供 `qwen-audio-3.1-understanding` 一个模型，输入支持文本与音频，输出为文本。本文汇总模型能力、上下文限制与调用入口，便于快速接入。

## 支持的模型与能力

音频理解模型列表见 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md)，目前仅包含：

| 模型名称 | 说明 | 推理服务供应商 |
| --- | --- | --- |
| `qwen-audio-3.1-understanding` | 集语音识别、分角色转写和通用音频理解于一体的音频语言模型 | 阿里云百炼 |

核心能力（详见 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md)）：

- **语音识别**：将语音内容转写为文本。
- **分角色转写**：支持多人录音场景下按说话人区分转写结果。
- **通用音频理解**：理解语音、环境声与音乐的内容，可结合文本指令做问答、摘要等任务。

模态支持：

| 项目 | 支持情况 |
| --- | --- |
| 输入模态 | 文本、音频 |
| 输出模态 | 文本 |

## 关键参数

上下文限制按地域给出，华北2（北京）与新加坡两个地域的取值一致：

| 参数 | 华北2（北京） | 新加坡 |
| --- | --- | --- |
| 最大输入长度 | 64K | 64K |
| 最大输出长度 | 64K | 64K |
| 上下文长度 | 64K | 64K |

> **注意**：上下文长度为输入与输出共享的总预算，音频会被转换为 token 计入输入长度。长音频叠加长文本提示词时，需预留足够的输出空间，避免触发截断或报错。

计费与限流不在模型页内直接列出，需分别查阅「模型调用计费」中的 `qwen-audio-understanding-pricing` 小节，以及「限流」文档中的 `qwen-audio-understanding-rate-limit` 小节。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key，确认调用地域（华北2（北京）或新加坡）与模型可用区一致。
2. 参照 HTTP API 参考构造请求：在消息中同时传入音频与文本指令，`model` 取 `qwen-audio-3.1-understanding`。
3. 根据任务类型设计文本提示词，例如「转写这段录音并标注说话人」「描述音频中的环境声」「总结这段会议内容」。
4. 解析返回的文本结果；分角色转写等结构化输出的具体字段以 API 参考为准。

调用接口的完整参数、音频传入形式与返回结构，见模型页「调用方式」中链接的 Qwen-Audio-Understanding HTTP API 参考（[qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md)）。

## 限制与注意事项

- **模型选择单一**：音频理解分类当前仅有 `qwen-audio-3.1-understanding`，若需要语音合成或实时语音对话，应选择其他模型分类。
- **仅输出文本**：模型不生成音频，音频生成类需求不适用。
- **上下文上限 64K**：超长音频需自行切分后分段处理，再在业务侧合并结果；分角色转写在切分场景下需自行维护说话人标识的一致性。
- **地域差异**：北京与新加坡的上下文参数相同，但接入地址、计费与限流配额需按所选地域分别确认。
- **文档未覆盖的细节**：音频格式、采样率、单文件时长与大小上限、并发与说话人数量上限等，原始模型页未列出，请以 HTTP API 参考及控制台实际限制为准。

> **注意**：模型列表页与模型详情页均为能力索引型文档，价格、限流、API 参数通过外链维护，可能随版本更新而变化。上线前请以 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) 所指向的最新计费、限流与 API 文档为准，不要硬编码配额数值。

## 来源文档

- [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-understanding)
- [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-understanding)



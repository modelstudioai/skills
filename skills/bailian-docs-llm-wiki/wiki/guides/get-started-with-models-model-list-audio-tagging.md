# get started with models model list audio tagging

百炼平台的音频打标类目提供面向音频全要素理解的模型，用于将语音、说话人、环境音、音效、音乐等多维信息转写为结构化文本。当前该类目下收录的模型为 `qwen-audio-3.1-captioner`，适用于复杂声学场景分析与大规模音频数据处理。本文汇总该类目的模型清单、计费与限流参数及调用入口，便于开发者快速接入。

## 支持的模型

根据 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 的模型列表，当前类目仅包含一个模型：

| 模型名称 | 定位 | 推理服务供应商 |
| --- | --- | --- |
| `qwen-audio-3.1-captioner` | 音频全要素转写与分离 | 阿里云百炼 |

### 能力范围

依据 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 的说明，该模型在传统语音转写基础上增强了以下维度：

- **说话人信息**：识别并区分不同说话人，具备说话人与背景音频的分离能力。
- **时间戳**：输出音频片段的时间定位信息。
- **非语音音频**：感知并摘要环境音、音效、音乐等内容。
- **场景适配**：面向复杂声学场景与大规模数据处理做了优化。

> **注意**：原始文档未给出各能力的输出字段格式与示例，实际返回结构请以 HTTP API 参考文档为准。

## 关键参数

### 上下文限制

[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 中的「上下文限制」表格列出了最大输入长度、最大输出长度、上下文长度三项，但取值均为空。

> **注意**：上下文相关数值在原文中缺失，无法据此做长音频切分或 Token 预算规划。建议在控制台模型详情页确认，或通过小规模试跑验证边界后再上量。

### 计费（华北2·北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

上述为调用原价，不含限时优惠。活动价格以[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)展示为准。

### 限流（华北2·北京）

| 参数 | 值 |
| --- | --- |
| 每分钟调用次数（RPM） | 600 |

批量处理场景需按 RPM 上限设计并发与重试策略；原文未列出 TPM 限制。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key。
2. 通过 HTTP API 调用 `qwen-audio-3.1-captioner`，接口定义参见 Qwen-Audio ASR/Captioner HTTP API 参考文档（原文「调用方式」章节给出的唯一入口）。
3. 传入待处理音频，获取包含说话人、时间戳与非语音音频描述的转写结果。

> **注意**：[音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 类目页与模型详情页均未提供 SDK 调用示例、音频格式/时长约束及采样率要求，接入前需查阅 API 参考文档确认。

## 限制和注意事项

- **地域覆盖**：现有计费与限流数据仅覆盖华北2（北京），其他地域是否可用未在原文中说明。
- **参数缺口**：上下文长度、最大输入/输出长度为空，属于文档待补全项，不应按经验值假设。
- **成本估算**：音频输入的 Token 换算规则未在原文给出，实际费用需以调用返回的用量统计为准。
- **模型选型**：该类目当前只有一个模型，若需求为纯语音识别（ASR）而非全要素打标，应评估其他语音类模型是否更经济。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



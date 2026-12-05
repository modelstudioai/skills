# get started with models model list audio tagging

百炼平台的音频打标类目提供面向音频全要素理解的模型，当前收录了 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md)。该模型在传统语音转写基础上，增强了对说话人、时间戳、环境音、音效、音乐等多维音频信息的感知与摘要能力，适用于复杂声学场景分析与大规模数据处理。本文汇总该类目的模型清单、关键参数与调用方式，供开发者快速接入参考。

## 支持的模型

根据 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 模型列表，当前该类目下包含以下模型：

| 模型名称 | 说明 |
| --- | --- |
| qwen-audio-3.1-captioner | 新一代音频全要素转写与分离模型，支持说话人与背景音频分离 |

### 核心能力

- **音频全信息理解**：覆盖语音、环境音、音效、音乐等多维音频要素的转写与摘要。
- **说话人感知**：识别并区分不同说话人。
- **时间戳标注**：为音频内容提供时间维度信息。
- **音频分离**：具备说话人与背景音频的分离能力。

推理服务供应商为阿里云百炼。

## 关键参数

### 上下文限制

> **注意**：[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 原文中"最大输入长度""最大输出长度""上下文长度"等字段均为空值，尚未公布具体数值。接入前请以百炼控制台或最新官方文档为准。

### 限流（华北2·北京）

| 参数 | 值 |
| --- | --- |
| 每分钟调用次数（RPM） | 600 |

### 模型价格（华北2·北京）

以下为模型调用原价，不含限时优惠等活动信息：

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

活动优惠请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

## 使用方式

qwen-audio-3.1-captioner 通过 HTTP API 调用，接口详情参见音频 API 目录下的 `qwen-audio-asr-captioner-http-api` 文档。基本接入流程：

1. 在百炼控制台开通服务并获取 API Key。
2. 按 HTTP API 规范构造请求，传入待处理的音频数据。
3. 解析返回结果，获取转写文本、说话人、时间戳及音频要素摘要等信息。

具体的请求参数、鉴权方式与响应结构以 HTTP API 参考文档为准。

## 限制和注意事项

- **地域限制**：当前公开的价格与限流信息仅覆盖华北2（北京）地域，其他地域可用性需另行确认。
- **上下文参数缺失**：如上文所述，模型的输入/输出/上下文长度上限在原始文档中未给出，处理长音频前建议先做小规模验证。
- **限流约束**：RPM 上限为 600，批量或大规模数据处理场景需做好调用频率控制与重试策略。
- **计费口径**：表中价格为原价，实际结算可能受活动优惠影响，请以控制台实时价格为准。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



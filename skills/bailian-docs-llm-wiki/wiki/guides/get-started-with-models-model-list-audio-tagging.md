# get started with models model list audio tagging

音频打标（Audio Tagging）是百炼模型列表中的一个音频模型分类，当前收录的模型为 `qwen-audio-3.1-captioner`。该模型在语音转写基础上扩展了说话人、时间戳、环境音/音效/音乐等全要素信息的感知与摘要能力，适用于复杂声学场景分析和大规模音频数据处理。本文汇总该分类下的模型清单、计费与限流参数以及调用入口。

## 支持的模型

根据 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 分类页，当前该类目下仅有一个模型：

| 模型名称 | 分类 | 推理服务供应商 | 调用方式 |
| --- | --- | --- | --- |
| `qwen-audio-3.1-captioner` | 音频打标 / 音频全要素转写与分离 | 阿里云百炼 | HTTP API |

### 能力范围

依据 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 的模型说明，其能力包括：

- **语音转写**：传统 ASR 能力的延续。
- **说话人信息**：识别说话人维度信息，并支持说话人与背景音频分离。
- **时间戳**：输出带时间信息的转写结果。
- **非语音音频要素**：对环境音、音效、音乐等进行感知与摘要。
- **面向大规模数据处理优化**：适用于批量音频数据的转写与打标流水线。

## 关键参数

### 上下文限制

原文的上下文限制表格中，最大输入长度、最大输出长度、上下文长度均未填写具体数值。

> **注意**：[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 的「上下文限制」章节为空表，无法据此确定 Token 上限。集成前请以百炼控制台模型详情页或 HTTP API 参考文档中的实际约束为准，不要按经验值假设输入/输出长度。

### 计费（华北2·北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

上述为模型调用原价，不含限时优惠等活动价格；活动优惠需在[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

### 限流（华北2·北京）

| 参数 | 值 |
| --- | --- |
| 每分钟调用次数（RPM） | 600 |

> **注意**：原文仅给出 RPM，未提供 TPM（每分钟 Token 数）限制，也未列出北京以外地域的价格与限流。批量任务的实际吞吐可能同时受未公开的 Token 维度限流影响，建议按 RPM 600 做客户端限速并预留退避重试。

## 使用方式

- 通过 **HTTP API** 调用，接口文档为 Qwen-Audio ASR / Captioner HTTP API（`model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api`）。该接口文档由 ASR 与 Captioner 共用，请求体中的模型名需显式指定为 `qwen-audio-3.1-captioner`。
- 推理服务由阿里云百炼提供，使用百炼的 API Key 与地域 Endpoint（当前公开定价与限流对应华北2·北京）。
- 典型集成流程：准备音频输入 → 调用 HTTP API 获取转写与音频要素描述 → 按说话人/时间戳结构化落库，用于检索或下游标注。

具体的请求参数、音频格式与鉴权细节请查阅上述 HTTP API 参考文档，[音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 分类页本身不包含调用示例。

## 限制与注意事项

1. **上下文长度未公开**：见上文注意事项，长音频需自行切分并验证单次请求的可行长度。
2. **地域覆盖**：文档仅公布华北2（北京）的价格与限流，跨地域部署前需确认模型可用性。
3. **音频输入约束未说明**：原文未给出支持的音频编码格式、采样率、单文件时长/大小上限，需以 HTTP API 文档为准。
4. **计费按 Token 计**：音频输入折算为 Token 计费，长音频批量处理的成本应结合输入 0.8 元/百万 Token、输出 2.7 元/百万 Token 估算，输出（转写文本 + 要素摘要）通常占比不可忽略。
5. **限流为账号级共享**：RPM 600 需在多个并发任务间统一调度，避免批量作业触发限流后大面积失败。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



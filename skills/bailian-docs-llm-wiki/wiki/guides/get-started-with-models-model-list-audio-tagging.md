# get started with models model list audio tagging

音频打标（Audio Tagging）是百炼模型广场中的一个模型类目，用于对音频进行全要素理解与结构化转写，输出内容不止于语音文字，还包括说话人、时间戳、环境音、音效、音乐等多维声学信息。当前该类目下仅收录 `qwen-audio-3.1-captioner` 一个模型，由阿里云百炼提供推理服务，通过 HTTP API 调用。本文汇总该类目的模型清单、计费、限流与调用入口，便于快速接入。

## 支持的模型

根据 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 类目页，当前可用模型如下：

| 模型名称 | 能力定位 | 推理服务供应商 |
| --- | --- | --- |
| `qwen-audio-3.1-captioner` | 音频全要素转写与分离 | 阿里云百炼 |

### qwen-audio-3.1-captioner 能力说明

依据 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md)，该模型面向音频全信息理解、复杂声学场景分析与大规模数据处理场景，相比传统语音转写模型主要增强：

- **说话人信息**：识别并区分不同说话人。
- **时间戳**：为转写内容提供时间定位。
- **非语音音频感知**：环境音、音效、音乐的识别与摘要。
- **音频分离**：说话人语音与背景音频的分离能力。

典型适用场景：视频/播客内容结构化、音频数据清洗与标注、复杂声学场景分析、大规模音频语料预处理。

## 关键参数

### 上下文限制

> **注意**：[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 原文的「上下文限制」表格中，最大输入长度、最大输出长度、上下文长度均为空值，未给出具体数值。请勿据此假设无限制，接入前应以百炼控制台模型详情页或 API 参考文档中的实际约束为准。

### 计费（华北2·北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

上述为模型调用原价，不含限时优惠。实际活动价格请在[百炼控制台模型广场](https://bailian.console.aliyun.com/cn-beijing/model/market)查看。

### 限流（华北2·北京）

| 参数 | 值 |
| --- | --- |
| 每分钟调用次数（RPM） | 600 |

> **注意**：原文仅给出 RPM，未列出 TPM（每分钟 Token 数）限制。批量处理长音频时，除控制请求频率外，建议对并发与失败重试做保守设计，并以控制台实际配额为准。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key。
2. 选择地域：当前文档披露的价格与限流均对应 **华北2（北京）**，其他地域是否可用需另行确认。
3. 通过 HTTP API 调用，`model` 参数填写 `qwen-audio-3.1-captioner`。
4. 接口路径、请求体字段（音频输入方式、输出格式控制等）参见模型文档中指向的 API 参考：`model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api`。

> **注意**：[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 的「调用方式」仅列出 HTTP API 一项，未提供 DashScope SDK 或其他协议的独立入口说明；其链接指向的是 `qwen-audio-asr-captioner-http-api`（ASR/Captioner 共用接口文档）。若你参考的是通用 Qwen-Audio 对话接口文档，参数可能不通用，请以该 Captioner 专用 API 文档为准。

## 限制与注意事项

- **模型清单单一**：音频打标类目目前只有 `qwen-audio-3.1-captioner`，如需纯语音识别（ASR）或音频对话能力，应查阅其他模型类目，不要混用接口。
- **地域绑定**：价格与 RPM 数据仅覆盖华北2（北京），跨地域部署前需确认模型可用性。
- **上下文长度未知**：长音频建议先做分段处理，避免超出未公开的输入上限导致请求失败。
- **输出成本较高**：输出单价（2.7 元/百万 Token）约为输入单价（0.8 元/百万 Token）的 3.4 倍。全要素转写会产生大量描述性文本，批量任务应预估输出规模并控制冗余字段。
- **限流规划**：600 RPM 约合 10 QPS，大规模数据处理需在客户端做令牌桶/队列调度与指数退避重试。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



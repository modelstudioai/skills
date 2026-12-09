# get started with models model list audio tagging

百炼平台的音频打标类目提供面向音频全要素理解的模型，当前收录 **qwen-audio-3.1-captioner**。该模型在语音转写基础上，增强了对说话人、时间戳、环境音、音效、音乐等多维信息的感知与摘要能力，适用于复杂声学场景分析和大规模音频数据处理。本文汇总该类目的模型清单、计费与限流参数及调用入口，供开发者快速接入参考。

## 支持的模型

根据 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 模型列表页，当前该类目下仅包含一个模型：

| 模型名称 | 核心能力 | 推理服务供应商 |
| --- | --- | --- |
| qwen-audio-3.1-captioner | 音频全要素转写与分离：语音转写、说话人识别、时间戳、环境音/音效/音乐感知与摘要、说话人与背景音频分离 | 阿里云百炼 |

模型的详细能力说明见 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md)。

## 关键参数

### 计费（华北2·北京）

以下为模型调用原价，不含限时优惠等活动信息，实际价格请以[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)为准：

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

### 限流（华北2·北京）

| 参数 | 值 |
| --- | --- |
| 每分钟调用次数（RPM） | 600 |

> **注意**：[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 原文中"上下文限制"表格的最大输入长度、最大输出长度和上下文长度均为空值，暂无可确认的数值。涉及长音频或批量处理场景时，建议先通过小规模请求验证边界，或咨询官方获取最新限制。

## 使用方式

- **调用协议**：目前提供 HTTP API 调用方式，接口定义参见模型文档中的"调用方式"章节所链接的 Qwen-Audio ASR/Captioner HTTP API 参考。
- **接入流程**：
  1. 在百炼控制台开通服务并获取 API Key；
  2. 按 HTTP API 规范构造请求，指定模型名 `qwen-audio-3.1-captioner` 并传入音频输入；
  3. 解析返回的转写与打标结果（说话人、时间戳、环境音等要素）。
- **典型场景**：会议/多人对话转写归档、音视频内容标注、声学事件检测数据集构建等需要结构化音频信息的批处理任务。

## 限制和注意事项

- **区域限制**：当前公开的计费与限流信息仅覆盖华北2（北京）地域，其他地域可用性需另行确认。
- **限流规划**：RPM 上限为 600，大规模数据处理任务需在客户端做并发控制与重试退避，避免触发限流。
- **成本控制**：输出单价（2.7 元/百万 Token）明显高于输入单价（0.8 元/百万 Token），全要素转写会产生较长输出，批量任务前应估算 Token 消耗。
- **上下文边界未知**：如上文注意事项所述，原文未给出上下文长度数值，超长音频建议先切分再处理。
- **文档时效性**：模型列表可能随平台更新扩充，接入前请核对 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 列表页的最新内容。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



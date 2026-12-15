# get started with models model list audio tagging

百炼平台提供基于 Qwen-Audio 系列的音频打标能力，旨在解决复杂声学场景下的全信息理解需求。该功能不仅支持传统的语音转写，还增强了对说话人、时间戳、环境音及音乐等多维信息的感知与分离能力。开发者可通过 HTTP API 调用相关模型，实现大规模音频数据的结构化处理。

## 支持的模型与核心功能

目前，音频打标类别下主要包含 **qwen-audio-3.1-captioner** 模型。根据 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 的定义，这是一款面向音频全要素转写与分离的新一代模型，其核心特性包括：

*   **多维信息感知**：超越单纯的文字转录，能够识别并摘要说话人身份、精确时间戳、背景环境音、音效以及音乐元素。
*   **声源分离能力**：具备强劲的说话人与背景音频分离技术，适用于嘈杂或混合声源的复杂场景。
*   **大规模数据处理优化**：针对批量音频分析任务进行了性能优化。

在模型列表层级中，[音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 页面明确将 `qwen-audio-3.1-captioner` 列为该分类下的唯一可用模型入口。

## 关键参数与限制

### 上下文限制
关于具体的最大输入/输出长度及上下文窗口大小，原始文档中的表格数据为空或未明确指定具体数值。建议在实际集成前，通过控制台或最新 API 文档确认当前的上下文限制，以避免因超长音频导致调用失败。

> **注意**：[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 文档中的“上下文限制”章节显示为空白表格，这可能意味着该模型对音频时长有特定的隐式限制（如文件大小或秒数），而非传统的 Token 计数限制，或者文档尚未更新具体数值。

### 限流策略
模型服务部署于阿里云百炼平台，默认区域为华北2（北京）。根据 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 提供的信息，当前的速率限制如下：

| 参数 | 值 |
| :--- | :--- |
| 每分钟调用次数 (RPM) | 600 |

### 计费标准
价格以每百万 Token 为单位计算（注：音频模型通常涉及音频特征提取后的 Token 化，具体换算比例需参考详细计费说明）：

| 计费项 | 价格（元） | 单位 |
| :--- | :--- | :--- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

*提示：以上为原价，实际费用可能受限时优惠活动影响，请以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 实时展示为准。*

## 使用方式

开发者主要通过 **HTTP API** 进行模型调用。具体的接口定义、请求头配置及 Payload 格式，请参照官方 API 参考文档中的 `qwen-audio-asr-captioner-http-api` 部分。

典型的工作流程包括：
1. 准备音频文件（确保格式符合 API 要求，如 WAV, MP3 等）。
2. 构造 HTTP POST 请求，携带音频数据或 URL。
3. 解析返回的 JSON 响应，获取包含说话人、时间戳及内容标签的结构化数据。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



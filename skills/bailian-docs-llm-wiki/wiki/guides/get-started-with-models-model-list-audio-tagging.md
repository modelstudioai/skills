# get started with models model list audio tagging

百炼平台提供音频打标能力，核心模型为 `qwen-audio-3.1-captioner`。该模型专注于音频全信息理解，支持说话人分离、时间戳标注及环境音识别，适用于复杂声学场景分析。开发者可通过 HTTP API 调用该服务，具体模型列表可参考 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md)。

## 支持的模型与功能

目前音频打标类别下主要包含 **Qwen-Audio-3.1-Captioner** 模型。根据 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 的描述，该模型具备以下核心能力：

*   **多维信息感知**：在传统语音转写基础上，增强了对说话人、时间戳、环境音、音效及音乐的摘要能力。
*   **音频分离**：具备强劲的说话人与背景音频分离能力，适合大规模数据处理。
*   **全要素转写**：面向音频全信息理解优化，能够处理复杂的声学场景。

## 关键参数与限制

### 上下文限制
关于最大输入/输出长度及上下文窗口的具体数值，原始文档中未明确给出具体数字（表格内容为空）。建议在实际开发前通过控制台或 API 测试确认具体的 Token 限制。

### 限流配置
在华北2（北京）地域，模型的默认限流策略如下：
*   **每分钟调用次数 (RPM)**: 600

> **注意**：不同地域的限流策略可能有所不同，请根据实际部署区域查阅最新配额。

### 计费标准
模型按 Token 计费，以下为华北2（北京）地域的原价参考（不含限时优惠）：

| 计费项 | 价格（元） | 单位 |
| :--- | :--- | :--- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

详细价格变动及活动信息，请以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 实时数据为准。

## 使用方式

开发者可以通过 HTTP API 方式调用 `qwen-audio-3.1-captioner` 模型。具体的接口定义、请求参数及响应格式，请参考官方 API 文档：[HTTP API](../../../../model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md)。

建议在集成时重点关注音频格式兼容性以及长音频的分片处理逻辑，以充分利用其说话人分离和时间戳对齐能力。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



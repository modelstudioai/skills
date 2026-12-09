# get started with models model list audio tagging

百炼平台的音频打标类目提供面向音频全要素理解的模型，当前收录了 `qwen-audio-3.1-captioner`。该模型在语音转写基础上增强了对说话人、时间戳、环境音、音效、音乐等多维信息的感知与摘要能力，适用于复杂声学场景分析与大规模音频数据处理。本文汇总该类目的模型清单、关键参数与调用方式，便于开发者快速接入。

## 支持的模型

根据 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 的模型列表，当前该类目下仅包含一个模型：

| 模型名称 | 定位 | 推理服务供应商 |
| --- | --- | --- |
| `qwen-audio-3.1-captioner` | 音频全要素转写与分离模型 | 阿里云百炼 |

核心能力（详见 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md)）：

- **多维音频信息感知**：识别并摘要说话人、时间戳、环境音、音效、音乐等信息，而非仅输出纯文本转写。
- **说话人与背景音频分离**：具备较强的说话人语音与背景音频分离能力。
- **大规模数据处理优化**：面向批量音频处理场景设计。

## 关键参数

### 计费（华北2-北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

以上为模型调用原价，不含限时优惠等活动信息，实际价格请以[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)为准。

### 限流（华北2-北京）

| 参数 | 值 |
| --- | --- |
| 每分钟调用次数（RPM） | 600 |

> **注意**：[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 原文中"上下文限制"表格的最大输入长度、最大输出长度、上下文长度均为空值，尚未公布具体数值。涉及长音频或大批量请求时，建议先做小规模验证，或向平台确认实际限制后再设计切分策略。

## 使用方式

模型通过 HTTP API 调用，接口说明参见原文"调用方式"章节链接的 Qwen Audio ASR Captioner HTTP API 文档（位于 `model-api-reference/audio-api-directory/` 目录下）。接入前请确认：

1. 已开通百炼服务并获取 API Key。
2. 调用地域为华北2（北京），计费与限流均以该地域为准。
3. 按 RPM 600 的上限规划并发与重试逻辑，批量任务建议加入限速与退避机制。

## 限制和注意事项

- **地域限制**：目前公开的计费与限流信息仅覆盖华北2（北京）地域，其他地域可用性未在原文中说明。
- **上下文长度未知**：如上文注意项所述，输入/输出长度上限暂缺，长音频需自行分段处理并验证。
- **Token 计费**：音频输入同样按 Token 计量，长音频的成本估算应结合实测 Token 消耗，而非仅按时长推算。
- **模型清单可能更新**：音频打标类目当前仅有 `qwen-audio-3.1-captioner` 一个模型，后续新增模型请以 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) 列表页为准。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



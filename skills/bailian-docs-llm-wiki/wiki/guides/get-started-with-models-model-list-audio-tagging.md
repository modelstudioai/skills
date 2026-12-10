# get started with models model list audio tagging

音频打标（Audio Tagging）是百炼模型广场中的一个模型分类，用于对音频进行全要素转写与结构化标注。当前该分类下收录 `qwen-audio-3.1-captioner` 一个模型，可在语音转写之外输出说话人、时间戳、环境音/音效/音乐等多维信息。本文汇总该分类的模型能力、计费与限流参数以及调用入口，便于开发者快速选型和接入。

## 支持的模型与能力

根据 [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md)，该分类目前仅包含：

| 模型名称 | 定位 | 推理服务供应商 |
| --- | --- | --- |
| `qwen-audio-3.1-captioner` | 音频全要素转写与分离 | 阿里云百炼 |

`qwen-audio-3.1-captioner` 的核心能力（详见 [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md)）：

- **语音转写**：基础 ASR 能力。
- **说话人信息**：识别并区分说话人。
- **时间戳**：为转写内容提供时间定位。
- **非语音音频感知**：环境音、音效、音乐的识别与摘要。
- **音频分离**：说话人语音与背景音频分离。

适用场景为复杂声学场景分析与大规模音频数据处理。

## 关键参数

### 计费（华北2·北京，原价）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 0.8 | 每百万 Token |
| 输出 | 2.7 | 每百万 Token |

上述为调用原价，不含限时优惠。实际活动价格请在[百炼控制台模型市场](https://bailian.console.aliyun.com/cn-beijing/model/market)确认。

### 限流（华北2·北京）

| 参数 | 值 |
| --- | --- |
| 每分钟调用次数（RPM） | 600 |

> **注意**：原文仅给出 RPM，未提供 TPM（每分钟 Token 数）限制。批量处理长音频时建议自行做并发与重试控制，避免触发限流。

### 上下文限制

> **注意**：[qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) 中「上下文限制」表格的最大输入长度、最大输出长度、上下文长度均为空值，属于文档信息缺失。请勿据此假设无长度上限，接入前应以控制台模型详情页或 HTTP API 参考文档中的实际约束为准。

## 使用方式

调用入口为 HTTP API，参考文档路径：

```
model-api-reference/audio-api-directory/qwen-audio-asr-captioner-http-api.md
```

接入建议流程：

1. 在百炼控制台开通模型服务并获取 API Key。
2. 确认调用地域为**华北2（北京）**，并使用对应地域的 Endpoint。
3. 按 Qwen-Audio ASR / Captioner HTTP API 文档构造请求，传入音频与打标指令。
4. 解析返回的转写文本、说话人、时间戳及非语音音频标注字段。

## 限制与注意事项

- **地域限制**：原文的价格与限流数据仅覆盖华北2（北京），其他地域是否可用及配额需另行确认。
- **模型数量**：音频打标分类当前仅有一个模型，若需要通用音频对话或多轮音频问答能力，应查阅其他音频模型分类。
- **计费按 Token**：音频输入会折算为 Token 计费，长音频批量处理的成本需按实际音频时长估算，而非按调用次数估算。
- **文档时效性**：模型价格与 RPM 可能随版本调整，以控制台与官方文档最新值为准。

## 来源文档

- [音频打标](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-tagging.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-tagging)
- [qwen-audio-3.1-captioner](../../raw/_short/qwen-audio-3-1-captioner-67feae642072134e.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-captioner)



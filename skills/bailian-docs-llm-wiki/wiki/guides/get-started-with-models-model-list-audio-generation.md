# get started with models model list audio generation

百炼平台的音频生成类目当前提供 qwen-audio-3.1-tts-next 模型，支持从文本、时间戳和参考音频生成包含人声、音效、环境音的完整音频内容。本文汇总该模型的上下文限制、计费、限流及调用方式等关键信息，帮助开发者快速接入。

## 支持的模型与功能

根据 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 模型列表，当前音频生成类目下仅包含一个模型：

| 模型名称 | 类型 | 核心能力 |
|---|---|---|
| qwen-audio-3.1-tts-next | Audiogen（统一音频生成） | 多语种 TTS、单人/多人对话、Podcast 播客、影视声景、环境音与音效 |

该模型不局限于传统 TTS 语音合成，而是围绕文本、时间戳和参考音频等输入，一次生成完整的音频内容。详细能力说明见 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)。

## 关键参数与限制

### 上下文限制

| 参数 | 值 |
|---|---|
| 最大输入长度 | 未公布 |
| 单次生成音频时长上限 | 播客场景：240 秒（4 分钟）；其他场景：120 秒 |
| 参考音频数量 | 最多 3 条 |
| 单条参考音频时长 | ≤ 30 秒 |
| 单条参考音频大小 | ≤ 10 MB |
| 参考音频格式 | WAV、MP3、OGG Opus |

> **注意**：不支持裸 PCM 格式的参考音频，需提前转码为上述支持的格式。

### 限流

所有地域（华北2-北京、新加坡）均为 **180 RPM**（每分钟调用次数）。

## 计费

按输入和输出 Token 数分别计费，单位为元/百万 Token：

| 地域 | 输入单价 | 输出单价 |
|---|---|---|
| 华北2（北京） | 6 | 12 |
| 新加坡 | 6.781 | 5.104 |

> **注意**：新加坡地域的输出单价（5.104）低于输入单价（6.781），与北京地域的定价结构相反，接入时请注意区分地域成本差异。以上为原价，限时优惠请查看百炼控制台。

## 使用方式

通过 **HTTPS API** 调用，返回完整音频文件。推理服务由阿里云百炼提供。

- **效果与提示词写法**：参见平台文档中的「音频生成」体验指南。
- **请求参数及代码示例**：参见「音频生成 API 参考」。

基本流程：

1. 准备文本 prompt，可选附带时间戳控制和参考音频（≤ 3 条，每条 ≤ 30 秒）。
2. 构造 HTTPS 请求，指定模型为 `qwen-audio-3.1-tts-next`。
3. 接收返回的完整音频文件。

更多模型规格细节可查阅 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 原始文档。

## 来源文档

- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)
- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)



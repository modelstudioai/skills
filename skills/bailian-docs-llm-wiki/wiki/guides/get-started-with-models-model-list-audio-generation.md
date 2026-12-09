# get started with models model list audio generation

百炼平台的音频生成模型支持从文本、时间戳和参考音频等输入，一次性生成包含人声、音效、环境音的完整音频内容。当前可用的音频生成模型为 **qwen-audio-3.1-tts-next**，覆盖多语种 TTS、多人对话、播客、影视声景等多种任务场景。本文汇总该模型的能力、参数限制、调用方式及计费信息，帮助开发者快速接入。

## 支持的模型与功能

根据 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 模型列表，当前音频生成类目下提供以下模型：

| 模型名称 | 定位 |
|---|---|
| qwen-audio-3.1-tts-next | 统一音频生成（Audiogen），不局限于传统 TTS |

[qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 支持的任务类型包括：

- **多语种 TTS**：单人语音合成
- **多人对话 / Podcast 播客**：多角色音色区分与对话生成
- **影视剧声景**：人声 + 音效 + 环境音的综合场景
- **环境音与音效**：独立音效或背景音生成

核心能力亮点：自然人声表达、稳定音色保持、灵活时间控制、高质量综合声景生成。

## 关键参数与限制

以下为模型的上下文及输入约束（来源：[qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)）：

| 参数 | 值 |
|---|---|
| 单次生成音频时长上限 | 播客场景：**240 秒**（4 分钟）；其他场景：**120 秒** |
| 参考音频数量 | 最多 **3 条** |
| 单条参考音频时长 | 最长 **30 秒** |
| 单条参考音频大小 | 不超过 **10 MB** |
| 参考音频格式 | WAV、MP3、OGG Opus |

> **注意**：参考音频**不支持裸 PCM 格式**。如果你的音频源是 PCM，需先转码为 WAV 等受支持格式后再传入。

### 限流

| 地域 | RPM（每分钟调用次数） |
|---|---|
| 华北2（北京） | 180 |
| 新加坡 | 180 |

## 使用方式

模型通过 **HTTPS API** 调用，返回完整音频文件。推理服务由阿里云百炼提供。

调用流程概要：

1. 构造请求，包含文本 [prompt](prompt.md)、可选的时间戳信息和参考音频。
2. 通过 HTTPS API 发送请求。
3. 接收返回的完整音频文件。

具体的提示词写法与效果调优，请参阅音频生成体验文档；请求参数结构与代码示例，请参阅音频生成 API 参考文档。

## 计费说明

按输入和输出 Token 数分别计费，不同地域单价如下：

| 地域 | 输入（元/百万 Token） | 输出（元/百万 Token） |
|---|---|---|
| 华北2（北京） | 6 | 12 |
| 新加坡 | 6.781 | 5.104 |

> **注意**：以上为模型调用原价，不包含限时优惠活动。实际费用请以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 显示为准。

## 适用场景

- 短视频配音与旁白
- 播客节目自动生成
- 影视 / 游戏音频制作（含环境音、音效）
- 多语种内容本地化

开发者在接入时应重点关注参考音频的格式与时长限制，以及不同场景下的生成时长上限差异（播客 240s vs 其他 120s），合理规划输入拆分策略。

## 来源文档

- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)
- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)



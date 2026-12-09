# get started with models model list audio generation

百炼平台的音频生成类目当前提供统一音频生成模型 **qwen-audio-3.1-tts-next**，支持从文本、时间戳和参考音频一次生成包含人声、音效与环境音的完整音频内容。本页汇总该模型的适用场景、上下文限制、计费与限流信息，帮助开发者快速评估接入方案。模型清单详见 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md)。

## 支持的模型与功能

| 模型 | 类型 | 推理服务供应商 |
| --- | --- | --- |
| qwen-audio-3.1-tts-next | Audiogen（统一音频生成） | 阿里云百炼 |

与传统 TTS 仅做语音合成不同，该模型面向综合声景生成，支持的任务包括：

- 多语种 TTS、单人说话
- 多人对话、Podcast 播客
- 影视剧声景
- 环境音与音效

核心能力为自然人声表达、稳定音色保持、灵活的时间控制。典型场景：内容创作、短视频、播客、影视与游戏音频制作。详细能力说明见 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)。

## 关键参数与限制

### 上下文限制

| 参数 | 值 |
| --- | --- |
| 最大输入长度 | -（未公布） |
| 单次生成音频时长上限 | 播客：240 秒（4 分钟）；其他场景：120 秒 |
| 参考音频数量 | 最多 3 条 |
| 单条参考音频时长 | 最长 30 秒 |
| 单条参考音频大小 | ≤ 10 MB |
| 参考音频格式 | WAV、MP3、OGG Opus；**不支持裸 PCM** |

> **注意**：原始文档中"最大输入长度"标注为 `-`，即官方未给出明确上限。请勿据此假设无限制，长文本建议分段生成后拼接，并以实际调用返回的错误信息为准。

### 限流

| 地域 | RPM（每分钟调用次数） |
| --- | --- |
| 华北2（北京） | 180 |
| 新加坡 | 180 |

两个地域限流一致，批量生产任务需在客户端做请求排队与重试退避。

## 计费

按输入 / 输出 Token 数分别计费，单位为元/百万 Token：

| 地域 | 输入 | 输出 |
| --- | --- | --- |
| 华北2（北京） | 6 | 12 |
| 新加坡 | 6.781 | 5.104 |

> **注意**：两地域的价格结构相反——北京输出单价高于输入（12 > 6），新加坡输出单价低于输入（5.104 < 6.781）。由于音频生成的输出 Token 通常远多于输入，跨地域选型时不能只比较输入单价，需按实际输入/输出比例估算总成本。以上为调用原价，不含限时优惠，活动信息以[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)为准。

## 使用方式

- **协议**：HTTPS API 调用，同步返回完整音频文件（非流式分片）。
- **输入要素**：文本、时间戳、参考音频（用于音色控制），三者可组合使用。
- **提示词与效果调优**：参见音频生成体验文档（`model-experience/speech-and-audio/audio-generation`）。
- **请求参数与代码示例**：参见音频生成 API 参考（`model-api-reference/audio-api-directory/audio-generation-api`）。

接入建议：

1. 先确认目标场景对应的时长上限（播客 240 秒 / 其他 120 秒），据此切分脚本。
2. 准备参考音频时校验格式与体积，PCM 需先封装为 WAV。
3. 按 RPM 180 设计并发上限，并对生成失败做幂等重试。

## 注意事项

- 模型名称含 `tts`，但实际定位为统一音频生成（Audiogen），不要按纯 TTS 接口的心智模型设计输入结构。
- 单次请求返回完整音频文件，长音频（尤其接近 240 秒的播客）需预留足够的 HTTP 超时时间。
- 参考音频最多 3 条，多人对话场景中说话人数量与参考音频的映射关系需参考 API 文档确认。
- 本页参数摘自 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)，价格与限流可能随版本调整，上线前请复核控制台数据。

## 来源文档

- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)
- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)



# get started with models model list audio generation

百炼平台的音频生成类目提供统一音频生成模型，支持从文本、时间戳和参考音频等输入一次生成包含人声、音效、环境音的完整音频内容。当前该类目下收录了 qwen-audio-3.1-tts-next 模型，适用于播客、短视频、影视及游戏音频制作等场景。本文汇总模型能力、关键参数、调用方式与使用限制，帮助开发者快速接入。

## 支持的模型与功能

根据 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 模型列表，当前音频生成类目包含以下模型：

| 模型 | 定位 |
| --- | --- |
| qwen-audio-3.1-tts-next | 统一音频生成（Audiogen），超越传统 TTS 单一语音合成 |

qwen-audio-3.1-tts-next 的核心能力包括：

- **多语种 TTS**：支持多种语言的语音合成
- **单人说话 / 多人对话**：可生成不同角色的对话音频
- **Podcast 播客**：支持长时长播客内容生成
- **影视剧声景**：综合人声、音效与环境音的场景化音频
- **环境音与音效**：独立或混合生成非语音类音频

其技术亮点在于自然的人声表达、稳定的音色保持、灵活的时间控制以及高质量综合声景生成。详细能力说明参见 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)。

## 关键参数与上下文限制

以下为 qwen-audio-3.1-tts-next 的输入输出约束：

| 参数 | 值 |
| --- | --- |
| 单次生成音频时长上限 | 播客场景：240 秒（4 分钟）；其他场景：120 秒 |
| 参考音频数量 | 最多 3 条 |
| 单条参考音频时长 | 最长 30 秒 |
| 单条参考音频大小 | 不超过 10 MB |
| 参考音频格式 | WAV、MP3、OGG Opus |

> **注意**：参考音频不支持裸 PCM 格式，上传前请确保已封装为上述容器格式。

### 计费

按输入和输出 Token 数分别计费，不同地域单价如下：

| 地域 | 输入（元/百万 Token） | 输出（元/百万 Token） |
| --- | --- | --- |
| 华北2（北京） | 6 | 12 |
| 新加坡 | 6.781 | 5.104 |

以上为原价，不含限时优惠。活动信息请查看百炼控制台。

### 限流

两个地域的 RPM（每分钟调用次数）均为 **180**。如需更高并发，请联系平台申请配额提升。

## 使用方式

通过 **HTTPS API** 调用，返回完整音频文件。基本流程：

1. 构造请求，指定模型名称 `qwen-audio-3.1-tts-next`，传入文本 prompt、可选的时间戳和参考音频。
2. 发送 HTTPS 请求至百炼推理服务端点。
3. 接收返回的完整音频文件并保存或播放。

具体的提示词写法与效果调优，请参考音频生成体验文档；请求参数结构与代码示例，请参考音频生成 API 参考文档。更多模型规格细节见 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)。

## 限制与注意事项

- **时长硬限制**：非播客场景单次生成不超过 120 秒，播客场景不超过 240 秒。超长内容需分段生成后拼接。
- **参考音频约束**：最多 3 条、每条 ≤30 秒且 ≤10 MB，格式仅限 WAV / MP3 / OGG Opus。
- **推理服务供应商**：由阿里云百炼提供，部署区域为华北2（北京）和新加坡。
- **计费差异**：新加坡地域的输出单价低于北京，但输入单价略高，跨地域部署时请注意成本核算。
- **模型列表更新**：音频生成类目下的模型可能随平台迭代新增，建议定期查阅 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 获取最新列表。

## 来源文档

- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)
- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)



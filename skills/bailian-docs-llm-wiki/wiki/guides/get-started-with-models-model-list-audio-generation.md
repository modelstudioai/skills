# get started with models model list audio generation

百炼平台的音频生成类目目前提供统一音频生成模型 **qwen-audio-3.1-tts-next**，支持从文本、时间戳和参考音频一次性生成包含人声、音效与环境音的完整音频内容。本页汇总该模型的适用场景、上下文限制、计费与限流信息，帮助开发者快速完成接入评估。

## 支持的模型与功能

根据 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 模型列表，当前音频生成类目下仅收录一个模型：

| 模型名称 | 类型 | 推理服务供应商 |
| --- | --- | --- |
| qwen-audio-3.1-tts-next | Audiogen（统一音频生成） | 阿里云百炼 |

与传统 TTS 只做单一语音合成不同，该模型可围绕文本、时间戳和参考音频等输入，一次生成完整音频。据 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 说明，支持的任务包括：

- 多语种 TTS
- 单人说话
- 多人对话
- Podcast 播客
- 影视剧声景
- 环境音与音效

典型应用场景为内容创作、短视频、播客、影视和游戏音频制作。

## 关键参数与限制

### 上下文限制

| 参数 | 值 |
| --- | --- |
| 最大输入长度 | -（未公布） |
| 单次生成音频时长上限 | 播客：240 秒（4 分钟）；其他场景：120 秒 |
| 参考音频数量 | 最多 3 条 |
| 单条参考音频时长 | 最长 30 秒 |
| 单条参考音频大小 | 不超过 10 MB |
| 参考音频格式 | WAV、MP3、OGG Opus；不支持裸 PCM |

> **注意**：原始文档中"最大输入长度"标注为 `-`，即官方未给出明确上限。请勿据此假设输入无限制，长文本建议自行分段并实测验证。

### 限流

| 地域 | 每分钟调用次数（RPM） |
| --- | --- |
| 华北2（北京） | 180 |
| 新加坡 | 180 |

两个地域 RPM 一致，批量生成任务需在客户端做速率控制与重试退避。

## 计费

按输入和输出 Token 数分别计费，单位为元/百万 Token：

| 地域 | 输入 | 输出 |
| --- | --- | --- |
| 华北2（北京） | 6 | 12 |
| 新加坡 | 6.781 | 5.104 |

> **注意**：新加坡地域的输出单价（5.104）低于输入单价（6.781），与北京地域"输出为输入两倍"的比例关系相反。跨地域选型时不要按同一比例估算成本，请以 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 中的实时价格表为准。

以上为调用原价，不含限时优惠；活动信息见[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)。

## 使用方式

- **协议**：通过 HTTPS API 调用，返回完整音频文件（非流式分片描述）。
- **输入构成**：文本 + 可选时间戳 + 可选参考音频（用于音色保持）。
- **提示词与效果调优**：参见音频生成体验文档。
- **请求参数与代码示例**：参见音频生成 API 参考。

接入建议流程：

1. 确认目标地域（北京 / 新加坡）并开通模型权限。
2. 准备参考音频，转换为 WAV / MP3 / OGG Opus，裁剪至 30 秒内、10 MB 以内，最多 3 条。
3. 按场景规划单次生成时长：播客不超过 240 秒，其他场景不超过 120 秒；超长内容需拆段生成后拼接。
4. 实现 RPM ≤ 180 的调用节流与失败重试。

## 注意事项

- 模型定位为统一音频生成，若仅需纯语音合成，仍可复用同一接口，但计费按 Token 而非字符或音频秒数计算，成本估算方式与传统 TTS 不同。
- 参考音频不支持裸 PCM，上传前必须封装为受支持的容器格式。
- 时长上限按场景区分，播客与其他场景不可混用同一阈值。
- 模型列表会随版本更新变化，集成前请复核 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 中的最新条目。

## 来源文档

- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)
- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)



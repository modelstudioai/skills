# get started with models model list audio generation

本页汇总百炼平台「音频生成」类目下的模型清单及其调用要点。当前该类目仅收录 qwen-audio-3.1-tts-next 一个模型，它不是传统的单一语音合成（TTS）模型，而是可一次性生成人声、音效、环境音的统一音频生成（Audiogen）模型。下文按模型能力、输入限制、调用方式、计费与限流组织，便于快速评估接入成本。

## 支持的模型

| 模型名称 | 类型 | 推理服务供应商 | 说明 |
| --- | --- | --- | --- |
| qwen-audio-3.1-tts-next | 统一音频生成（Audiogen） | 阿里云百炼 | 支持多语种 TTS、单人说话、多人对话、Podcast 播客、影视剧声景、环境音与音效 |

模型清单见 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md)，模型详情见 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)。

### 能力要点

- 输入可包含文本、时间戳、参考音频，输出为完整音频内容（人声 + 音效 + 环境音）。
- 支持多语种语音合成、单人朗读、多人对话与播客形式的多说话人音频。
- 支持通过时间戳做时间控制，通过参考音频做音色保持。
- 典型场景：内容创作、短视频、播客、影视与游戏音频制作。

> **注意**：模型名中的 `tts` 容易误导。按 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 的说明，该模型已不再局限于传统 TTS 的单一语音合成，若按纯 TTS 接口的心智模型设计提示词与后处理逻辑，会浪费其声景生成能力。

## 关键参数与上下文限制

| 参数 | 值 |
| --- | --- |
| 最大输入长度 | 文档未给出（原文为 `-`） |
| 单次生成音频时长上限 | 播客：240 秒（4 分钟）；其他场景：120 秒 |
| 参考音频数量 | 最多 3 条 |
| 单条参考音频时长 | 最长 30 秒 |
| 单条参考音频大小 | ≤ 10 MB |
| 参考音频格式 | WAV、MP3、OGG Opus；**不支持裸 PCM** |

> **注意**：最大输入长度在原文中缺失，长文本脚本（如整期播客）不要假定可一次性提交，建议按目标时长切分后分段生成，并在业务侧做拼接。

## 调用方式

- 通过 **HTTPS API** 调用，返回完整音频文件（非流式增量片段的描述见 API 参考）。
- 提示词写法与效果示例：参见百炼文档「音频生成」（模型体验 > 语音与音频）。
- 请求参数与代码示例：参见百炼文档「音频生成 API 参考」（模型 API 参考 > 音频 API 目录）。
- 接入前建议先确认：目标场景（播客 / 非播客）对应的时长上限、参考音频是否已转码为 WAV/MP3/OGG Opus。

## 计费

按输入和输出 Token 数分别计费，下表为调用原价，不含限时优惠（活动信息见百炼控制台模型市场）。

| 地域 | 输入（元/百万 Token） | 输出（元/百万 Token） |
| --- | --- | --- |
| 华北2（北京） | 6 | 12 |
| 新加坡 | 6.781 | 5.104 |

> **注意**：两地域的输入/输出价格结构不一致——北京为输出贵于输入（6 / 12），新加坡为输出低于输入（6.781 / 5.104）。原文未解释该差异，做跨地域成本估算时不要直接套用同一比例，请以 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 中的分地域表格及「模型调用计费」文档为准。

## 限流

| 地域 | 每分钟调用次数（RPM） |
| --- | --- |
| 华北2（北京） | 180 |
| 新加坡 | 180 |

原文未给出 TPM 或并发音频生成任务数限制。由于单次请求可生成长达 120–240 秒的音频，实际吞吐通常先受单请求耗时约束，而非 RPM，客户端需设置足够长的超时并做重试/排队。

## 限制与注意事项

1. **时长硬上限**：播客场景 240 秒、其他场景 120 秒，长内容必须分段生成。
2. **参考音频约束**：最多 3 条、单条 ≤ 30 秒且 ≤ 10 MB；裸 PCM 不被接受，需先封装/转码为 WAV、MP3 或 OGG Opus。
3. **地域选择**：北京与新加坡的 RPM 相同，但价格不同，按业务所在地与成本选择接入点。
4. **文档时效性**：模型清单页目前仅列出 1 个模型，后续新增模型需回看 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 清单页确认。
5. **参数细节以 API 参考为准**：本页的时长、参考音频等约束来自模型说明页，具体字段名、时间戳格式与返回结构请核对音频生成 API 参考文档。

## 来源文档

- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)
- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)



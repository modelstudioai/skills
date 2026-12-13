# get started with models model list audio generation

百炼平台的音频生成类目当前收录统一音频生成模型 `qwen-audio-3.1-tts-next`，它不再局限于传统 TTS 的单一语音合成，而是基于文本、时间戳和参考音频一次性生成包含人声、音效与环境音的完整音频。本页汇总该模型的能力范围、上下文与输入限制、计费与限流指标以及调用入口，便于开发者快速评估接入成本。模型清单以 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 为准。

## 支持的模型与能力

| 模型 | 类型 | 推理服务供应商 |
| --- | --- | --- |
| `qwen-audio-3.1-tts-next` | 统一音频生成（Audiogen） | 阿里云百炼 |

根据 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md)，该模型支持的任务包括：

- 多语种 TTS、单人说话
- 多人对话、Podcast 播客
- 影视剧声景
- 环境音与音效

能力特点：人声表达更自然、音色保持稳定、支持灵活的时间控制（时间戳输入）、可生成高质量综合声景。典型场景为内容创作、短视频、播客、影视与游戏音频制作。

> **注意**：模型名中的 `tts` 具有历史沿用性质，实际定位为统一音频生成模型，请勿按纯语音合成模型的能力边界来设计业务逻辑。

## 关键参数与限制

### 上下文与输入约束

| 参数 | 值 |
| --- | --- |
| 最大输入长度 | 未公布（原文为 `-`） |
| 单次生成音频时长上限 | 播客：240 秒（4 分钟）；其他场景：120 秒 |
| 参考音频数量 | 最多 3 条 |
| 单条参考音频时长 | 最长 30 秒 |
| 单条参考音频大小 | ≤ 10 MB |
| 参考音频格式 | WAV、MP3、OGG Opus；**不支持裸 PCM** |

工程建议：

- 长内容需按场景切分请求：播客类单次不超过 240 秒，其余场景不超过 120 秒，超出部分自行分段并在业务侧拼接。
- 参考音频需提前转码为 WAV/MP3/OGG Opus，裸 PCM 会直接被拒绝；同时校验时长与体积，避免上传后失败。
- 由于最大输入长度未公布，长文本场景建议做保守分段与重试策略。

### 计费

按输入、输出 Token 分别计费（下表为调用原价，不含限时优惠）：

| 地域 | 输入（元/百万 Token） | 输出（元/百万 Token） |
| --- | --- | --- |
| 华北 2（北京） | 6 | 12 |
| 新加坡 | 6.781 | 5.104 |

> **注意**：新加坡地域的输出单价（5.104）低于输入单价（6.781），与北京地域的输入/输出价格关系相反。该数据来自原始文档，接入前请以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 的实时价格与优惠信息为准。

### 限流

| 地域 | RPM（每分钟调用次数） |
| --- | --- |
| 华北 2（北京） | 180 |
| 新加坡 | 180 |

批量生成场景需在客户端做速率控制与排队，避免触发限流。

## 使用方式

1. 选择地域（华北 2 北京 / 新加坡），确认对应地域的价格与 RPM。
2. 准备输入：文本脚本、可选时间戳、可选参考音频（≤3 条，符合格式与时长限制）。
3. 通过 **HTTPS API** 发起调用，接口返回**完整音频文件**（非流式增量片段）。
4. 提示词写法与效果调优参考音频生成体验文档；请求参数与代码示例参考音频生成 API 参考文档。

调用入口与参数细节的权威说明见 [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) 的「调用方式」章节。

## 注意事项

- **同步返回整段音频**：单次生成最长可达 240 秒，需为 HTTPS 请求设置足够长的超时时间，并做好失败重试。
- **地域差异**：价格按地域区分，RPM 相同；跨地域调用需分别配置 endpoint 与预算。
- **能力清单会变动**：本页仅覆盖当前音频生成类目下的模型，新增模型请查阅 [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) 模型列表页。
- **文档未覆盖项**：最大输入长度、并发数（除 RPM 外的 TPM 等指标）、音色列表与具体参数枚举在原始文档中未给出，需以 API 参考文档为准。

## 来源文档

- [音频生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-generation)
- [qwen-audio-3.1-tts-next](../../raw/_short/qwen-audio-3-1-tts-next-220dc00c73f15617.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-tts-next)



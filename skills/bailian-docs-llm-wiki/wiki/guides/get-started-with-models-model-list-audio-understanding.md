# get started with models model list audio understanding

百炼平台的音频理解模型目录当前收录 `qwen-audio-3.1-understanding` 一个模型，它将语音识别、分角色转写与通用音频理解整合在同一模型中。输入支持文本与音频，输出为文本，可用于多人会议录音转写、环境声与音乐内容描述等场景。本文汇总该模型的能力边界、上下文限制与调用入口，便于快速接入。

## 支持的模型与能力

根据 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) 模型列表，音频理解分类下目前仅包含：

| 模型名称 | 说明 | 推理服务供应商 |
| --- | --- | --- |
| `qwen-audio-3.1-understanding` | 语音识别、分角色转写、通用音频理解（语音 / 环境声 / 音乐） | 阿里云百炼 |

模态支持（见 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md)）：

| 能力项 | 支持情况 |
| --- | --- |
| 输入模态 | 文本、音频 |
| 输出模态 | 文本 |

典型用法：
- **语音识别**：将音频中的语音转为文本。
- **分角色转写**：对多人录音按说话人区分输出转写结果。
- **通用音频理解**：对语音内容、环境声、音乐进行问答式理解与描述。

## 关键参数：上下文限制

两个地域的上下文规格一致：

| 地域 | 最大输入长度 | 最大输出长度 | 上下文长度 |
| --- | --- | --- | --- |
| 华北2（北京） | 64K | 64K | 64K |
| 新加坡 | 64K | 64K | 64K |

> **注意**：上表中的 64K 为 Token 口径的上下文规格，原始文档未给出音频时长、文件大小、采样率与支持的音频格式等约束。实际接入前请以 HTTP API 参考中的音频输入参数说明为准，不要按上下文长度反推可用音频时长。

## 使用方式

1. 在百炼控制台开通服务并获取 API Key，确认所调用地域（华北2（北京）或新加坡）与模型可用区一致。
2. 按 HTTP API 参考构造请求：在消息中同时传入音频输入与文本指令（例如“转写这段录音并区分说话人”）。
3. 解析返回的文本结果；分角色转写场景需在文本指令中明确要求区分说话人。

调用接口文档入口见 [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) 中的「调用方式」章节，指向 *Qwen Audio Understanding HTTP API 参考*（`model-api-reference/audio-api-directory/qwen-audio-understanding-http-api.md`）。

> **注意**：原始文档仅列出 HTTP API 一种调用入口，未声明 DashScope SDK（Python / Java）对该模型的支持情况。若需使用 SDK，请先在 API 参考中确认兼容性。

## 限制与注意事项

- **模型选择**：音频理解目录当前只有 `qwen-audio-3.1-understanding`，不存在多版本可切换；请勿在代码中硬编码其他 `qwen-audio-*` 名称，参见 [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md)。
- **输出模态**：仅输出文本，不生成音频；语音合成类需求需选用其他模型。
- **计费**：价格以「模型调用计费」页面的 `qwen-audio-understanding-pricing` 锚点为准，原始文档未内联具体单价。
- **限流**：QPS / 并发配额以「限流」页面的 `qwen-audio-understanding-rate-limit` 锚点为准；批量转写任务需自行做限速与重试。
- **长音频处理**：受 64K 上下文约束，长录音建议分段送入并在业务侧合并转写结果，同时保留说话人标签的一致性。

> **注意**：计费与限流数值会随地域和版本调整，且原始文档以相对链接引用（`../../../test-1/model-pricing.md`、`../../rate-limit.md`），路径可能随文档结构调整而变化。上线前请核对最新的计费与限流页面，避免使用缓存的旧配额。

## 来源文档

- [音频理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-audio-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-audio-understanding)
- [qwen-audio-3.1-understanding](../../raw/_short/qwen-audio-3-1-understanding-a340b7fb519b8431.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-audio-3-1-understanding)



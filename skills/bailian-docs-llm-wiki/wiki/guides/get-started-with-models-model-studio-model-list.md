# get started with models model studio model list

百炼（Model Studio）的「模型列表」是平台所有可用模型能力的总入口，按模态与任务类型划分为 15 个子列表。该页面本身是一个索引，不包含具体的模型 ID、上下文长度或计费信息，开发者需要先在此确定能力分类，再进入对应子列表查询具体模型规格。本文基于 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 整理分类结构与选型路径。

## 支持的模型能力分类

[模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 将模型按以下 15 类组织，每类对应一个独立的子文档：

| 能力分类 | 典型任务 | 子列表文档（相对路径） |
| --- | --- | --- |
| 文本生成 | 对话、写作、推理、工具调用 | `model-studio-model-list/model-list-text-generation.md` |
| 视觉理解 | 图片/视频内容理解、OCR、图文问答 | `model-studio-model-list/model-list-visual-understanding.md` |
| 图像生成 | 文生图、图像编辑 | `model-studio-model-list/model-list-image-generation.md` |
| 视频生成 | 文生视频、图生视频 | `model-studio-model-list/model-list-video-generation.md` |
| 全模态 | 多模态输入输出的统一模型 | `model-studio-model-list/model-list-omni.md` |
| 语音识别 | 音频转文字（ASR） | `model-studio-model-list/model-list-speech-recognition.md` |
| 语音合成 | 文字转语音（TTS） | `model-studio-model-list/model-list-speech-synthesis.md` |
| 音频理解 | 非语音音频内容理解 | `model-studio-model-list/model-list-audio-understanding.md` |
| 音频打标 | 音频属性/标签识别 | `model-studio-model-list/model-list-audio-tagging.md` |
| 音频生成 | 音乐、音效等生成 | `model-studio-model-list/model-list-audio-generation.md` |
| 语音转语音 | 端到端语音对话 | `model-studio-model-list/model-list-speech-to-speech.md` |
| 世界模型 | 环境/场景建模与模拟 | `model-studio-model-list/model-list-world-model.md` |
| 3D 模型生成 | 三维资产生成 | `model-studio-model-list/model-list-3d-generation.md` |
| 向量与重排序 | Embedding、Rerank，用于检索与 RAG | `model-studio-model-list/model-list-embedding-reranking.md` |
| 决策模型 | 决策/规划类任务 | `model-studio-model-list/model-list-decision.md` |

> **注意**：上表中的「典型任务」为便于选型的归纳说明，原始索引页仅给出分类名称与链接。各分类下实际支持的模型、版本与能力边界，以对应子列表文档为准。

## 选型路径

1. **按输入输出模态定位分类**：纯文本 → 文本生成；含图像/视频输入 → 视觉理解；需要生成图片/视频 → 图像生成、视频生成；语音链路 → 语音识别 / 语音合成 / 语音转语音。
2. **检索类场景单独选型**：构建 RAG、语义检索、知识库时，需要同时选择「向量与重排序」中的 Embedding 模型和 Rerank 模型，与文本生成模型配合使用。
3. **多模态统一调用**：若希望用一个模型处理多种模态输入，优先查看「全模态」分类，避免拼接多个单模态模型。
4. **进入子列表确认模型 ID**：在子列表中核对模型名称（`model` 参数取值）、上下文/输入限制、是否支持流式与工具调用、计费单价与免费额度。

## 使用方式

调用流程与分类无关，通用步骤如下：

1. 开通百炼服务并获取 API Key，配置到环境变量（如 `DASHSCOPE_API_KEY`）。
2. 在 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 中确定能力分类，进入子列表复制准确的模型 ID。
3. 按该模型所属的接口协议发起请求：文本/视觉类通常走对话补全接口，图像、视频、语音等异步生成类通常需要提交任务后轮询结果。
4. 在请求体中传入 `model` 及对应的输入字段，其余参数按子列表中的模型说明填写。

> **注意**：不同分类的接口协议、同步/异步模式和 SDK 支持情况并不一致，不能假设所有模型都可以用同一套 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用。具体调用方式请查阅各子列表文档中的接口链接。

## 关键参数说明

索引页本身不定义任何请求参数。跨模型通用的调用要素为：

- `model`：模型 ID，必须与子列表中的取值完全一致，含快照版本后缀时需原样传入。
- 输入字段：文本类为 `messages`/`prompt`，多模态类为包含图像、音频、视频 URL 或 Base64 的结构化输入。
- 生成控制参数：如 `temperature`、`top_p`、`max_tokens`、`stream` 等，**是否支持及取值范围因模型而异**。
- 异步任务类模型额外涉及任务 ID 与结果查询接口。

各参数的默认值、上限与模型专属参数（如图像尺寸、音色、分辨率等）均以子列表及其关联的 API 文档为准。

## 限制与注意事项

- **索引页无规格信息**：上下文长度、并发/QPS 限制、单价、免费额度、地域可用性均不在本页，需逐项在子列表核对。
- **模型迭代快**：模型会新增、下线或发布新快照版本，硬编码模型 ID 前建议确认其生命周期状态，优先使用稳定版本而非 `latest` 类别名（若子列表提供）。
- **部分模型需申请或受限**：某些能力可能处于邀测、限流或需要单独开通的状态，以子列表中的标注为准。
- **不要跨分类套用参数**：例如把文本生成的生成参数直接用于语音或图像模型，通常会报参数不支持错误。

> **注意**：本页内容是对 [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) 索引结构的整理，不构成模型规格承诺。线上文档会随模型上下架持续更新，若本文与子列表描述冲突，以子列表及官方在线文档为准。

## 来源文档

- [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) · [官网](https://help.aliyun.com/zh/model-studio/model-studio-model-list)



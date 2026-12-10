# get started with models model studio model list

百炼（Model Studio）的[模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)是平台模型能力的总入口，按**模态与任务类型**划分为 15 个子类目，每个类目对应一份独立的模型清单文档。该页面本身是一个索引页，不包含具体的模型 ID、上下文长度、价格等参数；开发者需要先按任务定位类目，再进入对应子页面完成选型。

## 支持的模型能力分类

下表整理自[模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)的一级目录，"子页面"列为原文中的相对文件名（位于 `model-studio-model-list/` 目录下）。

| 能力类目 | 典型任务 | 子页面 |
| --- | --- | --- |
| 文本生成 | 对话、写作、推理、工具调用 | `model-list-text-generation.md` |
| 视觉理解 | 图片/视频内容理解、OCR、视觉问答 | `model-list-visual-understanding.md` |
| 图像生成 | 文生图、图像编辑 | `model-list-image-generation.md` |
| 视频生成 | 文生视频、图生视频 | `model-list-video-generation.md` |
| 全模态 | 多模态输入输出的统一模型 | `model-list-omni.md` |
| 语音识别 | 音频转文本（ASR） | `model-list-speech-recognition.md` |
| 语音合成 | 文本转音频（TTS） | `model-list-speech-synthesis.md` |
| 音频理解 | 非语音音频的语义理解 | `model-list-audio-understanding.md` |
| 音频打标 | 音频事件/属性标注 | `model-list-audio-tagging.md` |
| 音频生成 | 音乐、音效生成 | `model-list-audio-generation.md` |
| 语音转语音 | 端到端语音对话 | `model-list-speech-to-speech.md` |
| 世界模型 | 环境/场景建模与推演 | `model-list-world-model.md` |
| 3D 模型生成 | 三维资产生成 | `model-list-3d-generation.md` |
| 向量与重排序 | Embedding、Rerank（检索/RAG 链路） | `model-list-embedding-reranking.md` |
| 决策模型 | 决策类任务 | `model-list-decision.md` |

> **注意**：类目划分并非按"厂商"或"系列"组织，同一模型可能同时出现在多个类目中（例如全模态模型与视觉理解、语音相关类目存在能力重叠）。选型时以任务所需模态为准，不要假设类目之间互斥。

## 关键参数与选型维度

索引页不提供参数明细。进入具体类目的子页面后，建议按以下维度对比候选模型：

- **模型 ID（`model` 参数）**：调用时唯一标识，注意区分稳定版、`latest` 版与快照版（带日期后缀）。
- **输入/输出模态**：决定请求体结构（纯文本 messages、图文混合 content、音频/视频 URL 等）。
- **上下文与输出长度上限**：影响长文档、长会话与多轮历史的裁剪策略。
- **调用协议**：同步请求 / 流式（SSE）/ 异步任务提交 + 轮询。
- **能力开关**：是否支持工具调用（function calling）、结构化输出、深度思考、联网搜索等。
- **计费与限流**：计费单位（token / 张 / 秒 / 次）、免费额度、QPS 与并发上限。
- **可用地域与开通状态**：部分模型需单独申请或仅在特定地域提供。

> **注意**：以上为通用选型维度，**不是**[模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)原文给出的字段定义。各能力的实际参数名与取值范围以对应子页面为准，切勿跨类目套用（例如图像生成的尺寸参数不适用于文本生成）。

## 使用方式

推荐的选型到调用流程：

1. **确定任务模态**：明确输入与输出的数据类型（文本 / 图像 / 音频 / 视频 / 向量）。
2. **定位类目**：在[模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md)中选择对应类目，进入子页面。
3. **筛选模型**：在子页面中按上下文长度、能力开关、计费与限流筛出候选模型 ID。
4. **按该能力的 API 文档构造请求**：文本与视觉理解类通常走对话式接口；图像、视频、3D 等生成类通常为异步任务（提交任务 → 获取任务 ID → 轮询结果）；语音类可能使用独立的 SDK 或 WebSocket 协议。
5. **验证与固化版本**：先用小样本验证效果，再在生产环境固定到快照版本，避免 `latest` 版本更新导致输出漂移。

> **注意**：第 4 步的协议差异属于常见实现模式，索引页未做说明。落地前务必核对目标模型子页面中标注的调用方式，不要默认所有模型都兼容同一套 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)。

## 限制与注意事项

- **索引页无版本信息**：原文仅为目录，未标注更新时间与模型上下线状态。模型清单变动频繁，建议定期回看子页面，不要将模型 ID 硬编码后长期不复核。
- **新兴类目稳定性较低**：世界模型、3D 模型生成、音频打标、决策模型等类目属于较新的能力方向，可能处于邀测、限量开放或接口调整阶段，生产接入前需确认可用性与 SLA。
- **能力边界易混淆**：语音识别（转写）与音频理解（语义）、语音合成与音频生成（音乐/音效）、语音转语音与全模态属于不同任务，选错类目会导致接口与计费模型完全不匹配。
- **RAG 场景需成对选型**：向量与重排序类目中的 Embedding 与 Rerank 模型需配套使用，且 Embedding 模型更换后必须重建向量索引。
- **不要跨类目推断限额**：上下文长度、并发、免费额度按模型独立定义，索引页不做统一承诺。

## 来源文档

- [模型列表](../../raw/model-user-guide/get-started-with-models/model-studio-model-list.md) · [官网](https://help.aliyun.com/zh/model-studio/model-studio-model-list)



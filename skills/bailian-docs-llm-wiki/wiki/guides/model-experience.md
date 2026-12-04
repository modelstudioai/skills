# model experience

百炼平台的模型调用（Model Experience）提供统一的模型接入入口，覆盖文本、视觉、语音、向量和全模态五大类能力。开发者可通过平台快速体验和集成各类模型，无需自行部署推理环境。详细的分类与入口参见 [模型调用](../../raw/model-user-guide/model-experience.md)。

## 支持的模型类别

根据 [模型调用](../../raw/model-user-guide/model-experience.md) 文档，平台支持以下五类模型：

| 类别 | 说明 | 典型场景 |
|------|------|----------|
| **文本** | 文本生成模型（Text Generation） | 对话、摘要、翻译、代码生成等 |
| **视觉** | 图像与视频生成模型（Image & Video Generation） | 文生图、图像编辑、视频生成等 |
| **语音** | 语音与音频模型（Speech & Audio） | 语音合成（TTS）、语音识别（ASR）等 |
| **向量** | Embedding 与 Rerank 模型 | 语义检索、相似度计算、重排序等 |
| **全模态** | Omni-modal 模型 | 跨模态理解与生成（图文音视频联合处理） |

## 使用方式

1. **选择模型类别**：根据业务需求，从上述五类中选择对应的模型方向。
2. **查阅子文档**：每个类别有独立的详细文档，包含具体可用模型列表、API 参数和调用示例：
   - 文本生成：`model-experience/text-generation-model.md`
   - 视觉生成：`model-experience/image-and-video-generation.md`
   - 语音音频：`model-experience/speech-and-audio.md`
   - 向量/重排：`model-experience/embedding-rerank-model.md`
   - 全模态：`model-experience/omni-modal.md`
3. **API 调用**：通过百炼平台提供的 API 接口进行模型调用，具体鉴权方式和请求格式请参考各类别子文档。

## 关键参数

不同类别的模型参数差异较大，以下为通用关注点：

- **model**：指定调用的模型 ID（如 `qwen-turbo`、`qwen-vl-plus` 等），各类别可用模型不同。
- **输入格式**：文本类接受 `messages` 数组；视觉类可能涉及 `prompt` + 参考图；语音类涉及音频文件或文本输入；向量类接受待编码文本列表。
- **输出控制**：`temperature`、`top_p`、`max_tokens` 等参数主要适用于文本生成类模型，其他类别有各自的专属参数。

> **注意**：具体的参数名称、取值范围和默认值以各类别子文档为准，不同模型之间可能存在差异。建议调用前仔细阅读对应模型的参数说明。

## 限制和注意事项

- **模型可用性**：各类别下可用的具体模型会持续更新，请以 [模型调用](../../raw/model-user-guide/model-experience.md) 及其子文档中的最新列表为准。
- **配额与计费**：不同模型的调用配额和计费方式可能不同，开发前请确认账户额度。
- **模态边界**：如需同时处理多种模态（如图文混合输入），应优先考虑全模态（Omni-modal）模型，而非拼接多个单模态模型的调用结果。
- **向量模型用途**：Embedding 和 Rerank 模型不直接生成内容，通常作为 RAG（检索增强生成）流水线中的组件使用，需配合文本生成模型完成端到端任务。

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md)



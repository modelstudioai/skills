# 检索增强生成

检索增强生成（Retrieval-Augmented Generation，简称 RAG）是一种将大语言模型（LLM）与外部知识源动态结合的技术范式：在模型生成响应前，先从结构化或非结构化知识库中检索相关片段，并将其作为上下文注入提示词，从而提升回答的准确性、时效性与领域专业性。

## 在百炼平台的不同场景中，这个概念如何使用

在百炼平台，RAG 不是独立模块，而是贯穿多个能力层的**核心增强机制**，开发者无需自行搭建向量数据库或实现检索逻辑，只需通过统一配置即可启用：

- **Agent 1.0（旧版 Flow Agent）**：在智能体应用创建流程中，可直接「绑定知识库」——平台自动完成文档切片、向量化（默认调用 `qwen3.7-text-embedding`）、语义检索与结果注入。检索结果以 `<context>...</context>` 标签形式拼入 Prompt，参与最终生成。适用于华北2（北京）地域的轻量级业务助手（如客服问答、产品咨询）。

- **应用集成场景（网站/微信/企微/钉钉）**：在 AppFlow 连接流配置百炼应用时，可在应用编辑页「关联知识库」或「添加本地知识库」。平台支持 PDF/DOCX/XLSX/PPTX/图片等多格式解析，并对表格类内容做结构化切分（如按行/按表），确保数值、字段关系不丢失。知识检索与生成由百炼服务端全自动串联，前端无感知。

- **自定义 RAG 应用（高级用法）**：若需完全控制检索链路（例如融合自有向量库、多路召回、自定义重排序），可组合调用百炼的底层能力：
  - 使用 `/api/v1/services/embeddings/text-embedding/...` 接口生成查询向量；
  - 调用 `/api/v1/services/rerank/text-rerank/...` 对初检结果进行精排（推荐 `qwen3-rerank`）；
  - 将重排后的 top-K 片段手动拼入 Prompt，再调用 `/api/v1/services/aigc/text-generation/...` 完成生成。

> ✅ 提示：所有场景下，RAG 检索出的内容均计入模型输入 Token，需关注 `maxInputLength` 限制（如 `qwen-plus` 默认 8192）。建议在知识库配置中启用「智能切片」并设置合理 chunk_size（推荐 256–512 字符），避免单次检索返回过长文本导致上下文溢出。

## 关键参数和配置

| 参数 | 所属场景 | 说明 | 推荐值/注意事项 |
|------|----------|------|------------------|
| `knowledgeBaseId` | Agent 1.0 / 应用集成 | 知识库唯一 ID，在控制台「知识库管理」中获取 | 必填；仅支持已发布状态的知识库 |
| `retrievalTopK` | Agent 1.0 / 应用集成 | 检索返回的最相关片段数 | 默认 3；建议 ≤5，兼顾效果与 Token 开销 |
| `chunkSize` / `overlap` | 知识库创建时配置 | 文档切片长度（字符数）与相邻切片重叠量 | `chunkSize=384`, `overlap=64` 平衡细粒度与语义完整性 |
| `instruct`（Rerank） | 自定义 RAG | 排序任务指令，影响相关性判断逻辑 | 如 `"Given a user question about product specs, rank documents by technical accuracy."` |
| `top_n`（Rerank） | 自定义 RAG | 重排序后返回的最终结果数 | 通常设为 3–10，供后续生成使用 |

> ⚠️ 注意：  
> - RAG 功能**强依赖地域**：知识库创建、检索服务调用、Agent 绑定均需在**同一地域**（当前主要支持华北2（北京））；跨地域调用将失败。  
> - 向量模型默认使用 `qwen3.7-text-embedding`（高精度长上下文），如需更低延迟，可在知识库高级设置中切换为 `qwen3.7-text-embedding-flash`。  
> - 若启用「本地知识库」（即上传文件直连 RAG），平台仍调用百炼向量服务完成嵌入，无需用户部署 Embedding 模型。

## 面向开发者：一句话实践建议

**优先使用控制台「知识库 + Agent/应用」一体化配置**；仅当需要多源融合、自定义召回策略或调试检索质量时，才拆解调用 `/embeddings` → `/rerank` → `/text-generation` 三步 API。

## 关联主题页

- [agent legacy](../guides/agent-legacy.md)
- [application use cases](../guides/application-use-cases.md)
- [vector and sort](../api/vector-and-sort.md)



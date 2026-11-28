# 检索增强生成

检索增强生成（Retrieval-Augmented Generation，简称 RAG）是百炼平台实现“私有知识精准问答”的核心范式：它通过在大模型生成前动态检索相关知识片段，并将检索结果作为上下文注入提示词（Prompt），使模型回答既保持语言连贯性，又严格基于企业真实、可信的私有数据。

## 在百炼平台的不同场景中，这个概念如何使用

RAG 在百炼中不是单一功能，而是贯穿多层能力的架构理念，按使用深度分为三类：

- **基础检索服务**：调用 `/api/v1/indices/rag/index/retrieve` 接口，传入 `index_id` 和用户问题，直接返回原始切片（chunks）。适用于需完全自控检索逻辑、或需后处理（如规则过滤、多源融合）的开发者。
- **知识问答服务（RAG 应用）**：通过已发布的 `agent_id` 调用 `/api/v2/apps/knowledge/chat` 或 `/api/v1/indices/knowledge/search`。此时 RAG 策略（如混合检索、重排、Wiki 合成、安全过滤）已在 Agent 中封装，开发者只需关注业务输入与输出。
- **[Agent 上下文](agent-context.md)增强**：在通用 Agent 调用（`/v1/agents/{agent_id}/chat`）中，通过 `context.knowledge.kb_id` 注入知识库。该方式不改变 Agent 本身行为，仅扩展其“可引用的事实范围”，支持与 Memory、Connector 等能力组合使用，实现复杂任务链（如“查库存（connector）→ 对比规格文档（knowledge）→ 生成推荐话术（LLM）”）。

所有场景均统一依赖知识库（Knowledge Base）作为 RAG 的数据底座——知识库完成文档解析、智能切片、向量化与索引构建，是 RAG 效果的源头保障。

## 关键参数和配置

RAG 效果由以下关键参数协同控制，可在控制台或 API 中配置：

- **检索阶段**：
  - `vector_top_k` / `keyword_top_k`：初筛召回数，范围 1–100；建议设为 20–50 平衡精度与延迟。
  - `max_retrieved`：最终返回切片数，问答服务上限为 20；流式问答中该值决定上下文长度上限。
  - `similarity_threshold`：相似度阈值（0.01–1.0），低于此值的切片被自动过滤；默认 0.3，模糊查询可适当调低。
  - `filter_labels`：字符串数组，用于标签精确过滤（如 `["product_manual", "v2.3"]`），提升领域相关性。

- **模型配置（创建知识库时指定）**：
  - `embeddingModelName`：向量模型，推荐 `qwen3.7-text-embedding`（平衡效果与成本）或 `text-embedding-v4`（高精度长文本）。
  - `rerankModelName`：重排模型，纯文本选 `qwen3-rerank`，含图片/表格等多模态内容选 `qwen3-vl-rerank`。
  - `synthesisModelId`（仅 Wiki 场景）：用于 Wiki Page 生成与摘要合成，如 `qwen3.8-flash`。

- **高级策略（Agent 封装层）**：
  - 多知识库路由权重、混排策略、防泄漏（`enable_leak_prevention`）、拒答兜底（`enable_refusal`）等，均在 Agent 配置中定义，无需每次请求重复传入。

> ⚠️ 注意：`index_id`（知识库 ID）与 `agent_id`（服务 ID）是两个独立标识——RAG 能力必须通过已发布的 `agent_id` 调用运行时接口，不可直接用 `index_id` 发起问答。

## 面向开发者，简洁实用

- **快速验证**：用控制台 Playground 选择知识库，输入问题，实时查看检索切片与生成答案，支持切换模型与开启引用高亮。
- **API 集成**：优先使用 `/api/v2/apps/knowledge/chat`（流式问答）或 `/api/v1/indices/knowledge/search`（结构化检索），传入 `agent_id` 即可，无需管理底层索引细节。
- **SDK 推荐**：Python 使用 `dashscope` SDK 的 `KnowledgeQaClient`；其他语言参考官方 SDK 文档，避免手动拼接 REST 请求。
- **调试技巧**：开启 `debug: true` 参数（部分接口支持）可返回检索过程详情（如各切片相似度、重排前后顺序），快速定位召回不足或噪声干扰问题。
- **避坑提醒**：
  - 切片方式与最大长度在知识库创建时锁定，后续无法修改——首次导入务必验证切分合理性；
  - 标签仅支持 `a-z A-Z 0-9 _ -`，且单个不超过 64 字符；
  - 启用 Wiki 功能需旗舰版知识库，且仅限 `basic_document_qa` 场景；
  - 所有 RAG 调用必须使用华北2（北京）地域的 `workspace_id` 和 API Key。

## 关联主题页

- [rag api](../api/rag-api.md)
- [knowledge base](../guides/knowledge-base.md)
- [use cases](../guides/use-cases.md)
- [application use cases](../guides/application-use-cases.md)
- [agent context](../guides/agent-context.md)



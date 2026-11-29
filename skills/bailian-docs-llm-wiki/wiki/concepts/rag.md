# 检索增强生成

检索增强生成（Retrieval-Augmented Generation，RAG）是百炼平台实现大模型能力与私有知识深度融合的核心范式：它通过在大模型推理前动态检索相关知识片段，并将检索结果作为上下文注入提示词，从而显著提升回答的准确性、时效性与事实一致性，同时有效缓解幻觉问题。

## 在百炼平台的不同场景中，这个概念如何使用

RAG 在百炼中不是单一功能，而是贯穿知识管理、应用构建与运行时服务的横切能力，具体体现为以下三类典型用法：

- **知识库问答服务**：最常用场景。用户调用 `/api/v2/apps/knowledge/chat` 接口发起多轮对话时，系统自动执行「查询改写 → 多知识库并行检索（支持文档/结构化数据/图片/音视频）→ 混排重排序 → 注入 top_k 片段至 LLM 提示词」全流程，最终生成带引用标注的流式响应。适用于客服机器人、内部知识助手等生产级应用。

- **知识库检索服务**：面向需自主控制生成逻辑的开发者。调用 `/api/v1/indices/knowledge/search` 或底层 `/api/v1/indices/rag/index/retrieve`，仅返回高相关性文本片段（含元数据、相似度分、原文位置），不触发大模型生成。适合构建自定义 Agent 决策链、合规审核前置过滤、或与本地模型集成。

- **Agent 增强型智能体**：在 Agent 2.0 架构中，RAG 是默认启用的“记忆”模块。通过 `agent_config` 配置知识库路由策略（如按问题类型自动选择产品库/合同库）、防泄漏规则（屏蔽敏感字段）、以及 `turbo`（快速轻量）或 `agentic`（多步推理+重检）模式，使 Agent 具备可解释、可审计、可干预的知识调用能力。

> ✅ 提示：所有 RAG 调用均需绑定已发布的 `agent_id`（非知识库 ID），且该 Agent 必须关联至少一个已发布状态的知识库。

## 关键参数和配置

以下参数直接影响 RAG 效果，建议根据场景明确设置（多数可在控制台知识库配置页或 `agent_config` 中调整）：

| 参数名 | 说明 | 推荐值 | 生效位置 |
|---------|------|--------|-----------|
| `top_k` | 检索后返回给大模型的文本片段数量 | 简单问答：1–3；复杂分析：5–10 | 知识库配置 / `agent_config.retrieval.top_k` |
| `similarity_threshold` | 过滤低质量片段的余弦相似度阈值 | 严格场景：0.5–0.7；宽松召回：0.1–0.3 | 知识库配置 / `agent_config.retrieval.similarity_threshold` |
| `rerank_model` | 对初始检索结果进行精排的模型 | 纯文本：`qwen3-rerank`；图文混合：`qwen3-vl-rerank` | 知识检索服务全局配置 / `agent_config.rerank.model` |
| `max_chunk_length` | 切片最大 token 数（影响上下文完整性） | 默认 600；技术文档可设 1000–2000 | 创建知识库时固定，不可修改 |
| `query_rewrite_enabled` | 是否启用多轮对话中的 Query 改写 | 强烈建议开启（提升召回率） | 知识库配置页勾选 |

⚠️ 注意：`top_k` 与 `similarity_threshold` 存在协同关系——提高阈值时应适当增大 `top_k`，避免因过度过滤导致无结果；反之，降低阈值时需减小 `top_k`，防止噪声干扰生成。

## 面向开发者，简洁实用

- **快速验证**：直接使用控制台 [Playground](https://bailian.console.aliyun.com/?tab=playground) 选择知识库，切换「知识问答」模式，输入问题实时观察检索片段与生成结果。
- **API 集成**：  
  - 检索服务：`POST /api/v1/indices/knowledge/search` + `{"agent_id": "...", "query": "..."}`  
  - 问答服务：`POST /api/v2/apps/knowledge/chat` + `{"stream": true, "input": {"messages": [...]}}`  
  - 所有请求必须携带 `Authorization: Bearer <API-Key>` 及正确 `workspace_id` 构造的 Base URL。
- **调试技巧**：  
  - 查看响应中的 `retrieved_chunks` 字段，确认检索是否命中预期内容；  
  - 若结果不准，优先检查知识库文档是否已成功解析（通过 `/api/v1/indices/rag/index/files` 查询状态）；  
  - 使用 `RequestId` 提交工单时，务必附上完整请求体与响应体（脱敏后），便于定位检索或重排环节问题。
- **性能提示**：单次问答默认最多召回 10 个片段；若需更高精度，建议优化知识库切片策略（如按语义段落切分而非固定长度），而非盲目增大 `top_k`。

## 关联主题页

- [rag api](../api/rag-api.md)
- [knowledge base](../guides/knowledge-base.md)
- [application use cases](../guides/application-use-cases.md)
- [use cases](../guides/use-cases.md)
- [application support](../guides/application-support.md)



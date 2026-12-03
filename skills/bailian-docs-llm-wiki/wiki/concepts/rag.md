# 检索增强生成

检索增强生成（Retrieval-Augmented Generation，RAG）是一种将大语言模型（LLM）的生成能力与外部知识源的精准检索能力相结合的技术范式。它通过在模型推理前动态检索相关上下文片段，并将其注入提示（prompt），显著提升回答的事实准确性、领域专业性和时效性，同时降低幻觉风险。

## 在百炼平台的不同场景中，这个概念如何使用

在百炼平台中，“检索增强生成”并非单一 API，而是贯穿多个层级的**可配置、可编排、可扩展的知识增强机制**，具体体现为以下三类统一抽象：

- **应用层 RAG（零代码/低代码）**：在百炼控制台创建问答类应用时，直接关联已发布的“知识库”，平台自动完成文档切分、向量化、检索与上下文拼接。适用于网站嵌入、微信/企微/钉钉客服等场景，开发者无需编写检索逻辑，仅需配置 `召回片段数` 和 `相似度阈值` 即可启用。
  
- **Agent 上下文层 RAG（结构化注入）**：在调用 `/v1/chat/completions` 时，通过 `extra_parameters.agent_context.knowledge` 字段声明 `kb_id`，将知识库检索结果作为运行时上下文注入 Agent。该方式支持与 Memory、Connector 等其他上下文模块组合使用（如 `knowledge + memory`），适用于需要记忆+知识联合推理的智能体应用。

- **自定义 RAG（全链路可控）**：开发者完全自主实现检索流程：  
  1. 使用百炼 `text-embedding-*` 或 `multimodal-embedding-*` 接口对私有文档进行向量化；  
  2. 调用 `qwen3-rerank` 等排序模型对初检结果重排；  
  3. 将 top-K 片段拼入 `messages` 的 `system` 或 `user` 角色内容中，再调用 LLM 生成。  
  此模式适用于需定制切分策略、混合多源检索（如数据库+文档）、或部署本地向量库（如 ADB-PG）的高阶场景。

> ✅ 所有上述方式均复用同一套底层向量与排序能力（见 `vector and sort` 文档），确保语义一致性与性能优化。

## 关键参数和配置

| 参数 | 位置 | 说明 | 建议值 |
|------|------|------|--------|
| `kb_id` | `extra_parameters.agent_context.knowledge.kb_id` | 知识库唯一 ID（需已在控制台发布） | 必填，格式如 `kb-xxxxx` |
| `top_k` / `召回片段数` | 应用配置页 或 `agent_context` 隐式控制 | 控制检索返回的上下文片段数量 | 默认 3；高精度问答建议设为 3–5 |
| `similarity_threshold` / `相似度阈值` | 应用配置页 | 过滤低相关性检索结果（0.0–1.0） | 默认 0.4；敏感场景建议 0.6–0.8 |
| `temperature` | `messages` 同级参数 | 控制生成答案的确定性（非 RAG 专属，但影响最终输出稳定性） | 客服/问答类建议 0.1–0.3 |
| `instruct`（用于 rerank） | `POST /services/rerank/...` 请求体 | 自然语言指令，显式引导排序意图（如 `"Retrieve passages that directly answer the question"`） | 强烈推荐显式设置，显著提升重排质量 |

⚠️ 注意：  
- 知识库检索结果默认截断为 top-3，且不可在 `agent_context` 中覆盖该限制；如需更多片段，请使用**自定义 RAG** 流程。  
- `agent_context` 总大小（含所有 JSON 字段）不得超过 2MB，超限将导致请求失败。

## 面向开发者，简洁实用

- ✅ **快速上手**：优先使用控制台知识库 + 应用配置，5 分钟完成 RAG 助手上线。  
- ✅ **进阶可控**：用 `qwen3-rerank` 替代简单向量相似度匹配，重排后准确率平均提升 12%+（内部评测）。  
- ✅ **生产就绪**：支持 ADB-PG 向量库托管，满足多应用共享、权限隔离、冷热数据分离等企业级需求。  
- ❌ **避免踩坑**：  
  - 不要依赖模型自身“记住”知识——所有关键事实必须显式注入上下文；  
  - 不要省略 `instruct` 参数调用 rerank 模型，否则效果退化明显；  
  - 文件上传知识库时，确保 `.pdf` 后缀为小写，且无空首行（否则解析失败）。  

如遇检索不相关、片段缺失或响应延迟，优先检查：① 知识库是否已发布；② `kb_id` 是否正确；③ `similarity_threshold` 是否过高；④ 使用 `RequestId` 提交工单并附上检索 query 与预期片段。

## 关联主题页

- [use cases](../guides/use-cases.md)
- [application use cases](../guides/application-use-cases.md)
- [agent context](../guides/agent-context.md)
- [vector and sort](../api/vector-and-sort.md)
- [application support](../guides/application-support.md)



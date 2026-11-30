# 检索增强生成

检索增强生成（Retrieval-Augmented Generation，简称 RAG）是一种将大语言模型（LLM）与外部知识源动态结合的技术范式：在生成响应前，系统先从结构化或非结构化知识库中检索相关片段，再将检索结果与用户查询一并输入模型，引导其生成更准确、可溯源、领域适配的回复。

## 在百炼平台的不同场景中，这个概念如何使用

RAG 在百炼平台不是单一功能，而是贯穿多个产品层级的**核心架构模式**，开发者可根据需求选择不同抽象层级的实现方式：

- **应用层（低代码/无代码）**：在「智能体应用」中启用知识库服务，通过控制台上传 PDF/DOCX/XLSX 等文件，平台自动完成解析、切片、向量化与索引构建；应用运行时，系统自动执行检索 → 重排 → 注入 → 生成全流程，开发者仅需配置 `top_k`（召回数）和 `similarity_threshold`（相似度阈值）等关键参数。
  
- **开发层（SDK/API）**：通过 LlamaIndex 托管服务构建自定义 RAG 应用，调用 `qwen3.7-text-embedding` 或 `qwen3-vl-embedding` 生成向量，结合 `qwen3.7-text-rerank` 进行精排，最终将 top-N 片段拼入 `messages` 的 `system` 或 `user` 角色中，交由 `qwen3.7-max` 等文本模型生成。此方式支持多知识库并行检索、自定义切分策略与嵌入模型选型。

- **插件与集成层**：在 Agent 应用中，RAG 可作为独立插件能力被调用（如“知识检索服务”），也可与其他插件（如计算器、图片生成）协同编排；所有检索结果均以结构化 JSON 形式注入模型上下文，确保生成过程可审计、可调试。

> ✅ 提示：百炼推荐优先使用托管知识库（云端 RAG），因其已预集成 DashScopeParse 解析引擎与 Qwen 系列向量/排序模型，开箱即用；对数据敏感或需完全可控的场景，可选用本地 RAG 方案，自行管理向量数据库与检索逻辑。

## 关键参数和配置

以下参数直接影响 RAG 效果，需根据知识库质量与业务目标合理设置：

| 参数 | 作用 | 推荐取值 | 说明 |
|------|------|----------|------|
| `top_k` | 检索返回的最相关段落数 | `3–5` | 过多引入噪声，过少信息不足；在 `application-use-cases` 中明确建议该范围 |
| `similarity_threshold` | 过滤低相关检索结果的最小余弦相似度 | `0.3–0.7` | 知识库质量高时可设更高（如 0.6+），模糊匹配场景可适当降低 |
| `dimensions` | 向量维度（影响检索精度与性能） | `1024`（默认）、`2048` | 仅部分向量模型（如 `qwen3.7-text-embedding`）支持显式指定 |
| `instruct` | 排序模型的任务指令（用于 rerank） | `"Retrieve semantically similar text."` | 显式设置可显著提升重排相关性，见 `vector-and-sort` 文档 |
| `text_type`（异步向量） | 区分底库文档 vs 查询文本的表征优化方向 | `document`（入库）、`query`（检索） | 异步向量模型 `text-embedding-async-v2` 必须正确设置 |

⚠️ 注意：  
- 所有 RAG 调用必须确保 **API Key 与业务空间 ID（WorkspaceId）严格匹配**，否则知识库无法加载；  
- 云端知识库单文件 ≤100MB 或 1000 页，超限需拆分或申请扩容；  
- [流式输出](streaming.md)（`stream=True`）下，RAG 检索阶段不流式，仅生成阶段流式；如需端到端流式体验，建议启用 `incremental_output=True` 避免前端重复渲染。

## 面向开发者，简洁实用

- **快速验证**：在控制台「应用调试区」直接输入问题，查看检索命中片段与最终回复，确认知识覆盖度与语义对齐效果；  
- **调试定位**：若结果不准，优先检查 `RequestId` 并提交工单，附上检索关键词、知识库样本及预期答案；不建议依赖前端渲染掩盖语义缺陷；  
- **性能优化**：高频查询场景下，用 `qwen3.7-text-embedding-flash` 替代标准版向量模型，延迟降低约 40%；混合模态检索优先选用 `qwen3-vl-embedding` + `qwen3-vl-rerank` 组合；  
- **合规就绪**：RAG 应用上线前须完成[应用合规备案](../../model-user-guide/security-and-compliance/compliance-and-launch-filing-guide-for-ai-apps-powered-by-the-tongyi-model.md)，知识库内容需符合《生成式人工智能服务管理暂行办法》。

## 关联主题页

- [use cases](../guides/use-cases.md)
- [application use cases](../guides/application-use-cases.md)
- [application support](../guides/application-support.md)
- [vector and sort](../api/vector-and-sort.md)



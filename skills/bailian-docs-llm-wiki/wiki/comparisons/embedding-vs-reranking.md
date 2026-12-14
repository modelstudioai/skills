# 向量嵌入与重排序模型对比

## 1. 背景与目的

在构建检索增强生成（RAG）、语义搜索及多模态匹配系统时，**向量嵌入（Embedding）**与**重排序（Rerank）**是提升检索精度的两个核心环节。

*   **向量嵌入**负责将非结构化数据（文本、图像、视频）转换为高维数值向量，用于快速召回相关文档。
*   **重排序**负责对初步召回的候选集进行二次精细打分，解决“召回容易但排序不准”的问题，显著提升最终结果的相关性。

本文档旨在对比百炼平台提供的 Embedding 与 Rerank 模型在输入输出、性能指标、计费策略及适用场景上的差异，帮助开发者根据业务需求（如成本敏感度、延迟要求、模态复杂度）进行技术选型。

---

## 2. 核心维度对比表

| 对比维度 | 向量嵌入 (Embedding) | 重排序 (Rerank) |
| :--- | :--- | :--- |
| **核心功能** | 将内容映射为固定维度的稠密/稀疏向量，用于相似度计算（余弦相似度等）。 | 对 Query 和 Document 对进行交叉注意力计算，输出相关性分数，用于重新排序。 |
| **输入格式** | **单条或批量文本/多模态数据**。<br>• 文本：字符串列表<br>• 多模态：包含 `text`, `image`, `video` 字段的 JSON 对象 | **Query + Documents 列表**。<br>• 必须同时提供查询语句和待排序的文档集合。<br>• 支持纯文本或多模态混合输入。 |
| **输出格式** | **向量数组**。<br>• 默认返回浮点数列表 (`float`)。<br>• 部分模型支持 Base64 编码以节省带宽。<br>• 维度可配置（如 256~2560）。 | **排序后的文档列表 + 相关性分数**。<br>• 返回按分数降序排列的文档索引及对应的 `relevance_score`。 |
| **典型模型代表** | • **旗舰**: `qwen3.7-text-embedding`<br>• **轻量**: `qwen3.7-text-embedding-flash`<br>• **多模态**: `qwen3-vl-embedding` | • **最新**: `qwen3.7-text-rerank`<br>• **经典**: `gte-rerank-v2` (注意下线计划)<br>• **多模态**: `qwen3-vl-rerank` |
| **API 端点类型** | `/compatible-mode/v1/embeddings` (OpenAI 兼容)<br>或 DashScope 原生接口 | `/api/v1/services/rerank/text-rerank` (DashScope 原生)<br>*(注：具体路径视 SDK 版本而定)* |
| **计费方式** | **按 Token 计费**。<br>• 输入内容的总 Token 数 × 单价。<br>• Batch File 模式通常有价格优惠（如减半）。 | **按 Token 计费**。<br>• 计算公式通常为：`(Query Tokens + Sum(Document Tokens)) × 单价`。<br>• 因需处理成对数据，单次调用成本通常高于单纯 Embedding。 |
| **上下文限制** | • `qwen3.7-text-embedding`: 最高 131,072 Tokens<br>• `multimodal-embedding-v1`: 仅 512 Tokens (极严) | • `qwen3.7-text-rerank`: 总输入 (Query+Docs) ≤ 32,768 Tokens<br>• 支持最多 500 个文档同时重排 |
| **主要应用场景** | • 建立向量数据库索引<br>• 语义去重<br>• 聚类分析<br>• 初始召回阶段 | • RAG 系统的精排阶段<br>• 搜索结果优化<br>• 推荐系统相关性过滤 |

---

## 3. 各方案详细分析与适用建议

### 3.1 向量嵌入模型选型建议

#### A. 追求极致精度与长文本处理
*   **推荐模型**：`qwen3.7-text-embedding`
*   **特点**：基于 Qwen3.7 底座，支持超长上下文（131k tokens），无需截断即可获取完整语义。支持自定义维度（256~2560），灵活平衡存储与精度。
*   **适用场景**：法律合同分析、长篇技术文档检索、高精度知识库构建。
*   **注意**：不同版本的 Embedding 模型生成的向量空间**不兼容**。若从旧版（如 v3）迁移至 qwen3.7，必须重建所有索引。

#### B. 成本敏感与高吞吐场景
*   **推荐模型**：`qwen3.7-text-embedding-flash`
*   **特点**：价格极具优势（约 0.125 元/百万 tokens，仅为旗舰版的 1/4），支持 Sparse Embedding（稀疏向量），适合大规模离线数据处理。
*   **适用场景**：海量日志分析、电商商品标题向量化、对实时性要求不高的大规模入库任务。
*   **技巧**：结合异步批处理接口使用，进一步降低单位成本。

#### C. 跨模态检索（文搜图/视频）
*   **推荐模型**：`qwen3-vl-embedding` 或 `tongyi-embedding-vision-plus`
*   **特点**：将文本、图片、视频映射到同一语义空间。`qwen3-vl-embedding` 支持融合向量模式（`enable_fusion=true`），可将多模态信息压缩为单一向量。
*   **适用场景**：以文搜图、视频内容审核、多模态问答助手。
*   **注意**：视频输入会消耗大量 Token（帧序列折算），建议在调用前进行抽帧或压缩处理以控制成本。

### 3.2 重排序模型选型建议

#### A. 通用文本精排
*   **推荐模型**：`qwen3.7-text-rerank`
*   **特点**：最新一代模型，Web 检索效果显著提升，支持高达 500 个文档的重排，上下文窗口大（32k）。
*   **适用场景**：标准 RAG 流程中的 Top-K 精排，搜索引擎结果优化。
*   **替代方案**：`gte-rerank-v2` 虽为经典强基线，但官方公告将于 2026年05月30日 下线，新项目不建议采用。

#### B. 多模态关联排序
*   **推荐模型**：`qwen3-vl-rerank`
*   **特点**：支持文本、图片、视频的混合模态排序，能理解图文之间的细粒度关联。
*   **适用场景**：多模态搜索结果的精排，例如用户搜索“红色跑车”，需对包含图片和描述的结果进行综合相关性打分。

---

## 4. 技术选型决策指南

开发者在选择 Embedding 与 Rerank 组合时，应遵循以下逻辑：

1.  **确定模态需求**：
    *   纯文本 → 选择 Text Embedding + Text Rerank。
    *   含图像/视频 → 选择 Multimodal Embedding + Multimodal Rerank。

2.  **评估成本 vs. 精度**：
    *   **高精度优先**：`qwen3.7-text-embedding` + `qwen3.7-text-rerank`。这是目前的旗舰组合，效果最佳，但成本较高。
    *   **性价比优先**：`qwen3.7-text-embedding-flash` + `qwen3.7-text-rerank`。利用 Flash 版本低成本完成召回，再用 Rerank 保证最终精度。
    *   **极致低成本**：`text-embedding-v4` + `gte-rerank-v2`（仅限存量维护，新项目慎用）。

3.  **考虑延迟与并发**：
    *   **实时交互**：务必使用同步接口。注意 `qwen3.7-text-embedding` 在北京地域 RPM 高达 24,000，适合高并发；而异步接口（`text-embedding-async-*`）RPM 极低（60），严禁用于在线服务。
    *   **离线处理**：使用 Batch File 或异步接口，虽然排队时间长，但单价更低且不受实时限流影响。

4.  **关键参数调优**：
    *   **Embedding**：设置 `dimensions` 时需权衡存储成本。通常 1024 维是平衡点；若存储压力大，可降至 512 或 256 维，但需测试召回率损失。
    *   **Rerank**：使用 `instruct` 参数自定义排序策略。例如，若侧重语义相似而非问答匹配，可设置为 `"Retrieve semantically similar text."`。

## 5. 常见陷阱与注意事项

*   **向量空间隔离**：**严禁**混用不同版本模型生成的向量。例如，不能用 `text-embedding-v3` 生成的库向量去匹配 `qwen3.7-text-embedding` 生成的查询向量，这会导致检索完全失效。切换模型必须全量重建索引。
*   **Token 计算误区**：Rerank 的成本计算不仅看文档数量，更看总 Token 数。如果单个文档过长，即使只有 10 个文档也可能超出 32k 的限制。建议在送入 Rerank 前对长文档进行分块（Chunking）。
*   **网关兼容性**：在使用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)时，若指定 `encoding_format="base64"`，请注意路由到的网关类型。老网关可能强制返回 `float`，代码需做好解析兼容。
*   **视频处理成本**：多模态模型处理视频时，会将视频转为帧序列。未经优化的原始视频可能导致 Token 爆炸式增长，务必在预处理阶段进行关键帧提取。

## 被对比主题页

- [get started with models model list embedding reranking](../guides/get-started-with-models-model-list-embedding-reranking.md)
- [vector and sort](../api/vector-and-sort.md)



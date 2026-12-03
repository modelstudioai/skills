# 向量嵌入与重排序

向量嵌入（Embedding）是将文本、图像、视频等非结构化数据映射到稠密实数向量空间的过程，使语义相似的内容在向量空间中距离更近；重排序（Rerank）则是在初步检索结果基础上，利用更精细的交叉注意力模型对候选文档进行相关性精排，显著提升检索准确率。二者共同构成百炼平台语义检索与RAG系统的核心底层能力。

## 在百炼平台的不同场景中，这个概念如何使用

- **RAG知识检索**：用户提问时，平台首先调用文本或多模态嵌入模型（如 `qwen3.7-text-embedding` 或 `qwen3-vl-embedding`）将查询和知识库文档向量化，通过向量相似度（如余弦相似度）完成初筛；随后调用重排序模型（如 `qwen3.7-text-rerank` 或 `qwen3-vl-rerank`）对Top-K初筛结果进行精细化打分与重排，确保最相关结果排在前列。
- **跨模态搜索**：在图文混合检索场景中，`qwen3-vl-embedding` 可为文本+图像联合生成融合向量（`enable_fusion=true`），或分别输出独立向量；`qwen3-vl-rerank` 支持直接输入文本query与含图片/视频的documents列表，实现端到端跨模态相关性排序。
- **批量知识入库**：对千万级文档构建向量索引时，优先选用异步嵌入模型（如 `text-embedding-async-v2`），上传CSV/JSONL文件URL，单次处理最多10万行，大幅降低开发运维成本。
- **低延迟应用优化**：在客服对话等实时性要求高的场景，可选用轻量嵌入模型（如 `qwen3.7-text-embedding-flash`）加速初检，再用 `qwen3-rerank` 对少量候选（如 top 50）做快速重排，兼顾性能与精度。

## 关键参数和配置

| 参数 | 适用模型 | 说明 | 推荐值 |
|------|----------|------|--------|
| `dimensions` | `qwen3.7-text-embedding`, `text-embedding-v4` | 指定向量维度，影响精度与存储开销 | `1024`（默认），长上下文场景可选 `2048`；轻量部署可选 `64` |
| `encoding_format` | 文本嵌入同步接口 | 返回格式：`float`（默认，兼容性最好）或 `base64`（节省带宽） | 生产环境建议固定为 `float`，避免老网关降级导致行为不一致 |
| `enable_fusion` | `qwen3-vl-embedding` | 是否将多模态输入压缩为单个融合向量 | `true`（跨模态检索）、`false`（需分别计算各模态相似度） |
| `instruct` | 所有 Rerank 模型（`qwen3.7-text-rerank` 等） | 显式声明任务意图，直接影响排序逻辑 | `"Given a user question, rank documents by answer relevance."`（通用问答）；`"Retrieve semantically similar text."`（语义去重） |
| `top_n` | 所有 Rerank 模型 | 控制返回结果数量，避免冗余传输 | 初筛后通常设为 `10`–`50`；`qwen3.7-text-rerank` 最高支持 `500` |

> ⚠️ 注意：`gte-rerank-v2` 已进入下线倒计时（2026年05月30日停服），新项目请统一迁移至 `qwen3-rerank`（均衡型）或 `qwen3.7-text-rerank`（高精度型）。

## 面向开发者，简洁实用

- **接口统一性**：嵌入与重排序均提供 [OpenAI 兼容接口](openai-compatibility.md)（`/compatible-mode/v1/embeddings` / `/compatible-mode/v1/rerank`）和 DashScope 原生接口，SDK 调用方式一致，便于快速集成。
- **输入灵活**：文本嵌入支持字符串、字符串数组、文件URL；多模态嵌入与重排序支持 `{"text": "...", "image": "https://..."}` 等混合结构体；视频重排序支持 `fps` 参数控制抽帧密度。
- **生产就绪提示**：
  - 异步嵌入任务结果保留仅 **24 小时**，请及时拉取并持久化；
  - 多模态输入的图片/视频 URL 必须为公网可访问地址，且临时OSS URL有效期为 **48 小时**；
  - 北京、新加坡等地域的模型调用需匹配对应 Endpoint（如 `cn-beijing.maas.aliyuncs.com`），API Key 不互通；
  - 高并发场景下，重排序建议限制 `top_n ≤ 100`，避免服务端超时；嵌入批量请求建议单次 ≤ 1000 条以保障稳定性。

## 关联主题页

- [vector and sort](../api/vector-and-sort.md)
- [application use cases](../guides/application-use-cases.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [more about models](../api/more-about-models.md)



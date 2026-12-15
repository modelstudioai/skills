# model experience embedding rerank model

百炼平台提供丰富的向量（Embedding）与重排序（Rerank）模型，支持文本、多模态数据的向量化及检索结果精排。这些模型适用于语义搜索、RAG 构建、跨模态匹配等场景，开发者可根据精度、成本及模态需求选择合适的模型组合。

## 支持的模型与功能

### 文本 Embedding
针对纯文本搜索、聚类或 RAG 场景，推荐使用 `text-embedding-v4` 或最新的 `qwen3.7-text-embedding` 系列。若需迁移旧索引，`text-embedding-v3` 保持维度兼容。

*   **维度选择策略**：
    *   **大规模/存储受限**：256 或 512 维。
    *   **通用场景**：1024 维（默认，平衡效果与性能）。
    *   **高精度要求**：1536 或 2048 维。
*   **主要模型参数对比**：
    | 模型 ID | 类型 | 向量维度范围 | 最大 Token 数 | 适用场景 |
    | :--- | :--- | :--- | :--- | :--- |
    | `qwen3.7-text-embedding` | 文本 | 256~2560 (默认1024) | 131,072 | 高性能文本搜索、RAG |
    | `qwen3.7-text-embedding-flash` | 文本 | 256~1024 (默认1024) | 131,072 | 注重成本与吞吐量的场景 |
    | `text-embedding-v4` | 文本 | 64~2048 (默认1024) | 8,192 | 通用文本搜索、RAG |
    | `text-embedding-v3` | 文本 | 512~1024 (默认1024) | 8,192 | v3 索引迁移 |

详细模型列表及闭源模型迁移对照表请参考 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)。

### 多模态 Embedding
支持文本、图片、视频的向量化，分为“融合向量”和“独立向量”两种模式。

*   **融合向量**：将图文视频融合为单一向量，适用于图文混合检索。推荐 `qwen3-vl-embedding`（支持融合+独立）、`qwen2.5-vl-embedding`（仅融合）。
*   **独立向量**：为每种模态生成独立向量，适用于跨模态搜索（如文搜图）。推荐 `tongyi-embedding-vision-plus` 系列。
*   **注意**：如果只有纯文本数据，建议使用文本 Embedding 模型，速度更快且成本更低。

调用方式及代码示例详见 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md)。

### 重排序 (Rerank)
用于在 Embedding 检索后对 Top-N 结果进行精排，通过交叉注意力机制提升相关性。

*   **纯文本重排序**：推荐 `qwen3-rerank`（支持 100+ 语言，最多 500 文档）或 `qwen3.7-text-rerank`（支持 201 种语种，单条最大 30k Token）。
*   **多模态重排序**：使用 `qwen3-vl-rerank`，支持文本、图片和视频的混合排序。

> **注意**：根据最新文档信息，`gte-rerank` 模型将于 2026年05月30日下线，建议新项目直接使用 `qwen3-rerank` 替代。此外，部分文档中提到的 `gte-rerank-v2` 仍在列表中，但官方推荐趋势明显指向 Qwen 系列。

## 关键参数说明

### Embedding 参数
*   **model**: 指定模型 ID，如 `qwen3.7-text-embedding`。
*   **input**: 待向量化的文本或内容对象。
*   **dimension**: 可选，指定输出向量维度。不同模型支持的范围不同，例如 `qwen3-vl-embedding` 支持 256~2560。
*   **enable_fusion**: 仅在 `qwen3-vl-embedding` 等特定模型中使用，设为 `true` 时返回融合向量。对于 `tongyi-embedding-vision-plus-2026-03-06`，通过将多模态内容放在同一对象中实现融合，无需此参数。

### Rerank 参数
*   **query**: 查询语句或对象（多模态时包含 text/image/video）。
*   **documents**: 候选文档列表。
*   **top_n**: 返回排名最高的 N 个结果。若未设置，返回所有排序后的文档。
*   **instruct**: 引导排序策略的英文指令。
    *   默认（问答检索）：`"Given a web search query, retrieve relevant passages that answer the query."`
    *   语义相似度：`"Retrieve semantically similar text."`
*   **return_documents**: 是否在响应中返回原始文档内容。

## 使用方式

### 1. OpenAI 兼容接口
适用于标准文本 Embedding 和部分文本 Rerank 场景。

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

# 文本 Embedding 示例
completion = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="衣服的质量杠杠的"
)
print(completion.data[0].embedding)
```

> **注意**：多模态 Embedding（融合/独立向量）和多模态 Rerank **不支持** [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，必须使用 DashScope SDK 或原生 API。

### 2. DashScope SDK / API
适用于所有模型，特别是多模态场景。

```python
import dashscope
import os

dashscope.api_key = os.getenv("DASHSCOPE_API_KEY")

# 多模态融合向量示例 (qwen3-vl-embedding)
resp = dashscope.MultiModalEmbedding.call(
    model="qwen3-vl-embedding",
    input=[{"text": "测试文本"}, {"image": "http://..."}],
    enable_fusion=True
)

# 文本重排序示例
rerank_resp = dashscope.TextReRank.call(
    model="qwen3-rerank",
    query="什么是重排序模型",
    documents=["文档1...", "文档2..."],
    top_n=2
)
```

更多代码细节请查阅 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) 和 [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md)。

## 限制与注意事项

1.  **Token 限制**：
    *   **Embedding**：不同模型最大输入 Token 数差异巨大（从 1,024 到 131,072 不等），超出限制会报错。
    *   **Rerank**：单次请求总 Token 数有上限（如 120,000），计算公式为 `查询 Token x 文档数量 + 所有文档 Token 总数`。单条文档超过最大 Token 限制（如 4,000 或 30,000）时，API 返回 HTTP 400 错误，不会截断。
2.  **地域配置**：调用时需确保 `base_url` 或 `region` 与你的 Workspace 所在地域一致（如北京 `cn-beijing` 或新加坡 `ap-southeast-1`）。
3.  **多模态接口限制**：
    *   `qwen3-vl-embedding` 的融合向量功能暂不支持 Java DashScope SDK，仅支持 Python SDK 或 HTTP API。
    *   `qwen3-vl-rerank` 不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。
4.  **最佳实践**：Rerank 最能发挥价值的场景是初始检索返回 20-100+ 个相关度参差不齐的结果时。如果初始检索已非常精准，Rerank 带来的增益有限且增加延迟。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)



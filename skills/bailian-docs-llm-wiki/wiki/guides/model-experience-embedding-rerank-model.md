# model experience embedding rerank model

百炼平台提供丰富的向量（Embedding）与重排序（Rerank）模型，支持文本、多模态数据的向量化及检索结果精排。开发者可根据场景选择 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 进行调用，以优化语义搜索、RAG 检索及跨模态匹配的效果。

## 支持的模型与功能

### 文本 Embedding
适用于纯文本搜索、RAG 和聚类场景。推荐优先使用 `text-embedding-v4` 或最新的 `qwen3.7-text-embedding`。若需迁移已有的 v3 索引，可使用 `text-embedding-v3` 以保持维度兼容。

*   **维度选择建议**：
    *   大规模搜索且存储空间有限：256 或 512 维。
    *   通用场景：1024 维（默认，平衡效果）。
    *   高精度要求：1536 或 2048 维。

### 多模态 Embedding
支持文本、图片、视频的向量化，分为“融合向量”和“独立向量”两种模式：
*   **融合向量**：将不同模态内容融合为一个向量，适用于图文混合检索。推荐使用 `qwen3-vl-embedding` 或 `tongyi-embedding-vision-plus-2026-03-06`。
*   **独立向量**：为每种模态分别生成向量，适用于跨模态搜索（如文搜图）。推荐使用 `tongyi-embedding-vision-plus`。

> **注意**：根据 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) 文档，`qwen2.5-vl-embedding` 仅支持融合向量；而 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) 指出 `tongyi-embedding-vision-plus-2026-03-06` 同时支持融合与独立向量，具体能力请以最新 API 参考为准。

### 重排序 (Rerank)
用于提升 RAG 精度，在 Embedding 检索后对 Top-N 结果进行交叉注意力打分。
*   **纯文本重排序**：推荐 `qwen3-rerank`（支持 100+ 语言，最多 500 个文档）或 `qwen3.7-text-rerank`。
*   **多模态重排序**：使用 `qwen3-vl-rerank`，支持文本、图片和视频混合排序。

> **注意**：[重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) 文档明确指出 `gte-rerank` 模型将于 2026 年 05 月 30 日下线，请尽早迁移至 `qwen3-rerank`。

## 关键参数说明

| 参数 | 适用模型/场景 | 说明 |
| :--- | :--- | :--- |
| `model` | 所有 | 指定模型 ID，如 `text-embedding-v4`, `qwen3-rerank`。 |
| `input` / `documents` | Embedding / Rerank | Embedding 传入待处理文本或媒体 URL；Rerank 传入查询词 (`query`) 和候选文档列表 (`documents`)。 |
| `dimension` | Embedding | 指定输出向量维度。不同模型支持范围不同（如 `qwen3-vl-embedding` 支持 256~2560）。 |
| `enable_fusion` | 部分多模态 Embedding | `qwen3-vl-embedding` 等模型通过此 bool 字段控制是否返回融合向量。 |
| `top_n` | Rerank | 返回相关性最高的前 N 个结果。未设置时返回所有排序后的文档。 |
| `instruct` | Rerank | 英文指令，引导排序策略。例如 `"Retrieve semantically similar text."` 侧重语义等价，默认侧重问答检索。 |
| `return_documents` | Rerank | DashScope SDK/API 中设置为 `true` 可返回原始文档内容。 |

## 使用方式

### 1. 文本 Embedding 调用示例
支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)和 DashScope SDK。以下展示 OpenAI 兼容 Python 调用：

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

completion = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="衣服的质量杠杠的"
)
print(completion.model_dump_json())
```

### 2. 多模态 Embedding 调用示例
多模态独立向量或融合向量通常需通过 DashScope SDK 或原生 API 调用，**不支持** [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。

```python
import dashscope
import os

client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# 生成融合向量示例
resp = client.multimodal.embeddings.create(
    model="qwen3-vl-embedding",
    input=[{"text": "测试文本"}, {"image": "http://example.com/img.png"}],
    enable_fusion=True,
    dimension=1024
)
```

### 3. 重排序调用示例
支持 OpenAI 兼容接口（仅限文本重排序）和 DashScope SDK。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-api/v1",
)

results = client.post(
    "/reranks",
    body={
        "model": "qwen3-rerank",
        "query": "什么是重排序模型",
        "documents": ["文档A", "文档B"],
        "top_n": 2
    },
    cast_to=object
)
```

## 限制与注意事项

1.  **接口兼容性差异**：
    *   **OpenAI 兼容接口**：仅支持文本 Embedding 和文本 Rerank。多模态 Embedding（独立/融合）和多模态 Rerank **必须**使用 DashScope SDK 或原生 API。
    *   **控制台限制**：多模态向量化功能暂不支持在控制台直接使用，需通过代码调用。

2.  **Token 与长度限制**：
    *   **Embedding**：不同模型最大 Token 数差异巨大。例如 `qwen3.7-text-embedding` 支持 131,072 tokens，而 `text-embedding-v4` 仅支持 8,192 tokens。多模态模型如 `tongyi-embedding-vision-plus` 单条输入限制较低（约 1,024 tokens）。
    *   **Rerank**：单条查询或文档超过最大 Token 限制时，API 直接返回 HTTP 400 错误，**不会截断**。单次请求总 Token 数也有上限（如 `qwen3-rerank` 建议不超过 120,000）。

3.  **性能与成本权衡**：
    *   对于纯文本数据，建议使用 `text-embedding-v4` 或 `qwen3.7-text-embedding-flash`，相比多模态模型速度更快、成本更低。
    *   Rerank 最能发挥价值的场景是初始检索返回 20-100+ 个相关度参差不齐的结果时。如果检索结果已高度精确，Rerank 带来的增益有限且增加延迟。

4.  **地域配置**：
    *   调用时需确保 `base_url` 或 `region` 参数与实际开通的地域一致（如北京 `cn-beijing` 或新加坡 `ap-southeast-1`），各地域 API Key 不互通。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)



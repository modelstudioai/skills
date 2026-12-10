# model experience embedding rerank model

百炼平台提供文本 Embedding、多模态 Embedding 和重排序（Rerank）三类模型，覆盖语义搜索、RAG 检索、跨模态匹配等场景。开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK/API 调用这些模型，将非结构化数据转换为向量或对检索结果进行精排。本文汇总模型选型、关键参数、调用方式及限制事项。

## 支持的模型与功能

### 文本 Embedding

适用于纯文本搜索、RAG 和聚类场景。详细模型列表参见[向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)。

| 模型 ID | 向量维度 | 最大 Token 数 | 说明 |
| --- | --- | --- | --- |
| `qwen3.7-text-embedding` | 256~2560（默认 1024） | 131,072 | 推荐首选，长文本支持 |
| `qwen3.7-text-embedding-flash` | 256~1024（默认 1024） | 131,072 | 注重成本与吞吐 |
| `text-embedding-v4` | 64~2048（默认 1024） | 8,192 | 通用场景 |
| `text-embedding-v3` | 512~1024（默认 1024） | 8,192 | 已有 v3 索引迁移用 |

**维度选择建议：**
- 大规模搜索且存储有限：256 或 512 维
- 通用场景：1024 维（默认，效果平衡）
- 高精度检索：1536 或 2048 维

### 多模态 Embedding

用于跨模态检索（文搜图、图搜图、文搜视频）。根据需求选择融合向量或独立向量模式：

| 模型 ID | 向量维度 | 最大 Token 数 | 向量模式 |
| --- | --- | --- | --- |
| `qwen3-vl-embedding` | 256~2560（默认 2560） | 32,000 | 融合 + 独立 |
| `qwen2.5-vl-embedding` | 512~2048（默认 1024） | 32,000 | 仅融合 |
| `tongyi-embedding-vision-plus-2026-03-06` | 64~1152（默认 1152） | 1,024 | 融合 + 独立 |
| `tongyi-embedding-vision-flash-2026-03-06` | 64~768（默认 768） | 1,024 | 融合 + 独立 |
| `tongyi-embedding-vision-plus` | 64~1152（默认 1152） | 1,024 | 仅独立 |
| `tongyi-embedding-vision-flash` | 64~768（默认 768） | 1,024 | 仅独立 |

- **融合向量**：将文本和图片融合为一个向量，适用于图文混合检索。
- **独立向量**：为每种模态分别生成向量，适用于跨模态搜索（文搜图、图搜图）。

> **注意**：如果只有纯文本数据，建议使用 `text-embedding-v4` 或 `qwen3.7-text-embedding`，速度更快、成本更低。多模态 Embedding 仅在需要跨模态检索时使用。

### 重排序（Rerank）

在 Embedding 检索之后对 Top-N 候选结果进行精排，通过交叉注意力机制提升排序质量。典型 RAG 流程：Embedding 检索 50–100 个候选 → Rerank 筛选 Top 5–10 → 传入 LLM。详见[重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md)。

| 模型 ID | 最大文档数 | 单条最大 Token | 单次请求最大 Token | 适用场景 |
| --- | --- | --- | --- | --- |
| `qwen3.7-text-rerank` | 500 | 30,000 | 120,000（建议） | 文本搜索、RAG |
| `qwen3-vl-rerank` | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 多模态混合排序 |
| `qwen3-rerank` | 500 | 4,000 | 120,000 | 文本搜索、RAG |
| `gte-rerank-v2` | 500 | 4,000 | 30,000 | 文本语义检索 |

> **注意**：`gte-rerank` 系列模型将于 2026 年 5 月 30 日下线，推荐迁移至 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

## 关键参数

### Embedding 参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，如 `qwen3.7-text-embedding` |
| `input` | 待向量化的文本或多模态内容 |
| `dimension` | 输出向量维度，需在模型支持范围内 |
| `enable_fusion` | 仅 `qwen3-vl-embedding` 使用，设为 `true` 时返回融合向量 |

对于 `tongyi-embedding-vision-plus-2026-03-06` 等带日期后缀的模型，融合向量通过将 text、image、video 放在同一个 content 对象中实现，无需 `enable_fusion` 参数。

### Rerank 参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，如 `qwen3-rerank` |
| `query` | 查询文本（多模态时为对象，如 `{"text": "..."}`) |
| `documents` | 候选文档列表 |
| `top_n` | 返回排名前 N 的结果；未设置则返回全部 |
| `return_documents` | 是否在响应中返回原始文档内容 |
| `instruct` | 排序策略指令（英文），影响排序行为 |
| `fps` | 仅多模态重排序，视频抽帧率 |

**`instruct` 常用策略：**
- 问答检索（默认）：`"Given a web search query, retrieve relevant passages that answer the query."`
- 语义相似度：`"Retrieve semantically similar text."` — 适合 FAQ 匹配场景

## 使用方式

### 前置准备

1. 获取并配置 API Key 到环境变量 `DASHSCOPE_API_KEY`
2. 安装 OpenAI SDK 或 DashScope SDK（按需选择）

### 文本 Embedding 调用

支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)和 DashScope SDK，详见[向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md)。

**OpenAI 兼容（Python）：**

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="待向量化的文本"
)
```

**DashScope SDK（Python）：**

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="待向量化的文本",
)
```

### 多模态 Embedding 调用

> **注意**：多模态独立向量仅支持 DashScope SDK/API，不支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)。多模态融合向量仅支持 Python DashScope SDK/API，暂不支持 Java DashScope SDK。

**独立向量示例：**

```python
resp = client.multimodal.embeddings.create(
    model="tongyi-embedding-vision-plus",
    input=[{"image": "https://example.com/image.png"}]
)
```

**融合向量示例（qwen3-vl-embedding）：**

```python
resp = client.multimodal.embeddings.create(
    model="qwen3-vl-embedding",
    input=[{"text": "描述文本"}, {"image": "https://..."}, {"video": "https://..."}],
    enable_fusion=True,
    dimension=1024
)
```

### 文本重排序调用

支持 OpenAI 兼容接口（路径 `/reranks`）和 DashScope SDK。

**OpenAI 兼容（curl）：**

```bash
curl -X POST \
  'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/reranks' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-rerank",
    "query": "查询文本",
    "documents": ["文档1", "文档2", "文档3"],
    "top_n": 2
  }'
```

**DashScope SDK（Python）：**

```python
resp = client.rerank.create(
    model="qwen3-rerank",
    query="查询文本",
    documents=["文档1", "文档2", "文档3"],
    top_n=2,
    return_documents=True
)
```

### 多模态重排序调用

仅支持 DashScope SDK/API，不支持 OpenAI 兼容接口。

```python
resp = client.rerank.create(
    model="qwen3-vl-rerank",
    query={"text": "查询文本"},
    documents=[
        {"text": "文本文档"},
        {"image": "https://example.com/img.jpg"},
        {"video": "https://example.com/video.mp4"}
    ],
    top_n=2,
    return_documents=True
)
```

## 限制和注意事项

1. **Token 超限不截断**：单条输入超过模型最大 Token 数时，API 返回 HTTP 400 错误，不会自动截断。
2. **Rerank 总 Token 计算**：`查询 Token × 文档数量 + 所有文档 Token 总数` 不得超过单次请求上限。
3. **接口兼容性差异**：
   - 文本 Embedding / 文本 Rerank → OpenAI 兼容 + DashScope 均可
   - 多模态独立向量 → 仅 DashScope SDK/API
   - 多模态融合向量 → 仅 Python DashScope SDK/API（Java 需走 HTTP）
   - 多模态重排序 → 仅 DashScope SDK/API
4. **地域配置**：北京地域 base URL 为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/...`，新加坡地域需替换为对应 endpoint，各地域 API Key 不互通。
5. **模型下线计划**：`gte-rerank` 将于 2026-05-30 下线，存量业务应尽早迁移至 `qwen3-rerank`。
6. **纯文本优先用文本模型**：多模态 Embedding 处理纯文本时速度较慢、成本较高，无跨模态需求时应选用文本 Embedding 模型。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)



# model experience embedding rerank model

百炼平台提供文本 Embedding、多模态 Embedding 和重排序（Rerank）三类模型，覆盖语义搜索、RAG 检索、跨模态匹配等场景。Embedding 模型将文本/图像/视频转换为数值向量用于召回，Rerank 模型对召回结果进行精排以提升最终精度。典型 RAG 流程为：Embedding 检索 50–100 个候选 → Rerank 筛选 Top 5–10 → 送入大语言模型生成回答。

## 支持的模型

### 文本 Embedding

| 模型 ID | 向量维度 | 最大 Token 数 | 适用场景 |
|---|---|---|---|
| `qwen3.7-text-embedding` | 256–2560（默认 1024） | 131,072 | 文本搜索、RAG、聚类 |
| `qwen3.7-text-embedding-flash` | 256–1024（默认 1024） | 131,072 | 注重成本与吞吐 |
| `text-embedding-v4` | 64–2048（默认 1024） | 8,192 | 通用文本搜索、RAG |
| `text-embedding-v3` | 512–1024（默认 1024） | 8,192 | 已有 v3 索引迁移 |

**维度选择建议**（参见 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)）：
- 大规模搜索且存储有限：256 或 512 维
- 通用场景：1024 维（默认，效果与成本平衡）
- 高精度检索：1536 或 2048 维

### 多模态 Embedding

| 模型 ID | 向量维度 | 最大 Token 数 | 向量类型 |
|---|---|---|---|
| `qwen3-vl-embedding` | 256–2560（默认 2560） | 32,000 | 融合 + 独立 |
| `qwen2.5-vl-embedding` | 512–2048（默认 1024） | 32,000 | 仅融合 |
| `tongyi-embedding-vision-plus-2026-03-06` | 64–1152（默认 1152） | 1,024 | 融合 + 独立 |
| `tongyi-embedding-vision-flash-2026-03-06` | 64–768（默认 768） | 1,024 | 融合 + 独立 |
| `tongyi-embedding-vision-plus` | 64–1152（默认 1152） | 1,024 | 仅独立 |
| `tongyi-embedding-vision-flash` | 64–768（默认 768） | 1,024 | 仅独立 |

- **融合向量**：将多种模态内容融合为一个向量，适用于图文混合检索。
- **独立向量**：为每种模态分别生成向量，适用于跨模态搜索（文搜图、图搜图）。

> **注意**：纯文本数据建议使用 `text-embedding-v4` 或 `qwen3.7-text-embedding`，速度更快、成本更低。多模态 Embedding 仅在需要跨模态检索时使用。

### 重排序（Rerank）

| 模型 ID | 最大文档数 | 单条最大 Token | 单次请求最大 Token | 支持语言 |
|---|---|---|---|---|
| `qwen3.7-text-rerank` | 500 | 30,000 | 120,000（建议） | 201 种 |
| `qwen3-vl-rerank` | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 33 种 |
| `qwen3-rerank` | 500 | 4,000 | 120,000 | 100+ 种 |
| `gte-rerank-v2` | 500 | 4,000 | 30,000 | 50+ 种 |

> **注意**：`gte-rerank` 系列模型将于 2026 年 5 月 30 日下线，推荐迁移至 `qwen3-rerank`。详见[官网公告](https://www.aliyun.com/notice/118217)。

## 关键参数

### Embedding 参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID |
| `input` | 待向量化的文本或多模态内容 |
| `dimension` | 输出向量维度（各模型支持范围不同） |
| `enable_fusion` | 仅 `qwen3-vl-embedding` 使用，设为 `true` 时返回融合向量 |

`tongyi-embedding-vision-plus-2026-03-06` 的融合方式不同：将 text/image/video 放在同一个 content 对象中即可自动融合，无需 `enable_fusion` 参数。

### Rerank 参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID |
| `query` | 查询文本（多模态时为对象，如 `{"text": "..."}` 或 `{"image": "url"}` ） |
| `documents` | 候选文档列表 |
| `top_n` | 返回排名前 N 的结果；未设置则返回全部 |
| `return_documents` | 是否在响应中包含原始文档内容 |
| `instruct` | 排序策略指令（英文），影响排序行为 |
| `fps` | 仅 `qwen3-vl-rerank`，视频抽帧率 |

**instruct 策略示例**（参见 [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md)）：
- 问答检索（默认）：`"Given a web search query, retrieve relevant passages that answer the query."`
- 语义相似度：`"Retrieve semantically similar text."` — 适合 FAQ 匹配场景

## 使用方式

### 前置准备

1. 获取并配置 API Key 到环境变量 `DASHSCOPE_API_KEY`
2. 安装 OpenAI SDK 或 DashScope SDK（按需选择）

### 文本 Embedding 调用

支持 **[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)** 和 **DashScope SDK/API** 两种方式。详细代码示例参见 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md)。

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

### 多模态 Embedding 调用

> **注意**：多模态独立向量仅支持 DashScope SDK/API，不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。多模态融合向量仅支持 Python DashScope SDK/API，暂不支持 Java DashScope SDK。

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# 独立向量
resp = client.multimodal.embeddings.create(
    model="tongyi-embedding-vision-plus",
    input=[{"image": "https://example.com/image.png"}]
)

# 融合向量（qwen3-vl-embedding）
resp = client.multimodal.embeddings.create(
    model="qwen3-vl-embedding",
    input=[{"text": "描述"}, {"image": "https://example.com/image.png"}],
    enable_fusion=True
)
```

### Rerank 调用

文本重排序支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)和 DashScope；多模态重排序仅支持 DashScope。

```python
# OpenAI 兼容（文本重排序）
results = client.post("/reranks", body={
    "model": "qwen3-rerank",
    "query": "查询问题",
    "documents": ["文档1", "文档2", "文档3"],
    "top_n": 2
}, cast_to=object)
```

```python
# DashScope（多模态重排序）
resp = client.rerank.create(
    model="qwen3-vl-rerank",
    query={"text": "查询问题"},
    documents=[
        {"text": "文本文档"},
        {"image": "https://example.com/image.jpg"},
        {"video": "https://example.com/video.mp4"}
    ],
    top_n=2,
    return_documents=True
)
```

> **注意**：OpenAI 兼容接口的 Rerank 端点路径为 `/compatible-api/v1/reranks`，与 Embedding 的 `/compatible-mode/v1/embeddings` 路径前缀不同，使用时需注意区分。

## 限制和注意事项

1. **Token 超限不截断**：单条输入超过模型最大 Token 数时，API 返回 HTTP 400 错误，不会自动截断。
2. **Rerank 总 Token 计算**：`查询 Token × 文档数量 + 所有文档 Token 总数` 不得超过单次请求上限。
3. **多模态文档数限制因类型而异**：`qwen3-vl-rerank` 文本最多 100 条、图片最多 40 条、视频最多 4 条。
4. **地域差异**：北京和新加坡地域的 API Key 和 base_url 不同，不可混用。新加坡地域 URL 格式为 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/...`。
5. **从闭源模型迁移**：OpenAI `text-embedding-3-large` → `text-embedding-v4`；Cohere Rerank 3.5 → `qwen3-rerank`；多模态场景 → `qwen3-vl-embedding`。完整对照见 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)



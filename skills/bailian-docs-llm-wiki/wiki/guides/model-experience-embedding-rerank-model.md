# model experience embedding rerank model

百炼平台提供文本 Embedding、多模态 Embedding 和重排序（Rerank）三类模型，覆盖语义搜索、RAG 检索、跨模态匹配等场景。典型 RAG 流程为：先通过 Embedding 模型将文档向量化并检索候选结果，再通过 Rerank 模型对候选结果精排，最终将 Top-K 结果传入大语言模型生成回答。本文汇总模型选型、关键参数、调用方式及限制事项。

## 支持的模型与功能

### 文本 Embedding

适用于纯文本搜索、RAG 和聚类场景。详细用法参见 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md)。

| 模型 ID | 向量维度 | 最大 Token 数 | 说明 |
|---|---|---|---|
| `qwen3.7-text-embedding` | 256~2560（默认 1024） | 131,072 | 最新一代，长文本支持 |
| `qwen3.7-text-embedding-flash` | 256~1024（默认 1024） | 131,072 | 注重成本与吞吐 |
| `text-embedding-v4` | 64~2048（默认 1024） | 8,192 | 通用推荐 |
| `text-embedding-v3` | 512~1024（默认 1024） | 8,192 | 已有 v3 索引迁移兼容 |

**维度选择建议：**
- 大规模搜索且存储有限：256 或 512 维
- 通用场景：1024 维（默认，效果与效率平衡）
- 高精度检索：1536 或 2048 维

### 多模态 Embedding

适用于跨模态检索（文搜图、图搜图、文搜视频）。根据需求选择融合向量或独立向量模式，详见 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) 中的选型指南。

| 模型 ID | 向量维度 | 最大 Token 数 | 向量模式 |
|---|---|---|---|
| `qwen3-vl-embedding` | 256~2560（默认 2560） | 32,000 | 融合 + 独立 |
| `qwen2.5-vl-embedding` | 512~2048（默认 1024） | 32,000 | 仅融合 |
| `tongyi-embedding-vision-plus-2026-03-06` | 64~1152（默认 1152） | 1,024 | 融合 + 独立 |
| `tongyi-embedding-vision-flash-2026-03-06` | 64~768（默认 768） | 1,024 | 融合 + 独立 |
| `tongyi-embedding-vision-plus` | 64~1152（默认 1152） | 1,024 | 仅独立 |
| `tongyi-embedding-vision-flash` | 64~768（默认 768） | 1,024 | 仅独立 |

- **融合向量**：将多种模态内容融合为一个向量，适用于图文混合检索。
- **独立向量**：为每种模态分别生成向量，适用于跨模态搜索（文搜图、图搜图）。

> **注意**：如果只有纯文本数据，建议使用 `text-embedding-v4` 或 `qwen3.7-text-embedding`，速度更快、成本更低、维度选择更多。多模态 Embedding 仅在需要跨模态检索时使用。

### 重排序（Rerank）

用于提升 RAG 精度：在 Embedding 检索之后对 Top-N 候选结果进行交叉注意力重排序。详细调用方式参见 [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md)。

| 模型 ID | 最大文档数 | 单条最大 Token | 单次请求最大 Token | 适用场景 |
|---|---|---|---|---|
| `qwen3.7-text-rerank` | 500 | 30,000 | 120,000（建议） | 文本重排序，201 种语言 |
| `qwen3-vl-rerank` | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 多模态混合重排序 |
| `qwen3-rerank` | 500 | 4,000 | 120,000 | 文本重排序，100+ 语言 |
| `gte-rerank-v2` | 500 | 4,000 | 30,000 | 文本重排序，50+ 语言 |

> **注意**：`gte-rerank` 系列模型将于 2026 年 05 月 30 日下线，推荐迁移至 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

## 关键参数

### Embedding 参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID，如 `qwen3.7-text-embedding` |
| `input` | 待向量化的文本或多模态内容 |
| `dimension` | 输出向量维度（可选），不同模型支持范围不同 |
| `enable_fusion` | 仅 `qwen3-vl-embedding` 使用，设为 `true` 时返回融合向量 |

对于 `tongyi-embedding-vision-plus-2026-03-06` 等新版本模型，融合向量通过将 text、image、video 放在同一个 content 对象中实现，无需 `enable_fusion` 参数。

### Rerank 参数

| 参数 | 说明 |
|---|---|
| `model` | 模型 ID，如 `qwen3-rerank` |
| `query` | 查询文本（多模态时为对象，如 `{"text": "..."}` 或 `{"image": "url"}` ） |
| `documents` | 候选文档列表（字符串数组或多模态对象数组） |
| `top_n` | 返回排名前 N 的结果；未设置则返回全部排序结果 |
| `return_documents` | 是否在响应中返回原始文档内容 |
| `instruct` | 排序策略指令（英文），影响排序行为 |
| `fps` | 仅 `qwen3-vl-rerank`，视频抽帧率 |

**`instruct` 常用策略：**
- 问答检索（默认）：`"Given a web search query, retrieve relevant passages that answer the query."` — 侧重寻找答案
- 语义相似度：`"Retrieve semantically similar text."` — 侧重语义等价，适合 FAQ 匹配

## 使用方式

### 前提条件

1. 获取并配置 API Key 到环境变量 `DASHSCOPE_API_KEY`
2. 如使用 SDK，安装 OpenAI SDK 或 DashScope SDK

### Embedding 调用示例

**[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（文本）：**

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
print(resp.model_dump_json())
```

**DashScope SDK（多模态融合向量）：**

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

resp = client.multimodal.embeddings.create(
    model="qwen3-vl-embedding",
    input=[{"text": "描述文本"}, {"image": "https://example.com/image.png"}],
    enable_fusion=True,
    dimension=1024
)
```

### Rerank 调用示例

**[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（文本重排序）：**

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-api/v1",
)

results = client.post("/reranks", body={
    "model": "qwen3-rerank",
    "query": "什么是重排序模型",
    "documents": ["文档1内容", "文档2内容", "文档3内容"],
    "top_n": 2
}, cast_to=object)
```

**DashScope SDK（多模态重排序）：**

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

resp = client.rerank.create(
    model="qwen3-vl-rerank",
    query={"text": "查询文本"},
    documents=[
        {"text": "文本文档"},
        {"image": "https://example.com/image.jpg"},
        {"video": "https://example.com/video.mp4"}
    ],
    top_n=2,
    return_documents=True
)
```

## 限制和注意事项

### 接口兼容性

| 功能 | [OpenAI 兼容接口](../concepts/openai-compatible-interface.md) | DashScope SDK/API |
|---|---|---|
| 文本 Embedding | ✅ | ✅ |
| 多模态独立向量 | ❌ | ✅ |
| 多模态融合向量 | ❌ | ✅（Python SDK / HTTP） |
| 文本 Rerank | ✅ | ✅ |
| 多模态 Rerank | ❌ | ✅ |

> **注意**：多模态融合向量暂不支持 Java DashScope SDK 调用，需使用 Python SDK 或 HTTP API。多模态独立向量支持 Java SDK。

### Token 与文档数限制

- **单条超限不截断**：单条查询或文档超过模型的最大 Token 数时，API 返回 HTTP 400 错误，不会自动截断。
- **单次请求 Token 计算**：Rerank 的总 Token = `查询 Token × 文档数量 + 所有文档 Token 总和`，不能超过单次请求上限。
- **多模态 Rerank 文档数按类型区分**：`qwen3-vl-rerank` 最多支持文本 100 条、图片 40 张、视频 4 个。

### 从闭源模型迁移

如果你正在使用 OpenAI、Cohere 或 Voyage 的模型，可参考以下对位关系（详见 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)）：

| 场景 | 闭源模型代表 | 百炼推荐 |
|---|---|---|
| 文本 Embedding | OpenAI text-embedding-3-large、Voyage-3-large | `text-embedding-v4` / `qwen3.7-text-embedding` |
| 多模态 Embedding | Cohere embed-v4、Voyage multimodal | `qwen3-vl-embedding` |
| 重排序 | Cohere Rerank 3.5、Voyage rerank-2.5 | `qwen3-rerank` / `qwen3.7-text-rerank` |

### 最佳实践

- **RAG 流程推荐**：Embedding 检索 50~100 个候选 → Rerank 筛选 Top 5~10 → 传入 LLM。当初始检索返回 20~100+ 个相关度参差不齐的结果时，Rerank 精度提升最显著。
- **地域配置**：调用时需将 `{WorkspaceId}` 替换为实际业务空间 ID，不同地域的 `region` 和 URL 不同（如北京 `cn-beijing`、新加坡 `ap-southeast-1`）。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)
- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)



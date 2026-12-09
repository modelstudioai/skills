# model experience embedding rerank model

百炼平台提供文本 Embedding、多模态 Embedding 和重排序（Rerank）三类模型，覆盖语义搜索、RAG 检索、跨模态匹配等场景。开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK/API 调用这些模型，将非结构化数据转换为向量或对检索结果进行精排。本文汇总模型选型、关键参数、调用方式及限制事项。

## 支持的模型与功能

### 文本 Embedding

适用于纯文本搜索、RAG 和聚类场景。详细模型列表参见[向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)。

| 模型 ID | 向量维度 | 最大 Token 数 | 说明 |
| --- | --- | --- | --- |
| `qwen3.7-text-embedding` | 256~2560（默认 1024） | 131,072 | 旗舰文本 Embedding |
| `qwen3.7-text-embedding-flash` | 256~1024（默认 1024） | 131,072 | 注重成本与吞吐 |
| `text-embedding-v4` | 64~2048（默认 1024） | 8,192 | 通用推荐 |
| `text-embedding-v3` | 512~1024（默认 1024） | 8,192 | 已有 v3 索引迁移 |

**维度选择建议：**
- 大规模搜索且存储有限：256 或 512 维
- 通用场景：1024 维（默认值）
- 高精度检索：1536 或 2048 维

### 多模态 Embedding

支持文本、图片、视频的向量化，分为融合向量和独立向量两种模式：

- **融合向量**：将多种模态内容融合为一个向量，适用于图文混合检索。推荐 `qwen3-vl-embedding`（同时支持融合+独立）、`qwen2.5-vl-embedding`（仅融合）。
- **独立向量**：为每种模态分别生成向量，适用于跨模态搜索（文搜图、图搜图）。推荐 `tongyi-embedding-vision-plus`。

> **注意**：如果只有纯文本数据，建议使用 `text-embedding-v4`，速度更快、成本更低。多模态 Embedding 仅在需要跨模态检索时使用。

### 重排序（Rerank）

在 Embedding 检索之后对 Top-N 候选结果重新打分排序，通过交叉注意力机制提升 RAG 精度。典型流程：Embedding 检索 50-100 个候选 → Rerank 筛选 Top 5-10 → 传入 LLM。详见[重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md)。

| 模型 | 最大文档数 | 单条最大 Token | 单次请求最大 Token | 适用场景 |
| --- | --- | --- | --- | --- |
| `qwen3.7-text-rerank` | 500 | 30,000 | 120,000（建议） | 文本搜索、RAG |
| `qwen3-rerank` | 500 | 4,000 | 120,000 | 文本搜索、RAG（100+ 语言） |
| `qwen3-vl-rerank` | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 多模态混合排序 |
| `gte-rerank-v2` | 500 | 4,000 | 30,000 | 文本搜索、RAG |

> **注意**：`gte-rerank` 系列模型将于 2026 年 5 月 30 日下线，推荐迁移至 `qwen3-rerank`。

## 关键参数

### Embedding 参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，如 `qwen3.7-text-embedding` |
| `input` | 待向量化的文本或多模态内容 |
| `dimension` | 输出向量维度（各模型支持范围不同） |
| `enable_fusion` | 仅 `qwen3-vl-embedding` 使用，设为 `true` 时返回融合向量 |

`tongyi-embedding-vision-plus-2026-03-06` 的融合向量通过将 text、image、video 放在同一个 content 对象中实现，无需 `enable_fusion` 参数。

### Rerank 参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，如 `qwen3-rerank` |
| `query` | 查询文本（多模态时为对象，如 `{"text": "..."}`) |
| `documents` | 候选文档列表 |
| `top_n` | 返回排名前 N 的结果；未设置则返回全部 |
| `return_documents` | 是否在响应中返回原始文档内容 |
| `instruct` | 排序策略指令（英文），可切换问答检索或语义相似度模式 |
| `fps` | 仅 `qwen3-vl-rerank`，视频抽帧率 |

**instruct 常用策略：**
- 问答检索（默认）：`"Given a web search query, retrieve relevant passages that answer the query."`
- 语义相似度：`"Retrieve semantically similar text."` — 适合 FAQ 匹配场景

## 使用方式

### 前置准备

1. 获取并配置 API Key 到环境变量 `DASHSCOPE_API_KEY`
2. 安装 OpenAI SDK 或 DashScope SDK（按需选择）

### 文本 Embedding 调用示例

通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用，详见[向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md)：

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

### 文本 Rerank 调用示例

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
        "documents": [
            "重排序模型广泛应用于搜索引擎和推荐系统",
            "量子计算是计算科学的前沿领域",
            "预训练语言模型的发展为重排序模型带来了新的进展"
        ],
        "top_n": 2
    },
    cast_to=object
)
print(results)
```

### 多模态融合向量调用示例

需通过 DashScope SDK 调用：

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

resp = client.multimodal.embeddings.create(
    model="qwen3-vl-embedding",
    input=[
        {"text": "测试文本"},
        {"image": "https://example.com/image.png"},
    ],
    enable_fusion=True,
    dimension=1024
)
```

## 限制和注意事项

1. **接口兼容性差异**：
   - 文本 Embedding 和文本 Rerank 支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)和 DashScope SDK/API。
   - 多模态独立向量仅支持 DashScope SDK/API，不支持 OpenAI 兼容接口。
   - 多模态融合向量仅支持 Python DashScope SDK 或 HTTP API，暂不支持 Java DashScope SDK 和 OpenAI 兼容接口。
   - 多模态重排序（`qwen3-vl-rerank`）仅支持 DashScope SDK/API。

2. **Token 超限处理**：Rerank 模型对单条输入超过最大 Token 数时返回 HTTP 400 错误，不会自动截断。单次请求总 Token 计算公式为 `查询 Token × 文档数量 + 所有文档 Token 总数`。

3. **地域配置**：北京地域 base URL 为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/...`，新加坡地域需替换为 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/...`，各地域 API Key 不互通。

4. **从闭源模型迁移**：OpenAI `text-embedding-3-large` 对应 `text-embedding-v4`；Cohere Rerank 3.5 对应 `qwen3-rerank` 或 `gte-rerank-v2`。完整映射参见[向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)中的迁移对照表。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)



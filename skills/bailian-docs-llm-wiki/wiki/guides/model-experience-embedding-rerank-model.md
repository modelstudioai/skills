# model experience embedding rerank model

百炼平台的向量（Embedding）与重排序（Rerank）模型用于语义搜索、RAG 检索、跨模态匹配和结果精排。Embedding 将文本/图片/视频转换为数值向量以支持召回，Rerank 则在召回结果上做交叉注意力打分，把最相关的文档排到前面。典型 RAG 链路为：Embedding 召回 50–100 条 → Rerank 精排取 Top 5–10 → 送入大语言模型。

## 模型选型

选型总览见 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)。

### 文本 Embedding

| 模型 ID | 向量维度 | 最大 Token | 说明 |
| --- | --- | --- | --- |
| `qwen3.7-text-embedding` | 256~2560（默认 1024） | 131,072 | 长文本搜索、RAG、聚类 |
| `qwen3.7-text-embedding-flash` | 256~1024（默认 1024） | 131,072 | 注重成本与吞吐 |
| `text-embedding-v4` | 64~2048（默认 1024） | 8,192 | 通用文本搜索、RAG、聚类 |
| `text-embedding-v3` | 512~1024（默认 1024） | 8,192 | 已有 v3 索引迁移（维度兼容） |

维度选择建议：存储空间敏感的大规模检索用 256/512；通用场景用默认 1024；高精度检索用 1536/2048。

> **注意**：[向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) 的选型建议仍以 `text-embedding-v4` 为文本首选，而 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) 的调用示例已统一使用 `qwen3.7-text-embedding`（上下文 131,072 Token）。长文档场景优先选用 qwen3.7 系列，v4/v3 主要用于兼容既有索引。

### 多模态 Embedding

- **融合向量**：文本 + 图片（+ 视频）融合为 1 个向量，适合图文混合检索。
  - `qwen3-vl-embedding`：256~2560（默认 2560），32,000 Token，支持融合 + 独立向量。
  - `qwen2.5-vl-embedding`：512~2048（默认 1024），32,000 Token，**仅**融合向量。
- **独立向量**：每种模态各自生成向量，适合文搜图、图搜图、文搜视频。
  - `tongyi-embedding-vision-plus` / `-flash`：64~1152 / 64~768，1,024 Token，仅独立向量。
  - `tongyi-embedding-vision-plus-2026-03-06` / `-flash-2026-03-06`：同上维度，支持融合 + 独立向量。

纯文本数据不要使用多模态 Embedding：文本模型速度更快、成本更低、维度选项更多。

### 重排序

| 模型 | 最大文档数 | 单条最大 Token | 单次请求最大 Token | 语言 |
| --- | --- | --- | --- | --- |
| `qwen3.7-text-rerank` | 500 | 30,000 | 120,000（建议） | 201 种语种与方言 |
| `qwen3-rerank` | 500 | 4,000 | 120,000 | 100+ |
| `qwen3-vl-rerank` | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 33 种 |
| `gte-rerank-v2` | 500 | 4,000 | 30,000 | 50+ |

> **注意**：`gte-rerank` 系列将于 **2026 年 5 月 30 日下线**（见 [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) 中的官网公告），但选型文档的闭源迁移表仍把 `gte-rerank-v2` 列为推荐对位模型。新项目请直接使用 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

## 关键参数

**Embedding**

- `model`：模型 ID；`input`：待向量化内容。文本接口传字符串或字符串数组；多模态接口传 `[{"text": ...}, {"image": ...}, {"video": ...}]` 形式的对象数组。
- `dimension`：输出向量维度，取值范围随模型不同（如 `qwen3-vl-embedding` 支持 2560/2048/1536/1024/768/512/256）。
- `enable_fusion`（bool）：仅 `qwen3-vl-embedding` 使用，`true` 时返回融合向量。
- `tongyi-embedding-vision-*-2026-03-06` 不使用 `enable_fusion`，把 text/image/video 放进**同一个 content 对象**即产生 1 个 `type="fused"` 的融合向量。

**Rerank**（详见 [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md)）

- `query` / `documents`：查询与候选文档列表；多模态模型下两者均为 `{"text"|"image"|"video": ...}` 对象。
- `top_n`：只返回前 N 条；不设置则返回全部排序结果；超过文档总数时返回全部。
- `return_documents`（bool）：是否在响应中回传文档原文。
- `instruct`：**用英文书写**的排序策略指令。
  - 问答检索（默认）：`Given a web search query, retrieve relevant passages that answer the query.`
  - 语义相似度（FAQ 匹配等）：`Retrieve semantically similar text.`
- `fps`：多模态视频抽帧帧率（如 `1.0`）。

## 使用方式

前置条件：获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时先安装 OpenAI SDK 或 DashScope SDK。以下 URL 中的 `{WorkspaceId}` 需替换为真实业务空间 ID，示例为华北 2（北京）地域，新加坡地域需替换为 `ap-southeast-1`，且各地域 API Key 不通用。

### 文本 Embedding（OpenAI 兼容）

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

DashScope 原生 HTTP 路径：`/api/v1/services/embeddings/text-embedding/text-embedding`，请求体为 `{"model": ..., "input": {"texts": [...]}}`。

### 多模态 Embedding（DashScope）

```python
resp = client.multimodal.embeddings.create(
    model="qwen3-vl-embedding",
    input=[{"text": text}, {"image": image}, {"video": video}],
    enable_fusion=True,      # 返回融合向量
    # dimension=1024
)
```

独立向量去掉 `enable_fusion`，或改用 `tongyi-embedding-vision-plus` 传单模态内容（`[{"image": url}]`）。完整 Python / Java / HTTP 示例见 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md)。

### 文本 Rerank

```python
resp = client.rerank.create(
    model="qwen3-rerank",
    query="什么是重排序模型",
    documents=["...", "...", "..."],
    top_n=2,
    return_documents=True
)
```

- OpenAI 兼容：`POST {base_url}/reranks`，参数平铺在 body 中。
- DashScope HTTP：`POST /api/v1/services/rerank/text-rerank/text-rerank`，参数分为 `input`（query、documents）与 `parameters`（top_n、return_documents、instruct、fps）。

> **注意**：两类接口的 base_url 路径不同——Embedding 的 OpenAI 兼容端点为 `/compatible-mode/v1`，而 Rerank 示例使用 `/compatible-api/v1`。按对应文档取值，不要混用。

### 多模态 Rerank

```python
resp = client.rerank.create(
    model="qwen3-vl-rerank",
    query={"text": "什么是文本排序模型"},
    documents=[{"text": "..."}, {"image": "https://..."}, {"video": "https://..."}],
    top_n=2,
    return_documents=True
)
```

## 限制与注意事项

**接口支持矩阵**

| 能力 | OpenAI 兼容 | DashScope Python | DashScope Java | 控制台 |
| --- | --- | --- | --- | --- |
| 文本 Embedding | 支持 | 支持 | 支持 | 支持 |
| 多模态独立向量 | 不支持 | 支持 | 支持 | 不支持 |
| 多模态融合向量 | 不支持 | 支持 | 仅 HTTP 调用 | 不支持 |
| 文本 Rerank | 支持（`/reranks`） | 支持 | — | — |
| 多模态 Rerank | 不支持 | 支持 | — | — |

**输入与容量**

- 单条查询或文档超过模型的单条 Token 上限时，API 直接返回 **HTTP 400**，**不会自动截断**，需在业务侧自行切分。
- Rerank 单次请求 Token 估算公式：`查询 Token 数 × 文档数量 + 所有文档 Token 总数`，不得超过单次请求上限（qwen3 系列 120,000，gte-rerank-v2 30,000）。
- `qwen3-vl-rerank` 的文档数上限按模态区分：文本 100、图片 40、视频 4，混合模态需按实际类型折算。
- 多模态 Embedding（tongyi-embedding-vision 系列）单条上限仅 1,024 Token，长文本请改用文本 Embedding 模型。

**效果与工程建议**

- Rerank 在初始召回 20–100+ 条、相关度参差不齐时收益最大；若召回已是精确关键词匹配，提升有限。
- 更换 Embedding 模型或修改 `dimension` 后，向量空间不兼容，必须重建索引；仅 v3→v3 迁移可保持维度兼容。
- 融合向量与独立向量不可混存于同一索引做相似度比较，需按检索模式分库建索引。
- 调用失败参见错误码文档，吞吐规划参见限流文档；Rerank 完整参数见排序模型（Rerank）API 参考。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)



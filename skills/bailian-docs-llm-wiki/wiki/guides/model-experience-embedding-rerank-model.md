# model experience embedding rerank model

百炼平台的向量（Embedding）与重排序（Rerank）模型用于构建语义检索与 RAG 流水线：Embedding 将文本/图片/视频转换为向量用于召回，Rerank 对召回的候选文档按相关性重新打分排序。典型流程为「Embedding 召回 50–100 条 → Rerank 筛选 Top 5–10 → 送入大模型」。本页汇总模型选型、关键参数、调用方式与限制，选型总览见 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)。

## 支持的模型

### 文本 Embedding

| 模型 ID | 向量维度 | 最大 Token | 说明 |
| --- | --- | --- | --- |
| `qwen3.7-text-embedding` | 256~2560（默认 1024） | 131,072 | 长文本搜索、RAG、聚类 |
| `qwen3.7-text-embedding-flash` | 256~1024（默认 1024） | 131,072 | 注重成本与吞吐 |
| `text-embedding-v4` | 64~2048（默认 1024） | 8,192 | 通用文本检索 |
| `text-embedding-v3` | 512~1024（默认 1024） | 8,192 | 兼容已有 v3 索引迁移 |

维度选择建议（来自 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)）：存储受限的大规模检索用 256/512；通用场景用默认 1024；高精度检索用 1536/2048。纯文本数据不要用多模态 Embedding，成本更高且维度选择更少。

### 多模态 Embedding

| 模型 ID | 向量维度 | 最大 Token | 融合向量 | 独立向量 |
| --- | --- | --- | --- | --- |
| `qwen3-vl-embedding` | 256~2560（默认 2560） | 32,000 | ✅（`enable_fusion=true`） | ✅ |
| `qwen2.5-vl-embedding` | 512~2048（默认 1024） | 32,000 | ✅ | ❌ |
| `tongyi-embedding-vision-plus-2026-03-06` | 64~1152（默认 1152） | 1,024 | ✅（同一 content 对象内多模态） | ✅ |
| `tongyi-embedding-vision-flash-2026-03-06` | 64~768（默认 768） | 1,024 | ✅ | ✅ |
| `tongyi-embedding-vision-plus` | 64~1152（默认 1152） | 1,024 | ❌ | ✅ |
| `tongyi-embedding-vision-flash` | 64~768（默认 768） | 1,024 | ❌ | ✅ |

- **独立向量**：每个模态各生成一个向量，适合文搜图、图搜图、文搜视频。
- **融合向量**：多个模态合成一个向量（返回 `type="fused"`），适合图文混合内容整体检索。

> **注意**：`tongyi-embedding-vision-plus`（无日期后缀）仅支持独立向量，而快照版 `tongyi-embedding-vision-plus-2026-03-06` 同时支持融合与独立向量。若需融合能力，请显式指定带日期的快照版本，不要沿用选型页中「独立向量用 `tongyi-embedding-vision-plus`」的旧表述。

### Rerank

| 模型 ID | 最大文档数 | 单条最大 Token | 单次请求最大 Token | 语言 |
| --- | --- | --- | --- | --- |
| `qwen3.7-text-rerank` | 500 | 30,000 | 120,000（建议） | 201 种 |
| `qwen3-rerank` | 500 | 4,000 | 120,000 | 100+ |
| `qwen3-vl-rerank` | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 33 种 |
| `gte-rerank-v2` | 500 | 4,000 | 30,000 | 50+ |

> **注意**：`gte-rerank` 系列将于 **2026-05-30 下线**，新项目请直接使用 `qwen3-rerank` 或 `qwen3.7-text-rerank`；[向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) 的迁移对照表仍将 `gte-rerank-v2` 列为推荐项，属于过时信息。

## 关键参数

**Embedding**

- `model`：模型 ID。
- `input`：文本字符串/数组；多模态为对象数组，如 `[{"text": ...}, {"image": url}, {"video": url}]`。
- `dimension`：输出向量维度，取值范围见上表。
- `enable_fusion`：仅 `qwen3-vl-embedding` 使用，`true` 时返回融合向量。`tongyi-embedding-vision-*-2026-03-06` 通过把多个模态放进**同一个 content 对象**实现融合，不接受该参数。

**Rerank**（详见 [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md)）

- `query`：文本字符串；`qwen3-vl-rerank` 使用对象形式，如 `{"text": "..."}` 或 `{"image": url}`。
- `documents`：候选文档列表；多模态为 `{"text"|"image"|"video": ...}` 对象列表。
- `top_n`：只返回前 N 条；不设置则返回全部排序结果，超过文档总数时返回全部。
- `return_documents`：是否在结果中回传原文。
- `instruct`：**英文**排序策略指令。默认问答检索 `"Given a web search query, retrieve relevant passages that answer the query."`；FAQ/语义等价场景用 `"Retrieve semantically similar text."`。
- `fps`：多模态视频抽帧率（如 `1.0`）。

## 使用方式

前置条件：获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时先安装 OpenAI SDK 或 DashScope SDK。各地域 API Key 不通用，端点中的 `{WorkspaceId}` 需替换为真实业务空间 ID。

### 端点对照

| 能力 | OpenAI 兼容 | DashScope HTTP |
| --- | --- | --- |
| 文本 Embedding | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings` | `.../api/v1/services/embeddings/text-embedding/text-embedding` |
| 多模态 Embedding | 不支持 | DashScope SDK / API |
| 文本 Rerank | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-api/v1/reranks` | `.../api/v1/services/rerank/text-rerank/text-rerank` |
| 多模态 Rerank | 不支持 | 同上（`model=qwen3-vl-rerank`） |

> **注意**：Embedding 的 OpenAI 兼容路径为 `/compatible-mode/v1`，而 Rerank 为 `/compatible-api/v1`，两者不同，混用会 404。新加坡地域需替换为 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/...`。

### 文本 Embedding（OpenAI 兼容）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)
resp = client.embeddings.create(model="text-embedding-v4", input="衣服的质量杠杠的")
print(resp.model_dump_json())
```

DashScope HTTP 的输入结构为 `{"model": ..., "input": {"texts": [...]}}`，与 OpenAI 兼容的扁平 `input` 不同。

### 多模态融合向量（DashScope Python）

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}", region="cn-beijing",
)

# qwen3-vl-embedding：显式 enable_fusion
resp = client.multimodal.embeddings.create(
    model="qwen3-vl-embedding",
    input=[{"text": "白色运动鞋"}, {"image": "https://.../256_1.png"}],
    enable_fusion=True,
    dimension=1024,
)

# tongyi-embedding-vision-plus-2026-03-06：同一对象内融合，无需 enable_fusion
resp = client.multimodal.embeddings.create(
    model="tongyi-embedding-vision-plus-2026-03-06",
    input=[{"text": "白色运动鞋", "image": "https://.../256_1.png"}],
    dimension=1152,
)
```

### 文本 Rerank（DashScope Python）

```python
resp = client.rerank.create(
    model="qwen3-rerank",
    query="什么是重排序模型",
    documents=["重排序模型按相关性对候选文本排序", "量子计算是计算科学的前沿领域"],
    top_n=2,
    return_documents=True,
)
```

OpenAI 兼容方式需用通用 POST：`client.post("/reranks", body={...}, cast_to=object)`，SDK 无专用 `rerank` 方法。

### 多模态 Rerank

```python
resp = client.rerank.create(
    model="qwen3-vl-rerank",
    query={"text": "什么是文本排序模型"},
    documents=[{"text": "..."}, {"image": "https://...jpg"}, {"video": "https://...mp4"}],
    top_n=2, return_documents=True,
)
```

## 限制和注意事项

- **接口支持面**：多模态独立向量与多模态 Rerank 仅支持 DashScope SDK/API；多模态融合向量仅支持 **Python** DashScope SDK 或 HTTP，不支持 Java DashScope SDK 与 OpenAI 兼容接口，也不能在控制台直接体验。
- **Token 超限不截断**：Rerank 单条 query/document 超过单条上限时直接返回 HTTP 400，需自行切分。
- **请求总量约束**：Rerank 单次请求 Token 估算为 `查询 Token 数 × 文档数量 + 所有文档 Token 总数`，不得超过单次上限（多数模型 120,000，`gte-rerank-v2` 为 30,000）。长 query 配大量文档时极易超限。
- **多模态文档数按类型区分**：`qwen3-vl-rerank` 文本 100 / 图片 40 / 视频 4，混合模态限制随构成变化。
- **向量维度一致性**：同一索引内必须使用相同模型与相同 `dimension`，不同模型（含快照版本）的向量空间不可混用；v3→v4 迁移仅在维度兼容时可行。
- **Rerank 的适用边界**：初检返回 20–100+ 条相关度参差的候选时收益最大；若已是精确关键词匹配，收益有限。
- **instruct 用英文**：中文指令效果不保证；未设置时默认问答检索策略，FAQ 场景务必显式改为语义相似度策略。

> **注意**：文本 Embedding 的推荐模型在不同文档中不一致——[向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) 推荐 `text-embedding-v4`，而 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) 的示例已统一使用 `qwen3.7-text-embedding`。长文本（>8,192 Token）或需要 2048 以上维度时应选 `qwen3.7-text-embedding`；已有 v4 索引可继续沿用。

## 来源文档

- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)
- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)



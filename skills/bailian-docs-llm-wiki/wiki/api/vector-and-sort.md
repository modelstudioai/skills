# vector and sort

百炼平台的向量（Embedding）与排序（Rerank）模型用于构建语义检索链路：向量模型把文本、图片、视频映射到统一语义空间用于召回，排序模型对召回结果做二次精排以提升 Top-N 准确率。本文汇总通用文本向量（同步/批处理）、多模态向量和文本/多模态排序三类 API 的模型规格、关键参数、调用方式与限制。

## 1. 能力与文档入口

| 能力 | 说明 | 参考文档 |
| --- | --- | --- |
| 通用文本向量（同步） | 单次请求即时返回向量，适合在线检索 | [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) |
| 通用文本向量（批处理） | 提交文件 URL 异步批量向量化 | [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) |
| 多模态向量 | 文本/图片/视频统一语义空间，支持独立与融合向量 | [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) |
| 排序模型 | 对候选文档按与 Query 的相关性精排 | [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) |

目录页参见 [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)、[多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)、[排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)。

## 2. 支持的模型

### 2.1 通用文本向量（同步，华北2·北京）

| 模型 | 可选维度（默认） | 最大行数 | 单行最大 Token | 单价/千输入 Token |
| --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560、2048、1536、**1024**、768、512、256 | 20 | 128,000 | 0.0005 元（Batch 0.00025 元） |
| qwen3.7-text-embedding-flash | **1024**、768、512、256 | 20 | 128,000 | 0.000125 元（Batch 0.000063 元） |
| text-embedding-v4 | 2048、1536、**1024**、768、512、256、128、64 | 10 | 8,192 | 0.0005 元 |
| text-embedding-v3 | **1024**、768、512、256、128、64 | 10 | 8,192 | 0.0005 元 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 | 0.0007 元 |

- 新加坡地域仅提供 qwen3.7-text-embedding、text-embedding-v4、text-embedding-v3，单价略高且无免费额度。
- 免费额度：qwen3.7 系列与 v4 各 100 万 Token（开通后 90 天内）；v3/v2/v1 无免费额度。

> **注意**：text-embedding-v3 的可选维度存在地域差异——北京支持 1024/768/512/256/128/64，新加坡仅支持 1024/768/512。跨地域迁移时需校验 `dimensions` 取值。

### 2.2 通用文本向量（批处理）

| 模型 | 维度 | 单次最大行数 | 单行最大 Token | 单价/千输入 Token |
| --- | --- | --- | --- | --- |
| text-embedding-async-v2 | 1536（float32） | 100,000 | 2,048 | 0.0007 元 |
| text-embedding-async-v1 | 1536（float32） | 100,000 | 2,048 | 0.0007 元 |

- 输入文件不超过 200 MB，一行一条文本。
- 限流：任务下发接口 1 RPS；排队+运行中作业不超过 50 个，实际并发运行不超过 3 个。
- async-v2 有 2000 万 Token 免费额度（90 天内），async-v1 无。

### 2.3 多模态向量

| 模型 | 默认维度 | 向量类型 | 文本上限 | 图片/视频限制（北京） |
| --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 / 融合（`enable_fusion`） | 32,000 Token | 单图 ≤10 MB，视频 ≤50 MB |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 32,000 Token | 单图 ≤5 MB，视频 ≤50 MB |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | 1,024 Token | 单图 ≤10 MB（建议 ≤5 MB），最多 64 张；视频 ≤50 MB，H.264/H.265 |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | 1,024 Token | 同上 |
| tongyi-embedding-vision-plus | 1152 | 仅独立 | 1,024 Token | 单图 ≤3 MB，最多 8 张；视频 ≤10 MB |
| tongyi-embedding-vision-flash | 768 | 仅独立 | 1,024 Token | 同上 |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 512 Token | 单图 ≤3 MB；视频 ≤10 MB |

- **独立向量**：`contents` 中每个输入各生成 1 个向量，适合以文搜图、以图搜图。
- **融合向量**：所有输入融合为 1 个向量。qwen3-vl-embedding 用 `enable_fusion=true`；`*-2026-03-06` 版本把 text/image/video 放进同一个 content 对象；qwen2.5-vl-embedding 始终返回融合向量。
- `multi_images` 多图序列仅 tongyi-embedding-vision 系列支持。
- 请求条数：qwen3-vl-embedding 元素总数 ≤20（图片 ≤10、视频 ≤1）；`*-2026-03-06` 元素 ≤20、图片总数 ≤64、视频 ≤8；multimodal-embedding-v1 元素 ≤20（图片/视频各 ≤1）。

> **注意**：文档中"所有模型均支持 text、image、video 三种输入类型及其组合"是笼统表述，实际能力以"模型能力对照"表为准：qwen2.5-vl-embedding 不支持独立向量与多图输入，tongyi-embedding-vision-plus/flash（非 2026-03-06 版本）不支持融合向量。

### 2.4 排序模型

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token | 备注 |
| --- | --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） | 201 种语种，支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md) |
| qwen3-rerank | 500 | 4,000 | 120,000 | 100+ 语种，支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md) |
| gte-rerank-v2 | 500 | 30,000 | 120,000 | 50+ 语种 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 跨模态精排，支持 `fps` |

请求 Token 计算公式：`Query Tokens × Document 数量 + Document Tokens 总和`。单条超限直接返回 HTTP 400，**不会自动截断**。

> **注意**：gte-rerank 将于 2026 年 05 月 30 日下线，官方推荐迁移到 qwen3-rerank；gte-rerank-v2 仍在支持列表中，二者不要混淆。

## 3. 关键参数

### 3.1 文本向量（OpenAI 兼容 / DashScope）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string（必选） | 模型名称 |
| `input` | string / array\<string\> / file（必选） | 待向量化文本，长度与批量上限随模型不同 |
| `dimensions` | integer（可选） | 输出维度，默认 1024；仅 qwen3.7 系列、v3、v4 支持 |
| `encoding_format` | string（可选） | `float` 或 `base64` |
| `text_type` | string（可选，DashScope/批处理） | `document`（默认）/ `query`；非对称检索建议区分，聚类分类用默认值 |

> **注意**：`encoding_format=base64` 不保证生效。老网关一律返回 float；新网关仅短请求按设置返回，长请求内部路由到老网关仍返回 float。客户端需兼容两种返回格式。

> **注意**：同步接口文档中 `dimensions` 的说明写为"2048、1536 仅适用于 text-embedding-v4"，但模型概览表中 qwen3.7-text-embedding 同样支持 2560/2048/1536，且 v3 支持 128/64。以模型概览表为准。

### 3.2 多模态向量

- `input.contents`：数组，元素形如 `{"text": "..."}`、`{"image": "URL 或 Base64"}`、`{"video": "URL"}`、`{"multi_images": [...]}`。
- `enable_fusion`：仅 qwen3-vl-embedding，开启后返回 1 个融合向量。
- `dimension`：multimodal-embedding-v1 不支持，固定 1024 维。
- 图片支持 URL 或 Base64；视频**仅支持 URL**。

### 3.3 排序模型

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `model` | 顶层 | 模型名称 |
| `query` | `input` | string；qwen3-vl-rerank 支持 `{"text": ...}` / `{"image": ...}` |
| `documents` | `input` | 数组；qwen3-vl-rerank 元素可为 `{"text"/"image"/"video": ...}` |
| `top_n` | `parameters` | 返回前 N 条，默认全部；大于总数时返回全部 |
| `return_documents` | `parameters` | 是否回传原文，默认 `false`；支持 gte-rerank-v2、qwen3-rerank、qwen3-vl-rerank |
| `instruct` | `parameters` | 自定义排序任务指令，仅 qwen3.7-text-rerank、qwen3-rerank、qwen3-vl-rerank 生效，建议英文 |
| `fps` | `parameters` | 仅 qwen3-vl-rerank，视频抽帧率，(0, 5]，默认 1.0 |

`instruct` 常用取值：
- 问答检索（默认）：`Given a web search query, retrieve relevant passages that answer the query.`
- 语义相似度：`Retrieve semantically similar text.`（适合 FAQ 匹配）

> **注意**：请求体说明中"`query` 最大长度不能超过 4,000 个 Token"是通用描述，与模型概览中 qwen3.7-text-rerank / gte-rerank-v2 单条 30,000 Token 的规格不一致，实际以所选模型的单条上限为准。

## 4. 使用方式

前置条件：获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时安装对应 SDK（DashScope SDK 支持 Python/Java，OpenAI 兼容可用官方 OpenAI SDK）。

### 4.1 文本向量 · OpenAI 兼容

```
POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings
```

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input=["风急天高猿啸哀", "渚清沙白鸟飞回"],
    dimensions=1024

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)



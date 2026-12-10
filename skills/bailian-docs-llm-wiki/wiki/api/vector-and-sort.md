# vector and sort

向量与排序（Vector & Sort）是百炼平台检索链路的两类基础模型能力：**Embedding** 将文本、图片、视频映射到统一语义空间用于召回，**Rerank** 对召回结果做二次精排以提升最终准确率。本页汇总各类接口的模型规格、关键参数、调用方式与限制，便于开发者在 RAG / 语义检索场景中选型和集成。

## 能力与接口划分

| 能力 | 接口 | 说明 | 文档 |
| --- | --- | --- | --- |
| 通用文本向量 | 同步接口 | 单次少量文本实时向量化，支持 OpenAI 兼容与 DashScope 两种协议 | [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) |
| 通用文本向量 | 批处理（异步）接口 | 以文件 URL 提交大批量文本，任务式返回结果 | [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) |
| 多模态向量 | Multimodal-Embedding | 文本/图片/视频统一语义空间，支持独立向量与融合向量 | [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) |
| 排序 | Rerank | 对 query + documents 打分排序，支持文本与多模态文档 | [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) |

入口目录见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)、[通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)、[多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)、[排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)。

## 支持的模型

### 通用文本向量（同步，北京地域）

| 模型 | 可选维度（默认） | 最大行数 | 单行最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560 / 2048 / 1536 / **1024** / 768 / 512 / 256 | 20 | 128,000 |
| qwen3.7-text-embedding-flash | **1024** / 768 / 512 / 256 | 20 | 128,000 |
| text-embedding-v4 | 2048 / 1536 / **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 |
| text-embedding-v3 | **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 |

- 新加坡地域仅提供 qwen3.7-text-embedding、text-embedding-v4、text-embedding-v3；其中 v3 的可选维度收窄为 1024 / 768 / 512。
- v1/v2 与 async 系列不支持 `dimensions`，维度固定 1536。

### 通用文本向量（批处理）

| 模型 | 维度 | 单次最大行数 | 单行最大 Token | 数据类型 |
| --- | --- | --- | --- | --- |
| text-embedding-async-v2 | 1536 | 100,000 | 2,048 | float(32) |
| text-embedding-async-v1 | 1536 | 100,000 | 2,048 | float(32) |

输入文件需为 HTTP URL，一行一条文本，文件不超过 200 MB。

### 多模态向量

| 模型 | 默认维度 | 向量类型 | 文本上限 | 备注 |
| --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 / 融合 | 32,000 Token | `enable_fusion=true` 开启融合；图片 ≤10 MB，视频 ≤50 MB |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 32,000 Token | 每种模态最多出现 1 次，不支持多图 |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | 1,024 Token | 多图最多 64 张；同一 content 对象内放多模态即融合 |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | 1,024 Token | 同上，价格更低 |
| tongyi-embedding-vision-plus / flash | 1152 / 768 | 仅独立 | 1,024 Token | `multi_images` 最多 8 张，单图 ≤3 MB，视频 ≤10 MB |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 512 Token | 不支持 `dimension` 参数 |

- 独立向量：`contents` 中每个输入各生成一个向量，适合以图搜图、以文搜图。
- 融合向量：所有输入合成 1 个向量，适合“商品图 + 描述”整体表征。
- 视频仅支持 URL；图片支持 URL 或 Base64（`data:image/{format};base64,{data}`）。

### 排序模型（Rerank）

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） |
| qwen3-rerank | 500 | 4,000 | 120,000 |
| gte-rerank-v2 | 500 | 30,000 | 120,000 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 |

请求 Token 计算公式：`Query Tokens × Document 数量 + Document Tokens 总和`。单条超限直接返回 HTTP 400，**不会自动截断**。

> **注意**：[文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) 中的下线公告写的是 “gte-rerank 模型将于 2026 年 05 月 30 日下线”，而模型表中列出的是 `gte-rerank-v2`。新项目请直接使用 `qwen3-rerank` 或 `qwen3.7-text-rerank`，避免依赖 gte 系列。

## 关键参数

### Embedding

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `model` | body | 模型名，必选 |
| `input` | body | 同步接口支持 string / array&lt;string&gt; / file；批处理接口为 `{"url": "..."}`；多模态为 `contents` 列表 |
| `dimensions` | body | 输出维度，仅 qwen3.7 系列、v3、v4 及多模态部分模型支持，默认 1024（多模态默认见上表） |
| `encoding_format` | body | `float` / `base64`，[OpenAI 兼容接口](../concepts/openai-compatible-api.md)可选 |
| `text_type` | parameters | `document`（默认）/ `query`。检索类非对称任务建议区分；聚类、分类用默认值 |
| `enable_fusion` | parameters | 仅 `qwen3-vl-embedding`，开启融合向量 |

> **注意**：`encoding_format` 的实际返回格式取决于路由网关——老网关无论传 `float` 还是 `base64` 都只返回 `float`；新网关的长请求也会回落老网关。不要依赖 `base64` 一定生效，客户端需兼容 `float`。

> **注意**：同步接口文档中 `dimensions` 的说明写“2048 / 1536 仅适用于 text-embedding-v4”，但模型概览表里 qwen3.7-text-embedding 同样支持 2560 / 2048 / 1536。以模型概览表为准。

### Rerank

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `input.query` | 必选 | 字符串；`qwen3-vl-rerank` 还支持 `{"text": ...}` / `{"image": ...}` |
| `input.documents` | 必选 | 字符串数组；`qwen3-vl-rerank` 支持 `{"text"/"image"/"video": ...}` |
| `parameters.top_n` | 可选 | 返回前 N 条，默认全部；大于文档总数时返回全部 |
| `parameters.return_documents` | 可选 | 是否回传原文，默认 `false`；支持 gte-rerank-v2、qwen3-rerank、qwen3-vl-rerank |
| `parameters.instruct` | 可选 | 自定义排序任务指令，仅 qwen3.7-text-rerank / qwen3-rerank / qwen3-vl-rerank 生效，建议英文 |
| `parameters.fps` | 可选 | 仅 qwen3-vl-rerank，视频抽帧率，(0, 5]，默认 1.0 |

`instruct` 常用两种策略：
- 问答检索（默认）：`Given a web search query, retrieve relevant passages that answer the query.`
- 语义相似：`Retrieve semantically similar text.`（适合 FAQ 相似问匹配）

> **注意**：Rerank 请求体说明中写 “query 最大长度不能超过 4,000 个 Token”，但模型表里 qwen3.7-text-rerank / gte-rerank-v2 的单条上限为 30,000 Token。4,000 是 qwen3-rerank 的限制，实际以所选模型的规格为准。

## 使用方式

### 前置条件

获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时安装 DashScope SDK 或 OpenAI SDK。

### Endpoint

| 接口 | Endpoint |
| --- | --- |
| 文本向量（OpenAI 兼容） | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings` |
| 文本向量批处理（创建任务） | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding` |
| 任务查询 | `GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}` |
| Rerank | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank` |
| 多模态向量 | `POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding` |

`{WorkspaceId}` 替换为真实业务空间 ID；新加坡地域将 `cn-beijing` 换为 `ap-southeast-1`。

> **注意**：多模态向量文档仍使用旧域名 `dashscope.aliyuncs.com`，而文本向量与 Rerank 文档已迁移到 `{WorkspaceId}.<region>.maas.aliyuncs.com`。集成时请以对应 API 详情页为准，并关注域名迁移公告。

### 文本向量（OpenAI 兼容）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="衣服的质量杠杠的，很漂亮",
    dimensions=1024,
    encoding_format="float",
)
print(resp.model_dump_json())
```

### 批处理（异步两步式）

```bash
# 1. 创建任务，必须带 X-DashScope-Async: enable
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -H 'X-DashScope-Async: enable' \
  -d '{
    "model": "text-embedding-async-v2",
    "input": {"url": "https://.../text_embedding_file.txt"},
    "parameters": {"text_type": "query"}
  }'

# 2. 用返回的 task_id 查询
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

任务状态：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。成功后从 `output.url` 下载向量结果，`usage.total_tokens` 为计费 Token 数。

### Rerank

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-rerank",
    "input": {
      "query": "什么是文本排序模型",
      "documents": ["文本排序模型根据相关性对候选文本排序", "量子计算是前沿领域"]
    },
    "parameters": {"top_n": 2, "return_documents": true}
  }'
```

`qwen3-rerank` 与 `qwen3.7-text-rerank`  additionally 提供 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，便于从既有 Rerank 生态迁移。

## 限制与注意事项

**输入与容量**
- 同步文本向量的“最大行数”是硬限制（qwen3.7 系列 20 行、v3/v4 10 行、v1/v2 25 行），超出需自行分批。
- 批处理单文件 ≤200 MB、≤100,000 行、单行 ≤2,048 Token。
- 多模态请求元素总数一般 ≤20；`qwen3-vl-embedding` 图片 ≤10、视频 ≤1；`tongyi-*-2026-03-06` 图片总数 ≤64、视频 ≤8。
- Rerank 需同时满足“文档数上限”“单条 Token 上限”“请求总 Token 上限”三个条件。

**异步任务**
- 任务下发接口 RPS = 1；排队 + 运行中的作业总数 ≤50，实际并发运行仅 3 个，其余排队。
- `task_id` 与结果 URL **仅保留 24 小时**，必须及时下载落盘。

> **注意**：[批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) 的响应字段说明中出现“模型生成图片的 URL 地址”“请您务必及时保存生成的图像”等表述，属于图像生成文档的残留文案。此处 `output.url` 实际指向**文本向量结果文件**。

**计费与额度**
- 免费额度通常为开通百炼后 90 天内 100 万 Token（批处理 async-v2 为 2000 万 Token）；v1/v2/v3、async-v1 等无免费额度。
- 新加坡地域文本向量与多模态模型均无免费额度，单价略高于北京地域。
- 同步接口部分模型支持 Batch 调用半价（如 qwen3.7-text-embedding 0.0005 → 0.00025 元/千 Token），离线场景优先走 Batch。

**工程建议**
- 检索场景务必区分 `text_type=query`（查询侧）与 `document`（入库侧），且入库与查询使用**同一模型、同一维度**，否则向量不可比。
- 降维（`dimensions`）可显著降低向量库存储与检索成本，但需重新建库，不能与旧维度向量混用。
- 典型链路：Embedding 召回 Top-100 → Rerank 精排 Top-5 → 送入 LLM。Rerank 默认 `return_documents=false` 以减少传输，需要原文时再开启。

## 来源文档

- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)



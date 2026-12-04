# vector and sort

百炼平台的向量与排序（Vector & Sort）能力包含三大类模型：通用文本向量、多模态向量和排序模型（Rerank）。文本/多模态向量将输入转换为语义空间中的数值表示，用于检索、聚类、分类等下游任务；排序模型则对召回结果做二次精排，提升 RAG 与搜索场景的相关性。本页汇总各类模型的规格、关键参数、调用方式与限制，便于开发者选型和接入。

## 功能与模型总览

| 类别 | 用途 | 主要模型 |
| --- | --- | --- |
| 通用文本向量（同步） | 文本 → 向量，实时请求 | qwen3.7-text-embedding、qwen3.7-text-embedding-flash、text-embedding-v4/v3/v2/v1 |
| 通用文本向量（批处理） | 大规模文件异步向量化 | text-embedding-async-v2/v1 |
| 多模态向量 | 文本/图片/视频 → 统一语义空间向量 | qwen3-vl-embedding、qwen2.5-vl-embedding、tongyi-embedding-vision-plus/flash（含 2026-03-06 版本）、multimodal-embedding-v1 |
| 排序模型（Rerank） | 对候选文档按相关性精排 | qwen3.7-text-rerank、qwen3-rerank、gte-rerank-v2、qwen3-vl-rerank |

分类入口见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)。

## 通用文本向量

### 同步接口

详细规格与代码示例见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。核心规格（北京地域）：

| 模型 | 可选维度（默认） | 最大行数 | 单行最大 Token | 单价/千 Token |
| --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560 / 2048 / 1536 / **1024** / 768 / 512 / 256 | 20 | 128,000 | 0.0005 元（Batch 0.00025） |
| qwen3.7-text-embedding-flash | **1024** / 768 / 512 / 256 | 20 | 128,000 | 0.000125 元（Batch 0.000063） |
| text-embedding-v4 | 2048 / 1536 / **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 | 0.0005 元 |
| text-embedding-v3 | **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 | 0.0005 元 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 | 0.0007 元 |

关键参数：

- `model`（必选）：模型名称。
- `input`（必选）：字符串、字符串列表或文件，长度/批量受上表约束。
- `dimensions`（可选）：仅 qwen3.7-text-embedding、v3、v4 支持自定义维度，默认 1024。
- `encoding_format`（可选）：`float` 或 `base64`。

调用方式：[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings`）或 DashScope API。`{WorkspaceId}` 需替换为真实业务空间 ID。

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="待向量化的文本",
    dimensions=1024,
    encoding_format="float",
)
```

> **注意**：`encoding_format=base64` 并非总是生效——老网关及新网关的长请求均只返回 `float` 数据，实际格式取决于请求路由，客户端需兼容两种返回。

> **注意**：同一模型在不同地域的规格不一致。例如 text-embedding-v3 在北京支持 64~1024 维，而新加坡仅支持 1024/768/512；新加坡地域无免费额度且不支持 Batch 折扣价。跨地域迁移前请核对目标地域的模型概览表。

### 批处理接口

适合离线大批量场景，详见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)。

- 模型：`text-embedding-async-v2` / `text-embedding-async-v1`，固定 1536 维 float32。
- 输入为文件 URL（一行一条文本）：单行 ≤ 2,048 Token，单次 ≤ 100,000 行，文件 ≤ 200MB。
- 仅支持异步 HTTP / DashScope SDK 调用，两步完成：创建任务获取 `task_id` → `GET /api/v1/tasks/{task_id}` 查询结果。
- 请求头必须携带 `X-DashScope-Async: enable`，否则报错 "current user api does not [support](../guides/support.md) synchronous calls"。
- `parameters.text_type`：`document`（默认）/ `query`。非对称检索任务建议区分 query 与 document；聚类等对称任务用默认值即可。
- 限流：任务下发接口 1 RPS；排队+运行中作业 ≤ 50 个，并发运行 ≤ 3 个。
- 任务状态与结果 URL 仅保留 **24 小时**，需及时下载保存。

> **注意**：批处理接口的响应字段描述存在从图像生成文档复用的痕迹（如 `url` 被描述为"模型生成图片的URL地址"、提示"及时保存生成的图像"），实际返回的是向量结果文件的 URL，请以实际响应为准。

## 多模态向量

将文本、图片、视频映射到同一语义空间，支持以文搜图、以图搜视频等跨模态检索。完整参数与示例见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)。

两种向量生成方式：

- **独立向量**：每个输入元素各生成一个向量，适合逐项比对（以图搜图等）。
- **融合向量**：多个输入融合为一个向量，适合整体语义表征（如图文商品统一检索）。

模型能力对照：

| 模型 | 默认维度 | 向量类型 | 备注 |
| --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 / 融合 | `enable_fusion=true` 开启融合；文本 ≤ 32,000 Token |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 每种模态最多出现 1 次，不支持多图 |
| tongyi-embedding-vision-plus/flash-2026-03-06 | 1152 / 768 | 独立 / 融合 | 同一 content 对象内放置多模态实现融合；多图最多 64 张 |
| tongyi-embedding-vision-plus/flash | 1152 / 768 | 仅独立 | 支持 `multi_images`（最多 8 张）；仅中英文 |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 不支持 `dimensions` 参数；文本 ≤ 512 Token |

调用方式：DashScope HTTP `POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding`，输入通过 `contents` 传入 text/image/video（部分模型支持 multi_images）。图片支持 URL 或 Base64，视频仅支持 URL。

限制要点：

- 图片/视频大小限制随模型不同（如 qwen3-vl-embedding 单图 ≤ 10MB、视频 ≤ 50MB；旧版 tongyi 系列单图 ≤ 3MB、视频 ≤ 10MB）。
- qwen3-vl-embedding 单次请求元素总数 ≤ 20，图片 ≤ 10、视频 ≤ 1。
- 语种覆盖差异大：qwen3-vl-embedding 支持 33 种语言，qwen2.5-vl-embedding 仅 11 种，tongyi 旧版及 multimodal-embedding-v1 仅中英文。

## 排序模型（Rerank）

对召回文档做二次精排，典型用于 RAG 与语义检索链路。参数与多模态示例见 [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)。

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） |
| qwen3-rerank | 500 | 4,000 | 120,000 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 |

请求总 Token 计算公式：`Query Tokens × Document 数量 + Document Tokens 总和`。单条超限直接返回 HTTP 400，**不会截断**。

关键参数（DashScope HTTP，`POST .../api/v1/services/rerank/text-rerank/text-rerank`）：

- `input.query`（必选）：字符串；qwen3-vl-rerank 还支持 `{"text": ...}` / `{"image": ...}` 对象格式。
- `input.documents`（必选）：字符串数组；qwen3-vl-rerank 支持 `{"text"/"image"/"video": ...}` 混合模态。
- `parameters.top_n`：返回前 N 条，默认全部。
- `parameters.return_documents`：是否回传原文，默认 `false`（qwen3.7-text-rerank 不在支持列表中）。
- `parameters.instruct`：自定义排序任务指令（仅 qwen3.7-text-rerank / qwen3-rerank / qwen3-vl-rerank），建议英文，默认为问答检索任务；语义相似度场景可用 `"Retrieve semantically similar text."`。
- `parameters.fps`：仅 qwen3-vl-rerank，视频抽帧频率，范围 (0, 5]，默认 1.0。

`qwen3-rerank` 与 `qwen3.7-text-rerank`  additionally 支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。

> **注意**：gte-rerank 模型将于 **2026 年 5 月 30 日下线**，官方推荐迁移至 qwen3-rerank。存量使用 gte-rerank-v2 的应用应尽早规划切换，并注意两者请求最大 Token 上限不同（30,000 → 120,000）。

## 通用限制与注意事项

- 所有接口均需先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；SDK 调用需安装 DashScope SDK。
- 北京与新加坡地域的可用模型、维度选项、价格与免费额度均不同，endpoint 域名也不同（`cn-beijing` vs `ap-southeast-1`），部署时按地域核对。
- 免费额度一般为开通后 90 天内有效（如 qwen3.7 系列 100 万 Token、text-embedding-async-v2 2000 万 Token），过期或用尽后按量计费。
- 向量维度一旦选定，入库与查询侧必须保持一致；降维（`dimensions`）可节省存储但可能损失精度，建议实测后确定。
- 检索链路建议：向量召回（区分 `text_type=query/document`）→ Rerank 精排（配合 `instruct` 指定任务类型），两级配合可显著提升最终相关性。

## 来源文档

- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)




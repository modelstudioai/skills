# vector and sort

百炼平台的向量与排序（Vector & Sort）能力包含三大类模型：通用文本向量（Text Embedding）、多模态向量（Multimodal Embedding）和排序模型（Rerank）。它们分别用于将文本/图像/视频转换为语义向量，以及对检索召回结果进行二次精排，是构建语义搜索、推荐系统和 RAG 应用的核心组件。整体入口见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)。

## 一、支持的模型与功能

### 1. 通用文本向量

将文本转换为数值向量，适用于语义搜索、聚类、分类等任务。分为同步接口和批处理接口两种调用方式，详见 [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)。

**同步接口**（北京地域主要模型）：

| 模型 | 向量维度 | 最大行数 | 单行最大 Token | 单价（每千输入 Token） |
| --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560 / 2048 / 1536 / 1024（默认）/ 768 / 512 / 256 | 20 | 128,000 | 0.0005 元 |
| qwen3.7-text-embedding-flash | 1024（默认）/ 768 / 512 / 256 | 20 | 128,000 | 0.000125 元 |
| text-embedding-v4 | 2048 / 1536 / 1024（默认）/ … / 64 | 10 | 8,192 | 0.0005 元 |
| text-embedding-v3 | 1024（默认）/ 768 / 512 / 256 / 128 / 64 | 10 | 8,192 | 0.0005 元 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 | 0.0007 元 |

qwen3.7 系列支持 201 种语种与方言；v4 属于 Qwen3-Embedding 系列，额外支持多种编程语言。Batch 调用价格约为标准价的 50%。完整参数见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。

**批处理接口**（异步）：`text-embedding-async-v2` / `text-embedding-async-v1`，固定 1536 维，单次最多 100,000 行、单行 2,048 Token、文件不超过 200MB。适合大规模离线向量化，详见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)。

### 2. 多模态向量

将文本、图像、视频映射到同一语义空间，支持以文搜图、以图搜视频等跨模态检索。核心特性与模型清单见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)。

| 模型 | 默认维度 | 向量类型 | 说明 |
| --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 / 融合 | `enable_fusion=true` 开启融合模式 |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 始终返回 1 个融合向量，不支持多图 |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | 基于 Qwen3 底座，最多 64 张图 |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | 轻量版 |
| tongyi-embedding-vision-plus / flash | 1152 / 768 | 仅独立 | 支持 multi_images（最多 8 张） |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 不支持 dimensions 参数 |

- **独立向量**：为每个输入分别生成向量，适合逐项对比（以图搜图）。
- **融合向量**：将多个输入融合为 1 个向量，适合商品图片 + 描述的整体表征。

### 3. 排序模型（Rerank）

对召回文档做二次精排，提升 RAG 与检索准确率。模型规格见 [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)。

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） |
| qwen3-rerank | 500 | 4,000 | 120,000 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 |

> **注意**：gte-rerank 模型将于 2026 年 05 月 30 日下线，官方推荐迁移至 qwen3-rerank。新项目请直接使用 qwen3 系列。

## 二、关键参数

**通用文本向量（[OpenAI 兼容接口](../concepts/openai-compatible-api.md)）**
- `model`（必选）：模型名称。
- `input`（必选）：字符串、字符串列表或文件。
- `dimensions`（可选）：向量维度，默认 1024；仅 qwen3.7-text-embedding、text-embedding-v3/v4 支持。
- `encoding_format`（可选）：`float` 或 `base64`。
- `text_type`（DashScope，可选）：`query` / `document`（默认）。非对称检索任务建议区分查询与底库文本；聚类等对称任务用默认值即可。

**多模态向量**
- `contents`：文本 / 图片 / 视频输入列表。
- `enable_fusion`：qwen3-vl-embedding 专用，开启融合向量。
- 图片支持 URL 或 Base64；视频仅支持 URL。

**Rerank**
- `input.query`（必选）：查询内容；qwen3-vl-rerank 支持 `{"text": ...}` 或 `{"image": ...}` 对象格式。
- `input.documents`（必选）：候选文档列表。
- `parameters.top_n`（可选）：返回前 N 条，默认全部。
- `parameters.return_documents`（可选）：是否返回原文，默认 `false`（gte-rerank-v2、qwen3-rerank、qwen3-vl-rerank 支持）。
- `parameters.instruct`（可选）：自定义排序任务指令，建议英文撰写，默认按问答检索排序（qwen3.7-text-rerank、qwen3-rerank、qwen3-vl-rerank 生效）。
- `parameters.fps`（可选）：仅 qwen3-vl-rerank，视频抽帧频率，范围 (0, 5]，默认 1.0。

## 三、使用方式

### OpenAI 兼容（文本向量）

```python
import os
from openai import OpenAI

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
print(resp.model_dump_json())
```

HTTP endpoint：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings`。调用时将 `{WorkspaceId}` 替换为真实业务空间 ID。

### DashScope HTTP（Rerank）

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen3-rerank",
    "input": {
        "query": "什么是文本排序模型",
        "documents": ["文档A", "文档B", "文档C"]
    },
    "parameters": {"top_n": 2}
}'
```

qwen3-rerank 与 qwen3.7-text-rerank 同时支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)。

### 批处理（异步两步式）

1. **创建任务**：`POST .../api/v1/services/embeddings/text-embedding/text-embedding`，必须携带请求头 `X-DashScope-Async: enable`，`input.url` 指向文本文件（一行一条），返回 `task_id`。
2. **查询结果**：`GET .../api/v1/tasks/{task_id}`，成功后从返回的 `url` 下载向量结果。

前提条件统一为：获取并配置 API Key 到环境变量 `DASHSCOPE_API_KEY`，SDK 调用需安装 DashScope SDK。

## 四、限制与注意事项

- **地域差异**：新加坡地域可用模型较少（如文本向量仅 qwen3.7-text-embedding、v4、v3），且无免费额度；v3 在新加坡仅支持 1024/768/512 维。请以对应地域表格为准。
- **Token 超限行为**：Rerank 单条 Query/Document 超限时返回 HTTP 400，**不会自动截断**。请求总 Token 计算公式为 `Query Tokens × Document 数量 + Document Tokens 总和`。
- **批处理限流**：任务下发接口 RPS 为 1；排队 + 运行中作业不超过 50 个，并发运行上限 3 个。任务数据（状态、结果 URL）仅保留 **24 小时**，需及时下载保存。
- **多模态输入限制**：qwen3-vl-embedding 单次元素总数 ≤ 20（图片 ≤ 10、视频 ≤ 1）；qwen2.5-vl-embedding 每种类型最多出现 1 次；multimodal-embedding-v1 图片/视频各最多 1 条。视频文件大小上限因模型而异（10MB～50MB）。

> **注意**：`encoding_format` 的实际返回格式取决于路由网关——老网关无论设置为何值均只返回 `float`；新网关下长请求会内部路由到老网关，同样仅返回 `float`。若依赖 `base64` 输出，需在客户端做兼容处理。

> **注意**：批处理接口文档中查询结果的响应字段沿用了图像任务的描述（如“模型生成图片的URL地址”“请您务必及时保存生成的图像”），实际返回的是文本向量结果文件的 URL，属文档措辞遗留问题，不影响接口行为。

## 来源文档

- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)



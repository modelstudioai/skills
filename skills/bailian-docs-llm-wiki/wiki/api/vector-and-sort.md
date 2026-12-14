# vector and sort

百炼平台提供向量（Embedding）与排序（Rerank）两类核心能力，支持将文本、图像及视频转换为高维语义向量，并对检索结果进行二次精准排序。这些功能广泛应用于语义搜索、推荐系统、聚类分析及 RAG 应用构建，旨在提升多模态内容的理解精度与检索效率。

## 支持的模型与功能

### 通用文本向量
通用文本向量模型主要用于将纯文本数据转换为数值向量。根据性能、成本及上下文长度需求，开发者可选择不同版本的模型：

*   **qwen3.7-text-embedding**：最新旗舰模型，支持最高 128,000 Token 的单行输入，覆盖 201 种主流语种，默认向量维度为 1024。
*   **text-embedding-v4 / v3**：属于 Qwen3-Embedding 系列，支持多种向量维度（如 1024, 768, 512 等），适用于大多数标准场景。
*   **text-embedding-v2 / v1**：早期版本，最大单行 Token 数为 2,048，适合轻量级或旧系统兼容场景。

详细参数对比及定价信息请参考 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。

### 多模态向量
多模态向量模型能够将文本、图像和视频映射到同一语义空间，支持跨模态检索（如以文搜图）。主要模型包括：

*   **qwen3-vl-embedding**：支持独立向量和融合向量模式，通过 `enable_fusion=true` 可将多模态输入融合为一个综合表征向量。
*   **tongyi-embedding-vision-plus/flash**：基于 Qwen3 底座，支持多图序列输入（最多 64 张），兼顾性能与成本。
*   **multimodal-embedding-v1**：基础多模态模型，固定输出 1024 维向量。

各模型的输入格式限制及向量类型说明详见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)。

### 排序模型 (Rerank)
排序模型用于对召回阶段的文档进行重排序，以提升最终结果的准确率。

*   **qwen3.7-text-rerank**：支持高达 500 个文档的重排，单条最大输入 30,000 Token，适用于大规模文本检索。
*   **qwen3-vl-rerank**：支持文本、图片及视频的混合模态排序，适用于多模态搜索场景。
*   **gte-rerank-v2**：经典排序模型，但需注意其生命周期状态。

> **注意**：根据官方公告，`gte-rerank` 模型将于 2026年05月30日下线，建议新项目直接使用 `qwen3-rerank` 或 `qwen3.7-text-rerank` 替代。详情请参见 [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)。

## 关键参数说明

在调用向量与排序接口时，以下参数对结果质量和性能有显著影响：

| 参数名 | 适用模块 | 说明 |
| :--- | :--- | :--- |
| `dimensions` | 文本/多模态向量 | 指定返回向量的维度。不同模型支持的维度列表不同（如 1024, 768, 512 等）。降低维度可减少存储和计算开销，但可能损失部分语义信息。 |
| `encoding_format` | 文本向量 | 控制返回 Embedding 的格式，支持 `float` 和 `base64`。注意：老网关仅支持 `float`；新网关短请求支持两者，长请求强制返回 `float`。 |
| `text_type` | 批处理向量 | 区分查询文本 (`query`) 和底库文本 (`document`)。在非对称检索任务中正确设置此参数可显著提升效果。 |
| `top_n` | 排序模型 | 返回排序后的前 N 个文档。若未指定，默认返回全部文档。 |
| `instruct` | 排序模型 | 自定义排序策略指令。例如设置为 `"Retrieve semantically similar text."` 以侧重语义相似度而非问答相关性。 |
| `enable_fusion` | 多模态向量 | 仅在 `qwen3-vl-embedding` 中有效。设为 `true` 时，将所有输入融合为单个向量；否则生成独立向量。 |

## 使用方式

### 1. 同步调用（推荐用于实时交互）
对于文本和多模态向量，以及排序模型，推荐使用 HTTP 同步接口或 OpenAI 兼容 SDK。

*   **Endpoint**: 需替换 `{WorkspaceId}` 为真实的业务空间 ID。
    *   北京地域示例: `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings`
*   **认证**: Header 中携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

```python
# Python 示例：使用 OpenAI 兼容接口获取文本向量
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

completion = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="待处理的文本内容",
    dimensions=1024,
    encoding_format="float"
)
print(completion.data[0].embedding)
```

### 2. 异步批处理（推荐用于海量离线数据）
当需要处理超过单次请求限制的大规模文本数据时，可使用批处理接口。该流程分为两步：
1.  **创建任务**：上传包含文本 URL 的请求，获取 `task_id`。
2.  **查询结果**：轮询 `GET /api/v1/tasks/{task_id}` 直到状态变为 `SUCCEEDED`，然后下载结果文件。

> **注意**：HTTP 调用批处理接口时，必须添加 Header `X-DashScope-Async: enable`，否则会报错“current user api does not [support](../guides/support.md) synchronous calls”。

## 限制与注意事项

1.  **Token 限制**：
    *   不同模型对单行文本的最大 Token 数有不同限制（如 qwen3.7 为 128k，v3/v4 为 8k，v1/v2 为 2k）。超出限制会导致请求失败。
    *   排序模型中，`Query Tokens × Document 数量 + Document Tokens 总和` 不得超过请求最大输入 Token 限制。
2.  **并发与限流**：
    *   异步批处理任务存在排队机制，单个用户同时运行的异步作业数量有限制（通常为 3-50 个，具体视模型而定）。
    *   请遵循平台的 [限流](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 规则，避免突发流量导致服务不可用。
3.  **数据有效期**：
    *   异步任务的结果数据（URL）仅保留 24 小时，超时后自动清除，请务必及时保存。
4.  **网关兼容性**：
    *   在使用 `encoding_format="base64"` 时，请注意路由到的网关类型。若遇到长请求被路由至老网关的情况，实际返回仍为 `float` 格式，代码需做好兼容处理。

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)



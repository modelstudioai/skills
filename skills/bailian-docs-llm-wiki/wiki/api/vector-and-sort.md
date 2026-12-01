# vector and sort

百炼平台的 `vector and sort` 功能体系涵盖文本/多模态向量化（embedding）与检索后[重排序](../concepts/rerank.md)（rerank）两大核心能力，用于构建高精度语义搜索、RAG、跨模态检索等应用。向量模型将原始内容映射到统一语义空间，排序模型则对召回结果进行细粒度相关性打分与重排，二者常协同使用以提升端到端效果。

## 支持的模型/功能

### 文本向量模型
支持同步与异步两类调用方式：
- **同步模型**（见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)）：`qwen3.7-text-embedding`、`qwen3.7-text-embedding-flash`、`text-embedding-v4`、`text-embedding-v3`、`text-embedding-v2`、`text-embedding-v1`。其中 `qwen3.7-text-embedding` 和 `text-embedding-v4` 支持可配置维度（如 2560、2048、1024 等），而 `v2/v1` 固定为 1536 维。
- **异步批处理模型**（见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)）：`text-embedding-async-v1` 和 `text-embedding-async-v2`，专为超大批量（单次最多 100,000 行）文本向量化设计，输入需通过 URL 指向文本文件。

### 多模态向量模型
支持文本、图像、视频的联合向量化（见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)）：
- `qwen3-vl-embedding`：支持独立向量与融合向量（通过 `enable_fusion=true` 开启），支持多图+文本/视频混合输入。
- `qwen2.5-vl-embedding`：仅支持融合向量，不支持独立向量或 `multi_images`。
- `tongyi-embedding-vision-plus-2026-03-06` 及 `tongyi-embedding-vision-flash-2026-03-06`：同时支持独立与融合向量，且支持 `multi_images`（最多 64 张）。
- `tongyi-embedding-vision-plus` / `tongyi-embedding-vision-flash`：仅支持独立向量，支持 `multi_images`（最多 8 张）。
> **注意**：文档 5 中 `tongyi-embedding-vision-plus` 的图片格式限制为 `JPG, PNG, BMP`，但同一文档表格中又列出支持 `JPEG, PNG, WEBP, BMP, TIFF, ICO, DIB, ICNS, SGI` —— 实际以更宽泛的后者为准，前者为过时描述。

### 排序（Rerank）模型
- **文本排序**：`qwen3.7-text-rerank`（推荐替代已下线的 `gte-rerank`）、`qwen3-rerank`、`gte-rerank-v2`。
- **多模态排序**：`qwen3-vl-rerank`，支持文本、图片、视频任意组合的 query-document 对排序，是唯一支持跨模态 rerank 的模型。

## 关键参数

| 参数 | 适用模型 | 说明 |
|------|----------|------|
| `dimensions` | `qwen3.7-text-embedding`, `text-embedding-v3`, `text-embedding-v4`, `qwen3-vl-embedding` | 指定向量维度（如 `1024`, `2048`），非所有模型均支持；`multimodal-embedding-v1` 和 `text-embedding-v2/v1` 不支持该参数。 |
| `encoding_format` | 同步文本向量模型 | 控制返回格式：`float`（默认）或 `base64`；**注意**：老网关及长请求（>8192 [Token](../concepts/token.md)）强制返回 `float`，不支持 `base64`（见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)）。 |
| `enable_fusion` | `qwen3-vl-embedding` | 布尔值，启用后将 `contents` 中所有输入融合为单个向量；其他多模态模型无此参数。 |
| `instruct` | `qwen3.7-text-rerank`, `qwen3-rerank`, `qwen3-vl-rerank` | 自定义任务指令（如 `"Retrieve semantically similar text."`），显著影响排序策略，建议用英文。 |
| `top_n` | 所有 rerank 模型 | 返回前 N 个最相关结果，若 N > 文档总数则返回全部。 |
| `fps` | `qwen3-vl-rerank` | 视频帧采样率（(0,5]），仅对该模型有效。 |

## 使用方式

### 向量生成
- **同步调用（小批量、低延迟）**：使用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope HTTP API，适用于实时场景（如用户输入即时向量化）。示例（Python）：
  ```python
  from openai import OpenAI
  client = OpenAI(base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1")
  resp = client.embeddings.create(model="qwen3.7-text-embedding", input=["hello", "world"], dimensions=1024)
  ```
- **异步调用（超大批量、离线处理）**：仅支持 `text-embedding-async-v1/v2`，需两步：1) POST 创建任务并获取 `task_id`；2) GET 查询 `task_id` 获取结果 URL（见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)）。
- **多模态调用**：统一使用 `POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding`，`input.contents` 数组内按需混排 `{"text":...}`, `{"image":...}`, `{"video":...}` 或 `{"multi_images":[...]}`。

### 排序调用
- 所有 rerank 模型均通过 `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank` 调用。
- `query` 和 `documents` 必须嵌套在 `input` 对象中。`qwen3-vl-rerank` 的 `query` 和 `documents` 元素可为字符串（文本）或对象（如 `{"image": "url"}`）。
- 支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（仅 `qwen3.7-text-rerank` 和 `qwen3-rerank`），需配置 `base_url` 为兼容模式地址。

## 限制和注意事项

- **[Token](../concepts/token.md) 与行数限制**：
  - 同步文本向量：`qwen3.7-text-embedding` 单行最长 128,000 [Token](../concepts/token.md)，最多 20 行；`text-embedding-v4` 单行最长 8,192 Token，最多 10 行（见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)）。
  - 异步文本向量：`text-embedding-async-v2` 单次最多 100,000 行，单行最长 2,048 Token。
  - Rerank：`qwen3.7-text-rerank` 单次请求总 Token 上限为 120,000（计算公式：`Query Tokens × Document 数量 + Document Tokens 总和`）。
- **地域与计费差异**：北京与新加坡地域的模型列表、单价、免费额度存在差异（如 `qwen3.7-text-embedding` 在北京有免费额度，在新加坡无），调用前需确认地域配置（见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 和 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)）。
- **模型生命周期**：`gte-rerank` 系列模型（包括 `gte-rerank-v2`）将于 2026 年 05 月 30 日下线，新项目应优先选用 `qwen3-rerank` 或 `qwen3.7-text-rerank`（见 [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)）。
- **多模态输入约束**：`qwen3-vl-embedding` 单次请求内容元素总数 ≤ 20（图片≤10，视频≤1）；`tongyi-embedding-vision-plus-2026-03-06` 单次图片总数 ≤ 64，视频 ≤ 8。

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)



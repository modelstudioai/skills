# vector and sort

百炼平台的 `vector and sort` 功能涵盖文本/多模态向量化（embedding）与检索后重排序（rerank）两大核心能力，用于构建语义搜索、RAG、跨模态检索等AI应用。向量模型将原始内容映射到统一语义空间，排序模型则对召回结果进行精细化相关性打分与重排，二者常协同使用以提升端到端检索质量。

## 支持的模型与功能

### 文本向量模型
支持同步与异步两类调用方式：
- **同步模型**（详见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)）：`qwen3.7-text-embedding`（最高128K token）、`text-embedding-v4`（最高8K token）、`text-embedding-v3`、`text-embedding-v2/v1`。支持多维度输出（如256–2560维），适用于低延迟场景。
- **异步批处理模型**（详见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)）：`text-embedding-async-v2`（单次最多100,000行，每行≤2,048 token），适合大规模离线向量化任务。

### 多模态向量模型
支持文本、图像、视频的联合向量化（详见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)）：
- `qwen3-vl-embedding`：支持独立向量与融合向量（通过 `enable_fusion=true`），默认2560维，文本最长32K token，图片≤10 MB。
- `tongyi-embedding-vision-plus-2026-03-06` 等系列：支持多图（最多64张）、多模态混合输入，但仅部分型号支持融合模式。

### 排序（Rerank）模型
专用于对召回文档进行二次精排：
- `qwen3.7-text-rerank`：支持500文档/请求，单条文档最长30K token，总请求token建议≤120K。
- `qwen3-vl-rerank`：支持文本、图像、视频混合排序，但文档数限制因模态而异（文本100、图片40、视频4）。
- > **注意**：`gte-rerank` 系列模型（含 `gte-rerank-v2`）将于2026年05月30日下线，官方明确推荐迁移到 `qwen3-rerank` 或 `qwen3.7-text-rerank` [原文标题](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)。

## 关键参数

| 参数 | 适用模型 | 说明 |
|------|----------|------|
| `dimensions` | `qwen3.7-text-embedding`, `text-embedding-v3/v4` | 指定向量维度（如1024、768），非所有模型均支持；`multimodal-embedding-v1` 固定1024维，不支持该参数。 |
| `encoding_format` | 同步文本向量模型 | 控制返回格式为 `float` 或 `base64`；但[同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)指出：老网关强制返回 `float`，长请求亦会降级至老网关，实际 `base64` 支持受限。 |
| `text_type` | 异步文本向量模型（`text-embedding-async-v1/v2`） | 可设为 `document`（默认）或 `query`，用于优化非对称检索任务效果。 |
| `instruct` | `qwen3.7-text-rerank`, `qwen3-rerank`, `qwen3-vl-rerank` | 自定义排序任务指令（如 `"Retrieve semantically similar text."`），显著影响排序逻辑，建议使用英文。 |
| `enable_fusion` | `qwen3-vl-embedding` | 开启后将多模态输入融合为单个向量；其他模型（如 `qwen2.5-vl-embedding`）仅支持融合，不可关闭。 |

## 使用方式

### 同步调用（推荐开发调试）
- **HTTP Endpoint**：`POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1/embeddings`（OpenAI兼容）或 `.../api/v1/services/embeddings/text-embedding/text-embedding`（DashScope原生）。
- **SDK 示例**（Python）：
  ```python
  from openai import OpenAI
  client = OpenAI(base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1", api_key=os.getenv("DASHSCOPE_API_KEY"))
  resp = client.embeddings.create(model="qwen3.7-text-embedding", input=["hello", "world"], dimensions=1024)
  ```

### 异步批处理（推荐生产批量任务）
- **两步流程**：1) `POST /api/v1/services/embeddings/text-embedding/text-embedding` 创建任务（需 `X-DashScope-Async: enable`）；2) `GET /api/v1/tasks/{task_id}` 轮询结果。
- **输入要求**：文件需为公开可访问URL，每行一条文本，单文件≤200MB，最多100,000行。

### 多模态与排序调用
- **多模态向量**：统一Endpoint `POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding`，`input.contents` 中按对象指定 `text`/`image`/`video`。
- **排序模型**：`POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank`，`input.query` 与 `input.documents` 必填，`documents` 可为字符串数组或模态对象数组。

## 限制和注意事项

- **[Token](../concepts/token.md) 限制严格**：同步模型对单行输入长度有硬性上限（如 `text-embedding-v4` 限8,192 token），超限直接返回 HTTP 400 错误，**不会自动截断**；异步模型对单行限2,048 token，但单次请求可处理100,000行。
- **地域与免费额度差异**：北京地域部分模型（如 `qwen3.7-text-embedding`）提供100万[Token](../concepts/token.md)免费额度，而新加坡地域同名模型无免费额度 [原文标题](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)；异步模型 `text-embedding-async-v2` 免费额度为2000万[Token](../concepts/token.md)。
- **网关兼容性风险**：`encoding_format=base64` 在长请求或老网关下失效，开发者应始终校验响应格式，避免依赖未保证的特性。
- **模型能力错配风险**：`tongyi-embedding-vision-plus` 系列不支持融合向量，若误传多模态混合内容至该模型，将无法获得预期融合表征；务必依据 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) 的“模型能力对照”表选型。
- **排序任务设计**：`instruct` 参数虽可提升特定任务效果，但若指令与实际数据分布偏差大（如用问答指令处理纯相似度匹配），可能降低效果，建议在真实数据上AB测试。

## 来源文档

- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)



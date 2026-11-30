# vector and sort

百炼平台的 `vector and sort` 功能涵盖文本/多模态[向量化（Embedding）](../concepts/embedding.md)与检索后重排序（Rerank）两大核心能力，用于构建语义搜索、RAG、跨模态检索等AI应用。向量模型将原始内容映射到统一语义空间，排序模型则对召回结果进行精细化相关性打分与重排，二者常协同使用以提升端到端检索质量。

## 支持的模型/功能

### 文本向量模型
支持同步（实时）与异步（批处理）两类调用方式：
- **同步模型**：`qwen3.7-text-embedding`、`qwen3.7-text-embedding-flash`、`text-embedding-v4`、`text-embedding-v3`、`text-embedding-v2`、`text-embedding-v1`，适用于低延迟场景（如在线搜索）。详细参数与地域差异见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。
- **异步模型**：`text-embedding-async-v2`（推荐）、`text-embedding-async-v1`，适用于超大批量文本（单次最多 100,000 行），需通过任务 ID 轮询结果 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)。

### 多模态向量模型
支持文本、图像、视频及其组合的联合向量化：
- `qwen3-vl-embedding`（支持独立向量与融合向量）、`qwen2.5-vl-embedding`（仅融合）、`tongyi-embedding-vision-plus-2026-03-06` 等，覆盖 30+ 语种及多种文件格式 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)。

### 排序（Rerank）模型
专用于对召回文档进行二次精排：
- `qwen3.7-text-rerank`（高精度文本排序）、`qwen3-rerank`（平衡性能与效果）、`qwen3-vl-rerank`（支持文本/图/视频混合排序）、`gte-rerank-v2`（兼容开源生态）。注意：`gte-rerank` 模型将于 2026 年 5 月 30 日下线，[文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) 文档已明确提示迁移建议。

> **注意**：文档 1 中 `text-embedding-v3` 在“北京”地域表格中标注支持 201 种语种，但文档 1 同一表格下方“新加坡”地域行中又标注为“50+ 主流语种”，存在矛盾；应以各模型官方说明为准，实际语种支持请以 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 中对应地域表格为准。

## 关键参数

| 参数 | 适用模型 | 说明 |
|------|----------|------|
| `dimensions` | `qwen3.7-text-embedding`, `text-embedding-v3`, `text-embedding-v4`, `qwen3-vl-embedding` | 指定向量维度（如 `1024`, `2048`），非所有模型均支持；`multimodal-embedding-v1` 固定为 1024 维。 |
| `encoding_format` | 同步文本向量模型 | 可选 `float`（默认）或 `base64`；但[同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 明确指出：老网关及长请求均强制返回 `float`，`base64` 实际不可用。 |
| `enable_fusion` | `qwen3-vl-embedding` | 设为 `true` 时启用多模态融合向量（单输入生成 1 个融合向量），否则生成独立向量。 |
| `instruct` | `qwen3.7-text-rerank`, `qwen3-rerank`, `qwen3-vl-rerank` | 自定义排序任务指令（如 `"Retrieve semantically similar text."`），显著影响排序逻辑，推荐显式设置。 |
| `text_type` | 异步文本向量模型（`text-embedding-async-v2`） | 可选 `document`（默认，用于底库）或 `query`（用于查询），影响向量表征优化方向。 |

## 使用方式

### 同步调用（文本向量）
使用 OpenAI 兼容 SDK 或 HTTP：
```python
from openai import OpenAI
client = OpenAI(
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
    api_key=os.getenv("DASHSCOPE_API_KEY")
)
resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input=["hello", "world"],
    dimensions=1024
)
```

### 异步调用（文本向量）
需两步：创建任务 → 轮询结果：
```bash
# 创建任务（传入文本文件 URL）
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'X-DashScope-Async: enable' \
  -d '{"model":"text-embedding-async-v2","input":{"url":"https://your-bucket/file.txt"}}'

# 查询结果（用返回的 task_id）
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 多模态向量与排序
- **多模态向量**：统一 endpoint `POST /api/v1/services/embeddings/multimodal-embedding/multimodal-embedding`，`input.contents` 中按需组合 `text`/`image`/`video` 对象。
- **排序**：`POST /api/v1/services/rerank/text-rerank/text-rerank`，`input.query` 与 `input.documents` 结构需严格匹配模型要求（如 `qwen3-vl-rerank` 的 `query` 可为 `{ "image": "url" }`）。

## 限制和注意事项

- **Token 限制**：同步文本向量模型单行上限差异大——`qwen3.7-text-embedding` 支持 128,000 Token，而 `text-embedding-v4` 仅支持 8,192 Token；排序模型 `qwen3-rerank` 单条文档上限为 4,000 Token，超限直接返回 400 错误，**不会自动截断**。
- **并发与配额**：异步向量服务有严格限流——单用户同时运行中任务 ≤ 3 个，排队中 + 运行中任务总数 ≤ 50 个；免费额度（如 100 万 Token）有效期为开通后 90 天，过期清零。
- **地域与路由**：北京、新加坡等地域的模型价格、免费额度、甚至语种支持均不同，调用前务必确认 `base_url` 和模型可用性；[OpenAI 兼容接口](../concepts/openai-compatibility.md)仅支持同步文本向量，不支持多模态或排序。
- **模型弃用**：`gte-rerank` 系列模型已进入下线倒计时，新项目请优先选用 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

## 来源文档

- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)



# vector and sort

百炼平台的向量与排序（Vector & Sort）能力涵盖三大模块：通用文本向量、多模态向量和文本排序模型。文本向量将文本转换为数值表示，用于语义搜索、推荐和聚类等任务；多模态向量将文本、图像和视频映射到统一语义空间，支持跨模态检索；排序模型对召回结果进行二次精排，提升检索准确率。三者配合可构建完整的 RAG 检索管线。

## 支持的模型

### 通用文本向量

详见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 和 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)。

**同步模型：**

| 模型 | 默认维度 | 可选维度 | 最大行数 | 单行最大 Token |
|------|---------|---------|---------|---------------|
| qwen3.7-text-embedding | 1024 | 2560, 2048, 1536, 768, 512, 256 | 20 | 128,000 |
| qwen3.7-text-embedding-flash | 1024 | 768, 512, 256 | 20 | 128,000 |
| text-embedding-v4 | 1024 | 2048, 1536, 768, 512, 256, 128, 64 | 10 | 8,192 |
| text-embedding-v3 | 1024 | 768, 512, 256, 128, 64 | 10 | 8,192 |
| text-embedding-v2 | 1536 | — | 25 | 2,048 |
| text-embedding-v1 | 1536 | — | 25 | 2,048 |

**异步批处理模型：**

| 模型 | 维度 | 最大行数 | 单行最大 Token |
|------|------|---------|---------------|
| text-embedding-async-v2 | 1536 | 100,000 | 2,048 |
| text-embedding-async-v1 | 1536 | 100,000 | 2,048 |

### 多模态向量

详见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)。

| 模型 | 默认维度 | 向量类型 | 输入类型 |
|------|---------|---------|---------|
| qwen3-vl-embedding | 2560 | 独立 / 融合 | text, image, video, 多图 |
| qwen2.5-vl-embedding | 1024 | 仅融合 | text, image, video |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | text, image, video, multi_images |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | text, image, video, multi_images |
| tongyi-embedding-vision-plus | 1152 | 仅独立 | text, image, video, multi_images |
| tongyi-embedding-vision-flash | 768 | 仅独立 | text, image, video, multi_images |
| multimodal-embedding-v1 | 1024 | 仅独立 | text, image, video |

### 排序模型（Rerank）

详见 [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)。

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token |
|------|-----------|---------------|---------------|
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） |
| qwen3-rerank | 500 | 4,000 | 120,000 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 |
| qwen3-vl-rerank | 文本100/图片40/视频4 | 8,000 | 120,000 |

> **注意**：gte-rerank 模型将于 2026 年 05 月 30 日下线，推荐使用 qwen3-rerank 替代。

## 关键参数

### 文本向量参数

- **model**（必选）：模型名称。
- **input**（必选）：待向量化文本，支持字符串、字符串列表或文件 URL。
- **dimensions**（可选）：指定输出向量维度，仅 qwen3.7-text-embedding、text-embedding-v3/v4 支持。
- **encoding_format**（可选）：返回格式，`float` 或 `base64`。实际返回取决于网关路由，长请求可能强制返回 float。
- **text_type**（可选，批处理接口）：`document`（默认）或 `query`。非对称检索场景建议区分查询和底库文本类型。

### 多模态向量参数

- **model**（必选）：模型名称。
- **input.contents**（必选）：内容数组，每项为 `{"text": "..."}` / `{"image": "url"}` / `{"video": "url"}` / `{"multi_images": [...]}` 格式。
- **enable_fusion**（可选）：仅 qwen3-vl-embedding 支持，设为 `true` 将所有输入融合为单一向量。tongyi-embedding-vision-*-2026-03-06 系列通过将多种模态放入同一 content 对象实现融合。
- **dimension**（可选）：输出维度，multimodal-embedding-v1 不支持此参数。

### 排序模型参数

- **model**（必选）：模型名称。
- **input.query**（必选）：查询内容，字符串或对象格式（qwen3-vl-rerank 支持 `{"text": "..."}` / `{"image": "url"}`）。
- **input.documents**（必选）：候选文档列表。
- **parameters.top_n**（可选）：返回前 N 个结果，默认全部。
- **parameters.return_documents**（可选）：是否返回文档原文，默认 `false`。
- **parameters.instruct**（可选）：自定义排序任务说明，仅 qwen3.7-text-rerank、qwen3-rerank、qwen3-vl-rerank 支持。建议英文撰写。
- **parameters.fps**（可选）：视频抽帧率，仅 qwen3-vl-rerank 支持，范围 (0, 5]，默认 1.0。

## 使用方式

### 前提条件

所有接口均需先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。SDK 调用需安装 DashScope SDK。

### 同步文本向量

支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)和 DashScope 原生接口。

**OpenAI 兼容（Python）：**

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

result = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input=["待向量化的文本"],
    dimensions=1024,
    encoding_format="float"
)
```

将 `{WorkspaceId}` 替换为业务空间 ID。新加坡地域使用 `ap-southeast-1`。

### 异步批处理文本向量

通过 HTTP 两步完成：创建任务 → 轮询结果。必须设置请求头 `X-DashScope-Async: enable`。

```bash
# 1. 创建任务
curl -X POST '...api/v1/services/embeddings/text-embedding/text-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'X-DashScope-Async: enable' \
  -d '{"model":"text-embedding-async-v2","input":{"url":"https://...file.txt"}}'

# 2. 查询结果（task_id 有效期 24 小时）
curl -X GET '...api/v1/tasks/{task_id}' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 多模态向量

```bash
curl -X POST 'https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-vl-embedding",
    "input": {
      "contents": [
        {"text": "查询文本"},
        {"image": "https://example.com/image.jpg"}
      ]
    }
  }'
```

### 排序模型

```bash
curl -X POST '...api/v1/services/rerank/text-rerank/text-rerank' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-rerank",
    "input": {
      "query": "用户问题",
      "documents": ["候选文档1", "候选文档2"]
    },
    "parameters": {"top_n": 5}
  }'
```

qwen3-rerank 和 qwen3.7-text-rerank 同时支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)。

## 限制和注意事项

1. **Token 超限行为**：排序模型单条输入超限时返回 HTTP 400 错误，不会自动截断。文本向量模型的截断行为请参考各模型文档。
2. **批处理并发限制**：异步文本向量任务下发 RPS 为 1，同时运行任务上限 3 个，排队+运行总数不超过 50 个。任务结果仅保留 24 小时。
3. **多模态输入限制**：不同模型的图片大小、视频大小、单次请求元素数量差异较大。例如 qwen3-vl-embedding 图片上限 10 MB、视频 50 MB；tongyi-embedding-vision-plus 图片上限 3 MB、视频 10 MB。
4. **地域差异**：北京和新加坡地域的可用模型、价格和免费额度不同。新加坡地域部分模型不可用且无免费额度。
5. **encoding_format 兼容性**：文本向量的 `base64` 输出格式取决于网关版本，长请求会被路由到老网关，强制返回 float。

> **注意**：[批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) 中 DashScope SDK 部分的参数说明引用了"万相-文生图V2"文档链接，疑为文档编辑遗留错误，实际参数应以该页面 HTTP 调用部分的说明为准。

> **注意**：[同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 中 `dimensions` 参数描述称 2048 和 1536 "仅适用于 text-embedding-v4"，但模型概览表格显示 qwen3.7-text-embedding 同样支持这两个维度值，以模型概览表格为准。

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)



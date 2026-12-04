# vector and sort

百炼平台的向量与排序（Vector & Sort）能力涵盖文本向量化、多模态向量化和文档重排序三大类 API，是构建语义搜索、RAG、推荐和聚类等应用的基础组件。文本向量模型将文本转换为数值向量，多模态向量模型将文本/图片/视频映射到统一语义空间，排序模型则对召回结果进行二次精排以提升检索准确率。

---

## 支持的模型

### 通用文本向量（同步接口）

通过 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 可获取完整的模型列表与参数说明。主要模型如下：

| 模型名称 | 默认维度 | 可选维度 | 最大行数 | 单行最大 Token | 单价（每千 Token） |
|---|---|---|---|---|---|
| qwen3.7-text-embedding | 1024 | 2560, 2048, 1536, 1024, 768, 512, 256 | 20 | 128,000 | ¥0.0005 |
| qwen3.7-text-embedding-flash | 1024 | 1024, 768, 512, 256 | 20 | 128,000 | ¥0.000125 |
| text-embedding-v4 | 1024 | 2048, 1536, 1024, 768, 512, 256, 128, 64 | 10 | 8,192 | ¥0.0005 |
| text-embedding-v3 | 1024 | 1024, 768, 512, 256, 128, 64 | 10 | 8,192 | ¥0.0005 |
| text-embedding-v2 | 1536 | 固定 | 25 | 2,048 | ¥0.0007 |
| text-embedding-v1 | 1536 | 固定 | 25 | 2,048 | ¥0.0007 |

- **qwen3.7 系列**支持 201 种语言，上下文窗口达 128K Token，适合长文档场景。
- **text-embedding-v4** 属于 Qwen3-Embedding 系列，支持 100+ 语种及编程语言。
- Batch 调用价格为同步调用的 50%。

### 通用文本向量（批处理接口）

[批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) 提供异步批量处理能力，适用于大规模离线向量化任务：

| 模型名称 | 维度 | 单次最大行数 | 单行最大 Token | 文件大小上限 |
|---|---|---|---|---|
| text-embedding-async-v2 | 1536 | 100,000 | 2,048 | 200 MB |
| text-embedding-async-v1 | 1536 | 100,000 | 2,048 | 200 MB |

- 并发限制：同时运行作业最多 3 个，排队 + 运行总数不超过 50 个。
- 任务结果保留 24 小时，需及时下载。

### 多模态向量

[Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) 描述了跨模态向量化的完整能力。核心模型：

| 模型名称 | 默认维度 | 向量类型 | 文本上限 | 图片上限 | 视频上限 |
|---|---|---|---|---|---|
| qwen3-vl-embedding | 2560 | 独立 / 融合 | 32,000 Token | 10 MB | 50 MB |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 32,000 Token | 5 MB | 50 MB |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | 1,024 Token | 10 MB（最多 64 张） | 50 MB |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | 1,024 Token | 10 MB（最多 64 张） | 50 MB |
| multimodal-embedding-v1 | 1024 | 仅独立 | 512 Token | 3 MB | 10 MB |

**向量类型说明：**
- **独立向量**：每个输入分别生成一个向量，适用于以图搜图、以文搜图。
- **融合向量**：将所有输入融合为一个向量，适用于商品图文综合检索等场景。`qwen3-vl-embedding` 通过 `enable_fusion=true` 开启；`tongyi-*-2026-03-06` 通过将多种模态放在同一 content 对象中实现。

### 排序模型（Rerank）

[文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) 文档详细说明了各排序模型的参数与用法：

| 模型名称 | 最大文档数 | 单条最大 Token | 请求最大 Token | 语种 |
|---|---|---|---|---|
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） | 201 种 |
| qwen3-rerank | 500 | 4,000 | 120,000 | 100+ 种 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 33 种 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 | 50+ 种 |

> **注意**：gte-rerank 模型将于 2026 年 5 月 30 日下线，推荐使用 qwen3-rerank 替代。详见[官网公告](https://www.aliyun.com/notice/118217)。

---

## 关键参数

### 文本向量同步接口

| 参数 | 类型 | 必选 | 说明 |
|---|---|---|---|
| `model` | string | 是 | 模型名称 |
| `input` | string / array / file | 是 | 待向量化文本 |
| `dimensions` | integer | 否 | 输出向量维度，默认 1024。仅 qwen3.7 系列、v3、v4 支持 |
| `encoding_format` | string | 否 | `float`（默认）或 `base64` |

> **注意**：`encoding_format` 设为 `base64` 时，实际返回格式取决于网关路由——老网关和长请求均只返回 `float`，不保证 `base64` 输出。

### 批处理接口

| 参数 | 类型 | 必选 | 说明 |
|---|---|---|---|
| `model` | string | 是 | `text-embedding-async-v1` 或 `v2` |
| `input.url` | string | 是 | 文本文件的 HTTP URL，一行一条 |
| `parameters.text_type` | string | 否 | `document`（默认）或 `query`，检索场景建议区分 |

HTTP 调用必须设置请求头 `X-DashScope-Async: enable`，否则报错。

### 多模态向量接口

| 参数 | 类型 | 必选 | 说明 |
|---|---|---|---|
| `model` | string | 是 | 模型名称 |
| `input.contents` | array | 是 | 内容列表，每项为 `{"text": ...}` / `{"image": ...}` / `{"video": ...}` / `{"multi_images": [...]}` |
| `parameters.dimension` | integer | 否 | 输出维度（multimodal-embedding-v1 不支持，固定 1024） |
| `parameters.enable_fusion` | boolean | 否 | 仅 qwen3-vl-embedding 支持，开启融合模式 |

### 排序接口

| 参数 | 类型 | 必选 | 说明 |
|---|---|---|---|
| `model` | string | 是 | 模型名称 |
| `input.query` | string / object | 是 | 查询内容。qwen3-vl-rerank 支持 `{"text": ...}` 或 `{"image": ...}` |
| `input.documents` | array | 是 | 候选文档列表 |
| `parameters.top_n` | int | 否 | 返回前 N 个结果，默认全部 |
| `parameters.return_documents` | bool | 否 | 是否返回文档原文，默认 false |
| `parameters.instruct` | string | 否 | 自定义排序任务指令（qwen3.7/qwen3/qwen3-vl 支持），建议英文 |
| `parameters.fps` | float | 否 | 视频抽帧率，仅 qwen3-vl-rerank，范围 (0, 5]，默认 1.0 |

---

## 使用方式

### 前提条件

所有接口均需先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。SDK 调用还需安装 DashScope SDK（Python / Java）。

### 文本向量 — OpenAI 兼容调用

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

result = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input=["待向量化的文本1", "待向量化的文本2"],
    dimensions=1024,
    encoding_format="float"
)
print(result.model_dump_json())
```

将 `{WorkspaceId}` 替换为真实的业务空间 ID。新加坡地域使用 `ap-southeast-1`。

### 文本向量 — 批处理调用

分两步：创建任务 → 轮询结果。

```bash
# 1. 创建任务
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -H 'X-DashScope-Async: enable' \
  -d '{"model":"text-embedding-async-v2","input":{"url":"https://example.com/data.txt"},"parameters":{"text_type":"document"}}'

# 2. 查询结果（用返回的 task_id 替换）
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 多模态向量调用

```bash
curl -X POST 'https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-vl-embedding",
    "input": {
      "contents": [
        {"text": "一只可爱的猫"},
        {"image": "https://example.com/cat.jpg"}
      ]
    },
    "parameters": {"enable_fusion": true}
  }'
```

### 排序调用

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-rerank",
    "input": {
      "query": "如何预防感冒",
      "documents": ["勤洗手可有效预防感冒", "量子计算是前沿领域", "感冒是常见疾病"]
    },
    "parameters": {"top_n": 2, "return_documents": true}
  }'
```

`qwen3-rerank` 和 `qwen3.7-text-rerank` 还支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。

---

## 限制和注意事项

1. **Token 超限行为**：排序模型单条输入超限时返回 HTTP 400 错误，不会自动截断。文本向量模型的截断行为请参考各模型文档。

2. **地域差异**：北京和新加坡地域的可用模型、价格和免费额度不同。例如 `text-embedding-v3` 在新加坡仅支持 1024/768/512 三种维度，而北京支持到 64 维。新加坡无免费额度。

3. **批处理并发**：异步向量化作业同时运行上限 3 个，排队 + 运行总数上限 50 个，任务下发 RPS 限制为 1。结果 URL 仅保留 24 小时。

4. **多模态输入限制**：
   - `qwen3-vl-embedding`：单次请求内容元素 ≤ 20，图片 ≤ 10，视频 ≤ 1。
   - `qwen2.5-vl-embedding`：每种模态类型最多出现 1 次，不支持多图。
   - `tongyi-*-2026-03-06`：内容元素 ≤ 20，图片总数 ≤ 64，视频 ≤ 8。
   - 视频仅支持 URL 输入，不支持 Base64。

5. **排序请求 Token 计算**：公式为 `Query Tokens × Document 数量 + Document Tokens 总和`，需确保不超过请求最大输入 Token 限制。

6. **instruct 参数**：排序模型的 `instruct` 参数可显著影响排序策略。默认为问答检索任务；FAQ 匹配等场景建议设置为 `"Retrieve semantically similar text."`。建议使用英文撰写。

> **注意**：`text-embedding-v1`/`v2` 和 `text-embedding-async-v1`/`v2` 为较早版本模型，维度固定 1536，上下文窗口仅 2048 Token。新项目建议优先选用 qwen3.7 系列或 text-embedding-v4，以获得更长上下文、更灵活维度和更低价格。

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)



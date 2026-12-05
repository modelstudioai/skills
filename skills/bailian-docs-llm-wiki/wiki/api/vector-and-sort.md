# vector and sort

百炼平台的向量与排序（Vector & Sort）能力包含三类模型：通用文本向量、多模态向量和排序模型（Rerank）。文本/多模态向量将输入映射到统一语义空间，用于语义检索、聚类、分类和跨模态匹配；Rerank 则对召回结果做二次精排，是 RAG 链路中提升准确率的关键环节。本页汇总各类模型的规格、关键参数、调用方式与限制，便于选型和接入。

## 功能总览

| 能力 | 用途 | 接口形态 |
| --- | --- | --- |
| 通用文本向量 | 文本 → 数值向量，语义搜索/推荐/聚类/分类 | 同步接口 + 异步批处理接口 |
| 多模态向量 | 文本/图片/视频 → 同一语义空间向量，跨模态检索 | DashScope HTTP / SDK |
| 排序模型（Rerank） | 对候选文档按与 query 的相关性重排 | DashScope HTTP，部分模型支持 OpenAI 兼容 |

目录结构见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)，其中文本向量入口为 [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)。

## 一、通用文本向量

### 1.1 同步接口模型规格（北京地域）

详见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。

| 模型 | 可选维度（默认值加粗） | 最大行数 | 单行最大 Token | 单价/千 Token |
| --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560、2048、1536、**1024**、768、512、256 | 20 | 128,000 | 0.0005 元（Batch 0.00025） |
| qwen3.7-text-embedding-flash | **1024**、768、512、256 | 20 | 128,000 | 0.000125 元（Batch 0.000063） |
| text-embedding-v4 | 2048、1536、**1024**、768、512、256、128、64 | 10 | 8,192 | 0.0005 元（Batch 0.00025） |
| text-embedding-v3 | **1024**、768、512、256、128、64 | 10 | 8,192 | 0.0005 元（Batch 0.00025） |
| text-embedding-v2 | 1536（固定） | 25 | 2,048 | 0.0007 元（Batch 0.00035） |
| text-embedding-v1 | 1536（固定） | 25 | 2,048 | 0.0007 元（Batch 0.00035） |

- 语种覆盖：qwen3.7 系列支持 201 种语种与方言；v4 支持 100+ 语种及多种编程语言；v3 支持 50+ 语种；v1/v2 仅覆盖中英等少数语种。
- 免费额度：qwen3.7 系列与 v4 各 100 万 Token（开通后 90 天内有效），v1/v2/v3 无免费额度。
- 新加坡地域仅提供 qwen3.7-text-embedding、text-embedding-v4、text-embedding-v3，且单价略高、无免费额度。

> **注意**：`dimensions` 参数的取值范围随模型和地域变化——2560 仅 qwen3.7-text-embedding 支持，2048/1536 在 v3 上不可用（v3 最高 1024），而新加坡地域的 text-embedding-v3 只开放 1024/768/512 三档。跨地域迁移代码时必须重新校验维度参数，否则会报参数错误。

### 1.2 同步接口关键参数（OpenAI 兼容）

- `model`（必选）：模型名称。
- `input`（必选）：`string` / `array<string>` / `file`，长度与批量上限见上表。
- `dimensions`（可选）：输出维度，默认 1024，仅 qwen3.7 系列、v3、v4 支持。
- `encoding_format`（可选）：`float` 或 `base64`。

> **注意**：`encoding_format=base64` 并非总是生效。老网关无论传入何值都只返回 `float`；新网关下长请求会被内部路由到老网关，同样只返回 `float`。客户端解析响应时应同时兼容两种格式，不要硬编码 base64 解码逻辑。

### 1.3 调用示例

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="衣服的质量杠杠的，很漂亮",
    dimensions=1024,
    encoding_format="float"
)
print(resp.model_dump_json())
```

HTTP 端点：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings`。`{WorkspaceId}` 需替换为真实业务空间 ID，不同地域域名不同。除 OpenAI 兼容模式外，也可使用 DashScope API/SDK 获取更多独有特性。

### 1.4 批处理（异步）接口

大批量离线向量化使用独立的异步模型，规格见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)。

| 模型 | 维度 | 单次最大行数 | 单行最大 Token | 单价/千 Token |
| --- | --- | --- | --- | --- |
| text-embedding-async-v2 | 1536（float32） | 100,000 | 2,048 | 0.0007 元 |
| text-embedding-async-v1 | 1536（float32） | 100,000 | 2,048 | 0.0007 元 |

调用流程为两步：

1. **创建任务**：`POST .../api/v1/services/embeddings/text-embedding/text-embedding`，请求头必须带 `X-DashScope-Async: enable`，请求体 `input.url` 指向一个逐行存放文本的 HTTP 文件（≤200MB）。返回 `task_id`。
2. **查询结果**：`GET .../api/v1/tasks/{task_id}`，`task_status` 为 `SUCCEEDED` 后从 `output.url` 下载向量文件。

关键约束：

- 缺少 `X-DashScope-Async` 头会报错 `current user api does not support synchronous calls`。
- 任务下发接口 RPS = 1；排队中 + 运行中作业总数 ≤ 50，并发运行作业数 ≤ 3。
- `parameters.text_type` 可取 `document`（默认）或 `query`。非对称检索任务建议区分底库文本与查询文本；聚类/分类等对称任务用默认值即可。
- 任务状态枚举：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。
- **任务数据与结果 URL 仅保留 24 小时**，超时自动清除，需及时落盘。

> **注意**：批处理接口的模型（`text-embedding-async-v1/v2`）与同步接口模型不通用，维度固定 1536、单行上限 2048 Token，不支持 `dimensions`。若已有基于 v3/v4 的 1024 维索引，直接改用异步接口会导致向量空间不一致，必须重建索引。另外原文响应字段说明中把 `output.url` 描述为"模型生成图片的URL地址"、并提示"及时保存生成的图像"，属于文案沿用错误，实际返回的是向量结果文件。

## 二、多模态向量

将文本、图像、视频映射到同一语义空间，可直接用余弦相似度做跨模态比较。完整规格见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)。

### 2.1 两种向量类型

- **独立向量**：`contents` 中每个输入各自生成一个向量，适合以图搜图、以文搜图等逐项比对。
- **融合向量**：所有输入融合为 1 个向量，适合"商品图 + 描述文本"整体表征。支持文本+图片、文本+视频、多图+文本、图片+视频+文本等组合。

| 模型 | 默认维度 | 向量类型 | 文本上限 | 图片/视频限制 |
| --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 / 融合 | 32,000 Token | 图片 ≤10MB；视频 ≤50MB |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 32,000 Token | 图片 ≤5MB；视频 ≤50MB |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | 1,024 Token | 建议 ≤5MB、最大 10MB，最多 64 张；视频 ≤50MB（H.264/H.265） |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | 1,024 Token | 同上 |
| tongyi-embedding-vision-plus | 1152 | 仅独立 | 1,024 Token | 图片 ≤3MB，最多 8 张；视频 ≤10MB |
| tongyi-embedding-vision-flash | 768 | 仅独立 | 1,024 Token | 同上 |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 512 Token | 图片 ≤3MB；视频 ≤10MB |

开启融合的方式因模型而异：`qwen3-vl-embedding` 设置 `enable_fusion=true`；`tongyi-embedding-vision-*-2026-03-06` 则把 text/image/video 放进同一个 content 对象。

### 2.2 输入约束

- 图片格式：qwen3/qwen2.5-vl 与 2026-03-06 版支持 JPEG/PNG/WEBP/BMP/TIFF/ICO/DIB/ICNS/SGI（URL 或 Base64）；旧版 tongyi-* 与 multimodal-embedding-v1 仅 JPG/PNG/BMP。
- 视频**仅支持 URL**，不支持 Base64。
- 条数限制：qwen3-vl-embedding 单次元素总数 ≤20（图片 ≤10、视频 ≤1）；qwen2.5-vl-embedding 每种类型最多出现 1 次；2026-03-06 版元素总数 ≤20、图片 ≤64、视频 ≤8；multimodal-embedding-v1 总数 ≤20（图片/视频各 ≤1，文本 ≤20）。
- `multi_images` 多图序列仅 tongyi-embedding-vision 系列支持。
- `multimodal-embedding-v1` 不支持 `dimension` 参数，固定 1024 维。

调用端点：`POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding`。

> **注意**：新加坡地域目前只提供 `tongyi-embedding-vision-plus` 和 `tongyi-embedding-vision-flash`（均为仅独立向量、中英文本），依赖融合向量或 qwen3-vl 系列的应用无法直接切换到该地域。

## 三、排序模型（Rerank）

对召回阶段的候选文档做二次精排，典型用于 RAG 与语义检索。参数与示例见 [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)。

### 3.1 模型规格

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token | 语种 |
| --- | --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） | 201 种语种与方言 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 33 种语言 |
| qwen3-rerank | 500 | 4,000 | 120,000 | 100+ 语种 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 | 50+ 语种 |

请求 Token 计算公式：`Query Tokens × Document 数量 + Document Tokens 总和`，不得超过上限。单条 Query 或 Document 超限时返回 **HTTP 400，不会自动截断**，需在业务侧自行分片。

> **注意**：`gte-rerank` 将于 **2026 年 5 月 30 日下线**，官方推荐迁移至 `qwen3-rerank`。仍在使用 gte-rerank 的服务应尽早替换模型名并回归验证排序效果。

### 3.2 关键参数

- `input.query`（必选）：字符串；`qwen3-vl-rerank` 还支持 `{"text": ...}` / `{"image": ...}` 对象形式。
- `input.documents`（必选）：字符串数组；`qwen3-vl-rerank` 的元素可为 `{"text"|"image"|"video": ...}`，图片支持 URL 或 `data:image/{format};base64,{data}`，视频仅 URL。
- `parameters.top_n`（可选）：返回前 N 条，默认全部；大于文档总数时返回全部。
- `parameters.return_documents`（可选）：是否回传原文，默认 `false` 以节省带宽。支持 gte-rerank-v2、qwen3-rerank、qwen3-vl-rerank。
- `parameters.instruct`（可选）：自定义排序任务指令，仅 qwen3.7-text-rerank、qwen3-rerank、qwen3-vl-rerank 生效。默认为问答检索 `"Given a web search query, retrieve relevant passages that answer the query."`；FAQ 等语义等价场景可改为 `"Retrieve semantically similar text."`。建议用英文撰写。
- `parameters.fps`（可选）：仅 qwen3-vl-rerank，视频抽帧频率，取值 (0, 5]，默认 1.0。

### 3.3 调用示例

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen3-rerank",
    "input": {
        "query": "什么是文本排序模型",
        "documents": [
            "文本排序模型根据文本相关性对候选文本进行排序",
            "量子计算是计算科学的一个前沿领域"
        ]
    },
    "parameters": {"top_n": 2, "return_documents": true}
}'
```

`qwen3-rerank` 与 `qwen3.7-text-rerank`  additionally 提供 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，便于复用现有生态代码。

> **注意**：`return_documents` 与 `instruct` 的模型支持范围不一致——`qwen3.7-text-rerank` 支持 `instruct` 但不在 `return_documents` 的支持列表中，而 `gte-rerank-v2` 相反。切换模型时需同步调整这两个参数，否则可能被忽略或报错。此外原文对 `query` 统一标注"最大长度不能超过 4,000 个 Token"，但模型概览中 qwen3.7-text-rerank 的单条上限为 30,000、qwen3-vl-rerank 为 8,000，应以模型概览表为准。

## 四、通用前提与注意事项

1. **鉴权**：所有接口均需先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时还需安装 DashScope SDK。HTTP 请求头为 `Authorization: Bearer sk-xxxx`、`Content-Type: application/json`。
2. **地域与域名**：北京

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)




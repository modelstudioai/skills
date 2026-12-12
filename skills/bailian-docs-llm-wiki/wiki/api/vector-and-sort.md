# vector and sort

百炼平台的「向量与排序」能力包含三类模型：通用文本向量（Text Embedding）、多模态向量（Multimodal Embedding）和排序模型（Rerank）。文本/多模态向量把输入映射到统一语义空间，用于语义检索、聚类、分类与 RAG 召回；Rerank 则对召回结果做二次精排，提升最终相关性。本页汇总各类模型的规格、关键参数、调用方式与限制，便于选型和接入。

## 能力与文档入口

| 能力 | 说明 | 参考文档 |
| --- | --- | --- |
| 通用文本向量 | 文本 → 向量，支持同步与批处理（异步）两种接口 | [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)、[批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) |
| 多模态向量 | 文本/图片/视频 → 同一语义空间向量，支持独立向量与融合向量 | [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) |
| 排序模型 | 对 query + documents 做相关性精排，支持文本与多模态 | [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) |

## 通用文本向量

### 同步接口模型规格（华北2·北京）

| 模型 | 可选维度 | 单次最大行数 | 单行最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560 / 2048 / 1536 / 1024（默认）/ 768 / 512 / 256 | 20 | 128,000 |
| qwen3.7-text-embedding-flash | 1024（默认）/ 768 / 512 / 256 | 20 | 128,000 |
| text-embedding-v4 | 2048 / 1536 / 1024（默认）/ 768 / 512 / 256 / 128 / 64 | 10 | 8,192 |
| text-embedding-v3 | 1024（默认）/ 768 / 512 / 256 / 128 / 64 | 10 | 8,192 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 |

新加坡地域仅提供 qwen3.7-text-embedding、text-embedding-v4、text-embedding-v3，且 v3 的可选维度收窄为 1024 / 768 / 512，单价与北京不同、无免费额度。选型时务必按地域核对 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) 中的两张表。

### 调用方式

支持 OpenAI 兼容接口与 DashScope 原生接口。OpenAI 兼容方式便于从既有生态迁移：

- base_url：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
- endpoint：`POST .../compatible-mode/v1/embeddings`
- `{WorkspaceId}` 需替换为真实业务空间 ID；新加坡地域使用 `ap-southeast-1` 域名。

```python
from openai import OpenAI
client = OpenAI(api_key=os.getenv("DASHSCOPE_API_KEY"),
                base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1")
resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="衣服的质量杠杠的",
    dimensions=1024,
    encoding_format="float")
```

关键参数：

- `model`（必选）：模型名。
- `input`（必选）：string、array\<string\> 或 file，长度/条数受上表约束。
- `dimensions`（可选）：仅 qwen3.7-text-embedding、text-embedding-v3/v4 支持，默认 1024。
- `encoding_format`（可选）：`float` / `base64`。
- `text_type`（DashScope 参数）：`document`（默认）/ `query`。非对称检索任务建议区分查询与底库文本；聚类、分类等对称任务用默认值即可。

> **注意**：`dimensions` 的参数说明称 2048、1536「仅适用于 text-embedding-v4」，但同页模型概览表中 qwen3.7-text-embedding 同样列出 2560/2048/1536。以模型概览表为准，参数说明为未及时更新的旧文案。

> **注意**：`encoding_format=base64` 不保证生效。请求路由到老网关、或新网关判定为「长请求」时，一律只返回 float 数据。客户端需兼容两种返回格式。

### 批处理（异步）接口

适用于大批量离线向量化，模型为 `text-embedding-async-v2` / `text-embedding-async-v1`，固定 1536 维、float32。

- 输入为 HTTP URL 指向的文本文件，一行一条；单行 ≤ 2,048 Token，单次 ≤ 100,000 行，文件 ≤ 200MB。
- 仅支持异步 HTTP：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding`，请求头必须带 `X-DashScope-Async: enable`，否则报 `current user api does not support synchronous calls`。
- 两步式：创建任务拿到 `task_id` → `GET /api/v1/tasks/{task_id}` 轮询。状态枚举：PENDING / RUNNING / SUCCEEDED / FAILED / CANCELED / UNKNOWN。
- 限流：任务下发接口 RPS = 1；排队中 + 运行中作业总数 ≤ 50，同时并发运行 ≤ 3。
- 任务数据（状态、结果 URL）仅保留 **24 小时**，需及时下载落库。

> **注意**：[批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) 中把 `output.url` 描述为「模型生成图片的URL地址」并提示「及时保存生成的图像」，这是从图像生成文档沿用的错误文案；该 URL 实际指向文本向量结果文件。

## 多模态向量

将文本、图像、视频映射到同一语义空间，可直接用余弦相似度做跨模态匹配（以文搜图、以图搜视频等）。

两种向量生成方式：

- **独立向量**：`contents` 中每个输入各生成 1 个向量，适合逐项比对。
- **融合向量**：所有输入融合为 1 个向量，适合「商品图 + 描述」整体表征。

| 模型 | 默认维度 | 向量类型 | 文本上限 | 备注 |
| --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 / 融合 | 32,000 Token | `enable_fusion=true` 开启融合；元素总数 ≤ 20，图片 ≤ 10，视频 ≤ 1 |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 32,000 Token | 每种类型最多出现 1 次，不支持多图 |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | 1,024 Token | 同一 content 对象内放 text/image/video 即融合；图片 ≤ 64，视频 ≤ 8 |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | 1,024 Token | 同上 |
| tongyi-embedding-vision-plus / flash | 1152 / 768 | 仅独立 | 1,024 Token | 支持 `multi_images`（≤ 8 张），单图 ≤ 3MB，视频 ≤ 10MB |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 512 Token | 不支持 dimension 参数；元素 ≤ 20，图/视频各 ≤ 1 |

调用要点：

- HTTP：`POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding`，也支持 DashScope SDK。
- 图片支持 URL 或 Base64；**视频仅支持 URL**。
- 格式：qwen3-vl / qwen2.5-vl 图片支持 JPEG/PNG/WEBP/BMP/TIFF 等，视频 MP4/AVI/MOV；tongyi-embedding-vision 系列视频格式更宽（含 MKV/FLV/WEBM 等），旧版 plus/flash 图片仅 JPG/PNG/BMP。
- 语种差异明显：qwen3-vl 与 2026-03-06 版本支持 30+ 语言，qwen2.5-vl 为 11 种，tongyi-embedding-vision-plus/flash 与 multimodal-embedding-v1 仅中英文。

> **注意**：多模态接口文档给出的 endpoint 仍是 `dashscope.aliyuncs.com`，而文本向量与 Rerank 已迁移到 `{WorkspaceId}.<region>.maas.aliyuncs.com` 业务空间域名。接入时以对应 API 文档为准，不要跨接口套用域名。

## 排序模型（Rerank）

对召回文档做二次精排，典型用于 RAG 与语义检索链路。

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） |
| qwen3-rerank | 500 | 4,000 | 120,000 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 |

请求最大 Token 计算式：`Query Tokens × Document 数量 + Document Tokens 总和`。单条超限直接返回 HTTP 400，**不会自动截断**。

调用方式：DashScope HTTP `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank`；`qwen3-rerank` 与 `qwen3.7-text-rerank` 另支持 OpenAI 兼容接口。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H 'Content-Type: application/json' \
  -d '{"model":"qwen3-rerank",
       "input":{"query":"什么是文本排序模型","documents":["...","..."]},
       "parameters":{"top_n":2,"instruct":"Given a web search query, retrieve relevant passages that answer the query."}}'
```

关键参数：

- `input.query`（必选）：字符串；`qwen3-vl-rerank` 还支持 `{"text": ...}` / `{"image": ...}` 对象形式。
- `input.documents`（必选）：字符串数组；`qwen3-vl-rerank` 可用 `{"text"|"image"|"video": ...}`，图片支持 Base64 Data URI（`data:image/{format};base64,{data}`），视频仅 URL。
- `parameters.top_n`：返回前 N 条，默认全部；大于文档总数时返回全部。
- `parameters.return_documents`：默认 `false` 以减少传输开销；支持 gte-rerank-v2、qwen3-rerank、qwen3-vl-rerank。
- `parameters.instruct`：自定义排序任务指令，仅 qwen3.7-text-rerank / qwen3-rerank / qwen3-vl-rerank 生效。默认为问答检索策略；FAQ 等语义等价场景可改为 `"Retrieve semantically similar text."`。建议用英文书写。
- `parameters.fps`：仅 qwen3-vl-rerank，视频抽帧频率，取值 (0, 5]，默认 1.0。

> **注意**：`query` 的参数说明写「最大长度不能超过 4,000 个 Token」，但模型概览中 qwen3.7-text-rerank 单条上限为 30,000、qwen3-vl-rerank 为 8,000。4,000 是旧模型的遗留描述，实际以模型概览表为准。

> **注意**：gte-rerank 系列将于 **2026-05-30 下线**，官方推荐迁移到 qwen3-rerank。新接入项目不要再选用 gte-rerank-v2。

## 通用限制与实践建议

1. **前置准备**：所有接口均需先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时安装 DashScope SDK。
2. **地域一致性**：北京与新加坡的可用模型、维度、单价、免费额度均不同，域名也不同（`cn-beijing` / `ap-southeast-1`）。跨地域调用前先核对模型是否上线。
3. **维度选择**：`dimensions` 越小存储与检索成本越低，但需保证建库与查询使用同一模型、同一维度，否则向量不可比。
4. **query/document 区分**：非对称检索场景，建库用 `text_type=document`、查询用 `text_type=query`；对称任务（聚类、分类）保持默认。
5. **批量策略**：在线小批量走同步接口（注意行数上限 10/20/25）；离线大规模走异步批处理，注意并发 3、排队 50 的配额与 24 小时结果有效期。
6. **典型链路**：Embedding 召回 → Rerank 精排 → 送入生成模型。Rerank 的 `top_n` 建议按下游上下文窗口裁剪，`return_documents=false` 可降低网络开销（自行按 index 回查原文）。

## 来源文档

- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)



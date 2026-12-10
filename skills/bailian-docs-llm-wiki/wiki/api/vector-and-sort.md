# vector and sort

百炼平台的向量与排序能力包含三大类模型：通用文本向量（Text Embedding）、多模态向量（Multimodal Embedding）和排序模型（Rerank）。文本向量将文本映射为稠密向量，用于语义检索、聚类和分类；多模态向量将文本、图片、视频统一到同一语义空间，支持跨模态匹配；Rerank 模型对召回结果做二次精排，提升 RAG 与搜索场景的准确率。整体入口见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)。

## 一、支持的模型与功能

### 1. 通用文本向量

分为同步接口与批处理（异步）接口两条链路，详见 [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)。

**同步接口**（北京地域，摘自 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)）：

| 模型 | 可选维度 | 最大行数 | 单行最大 Token | 单价（元/千 Token） |
| --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560 / 2048 / 1536 / **1024** / 768 / 512 / 256 | 20 | 128,000 | 0.0005（Batch 0.00025） |
| qwen3.7-text-embedding-flash | **1024** / 768 / 512 / 256 | 20 | 128,000 | 0.000125（Batch 0.000063） |
| text-embedding-v4 | 2048 / 1536 / **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 | 0.0005（Batch 0.00025） |
| text-embedding-v3 | **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 | 0.0005 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 | 0.0007（Batch 0.00035） |

加粗为默认维度。新加坡地域仅提供 qwen3.7-text-embedding、text-embedding-v4、text-embedding-v3，且无免费额度。

**批处理接口**（[批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)）：`text-embedding-async-v2` / `text-embedding-async-v1`，固定 1536 维 float32，单次最多 100,000 行、单行 2,048 Token、文件不超过 200MB，单价 0.0007 元/千 Token。适合离线大规模建库。

### 2. 多模态向量

[Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) 定义了两种向量生成方式：

- **独立向量**：`contents` 中每个输入各生成一个向量，适合以文搜图、以图搜图。
- **融合向量**：所有输入融合为一个向量，适合图文联合表征检索。

| 模型 | 默认维度 | 向量类型 | 文本上限 | 备注 |
| --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 / 融合 | 32,000 Token | `enable_fusion=true` 开启融合；图片 ≤10MB，视频 ≤50MB |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 32,000 Token | 每种模态最多出现 1 次，不支持多图 |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | 1,024 Token | 多图最多 64 张，视频 ≤50MB（H.264/H.265） |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | 1,024 Token | 同上 |
| tongyi-embedding-vision-plus | 1152 | 仅独立 | 1,024 Token | 多图最多 8 张，图片 ≤3MB，视频 ≤10MB |
| tongyi-embedding-vision-flash | 768 | 仅独立 | 1,024 Token | 同上 |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 512 Token | 不支持 `dimension` 参数 |

> **注意**：`tongyi-embedding-vision-plus/flash` 的旧版本仅支持独立向量，而带 `-2026-03-06` 后缀的新版本同时支持独立与融合向量，且图片数量上限从 8 张提升到 64 张、视频上限从 10MB 提升到 50MB。迁移时不要沿用旧版本的限制假设。融合方式的实现也不同：`qwen3-vl-embedding` 用 `enable_fusion` 开关，`tongyi-*-2026-03-06` 则通过把 text/image/video 放进同一个 content 对象实现。

### 3. 排序模型（Rerank）

[文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) 提供以下模型：

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议值） |
| qwen3-rerank | 500 | 4,000 | 120,000 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 |

请求总 Token 计算公式：`Query Tokens × Document 数量 + Document Tokens 总和`。单条超限直接返回 HTTP 400，**不会自动截断**。

> **注意**：`gte-rerank` 将于 2026 年 05 月 30 日下线，官方推荐迁移到 `qwen3-rerank`。新项目请直接选用 qwen3 系列。

## 二、关键参数

### 文本向量（同步）

- `model`（必选）：模型名称。
- `input`（必选）：string、array\<string\> 或 file，长度与批量受模型限制。
- `dimensions`（可选）：指定输出维度，默认 1024。仅 qwen3.7-text-embedding、text-embedding-v3/v4 支持；2560 仅 qwen3.7 可用，2048/1536 在 v3/v4 中仅 v4 可用。
- `encoding_format`（可选）：`float` 或 `base64`。
- `text_type`（DashScope 侧）：`document`（默认）或 `query`。非对称检索任务建议区分查询与底库文本；聚类、分类等对称任务用默认值即可。

> **注意**：`encoding_format=base64` 并非总能生效。老网关无论传什么值都只返回 float；新网关下长请求会被内部路由到老网关，同样只返回 float。依赖 base64 传输压缩的实现需做好降级处理。

### 多模态向量

- `contents`：输入元素列表，元素类型包括 `text`、`image`、`video`、`multi_images`。
- `enable_fusion`：仅 `qwen3-vl-embedding` 支持，置 true 生成融合向量。
- `dimension`：输出维度，`multimodal-embedding-v1` 不支持。
- 图片支持 URL 或 Base64；**视频仅支持 URL**。

### Rerank

- `input.query`（必选）：字符串；`qwen3-vl-rerank` 还支持 `{"text": ...}` / `{"image": ...}` 对象格式。
- `input.documents`（必选）：字符串数组；`qwen3-vl-rerank` 支持 `{"text"|"image"|"video": ...}` 字典元素。
- `parameters.top_n`：返回前 N 条，默认全部；大于文档总数时返回全部。
- `parameters.return_documents`：默认 `false`，支持 gte-rerank-v2、qwen3-rerank、qwen3-vl-rerank。
- `parameters.instruct`：自定义排序任务指令，仅 qwen3.7-text-rerank、qwen3-rerank、qwen3-vl-rerank 生效，建议用英文书写。默认为问答检索策略 `"Given a web search query, retrieve relevant passages that answer the query."`；FAQ 匹配等场景可改为 `"Retrieve semantically similar text."`。
- `parameters.fps`：仅 qwen3-vl-rerank，视频抽帧频率，取值 (0, 5]，默认 1.0。

## 三、使用方式

### 前置准备

获取并配置 API Key 到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时安装 DashScope SDK 或 OpenAI SDK。

### 同步文本向量（OpenAI 兼容）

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

HTTP endpoint：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings`。`{WorkspaceId}` 需替换为真实业务空间 ID。

### 批处理文本向量（仅异步）

两步式调用：

1. 创建任务：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding`，请求头必须带 `X-DashScope-Async: enable`，body 中 `input.url` 指向一行一条文本的文件。
2. 轮询结果：`GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}`。

任务状态枚举：`PENDING` / `RUNNING` / `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN`。成功后从 `output.url` 下载向量结果。

### 多模态向量

`POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding`，在 `contents` 中按模态传入文本、图片 URL/Base64 或视频 URL。

### Rerank

`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank`

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
    "model": "qwen3-rerank",
    "input": {
        "query": "什么是文本排序模型",
        "documents": ["文本排序模型根据相关性对候选文本排序", "量子计算是前沿领域"]
    },
    "parameters": {"top_n": 2, "return_documents": true}
}'
```

`qwen3-rerank` 与 `qwen3.7-text-rerank`  additionally 提供 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，便于从既有生态迁移。

## 四、限制与注意事项

**输入与容量**

- 各模型的行数、单行 Token、文件大小限制差异很大，切换模型时必须重新核对，不要按最大值统一编码。
- Rerank 单条超限返回 400 而非截断，长文档需在业务侧自行切分。
- 多模态视频一律只接受 URL，不接受 Base64。

**批处理限流**

- 任务下发接口 RPS 限制为 1。
- 排队中 + 运行中的作业总数不超过 50 个；同时并发运行的作业最多 3 个，其余排队等待。
- `task_id` 及结果数据仅保留 **24 小时**，超时自动清除，务必及时落盘。

> **注意**：批处理文档中查询结果的响应字段 `url` 被描述为"模型生成图片的URL地址"，并提示"请您务必及时保存生成的图像"。这是从图像生成文档沿用的措辞，实际返回的是文本向量结果文件的下载地址，不是图片。

**地域差异**

- 北京与新加坡的可用模型集合、价格、免费额度均不同：新加坡无免费额度，且不提供 v1/v2 及 flash 系列文本向量模型。
- 新加坡地域需将 base_url 中的 `cn-beijing` 换为 `ap-southeast-1`。
- 多模态接口的 HTTP endpoint 仍为 `dashscope.aliyuncs.com`，与文本向量的 `{WorkspaceId}.<region>.maas.aliyuncs.com` 形式不一致，接入时注意区分。

**免费额度**

- 北京地域 qwen3.7-text-embedding、qwen3.7-text-embedding-flash、text-embedding-v4 各有 100 万 Token 免费额度，有效期为开通百炼后 90 天；text-embedding-async-v2 为 2000 万 Token / 90 天。
- v1/v2/v3、text-embedding-async-v1、qwen2.5-vl-embedding 等无免费额度。

**选型建议**

- 新建文本检索链路优先 qwen3.7-text-embedding（长上下文 128K）或 text-embedding-v4；成本敏感场景用 flash 版本。
- 需要低维存储时用 `dimensions` 降维，而不是换回旧模型。
- 跨模态检索优先 qwen3-vl-embedding；纯独立向量、低成本场景可用 tongyi-embedding-vision-flash-2026-03-06。
- Rerank 默认按问答检索策略打分，FAQ 相似度匹配等非问答场景务必显式设置 `instruct`，否则相关性分数会明显偏低。

## 来源文档

- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)



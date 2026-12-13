# vector and sort

百炼平台的「向量与排序」能力包含三类模型：通用文本向量（Text Embedding）、多模态向量（Multimodal Embedding）和排序模型（Rerank）。前者负责把文本/图片/视频映射到统一语义空间用于召回，后者对召回结果做二次精排，二者组合构成典型的检索/RAG 链路。本页汇总各类模型的能力边界、关键参数、调用方式与限制，细节以 [向量与排序](../../raw/model-api-reference/vector-and-sort.md) 下的各 API 详情页为准。

## 一、能力分类与入口

| 能力 | 用途 | 接口文档 |
| --- | --- | --- |
| 通用文本向量（同步） | 实时语义检索、聚类、分类、推荐 | [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) |
| 通用文本向量（批处理） | 大规模离线建库，按文件 URL 提交异步任务 | [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) |
| 多模态向量 | 以文搜图、以图搜视频、跨模态相似度 | [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) |
| 文本/多模态排序 | 召回后精排，提升 RAG 准确率 | [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) |

目录页 [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) 仅作为同步/批处理两个子页的索引。

## 二、支持的模型

### 2.1 通用文本向量（同步）

北京地域：

| 模型 | 可选维度（默认值） | 最大行数 | 单行最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560 / 2048 / 1536 / **1024** / 768 / 512 / 256 | 20 | 128,000 |
| qwen3.7-text-embedding-flash | **1024** / 768 / 512 / 256 | 20 | 128,000 |
| text-embedding-v4 | 2048 / 1536 / **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 |
| text-embedding-v3 | **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 |

新加坡地域仅提供 qwen3.7-text-embedding、text-embedding-v4、text-embedding-v3，且无免费额度。

> **注意**：text-embedding-v3 的可选维度在两个地域不一致——北京支持 1024/768/512/256/128/64，新加坡仅支持 1024/768/512。跨地域迁移建库脚本时需校验 `dimensions`，否则同一份代码在另一地域会报错或产出不同维度的向量。

### 2.2 通用文本向量（批处理）

| 模型 | 维度 | 单次最大行数 | 单行最大 Token | 数据类型 |
| --- | --- | --- | --- | --- |
| text-embedding-async-v2 | 1536（固定） | 100,000 | 2,048 | float32 |
| text-embedding-async-v1 | 1536（固定） | 100,000 | 2,048 | float32 |

输入文件大小不超过 200 MB，一行一条文本。任务下发接口 RPS 限制为 1；排队中 + 运行中作业总数不超过 50 个，同时并发运行不超过 3 个。

### 2.3 多模态向量

| 模型 | 默认维度 | 向量类型 | 文本长度 | 备注 |
| --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 / 融合 | 32,000 Token | `enable_fusion=true` 开启融合；图片 ≤10 MB，视频 ≤50 MB |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 32,000 Token | 每类模态最多出现 1 次，不支持多图 |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 / 融合 | 1,024 Token | 多图最多 64 张；视频 ≤50 MB，H.264/H.265 |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 / 融合 | 1,024 Token | 同上 |
| tongyi-embedding-vision-plus | 1152 | 仅独立 | 1,024 Token | 多图最多 8 张，单图 ≤3 MB，视频 ≤10 MB |
| tongyi-embedding-vision-flash | 768 | 仅独立 | 1,024 Token | 同上 |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 512 Token | 不支持 `dimension` 参数 |

- **独立向量**：`contents` 中每个输入各生成 1 个向量，适合以图搜图、以文搜图。
- **融合向量**：所有输入融合为 1 个向量，适合「商品图 + 描述」整体表征。qwen3-vl-embedding 用 `enable_fusion` 开关；2026-03-06 版本通过把 text/image/video 放进同一个 content 对象实现。
- 所有模态向量位于同一语义空间，可直接用余弦相似度比较。

> **注意**：`tongyi-embedding-vision-plus` / `flash` 的**不带日期后缀版本仅支持独立向量**，融合能力只在 `-2026-03-06` 快照版本上提供；旧文档中「多模态模型均支持融合」的说法已过时，选型时务必锁定带日期的模型名。

### 2.4 排序模型（Rerank）

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议） |
| qwen3-rerank | 500 | 4,000 | 120,000 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 |

请求总 Token 计算公式：`Query Tokens × Document 数量 + Document Tokens 总和`。单条超限直接返回 HTTP 400，**不会自动截断**。

> **注意**：`gte-rerank` 将于 2026-05-30 下线，官方推荐迁移到 `qwen3-rerank`。存量代码中若仍写死 `gte-rerank`，需提前替换；`gte-rerank-v2` 与 `gte-rerank` 是不同模型名，请确认实际调用的是哪一个。

## 三、关键参数

### 3.1 文本向量（同步）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `model` | string，必选 | 模型名 |
| `input` | string / array&lt;string&gt; / file，必选 | 待向量化文本，长度与批量上限见上表 |
| `dimensions` | integer，可选 | 输出维度，默认 1024；仅 qwen3.7 系列、v3、v4 支持 |
| `encoding_format` | string，可选 | `float` 或 `base64` |

> **注意**：`dimensions` 的参数说明称 2048/1536「仅适用于 text-embedding-v4」，但同页模型概览表中 qwen3.7-text-embedding 也列出了 2048/1536/2560。以模型概览表为准，参数说明段落滞后于模型上线。

> **注意**：`encoding_format=base64` 不保证生效。老网关无论传什么都只返回 `float`；新网关下短请求按设置返回，长请求会被内部路由到老网关从而只返回 `float`。客户端解析逻辑必须同时兼容两种返回格式。

### 3.2 文本向量（批处理）

- Header `X-DashScope-Async: enable` **必选**，缺失会报 `current user api does not support synchronous calls`。
- `input.url`：待处理文本文件的 HTTP URL，一行一条。
- `parameters.text_type`：`document`（默认）/ `query`。检索这类非对称任务建议区分查询与底库；聚类、分类等对称任务用默认值即可。
- 响应 `output.task_id` / `task_status`（PENDING / RUNNING / SUCCEEDED / FAILED / CANCELED / UNKNOWN），`usage.total_tokens` 为计费 Token 数。

### 3.3 Rerank

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `query` | input | string；qwen3-vl-rerank 支持 `{"text": ...}` / `{"image": ...}` |
| `documents` | input | 字符串数组；qwen3-vl-rerank 支持 `{"text"/"image"/"video": ...}` |
| `top_n` | parameters | 返回前 N 条，默认全部；大于总数时返回全部 |
| `return_documents` | parameters | 是否回传原文，默认 `false`；支持 gte-rerank-v2、qwen3-rerank、qwen3-vl-rerank |
| `instruct` | parameters | 自定义排序任务指令，仅 qwen3.7-text-rerank / qwen3-rerank / qwen3-vl-rerank 生效，建议用英文 |
| `fps` | parameters | 仅 qwen3-vl-rerank，视频抽帧频率，取值 (0, 5]，默认 1.0 |

`instruct` 常用两种策略：
- 问答检索（默认）：`Given a web search query, retrieve relevant passages that answer the query.`
- 语义相似度：`Retrieve semantically similar text.`（适合 FAQ 相似问匹配）

> **注意**：Rerank 请求体文档统一写「query 最大长度不能超过 4,000 个 Token」，但模型概览中 qwen3.7-text-rerank 的单条上限为 30,000 Token。以模型概览表为准，4,000 是早期模型的通用描述。

## 四、使用方式

### 4.1 前置条件

获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时安装 DashScope SDK 或 OpenAI SDK。

### 4.2 Endpoint

| 接口 | Endpoint |
| --- | --- |
| 文本向量（OpenAI 兼容） | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings` |
| 文本向量批处理（创建） | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding` |
| 批处理结果查询 | `GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}` |
| 多模态向量 | `POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding` |
| Rerank | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank` |

`{WorkspaceId}` 需替换为真实业务空间 ID；新加坡地域将 `cn-beijing` 替换为 `ap-southeast-1`。

> **注意**：多模态向量文档仍使用旧域名 `dashscope.aliyuncs.com`，而文本向量与 Rerank 已迁移到 `{WorkspaceId}.<region>.maas.aliyuncs.com`。新接入建议统一使用带业务空间 ID 的新域名，旧域名属于历史写法。

### 4.3 文本向量（OpenAI 兼容，Python）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="衣服的质量杠杠的，很漂亮",
    dimensions=1024,
    encoding_format="float",
)
print(resp.model_dump_json())
```

### 4.4 批处理建库（两步）

```bash
# 1. 创建任务
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -H 'X-DashScope-Async: enable' \
  -d '{
    "model": "text-embedding-async-v2",
    "input": {"url": "https://example.com/corpus.txt"},
    "parameters": {"text_type": "document"}
  }'

# 2. 轮询结果
curl -X GET 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 4.5 Rerank 精排

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-rerank",
    "input": {
      "query": "什么是文本排序模型",
      "documents": [
        "文本排序模型根据文本相关性对候选文本进行排序",
        "量子计算是计算科学的一个前沿领域"
      ]
    },
    "parameters": {
      "top_n": 2,
      "instruct": "Given a web search query, retrieve relevant passages that answer the query."
    }
  }'
```

`qwen3-rerank` 与 `qwen3.7-text-rerank`  additionally 支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，便于从 OpenAI 生态迁移。

## 五、限制与注意事项

1. **维度不可混用**：同一向量库中必须使用同一模型、同一 `dimensions`。切换模型或维度需全量重建索引。
2. **超长不截断**：Rerank 单条超限返回 HTTP 400；文本向量超长同样会报错，需在业务侧自行分片。
3. **批处理结果 24 小时过期**：`task_id` 查询有效期与结果文件保留期均为 24 小时，超时自动清除，必须及时下载落盘。
4. **批处理并发受限**：单用户并发运行 3 个、排队+运行总数 50 个，下发接口 RPS=1，大规模建库需做任务调度与退避重试。
5. **多模态输入约束**：视频仅支持 URL（不支持 Base64）；图片支持 URL 或 Base64。qwen3-vl-embedding 单次内容元素 ≤20，图片 ≤10、视频 ≤1；multimodal-embedding-v1 图片/视频各 ≤1、文本 ≤20 且共享 20 条总上限。
6. **地域差异**：模型可用列表、可选维度、单价与免费额度在北京/新加坡不同，新加坡多数模型无免费额度。
7. **免费额度有效期**：文本向量与部分多模态模型为开通后 90 天内 100 万 Token（批处理 async-v2 为 2000 万 Token），过期按量计费。
8. **计费口径**：Rerank 与 Embedding 均按输入 Token 计费，Rerank 的 Query 会随每个 Document 重复计入，控制候选集大小可显著降本。

> **注意**：批处理接口响应字段文档中，`output.url` 被描述为「模型生成图片的 URL 地址」，成功响应示例还提示「请您务必及时保存生成的图像」。这是从图像生成接口复用的模板文案，实际返回的是**向量结果文件**的下载 URL，属于文档描述错误，不影响接口行为。

## 来源文档

- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)



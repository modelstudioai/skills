# vector and sort

百炼平台的向量与排序（Vector & Sort）能力包含三类模型：通用文本向量（Text Embedding）、多模态向量（Multimodal Embedding）和排序模型（Rerank）。文本/多模态向量将输入映射到统一语义空间，用于检索、聚类、分类；Rerank 在召回之后做二次精排，是 RAG 链路中提升准确率的关键环节。整体入口见 [向量与排序](../../raw/model-api-reference/vector-and-sort.md)。

## 一、支持的模型

### 1. 通用文本向量

同步接口支持 OpenAI 兼容与 DashScope 两种协议，详见 [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md)。

| 模型 | 可选维度（默认） | 单次最大行数 | 单行最大 Token | 单价/千 Token（北京） |
| --- | --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560 / 2048 / 1536 / **1024** / 768 / 512 / 256 | 20 | 128,000 | 0.0005 元（Batch 0.00025） |
| qwen3.7-text-embedding-flash | **1024** / 768 / 512 / 256 | 20 | 128,000 | 0.000125 元（Batch 0.000063） |
| text-embedding-v4 | 2048 / 1536 / **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 | 0.0005 元 |
| text-embedding-v3 | **1024** / 768 / 512 / 256 / 128 / 64 | 10 | 8,192 | 0.0005 元 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 | 0.0007 元 |

批处理（异步）接口仅支持 `text-embedding-async-v2` / `v1`，固定 1536 维、float32，单文件最多 100,000 行、单行 2,048 Token、文件 ≤ 200MB，参数与限流见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)。

> **注意**：新加坡地域的 `text-embedding-v3` 仅支持 1024 / 768 / 512 三种维度，且不提供 `qwen3.7-text-embedding-flash`、`text-embedding-v1/v2`；跨地域迁移时需校验 `dimensions` 取值。

### 2. 多模态向量

将文本、图片、视频编码到同一语义空间，可直接用余弦相似度做跨模态匹配。完整规格见 [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md)。

| 模型 | 默认维度 | 向量类型 | 文本上限 | 图片 / 视频限制 |
| --- | --- | --- | --- | --- |
| qwen3-vl-embedding | 2560 | 独立 + 融合（`enable_fusion=true`） | 32,000 Token | 图 ≤10MB；视频 ≤50MB |
| qwen2.5-vl-embedding | 1024 | 仅融合 | 32,000 Token | 图 ≤5MB；视频 ≤50MB |
| tongyi-embedding-vision-plus-2026-03-06 | 1152 | 独立 + 融合 | 1,024 Token | 多图最多 64 张，单张建议 ≤5MB（最大 10MB）；视频 ≤50MB，H.264/H.265 |
| tongyi-embedding-vision-flash-2026-03-06 | 768 | 独立 + 融合 | 1,024 Token | 同上 |
| tongyi-embedding-vision-plus / flash | 1152 / 768 | 仅独立 | 1,024 Token | 多图最多 8 张，单张 ≤3MB；视频 ≤10MB |
| multimodal-embedding-v1 | 1024（固定） | 仅独立 | 512 Token | 图 ≤3MB；视频 ≤10MB |

- **独立向量**：每个 content 元素各生成一个向量，适合以文搜图、以图搜图。
- **融合向量**：所有输入合成一个向量，适合"商品图 + 描述"整体表征。`qwen3-vl-embedding` 用 `enable_fusion` 开关；`*-2026-03-06` 版本通过把 text/image/video 放进同一个 content 对象实现。
- 视频仅支持 URL；图片支持 URL 或 Base64。

### 3. 排序模型（Rerank）

对召回文档做精排，接口与参数见 [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md)。

| 模型 | 最大文档数 | 单条最大 Token | 请求最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-rerank | 500 | 30,000 | 120,000（建议值） |
| qwen3-rerank | 500 | 4,000 | 120,000 |
| gte-rerank-v2 | 500 | 4,000 | 30,000 |
| qwen3-vl-rerank | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 |

请求 Token 计算公式：`Query Tokens × Document 数量 + Document Tokens 总和`。单条超限直接返回 HTTP 400，**不会自动截断**。

> **注意**：`gte-rerank` 将于 2026-05-30 下线，新项目请直接使用 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

## 二、关键参数

**通用文本向量（OpenAI 兼容）**
- `model`：模型名。
- `input`：string / array&lt;string&gt; / file，长度受上表约束。
- `dimensions`：输出维度，仅 qwen3.7 系列、v3、v4 支持；v1/v2 固定 1536。
- `encoding_format`：`float` 或 `base64`。
- `text_type`（DashScope）：`document`（默认）或 `query`。非对称检索场景务必区分：入库用 `document`，查询用 `query`；聚类/分类等对称任务保持默认。

> **注意**：`encoding_format=base64` 并非总生效——老网关一律返回 float；新网关下长请求会内部路由到老网关，同样只返回 float。客户端需按 float 兜底解析。

**批处理接口**
- Header `X-DashScope-Async: enable` 必填，缺失会报 `current user api does not support synchronous calls`。
- `input.url`：待向量化文本文件的 HTTP URL，一行一条。

**多模态向量**
- `contents`：元素列表，每项为 `{"text": ...}` / `{"image": ...}` / `{"video": ...}` / `{"multi_images": [...]}`。
- `enable_fusion`：仅 `qwen3-vl-embedding`。
- `dimension`：`multimodal-embedding-v1` 不支持，固定 1024。

**Rerank**
- `input.query`：字符串；`qwen3-vl-rerank` 还可传 `{"text": ...}` 或 `{"image": ...}`。
- `input.documents`：字符串数组；`qwen3-vl-rerank` 支持 `{"text"|"image"|"video": ...}` 混合。
- `parameters.top_n`：返回前 N 条，默认全部。
- `parameters.return_documents`：默认 `false`（省流量），支持 gte-rerank-v2 / qwen3-rerank / qwen3-vl-rerank。
- `parameters.instruct`：自定义任务指令，仅 qwen3.7-text-rerank / qwen3-rerank / qwen3-vl-rerank 生效，建议英文书写。默认为问答检索；FAQ 匹配可改为 `"Retrieve semantically similar text."`。
- `parameters.fps`：仅 `qwen3-vl-rerank`，视频抽帧频率，范围 (0, 5]，默认 1.0。

## 三、使用方式

前置条件统一为：获取 API Key → 配置到环境变量 `DASHSCOPE_API_KEY` → （SDK 调用时）安装 DashScope SDK。

**Endpoint 一览（北京，`{WorkspaceId}` 替换为业务空间 ID）**

| 能力 | Endpoint |
| --- | --- |
| 文本向量（OpenAI 兼容） | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings` |
| 文本向量批处理（创建任务） | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding` |
| 批处理结果查询 | `GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}` |
| 多模态向量 | `POST https://dashscope.aliyuncs.com/api/v1/services/embeddings/multimodal-embedding/multimodal-embedding` |
| Rerank | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank` |

新加坡地域将 `cn-beijing` 替换为 `ap-southeast-1`。`qwen3-rerank` 与 `qwen3.7-text-rerank` 另提供 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。

**文本向量（Python，OpenAI SDK）**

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

**批处理两步流程**

```bash
# 1. 创建任务，返回 task_id
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -H 'X-DashScope-Async: enable' \
  -d '{"model":"text-embedding-async-v2","input":{"url":"https://.../texts.txt"},"parameters":{"text_type":"document"}}'

# 2. 轮询任务状态，SUCCEEDED 后从 output.url 下载结果
curl -X GET "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/$TASK_ID" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

任务状态枚举：`PENDING / RUNNING / SUCCEEDED / FAILED / CANCELED / UNKNOWN`。

**Rerank**

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/rerank/text-rerank/text-rerank' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "qwen3-rerank",
    "input": {
      "query": "什么是文本排序模型",
      "documents": ["文本排序模型根据相关性对候选文本排序", "量子计算是前沿领域"]
    },
    "parameters": {"top_n": 2, "return_documents": true}
  }'
```

## 四、限制与注意事项

- **批处理并发**：任务下发接口 RPS = 1；排队 + 运行中的作业总数 ≤ 50，同时并发运行 ≤ 3，其余排队等待。
- **结果保留期**：批处理 `task_id` 与结果 URL 仅保留 **24 小时**，超时自动清除，必须及时落盘。
- **免费额度**：qwen3.7 系列、text-embedding-v4、qwen3-vl-embedding 等为 100 万 Token（开通后 90 天内）；text-embedding-async-v2 为 2000 万 Token；v1/v2/v3、qwen2.5-vl-embedding 等无免费额度。新加坡地域文本向量普遍无免费额度。
- **维度不可混用**：不同模型、不同 `dimensions` 产出的向量不在同一空间，索引与查询必须使用完全一致的模型与维度配置。
- **多模态请求条数**：`qwen3-vl-embedding` 单次元素总数 ≤ 20（图片 ≤10、视频 ≤1）；`qwen2.5-vl-embedding` 每种类型最多出现 1 次；`*-2026-03-06` 版本元素 ≤20、图片总数 ≤64、视频 ≤8；`multimodal-embedding-v1` 图片/视频各 ≤1、文本 ≤20。
- **语种覆盖差异大**：qwen3.7 系列支持 201 种语言方言，v4 为 100+ 且含编程语言，v1 仅 6 种；多模态侧 `tongyi-embedding-vision-plus/flash`（非 2026 版）与 `multimodal-embedding-v1` 仅支持中英文。选型前先核对语种。
- **Rerank 不截断**：超长输入直接报错，需在业务侧自行分片或裁剪。

> **注意**：[批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) 中查询结果的 `output.url` 字段被描述为"模型生成图片的URL地址"、并提示"请您务必及时保存生成的图像"，这与文本向量场景不符，应为文档沿用图像任务模板导致的笔误——该 URL 实际指向向量结果文件。

## 来源文档

- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)



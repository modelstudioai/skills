# rag api rag api knowledge base

百炼 RAG API 的知识库（Knowledge Base / Index）管理接口，覆盖知识库的创建并导入、列表查询、更新、删除以及存储与 QPS 监控。所有接口均为业务空间级 REST 端点，统一使用 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com` 作为 BASE_URL，通过 `Authorization: Bearer $BAILIAN_API_KEY` 鉴权。本页汇总各接口的端点、关键参数与易踩坑点，详细字段以各原始文档为准。

## 接口总览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建知识库并导入 | `POST /api/v1/indices/rag/index/create_v2` | 合并 CreateIndex + SubmitIndexJob，一步建库并导入文件 |
| 查询知识库列表 | `GET /api/v1/indices/rag/index/list` | 分页查询，支持按名称模糊过滤 |
| 更新知识库 | `POST /api/v1/indices/rag/index/update` | 改名称、描述、重排阈值，开关/修改 Wiki |
| 删除知识库 | `POST /api/v1/indices/rag/index/delete` | 不可逆，连带删除文档、切片与索引 |
| 获取监控数据 | `POST /api/v1/indices/rag/index/monitor` | 存储用量与 QPS 统计 |

入口目录见 [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)。调用前需先获取 API Key 与业务空间 ID 并完成鉴权配置。

## 支持的知识库类型与模型

### 类型与场景组合

`knowledgeType` 与 `knowledgeScene` **必须同时提供或同时省略**；同时省略时系统按 `structureType` 采用默认配置。

| knowledgeType | structureType | 可用 knowledgeScene |
| --- | --- | --- |
| `document`（文档搜索） | `unstructured` | `basic_document_qa`、`visual_perception_qa`、`lite_document_qa` |
| `table`（数据查询） | `structured` | `basic_table_qa` |
| `image`（图片问答） | `unstructured` | `image_qa` |
| `multimedia`（音视频搜索） | `unstructured` | `basic_multimedia_qa` |

约束要点：

- `lite_document_qa` 仅支持 `sinkType=BUILT_IN`，用 `DEFAULT` 会报 `Lite Rag only supports BUILT_IN sink type`。
- `visual_perception_qa`、`image_qa` 必须传 `multimodalEmbeddingModelName`（如 `qwen3-vl-embedding`），否则报 `invalid multi embedding model`。
- 类型与结构不匹配报 `knowledgeType and structureType do not match`；只传其中一个报 `knowledgeType and knowledgeScene cannot be empty`。

> **注意**：`document` 类型下的 `visual_document_qa`（图文并茂回复）接口仍接受该取值，但控制台已下线该入口，新建知识库不建议使用。详见 [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。

### 模型选择

| 用途 | 参数 | 可选值 / 默认值 |
| --- | --- | --- |
| 文本向量 | `embeddingModelName` | `text-embedding-v3`（基础文档问答默认）、`text-embedding-v4`、`qwen3.7-text-embedding` |
| 多模态向量 | `multimodalEmbeddingModelName` | `qwen3-vl-embedding`；视觉理解/图片问答必填，音视频可选 |
| 重排序 | `rerankModelName` | `qwen3-rerank`（默认）、`qwen3-rerank-hybrid`；`gte-rerank`、`gte-rerank-hybrid` 后续停止更新，不建议使用 |
| Wiki 抽取 | `wikiConfig.extraction.synthesisModelId` | `qwen3.8-flash`、`qwen3.8-max`、`qwen3.7-plus`（区分大小写，不可空白） |

## 关键参数

### 创建：导入来源与存储

- `sourceType`（必填）决定校验分支：`DATA_CENTER_FILE` → 必传 `docIds`；`DATA_CENTER_CATEGORY` → 必传 `categoryIds`；`DATA_CENTER_STRUCTURED_TABLE` → 必传 `tableIds` + `columns`。`dataSources[].sourceType` **不能替代**顶层 `sourceType`。
- `docIds` 来自 addFile 返回的 `fileId` 或 listFile 查询结果；单次建议不超过 10000 个文件。
- `sinkType`：`DEFAULT` / `BUILT_IN` 为平台内置向量存储；`ADB` 需同时传 `sinkInstanceId` 和 `sinkRegion`。
- 规格：`pipelineCommercialType` 取 `standard`（默认）或 `enterprise`；旗舰版必填 `pipelineCommercialCu`（1–200）。

> **注意**：文件 ID 的参数名是 `docIds`，不是 `file_ids` 或 `fileIds`；但校验失败时错误信息里显示的却是 `file_ids`，排查时不要被误导。

### 创建：切片与检索

| 参数 | 默认 | 范围 / 约束 |
| --- | --- | --- |
| `chunkMode` | `auto` | `length`、`page`、`regex`、`h1`~`h5` |
| `chunkSize` | 500 | 1–6000，建议 300–800；小于 100 时须设置更小的 `overlapSize` |
| `overlapSize` | 100 | 0–1024，且必须小于 `chunkSize` |
| `separator` | — | 仅 `chunkMode=regex` 时必填，如 `(?<=。)` |
| `rerankMinScore` | 0.01 | 0.01–1.00 |
| `rerankTopN` | 5 | 1–20，作为后续 Retrieve 的默认值，可被请求中的 `RerankTopN` 覆盖 |
| `sparseSimilarityTopK` / `denseSimilarityTopK` | 100 / 100 | 各 0–100，两者之和 ≤ 200，且基础文档问答下须 ≥ `rerankTopN` |
| `enableRewrite` | `true` | 多轮对话改写 |
| `rerankMode` | `qa` | `qa` / `similar` / `custom`（`custom` 时配 `rerankInstruct`） |

`metaExtractColumns` 最多 5 个字段，支持 `constant`、`variable`、`custom_prompt`、`regular`、`keywords` 五种取值方式，`enableSearch` / `enableLlm` 控制是否参与检索与模型输入。**仅在创建时生效，建库后无法通过更新接口补配**。

### 更新：可改字段极少

[更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) 仅支持 `id`、`name`、`description`、`rerankMinScore` 及 Wiki 相关字段。`DenseSimilarityTopK`、`SparseSimilarityTopK`、`PipelineCommercialType` 等为 POP 专有字段，REST 接口不支持，请勿传入。

> **注意**：三个接口对"知识库 ID"的参数命名不一致——更新用 `id`，删除用 `index_id`，监控用 `indexId`；创建接口返回的是 `data.pipelineId`。跨接口串写代码时需逐个核对。

### 监控：时间戳单位

`startTimestamp` / `endTimestamp` 为**秒级** Unix 时间戳（非毫秒），字符串或整数均可，查询跨度最长 30 天。返回 `storageMonitorData`（`indexStorageLimit` / `indexStorageUsage`，单位 GB）与 `qpsMonitorData`（`peakQps`、`totalRequests`、`avgQpsOfActiveSeconds` 及按窗口聚合的 `monitorData`）。参数细节见 [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md)。

> **注意**：监控接口的时间戳是秒级，而更新接口响应中的 `created_at` / `updated_at` 是毫秒级，同一套 API 内单位不统一，做时间换算时务必区分。

## 使用方式

### 创建图片问答知识库

```json
{
  "name": "image-kb",
  "structureType": "unstructured",
  "knowledgeType": "image",
  "knowledgeScene": "image_qa",
  "sinkType": "BUILT_IN",
  "sourceType": "DATA_CENTER_FILE",
  "multimodalEmbeddingModelName": "qwen3-vl-embedding",
  "docIds": ["your-file-id"]
}
```

创建成功返回知识库 ID（`data.pipelineId`）与导入任务 ID（`data.ingestionId`）。

### 分页查询列表

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "page_number=1" \
  -d "page_size=20"
```

query 参数：`page_number`（默认 1）、`page_size`（1–100，默认 10）、`pipeline_name`（名称模糊过滤，1–20 字符）。响应 `data.rows` 返回嵌入模型、重排配置、切片参数、`sinkType`、`metaExtractColumns` 等完整配置，可用于建库后的配置核对，字段清单见 [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)。

### 更新与删除

```bash
# 更新基本信息
curl -X POST "$BASE_URL/api/v1/indices/rag/index/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"id":"your-kb-id","rerankMinScore":0.01}'

# 删除（不可逆）
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"your-kb-id"}'
```

删除会一并移除该知识库下所有文档、切片与索引数据且无法恢复，调用前确认已无业务依赖，参见 [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md)。

### Wiki 与本体知识图谱

开启条件：`pipelineCommercialType=enterprise` 且 `knowledgeScene=basic_document_qa`。可在创建时随建库开启，也可通过更新接口开关。

- 开启时 `wikiEnabled=true`、`wikiAutoUpdate=true`（当前仅支持自动更新模式）、`wikiConfig.extraction` 必填，其中 `synthesisModelId` 与 `extractionGranularity`（`focused` / `standard` / `exhaustive`，无默认值）必传。
- `contentInstructions`、`extractionInstructions` 各不超过 4000 Unicode 字符；更新时空串表示清空，不传表示不修改。
- 开启与生成均为异步：创建接口返回成功仅代表受理。开启暂无状态查询接口，可通过查询 Agent 列表（`search_type=wiki`）确认服务已发布后再检索，生成进度用查询生成进度接口查看。

常见错误码：`Index.WikiEditionNotSupported`（非旗舰版）、`Index.WikiSceneNotSupported`（场景不符）、`Index.WikiConfigInvalid`（配置键非法）、`Index.WikiOperationConflict`（409，开关中冲突）、`Index.BadRequest.EmptyInput`（`wikiConfig` 传空对象 `{}`）。

## 限制与注意事项

- **关闭 Wiki 是破坏性操作**：会删除全部 Wiki Page 与本体知识图谱，含人工编辑内容和版本历史，不可恢复；重新开启需重传完整配置、全量重新生成并再次计费，Page ID 全新且从 V1 开始。检索服务实例与 `agent_id` 保留，重新开启完成后自动恢复可用。
- **关闭后重新开启不保留原配置**，必须重新提供完整 `wikiConfig.extraction`，否则报 `WikiConfigInvalid`；未开启状态下只传 `wikiConfig` 不传 `wikiEnabled` 会返回成功但静默不生效。
- **不支持自动同步**：创建接口传 `dataSync:true` 不生效。类目新增文件后需调用提交导入任务按类目追加；同名重新上传可能生成新文件 ID，不会替换旧文档；数据集中移除文件也不会从知识库删除，需两侧分别删除。
- **不要照抄控制台报文**：控制台走内部网关与专用参数（如 `dataType`、`cornerstoneParam`、`chunkOverlap`），与公开 API 的鉴权、端点、参数契约不同。`createIndexType`、`channelType` 暂不开放，请勿传入。
- **结构化数据最小参数组合**为 `sourceType=DATA_CENTER_STRUCTURED_TABLE` + `tableIds` + `columns`；`connectId`（替代旧字段 `datasourceCode`）、`database`、`table` 仅用于自定义数据库来源，不能用它们替代 `tableIds`。`tableIds` 传多个时仅取第一个。
- **元数据过滤在调用侧**：`enableSearch` / `enableLlm` 与查询时的 `metadata_filter` 作用不同，按元数据过滤需在应用调用的 `rag_options` 中同时指定 `pipeline_ids` 和 `metadata_filter`。
- 通用错误：400 `Index.InvalidParameter`（参数缺失或非法）、401 `InvalidApiKey`（API Key 无效或缺失）。排查问题时请提供响应中的 `request_id`。

## 来源文档

- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)



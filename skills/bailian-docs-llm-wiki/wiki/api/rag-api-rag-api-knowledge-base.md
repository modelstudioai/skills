# rag api rag api knowledge base

百炼 RAG API 的知识库管理模块提供知识库的创建、查询、更新、删除及监控能力，覆盖文档搜索、数据查询、图片问答和音视频搜索四种知识库类型。所有接口基于 REST 风格，通过业务空间专属域名调用，使用 Bearer Token 鉴权。本页汇总各接口的端点、关键参数与易错点，便于开发者快速集成。

## 接口总览

| 操作 | 方法 | 端点 |
| --- | --- | --- |
| 创建知识库并导入 | POST | `/api/v1/indices/rag/index/create_v2` |
| 查询知识库列表 | GET | `/api/v1/indices/rag/index/list` |
| 更新知识库 | POST | `/api/v1/indices/rag/index/update` |
| 删除知识库 | POST | `/api/v1/indices/rag/index/delete` |
| 获取监控数据 | POST | `/api/v1/indices/rag/index/monitor` |

**通用约定：**
- `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，请求头携带 `Authorization: Bearer $BAILIAN_API_KEY`。
- 前提：已获取 API Key 和业务空间 ID 并完成鉴权配置。
- 成功响应统一包含 `code=Success`、`status_code=200`、`request_id`（排查问题时请提供）。

完整接口目录见[知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)。

## 支持的知识库类型与模型

### 知识库类型与场景

`knowledgeType` 与 `knowledgeScene` 必须**同时提供或同时省略**；同时省略时系统按 `structureType` 采用默认配置。

| knowledgeType | structureType | 可用 knowledgeScene |
| --- | --- | --- |
| `document`（文档搜索） | `unstructured` | `basic_document_qa`、`visual_perception_qa`、`lite_document_qa` |
| `table`（数据查询） | `structured` | `basic_table_qa` |
| `image`（图片问答） | `unstructured` | `image_qa` |
| `multimedia`（音视频搜索） | `unstructured` | `basic_multimedia_qa` |

场景约束：
- `lite_document_qa` 要求 `sinkType=BUILT_IN`，用 `DEFAULT` 会报错。
- `visual_perception_qa` 和 `image_qa` 必须传 `multimodalEmbeddingModelName`（如 `qwen3-vl-embedding`），否则报 `invalid multi embedding model`。

> **注意**：`document` 类型下的 `visual_document_qa`（图文并茂回复）场景接口仍接受，但控制台已不再提供入口，不建议新建知识库时使用。详见[创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。

### 模型选择

- **向量嵌入模型**（`embeddingModelName`）：`text-embedding-v3`（基础文档问答默认）、`text-embedding-v4`、`qwen3.7-text-embedding`。
- **多模态向量模型**（`multimodalEmbeddingModelName`）：如 `qwen3-vl-embedding`，视觉理解/图片问答场景必填。
- **重排序模型**（`rerankModelName`）：默认 `qwen3-rerank`，也支持 `qwen3-rerank-hybrid`。

> **注意**：`gte-rerank`、`gte-rerank-hybrid` 后续停止更新，不建议在新建知识库中使用。

## 创建知识库并导入

一步完成创建与文件导入（合并了 CreateIndex 和 SubmitIndexJob），成功后返回知识库 ID（`data.pipelineId`）和导入任务 ID（`data.ingestionId`）。

### 关键参数

**基本参数：**

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `name` | 是 | 1-20 字符，业务空间内唯一 |
| `structureType` | 是 | `unstructured` 或 `structured` |
| `sinkType` | 是 | `DEFAULT`/`BUILT_IN`（平台内置存储）或 `ADB`（需同时传 `sinkInstanceId`、`sinkRegion`） |
| `sourceType` | 是 | `DATA_CENTER_FILE`（配 `docIds`）、`DATA_CENTER_CATEGORY`（配 `categoryIds`）、`DATA_CENTER_STRUCTURED_TABLE`（配 `tableIds` + `columns`） |
| `docIds` / `categoryIds` | 条件必填 | 文件/类目 ID 列表，建议不超过 10000 个 |
| `pipelineCommercialType` | 否 | `standard`（默认）或 `enterprise`（旗舰版，须传 `pipelineCommercialCu`，1-200） |

> **注意**：文件 ID 参数名为 `docIds`，不是 `file_ids` 或 `fileIds`；但校验失败时错误信息中的参数名却是 `file_ids`，排查时勿混淆。顶层 `sourceType` 决定校验分支，`dataSources` 中的同名字段不能替代它。

**切片与检索参数（常用默认值）：**

| 字段 | 默认值 | 取值范围/约束 |
| --- | --- | --- |
| `chunkMode` | `auto` | 可选 `length`、`page`、`regex`、`h1`~`h5` |
| `chunkSize` | 500 | 1-6000，建议 300-800；小于 100 时须设置更小的 `overlapSize` |
| `overlapSize` | 100 | 0-1024，必须小于 `chunkSize`；与控制台的 `chunkOverlap` 等价 |
| `separator` | — | 仅 `chunkMode=regex` 时必填 |
| `enableRewrite` | `true` | 多轮对话改写 |
| `rerankMinScore` | 0.01 | 0.01-1.00 |
| `rerankTopN` | 5 | 1-20，作为后续 Retrieve 的默认值，可被请求覆盖 |
| `sparseSimilarityTopK` / `denseSimilarityTopK` | 各 100 | 各 0-100，两者之和 ≤ 200 且 ≥ `rerankTopN` |

**元数据抽取**：`metaExtractColumns` 最多 5 个字段，支持 `constant`、`variable`、`custom_prompt`、`regular`、`keywords` 五种取值方式，可通过 `enableSearch`/`enableLlm` 控制是否参与检索和模型回答。**仅在创建时生效，创建后无法补配**。

**Wiki 生成**：旗舰版 + `basic_document_qa` 场景可在创建时开启 Wiki（`wikiEnabled=true`），须同时提供 `wikiAutoUpdate=true` 及 `wikiConfig.extraction` 组（`synthesisModelId` 可选 `qwen3.8-flash`/`qwen3.8-max`/`qwen3.7-plus`，`extractionGranularity` 可选 `focused`/`standard`/`exhaustive`）。开启与生成均为异步，返回成功仅代表受理。

### 使用示例（图片问答）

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

更多参数细节（结构化数据表、自定义数据库连接器等）见[创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。

## 查询知识库列表

分页查询业务空间下所有知识库，参数通过 query string 传递：`page_number`（默认 1）、`page_size`（1-100，默认 10）、`pipeline_name`（名称模糊过滤）。

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "page_number=1" -d "page_size=20"
```

响应 `data.rows` 中每个元素包含 `id`、`name`、`embeddingModelName`、`rerankModelName`、`chunkSize`、`sinkType` 等完整配置，可用于核对创建时的参数是否生效。字段清单见[查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)。

## 更新知识库

修改名称、描述、重排序阈值等基本信息，也可开关 Wiki 或修改 Wiki 配置。

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"id": "your-kb-id", "rerankMinScore": 0.01}'
```

> **注意**：各接口的知识库 ID 参数名不一致——更新接口用 `id`，删除接口用 `index_id`，监控接口用 `indexId`，请勿混用。另外 `DenseSimilarityTopK`、`SparseSimilarityTopK`、`PipelineCommercialType` 等为 POP 专有字段，REST 更新接口不支持。

**Wiki 更新的易错组合**（详见[更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md)）：
- 关闭后重新开启须重新提供完整 `wikiConfig.extraction`（关闭不保留原配置），否则报 `WikiConfigInvalid`。
- 未开启状态下只传 `wikiConfig` 不传 `wikiEnabled`：返回成功但静默无效。
- `wikiConfig` 传空对象 `{}` 报 `BadRequest.EmptyInput`；都不传或全为 `null` 才表示不修改。

> **注意**：关闭 Wiki 会**永久删除**全部 Wiki Page 与本体知识图谱（含人工编辑和版本历史），无法恢复；再次开启需对全部文档重新生成并再次计费。

## 删除知识库

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "your-kb-id"}'
```

`index_id` 即创建接口返回的 `data.pipelineId`。**此操作不可逆**，知识库下所有文档、切片和索引数据一并移除，调用前请确认无业务依赖。详见[删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md)。

## 获取监控数据

查询指定知识库在时间范围内的存储用量与 QPS 数据。请求体：`indexId`、`startTimestamp`、`endTimestamp`。

> **注意**：监控接口的时间戳为**秒级** Unix 时间戳（支持字符串或整数），而更新接口响应中的 `created_at`/`updated_at` 为毫秒级，二者单位不同。查询窗口最长 30 天。

响应 `data` 包含：
- `storageMonitorData`：`indexStorageLimit`、`indexStorageUsage`（单位 GB）。
- `qpsMonitorData`：`peakQps`、`totalRequests`、`avgQpsOfActiveSeconds`，以及按窗口聚合的 `monitorData` 列表（含 `successData`/`limitData`/`failData` 细分）。

完整字段说明见[获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md)。

## 限制与注意事项汇总

1. **不支持自动同步**：创建接口传入 `dataSync:true` 不生效。类目新增文件后需调用提交导入任务接口追加导入；同名重新上传可能生成新文件 ID，不会替换旧文档，也不会删除已从数据集移除的文档。
2. **不可照抄控制台报文**：控制台使用内部网关和专用参数（如 `dataType`、`cornerstoneParam`），与公开 API 契约不同，请以 API 文档为准。
3. **暂不开放的字段**：`createIndexType`、`channelType` 请勿传入。
4. **元数据抽取仅创建时可配**：`metaExtractColumns` 创建后不能通过更新接口补配，规划时需提前确定。
5. **命名差异陷阱**：`docIds` vs 错误信息中的 `file_ids`；`id` / `index_id` / `indexId` 三种 ID 参数名分布于不同接口。
6. **常见错误码**：`Index.InvalidParameter`（400，参数缺失或非法）、`InvalidApiKey`（401）、Wiki 相关的 `Index.WikiEditionNotSupported`、`Index.WikiSceneNotSupported`、`Index.WikiOperationConflict`（409，开关操作冲突）等。

## 来源文档

- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)
- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)



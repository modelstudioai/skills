# rag api rag api knowledge base

百炼 RAG API 的知识库（Knowledge Base / Index）管理接口集合，覆盖创建并导入、列表查询、更新、删除和监控数据获取五类操作。所有接口均以业务空间为作用域，通过 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com` 加 `Authorization: Bearer $BAILIAN_API_KEY` 调用。本页汇总各接口的端点、关键参数、模型选项与易踩坑点，便于开发者快速集成。

## 接口一览

| 操作 | 方法与端点 | 说明 | 文档 |
| --- | --- | --- | --- |
| 创建并导入 | `POST /api/v1/indices/rag/index/create_v2` | 合并 CreateIndex 与 SubmitIndexJob，一步建库并导入 | [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) |
| 查询列表 | `GET /api/v1/indices/rag/index/list` | 分页查询业务空间下全部知识库及模型配置 | [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) |
| 更新 | `POST /api/v1/indices/rag/index/update` | 改名称、描述、重排阈值、Wiki 配置 | [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) |
| 删除 | `POST /api/v1/indices/rag/index/delete` | 永久删除知识库及其文档、切片、索引 | [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) |
| 监控 | `POST /api/v1/indices/rag/index/monitor` | 查询存储用量与 QPS 监控 | [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) |

接口总目录见 [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)。调用前需先获取 API Key 与业务空间 ID 并完成鉴权配置。

## 知识库类型与支持的模型

### 类型与场景组合

`knowledgeType` 与 `knowledgeScene` 必须**同时提供或同时省略**；同时省略时系统按 `structureType` 采用默认配置。

| knowledgeType | 控制台名称 | structureType | knowledgeScene |
| --- | --- | --- | --- |
| `document` | 文档搜索 | `unstructured` | `basic_document_qa`、`visual_perception_qa`、`lite_document_qa` |
| `table` | 数据查询 | `structured` | `basic_table_qa` |
| `image` | 图片问答 | `unstructured` | `image_qa` |
| `multimedia` | 音视频搜索 | `unstructured` | `basic_multimedia_qa` |

约束：

- `lite_document_qa` 仅支持 `sinkType=BUILT_IN`，用 `DEFAULT` 会报 `Lite Rag only supports BUILT_IN sink type`。
- `visual_perception_qa`、`image_qa` 必须传 `multimodalEmbeddingModelName`，否则报 `invalid multi embedding model`。
- 类型与 `structureType` 不匹配报 `knowledgeType and structureType do not match`；场景不属于该类型报 `knowledgeType and knowledgeScene do not match`。

> **注意**：`document` 类型下的 `visual_document_qa`（图文并茂回复）接口仍接受，但控制台已下线该入口，不建议新建知识库时使用。

### 模型选项

| 用途 | 参数 | 可选值 / 默认值 |
| --- | --- | --- |
| 文本向量 | `embeddingModelName` | `text-embedding-v3`（基础文档问答默认）、`text-embedding-v4`、`qwen3.7-text-embedding` |
| 多模态向量 | `multimodalEmbeddingModelName` | 如 `qwen3-vl-embedding`；视觉理解/图片问答必填，音视频可选 |
| 重排序 | `rerankModelName` | `qwen3-rerank`（基础文档问答默认）、`qwen3-rerank-hybrid`；`gte-rerank`、`gte-rerank-hybrid` 后续停止更新，不建议使用 |
| Wiki 抽取 | `wikiConfig.extraction.synthesisModelId` | `qwen3.8-flash`、`qwen3.8-max`、`qwen3.7-plus`（区分大小写） |

## 关键参数

### 创建：基本与导入

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `name` | 是 | 1–20 字符，业务空间内唯一 |
| `description` | 否 | 0–500 字符 |
| `structureType` | 是 | `unstructured` / `structured` |
| `sinkType` | 是 | `DEFAULT`、`BUILT_IN` 均为平台内置存储；`ADB` 需同时传 `sinkInstanceId`、`sinkRegion` |
| `sourceType` | 是 | `DATA_CENTER_FILE`（配 `docIds`）、`DATA_CENTER_CATEGORY`（配 `categoryIds`）、`DATA_CENTER_STRUCTURED_TABLE`（配 `tableIds` + `columns`） |
| `docIds` / `categoryIds` | 条件必填 | 文件 ID 来自 addFile / listFile，类目 ID 来自 listCategory；建议单次不超过 10000 个 |
| `pipelineCommercialType` | 否 | `standard`（默认）/ `enterprise`（旗舰版） |
| `pipelineCommercialCu` | 条件必填 | 旗舰版必填，RCU 1–200 |
| `pipelineRetrieveRateLimitStrategy` | 否 | 仅旗舰版，当前仅 `downgrade`（默认） |

顶层 `sourceType` 决定校验分支，`dataSources[].sourceType` 不能替代它。结构化知识库通过数据中心已有表导入时，最小参数组合为 `sourceType=DATA_CENTER_STRUCTURED_TABLE` + `tableIds` + `columns`；`connectId`（替代旧字段 `datasourceCode`）、`database`、`table` 仅用于自定义数据库来源。`tableIds` 传多个时仅取第一个。

创建成功返回 `data.pipelineId`（知识库 ID）与 `data.ingestionId`（导入任务 ID）。

### 切片与解析

| 字段 | 默认 / 范围 |
| --- | --- |
| `chunkMode` | `auto`（默认）；可选 `length`、`page`、`regex`、`h1`~`h5` |
| `chunkSize` | 基础文档问答默认 500，范围 1–6000，建议 300–800；小于 100 时须设置更小的 `overlapSize` |
| `overlapSize` | 默认 100，范围 0–1024，必须小于 `chunkSize`；等价别名 `chunkOverlap` |
| `separator` | 仅 `chunkMode=regex` 时必填，如 `(?<=。)` |
| `enableHeaders` | 默认 `false`，将 xlsx/xls 首行作为表头拼接到每个切片 |
| `metaExtractColumns` | 最多 5 个字段，**仅创建时生效**，不能事后通过更新接口补配 |

### 检索与重排

| 字段 | 默认 / 范围 |
| --- | --- |
| `enableRewrite` | 基础文档问答默认 `true`（多轮改写） |
| `rerankMinScore` | 基础文档问答默认 0.01，范围 0.01–1.00 |
| `rerankTopN` | 默认 5，范围 1–20；作为 Retrieve 默认值，可被请求中的 `RerankTopN` 覆盖 |
| `sparseSimilarityTopK` / `denseSimilarityTopK` | 各默认 100，范围 0–100，两者之和 ≤ 200；基础文档问答中还须 ≥ `rerankTopN` |
| `rerankMode` | `qa`（默认）/ `similar` / `custom` |
| `rerankInstruct` | 仅 `rerankMode=custom` 生效 |

### Metadata 抽取

`metaExtractColumns` 元素字段：`key`（1–50 字符，仅英文与下划线）、`desc`（0–1000 字符）、`type`、`value`、`enableSearch`（默认 `false`）、`enableLlm`（默认 `false`）。

`type` 取值：`constant`（固定值）、`variable`（`file_name` / `cat_name`）、`custom_prompt`（大模型按描述抽取）、`regular`（正则）、`keywords`（英文逗号分隔，仅返回实际命中词）。

`enableSearch` / `enableLlm` 与查询时的 `metadata_filter` 作用不同：按元数据过滤需在应用调用的 `rag_options` 中同时指定 `pipeline_ids` 与 `metadata_filter`；抽取结果可通过查询文件详情接口的 `meta_extract_info` 核对。

### Wiki 配置（旗舰版 + 基础文档问答）

创建与更新接口均支持 Wiki 开关，前提为 `pipelineCommercialType=enterprise` 且 `knowledgeScene=basic_document_qa`。

| 字段 | 说明 |
| --- | --- |
| `wikiEnabled` | 创建时不传/`null` 视为不开启；更新时不传/`null` 表示不改变，`false` 关闭 |
| `wikiAutoUpdate` | 开启时必填，当前仅支持 `true` |
| `wikiConfig.extraction.synthesisModelId` | 开启时必传，不可空白 |
| `wikiConfig.extraction.extractionGranularity` | 开启时必传，无默认值：`focused` / `standard` / `exhaustive` |
| `wikiConfig.extraction.contentInstructions` | 内容生成要求，≤ 4000 Unicode 字符 |
| `wikiConfig.extraction.extractionInstructions` | 提取重点，≤ 4000 Unicode 字符 |

行为差异：

- **创建时**：Wiki 配置校验失败则整个创建请求失败、知识库不创建；校验通过后知识库先创建成功，Wiki 开启异步完成，返回成功仅代表受理。开启无状态查询接口，可通过查询 Agent 列表（`search_type=wiki`）确认服务已发布，生成进度用查询生成进度接口查看。
- **更新时**：已开启状态下只改传来的键，未传键保留原值，配置修改立即生效；指令类字段传空串表示清空。

## 使用方式

创建图片问答知识库（请求体示例，摘自 [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)）：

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

分页查询列表（query string 传参：`page_number` 默认 1，`page_size` 1–100 默认 10，`pipeline_name` 名称模糊过滤）：

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "page_number=1" -d "page_size=20"
```

更新基本信息：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"id":"your-kb-id","name":"your-kb-name","rerankMinScore":0.01}'
```

删除与监控：

```bash
# 删除（不可逆）
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"index_id":"your-kb-id"}'

# 监控（秒级时间戳，跨度 ≤ 30 天）
curl -X POST "$BASE_URL/api/v1/indices/rag/index/monitor" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"indexId":"your-kb-id","startTimestamp":"1780900000","endTimestamp":"1781000000"}'
```

其中 `BASE_URL=https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。所有接口统一返回 `code`、`status_code`、`success`、`message`、`status`、`request_id`，排查问题时提供 `request_id`。监控响应 `data` 含 `storageMonitorData`（`indexStorageLimit`、`indexStorageUsage`，单位 GB）与 `qpsMonitorData`（`peakQps`、`totalRequests`、`avgQpsOfActiveSeconds`、`monitorData` 窗口列表，窗口内含 `successData` / `limitData` / `failData` 拆分）。

## 限制和注意事项

### 参数命名不统一（最高频踩坑）

> **注意**：同一个知识库 ID 在不同接口中的参数名不同：创建返回 `data.pipelineId`，更新用 `id`，删除用 `index_id`，监控用 `indexId`。文件列表参数名为 `docIds`（不是 `file_ids` / `fileIds`），但校验失败时错误信息里显示的是 `file_ids`；Wiki 配置校验失败时 `message` 中字段名为 snake_case。

### 字段语义与取值范围冲突

> **注意**：`rerankMinScore` 在 [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) 中范围为 0.01–1.00，而 [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) 中标注为 [0, 1]，建议统一按 0.01–1.00 使用。

> **注意**：`enableHeaders` 在创建文档中定义为“xlsx/xls 首行作为表头拼接到切片”，而 [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) 的响应字段表描述为“切片是否保留标题层级信息”，两者语义不一致，以创建文档的定义为准。

> **注意**：列表接口响应示例中 `sourceType=DATA_CENTER_CATEGORY` 时，`docIds` 返回的是 `cate_` 前缀的类目 ID，与创建请求中 `docIds` 表示文件 ID 的含义不同；解析列表结果时应结合 `categoryIds`、`sourceType` 判断。

> **注意**：监控接口的响应示例中 `storageMonitorData`、`qpsMonitorData` 为空数组 `[]`，而字段表定义其为 object；无数据时按空值兼容处理，不要强依赖固定类型。

### 创建后不可变更 / 不开放的字段

- `metaExtractColumns` 仅创建时生效，更新接口无法补配。
- 更新接口不支持 `DenseSimilarityTopK`、`SparseSimilarityTopK`、`PipelineCommercialType` 等 POP 专有字段，请勿传入。
- `createIndexType`、`channelType` 创建时暂不开放（列表响应中仍可能返回）。
- 控制台浏览器网络请求走内部网关与专用参数（如 `dataType` 对应 `structureType`，`cornerstoneParam` 为内部字段），**不要照抄控制台报文调用公开 API**。

### 数据同步

创建接口不支持通过 `dataSync` 开启控制台的“自动同步知识索引”，传 `dataSync:true` 不生效（列表响应仍会返回 `dataSync` 字段）。类目新增文件后需调用提交导入任务按类目追加；数据集中同名重传可能生成新文件 ID，不会替换知识库旧文档；数据集移除文件也不会从知识库删除，需在数据集和知识库中分别删除。

### Wiki 开关的破坏性与静默失败

- 关闭 Wiki 会**删除全部 Wiki Page 与本体知识图谱**（含人工编辑与版本历史），不可恢复；重新开启需重新提供完整 `wikiConfig.extraction`、全量重新生成并再次计费，Page 使用新 ID 从 V1 开始。已创建的检索服务实例与 `agent_id` 保留，重新开启完成后自动恢复可用。
- 未开启状态下只传 `wikiConfig` 不传 `wikiEnabled`：返回成功但 Wiki 不开启（静默无效）。
- `wikiConfig` 传空对象 `{}` 报 `Index.BadRequest.EmptyInput`；都不传或全为 `null` 才表示不修改。

常见错误码：`Index.WikiEditionNotSupported`（非旗舰版）、`Index.WikiSceneNotSupported`（场景非 `basic_document_qa`）、`Index.WikiConfigInvalid`（配置键非法）、`Index.WikiOperationConflict`（409，开启/关闭中冲突）、`Index.InvalidParameter`（`wikiAutoUpdate` 缺失或不为 `true`）、`InvalidApiKey`（401）。

### 其他

- 删除操作不可逆，调用前确认知识库已无业务依赖。
- 监控时间戳为**秒级** Unix 时间戳（更新接口返回的 `created_at` / `updated_at` 则是毫秒级），结束时间不超过起始时间 + 30 天。
- 单次导入文件/类目建议不超过 10000 个。

## 来源文档

- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)



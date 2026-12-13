# rag api rag api knowledge base

知识库（Knowledge Base / Index）是百炼 RAG API 中承载文档切片、向量索引与检索配置的核心资源。本页汇总知识库生命周期相关的 5 个 REST 接口（创建并导入、查询列表、更新、删除、监控），并整理创建时的关键参数、类型/场景约束与易踩的命名与取值差异。所有接口均以业务空间为维度，调用前需完成 API Key 与业务空间 ID 的鉴权配置。

## 接口总览

| 功能 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建知识库并导入 | `POST /api/v1/indices/rag/index/create_v2` | 合并 CreateIndex 与 SubmitIndexJob，返回 `data.pipelineId`、`data.ingestionId` |
| 查询知识库列表 | `GET /api/v1/indices/rag/index/list` | 分页 + 名称模糊过滤，参数走 query string |
| 更新知识库 | `POST /api/v1/indices/rag/index/update` | 改名称、描述、`rerankMinScore`，以及 Wiki 开关与配置 |
| 删除知识库 | `POST /api/v1/indices/rag/index/delete` | 不可逆，连带删除文档、切片与索引 |
| 获取监控数据 | `POST /api/v1/indices/rag/index/monitor` | 存储用量与 QPS，时间窗最长 30 天 |

接口清单见 [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)。`BASE_URL` 统一为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，请求头 `Authorization: Bearer $BAILIAN_API_KEY`。

## 知识库类型与使用场景

`knowledgeType` 与 `knowledgeScene` **必须同时提供或同时省略**；同时省略时系统按 `structureType` 采用默认配置。

| knowledgeType | structureType | 可用 knowledgeScene |
| --- | --- | --- |
| `document`（文档搜索） | `unstructured` | `basic_document_qa`、`visual_perception_qa`、`lite_document_qa` |
| `table`（数据查询） | `structured` | `basic_table_qa` |
| `image`（图片问答） | `unstructured` | `image_qa` |
| `multimedia`（音视频搜索） | `unstructured` | `basic_multimedia_qa` |

场景相关的硬性约束：

- `lite_document_qa`：`sinkType` 必须为 `BUILT_IN`，用 `DEFAULT` 会报 `Lite Rag only supports BUILT_IN sink type`。
- `visual_perception_qa` / `image_qa`：必须传 `multimodalEmbeddingModelName`（如 `qwen3-vl-embedding`），否则报 `invalid multi embedding model`。
- 类型与结构不匹配报 `knowledgeType and structureType do not match`；场景不属于该类型报 `knowledgeType and knowledgeScene do not match`。

> **注意**：`document` 类型下接口仍接受 `visual_document_qa`（图文并茂回复），但控制台已下线该入口，新建知识库不建议使用。重排序模型 `gte-rerank`、`gte-rerank-hybrid` 后续停止更新，新建议优先 `qwen3-rerank` / `qwen3-rerank-hybrid`。详见 [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。

## 关键参数

### 创建（create_v2）

**基本与导入**

- `name`（必填，1–20 字符，业务空间内唯一）、`description`（0–500 字符）。
- `structureType`（必填）：`unstructured` / `structured`。
- `sinkType`（必填）：`DEFAULT`、`BUILT_IN` 均为平台内置向量存储；`ADB` 需同时传 `sinkInstanceId`、`sinkRegion`。
- `sourceType`（必填）决定校验分支：`DATA_CENTER_FILE` → `docIds`；`DATA_CENTER_CATEGORY` → `categoryIds`；`DATA_CENTER_STRUCTURED_TABLE` → `tableIds` + `columns`。`dataSources[].sourceType` **不能**替代顶层 `sourceType`。
- `embeddingModelName`：如 `text-embedding-v3`（基础文档问答默认）、`text-embedding-v4`、`qwen3.7-text-embedding`。
- 规格：`pipelineCommercialType` = `standard`（默认）/ `enterprise`；旗舰版必填 `pipelineCommercialCu`（1–200）。

**切片与解析**

- `chunkMode`：`auto`（默认）、`length`、`page`、`regex`、`h1`~`h5`；`regex` 时 `separator` 必填。
- `chunkSize`：默认 500，范围 1–6000，建议 300–800；小于 100 时须设置更小的 `overlapSize`。
- `overlapSize`：默认 100，范围 0–1024，且必须小于 `chunkSize`。
- `enableHeaders`：xlsx/xls 首行作表头并拼接到每个切片，默认 `false`。
- `metaExtractColumns`：最多 5 个字段，**仅创建时生效**，创建后无法通过更新接口补配。元素含 `key`（英文/下划线，1–50）、`desc`、`type`（`constant`/`variable`/`custom_prompt`/`regular`/`keywords`）、`value`、`enableSearch`、`enableLlm`。

**检索与重排**

| 参数 | 默认 | 范围/约束 |
| --- | --- | --- |
| `enableRewrite` | `true`（基础文档问答） | 多轮对话改写 |
| `rerankModelName` | `qwen3-rerank` | 见上文模型建议 |
| `rerankMinScore` | 0.01 | 0.01–1.00 |
| `rerankTopN` | 5 | 1–20，作为 Retrieve 默认值，可被请求中的 `RerankTopN` 覆盖 |
| `sparseSimilarityTopK` / `denseSimilarityTopK` | 100 / 100 | 各 0–100，两者之和 ≤ 200，且基础文档问答下之和 ≥ `rerankTopN` |
| `rerankMode` / `rerankInstruct` | `qa` | `similar`、`custom`；`custom` 时 `rerankInstruct` 生效 |

**结构化数据**：`tableIds` 传多个时仅取第一个；`columns` 元素含 `name`、`type`（`string`/`double`/`long`/`datetime`/`image_url`）、`isSearch`、`isRecall`。通过数据中心已有表导入时，最小参数组合为 `sourceType=DATA_CENTER_STRUCTURED_TABLE` + `tableIds` + `columns`，无需 `connectId`/`datasourceCode`/`database`/`table`（后者仅用于自定义数据库来源，`datasourceCode` 为旧字段，建议改用 `connectId`）。

### 更新（update）

仅支持 `id`（必填）、`name`、`description`、`rerankMinScore` 及 Wiki 相关字段。`DenseSimilarityTopK`、`SparseSimilarityTopK`、`PipelineCommercialType` 等为 POP 专有，REST 接口不支持。

> **注意**：`rerankMinScore` 在 [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) 中标注范围 0.01–1.00，而 [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) 标注为 [0, 1]。跨接口统一按 0.01–1.00 取值更稳妥。

### 监控（monitor）

`indexId`、`startTimestamp`、`endTimestamp` 均必填；时间戳为**秒级** Unix 时间戳（字符串或整数均可），结束时间不超过起始时间 + 30 天。返回 `storageMonitorData`（`indexStorageLimit`、`indexStorageUsage`，单位 GB）与 `qpsMonitorData`（`peakQps`、`totalRequests`、`avgQpsOfActiveSeconds`、`monitorData` 窗口列表，含 `successData`/`limitData`/`failData` 拆分）。

> **注意**：[获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) 的响应示例中 `storageMonitorData`、`qpsMonitorData` 为空数组 `[]`，而字段表描述为 object；无数据时按空数组解析、有数据时按对象解析。另注意监控入参为秒级时间戳，而更新接口返回的 `created_at`/`updated_at` 为毫秒级。

## 使用方式

### 1. 创建并导入

先通过数据导入接口注册文件拿到 `fileId`，再作为 `docIds` 传入：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/create_v2" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "image-kb",
    "structureType": "unstructured",
    "knowledgeType": "image",
    "knowledgeScene": "image_qa",
    "sinkType": "BUILT_IN",
    "sourceType": "DATA_CENTER_FILE",
    "multimodalEmbeddingModelName": "qwen3-vl-embedding",
    "docIds": ["your-file-id"]
  }'
```

成功后取 `data.pipelineId` 作为后续更新/删除/监控的知识库 ID，`data.ingestionId` 用于跟踪导入任务。

### 2. 查询列表

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "page_number=1" -d "page_size=20"
```

`page_size` 范围 1–100（默认 10），`pipeline_name` 为名称模糊过滤（1–20 字符）。响应 `data.rows[]` 返回 `id`、`structureType`、`embeddingModelName`、`rerankModelName`、`chunkSize`、`overlapSize`、`sinkType`、`metaExtractColumns` 等配置，可用于创建后的配置核对，字段清单见 [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)。

### 3. 更新与删除

```bash
# 更新：参数名是 id
curl -X POST "$BASE_URL/api/v1/indices/rag/index/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"id":"your-kb-id","rerankMinScore":0.01}'

# 删除：参数名是 index_id
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"index_id":"your-kb-id"}'
```

> **注意**：知识库 ID 的参数名在各接口不统一——创建返回 `data.pipelineId`，更新用 `id`，删除用 `index_id`，监控用 `indexId`；创建时文件列表用 `docIds`，但校验失败的错误信息里显示为 `file_ids`。按各接口文档逐一对照，不要复用同一套字段名。

### 4. Wiki 与本体知识图谱

开启条件：`pipelineCommercialType=enterprise` 且 `knowledgeScene=basic_document_qa`。可在创建时同步开启，也可通过更新接口开关。

- 必填组：`wikiEnabled=true`、`wikiAutoUpdate=true`（当前仅支持自动更新）、`wikiConfig.extraction.synthesisModelId`（`qwen3.8-flash`/`qwen3.8-max`/`qwen3.7-plus`，区分大小写）、`wikiConfig.extraction.extractionGranularity`（`focused`/`standard`/`exhaustive`，无默认值）。
- 可选：`contentInstructions`、`extractionInstructions`，各不超过 4000 Unicode 字符；更新时传空串表示清空，不传表示不修改。
- 创建时配置校验不通过则整个创建请求失败；校验通过后知识库先创建、Wiki 异步开启，返回成功仅代表受理。开启无状态查询接口，可通过 Agent 列表（`search_type=wiki`）确认服务已发布，生成进度用 Wiki 生成进度接口查看。
- 更新时的易踩组合：关闭后重新开启须重新提供完整 `extraction`（关闭不保留配置），否则 `Index.WikiConfigInvalid`；未开启状态下只传 `wikiConfig` 不传 `wikiEnabled` 返回成功但静默不生效；`wikiConfig` 传 `{}` 报 `Index.BadRequest.EmptyInput`。
- 常见错误码：`Index.WikiEditionNotSupported`、`Index.WikiSceneNotSupported`、`Index.WikiConfigInvalid`、`Index.WikiOperationConflict`（409）、`Index.InvalidParameter`。

> **注意**：关闭 Wiki 会**永久删除**已生成的全部 Wiki Page 与本体知识图谱（含人工编辑与版本历史），重新开启需全量重生成并再次计费，Page ID 重建、版本从 V1 开始；Wiki 检索服务的 `agent_id` 保留并在重新开启后恢复可用。

## 限制与注意事项

- **不可逆操作**：删除知识库会一并移除全部文档、切片与索引，无法恢复；调用前确认已无业务依赖（见 [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md)）。
- **导入规模**：`docIds` / `categoryIds` 建议单次不超过 10000 个。
- **无自动同步**：创建接口不支持 `dataSync`，传 `dataSync:true` 不生效。类目新增文件需调用「提交导入任务」按类目追加；同名重新上传可能生成新文件 ID 而不替换旧文档；数据集中移除文件也不会从知识库删除，需两侧分别删除。
- **不可后补的配置**：`metaExtractColumns` 仅创建时生效。元数据过滤检索需在应用调用的 `rag_options` 中同时指定 `pipeline_ids` 与 `metadata_filter`，与 `enableSearch`/`enableLlm` 作用不同。
- **未开放字段**：`createIndexType`、`channelType` 创建时请勿传入。
- **不要照抄控制台报文**：控制台走内部网关与专用参数（如 `dataType` 对应 `structureType`、`cornerstoneParam` 为内部字段），鉴权与参数契约与公开 API 不同。

> **注意**：列表接口响应中仍会返回 `dataSync`、`createIndexType`、`channelType`、`datasourceCode` 等字段，这些属于历史/内部字段或只读回显，不代表创建接口支持传入，请以创建接口文档为准。

> **注意**：`enableHeaders` 在创建文档中定义为「xlsx/xls 首行作表头并拼接到切片」，而列表接口字段表描述为「切片是否保留标题层级信息」，两处释义不一致；按创建文档的语义使用。另 `overlapSize` 与控制台报文的 `chunkOverlap` 等价，列表响应中两者可能同时出现。

- **通用错误码**：`400 Index.InvalidParameter`（参数缺失或非法）、`401 InvalidApiKey`（API Key 无效或缺失）。排查问题时请提供响应中的 `request_id`。

## 来源文档

- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)



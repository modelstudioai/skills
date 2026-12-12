# rag api rag api knowledge base

百炼 RAG API 的知识库（Knowledge Base / Index）管理接口集合，覆盖知识库的创建并导入、列表查询、更新、删除与监控数据获取。所有接口均为业务空间级 REST 接口，通过 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com` 调用，使用 `Authorization: Bearer $BAILIAN_API_KEY` 鉴权。本页汇总各接口的端点、关键参数与易踩坑点，详细字段以各原始文档为准。

## 接口一览

入口目录见 [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)。

| 功能 | 方法与路径 | 关键入参 | 关键返回 |
| --- | --- | --- | --- |
| 创建知识库并导入 | `POST /api/v1/indices/rag/index/create_v2` | `name`、`structureType`、`sinkType`、`sourceType` 等 | `data.pipelineId`（知识库 ID）、`data.ingestionId`（导入任务 ID） |
| 查询知识库列表 | `GET /api/v1/indices/rag/index/list` | `page_number`、`page_size`、`pipeline_name`（query string） | `data.rows[]`、`data.total_count` |
| 更新知识库 | `POST /api/v1/indices/rag/index/update` | `id`、`name`、`description`、`rerankMinScore`、Wiki 配置 | `data.id`、`created_at`、`updated_at`（毫秒） |
| 删除知识库 | `POST /api/v1/indices/rag/index/delete` | `index_id` | 仅通用响应字段 |
| 获取监控数据 | `POST /api/v1/indices/rag/index/monitor` | `indexId`、`startTimestamp`、`endTimestamp`（秒级） | `storageMonitorData`、`qpsMonitorData` |

> **注意**：知识库 ID 的参数名在四个接口中各不相同——创建返回 `pipelineId`，更新用 `id`，删除用 `index_id`，监控用 `indexId`。不要跨接口复用同一字段名。

## 支持的知识库类型与模型

### 类型与场景组合

`knowledgeType` 与 `knowledgeScene` 必须**同时提供或同时省略**；同时省略时按 `structureType` 采用默认配置。

| knowledgeType | 控制台名称 | structureType | knowledgeScene |
| --- | --- | --- | --- |
| `document` | 文档搜索 | `unstructured` | `basic_document_qa`、`visual_perception_qa`、`lite_document_qa` |
| `table` | 数据查询 | `structured` | `basic_table_qa` |
| `image` | 图片问答 | `unstructured` | `image_qa` |
| `multimedia` | 音视频搜索 | `unstructured` | `basic_multimedia_qa` |

场景约束：
- `lite_document_qa` 仅支持 `sinkType=BUILT_IN`，用 `DEFAULT` 会报 `Lite Rag only supports BUILT_IN sink type`。
- `visual_perception_qa`、`image_qa` 必须传 `multimodalEmbeddingModelName`（如 `qwen3-vl-embedding`），否则报 `invalid multi embedding model`。

### 模型选择

| 用途 | 参数 | 取值 |
| --- | --- | --- |
| 文本向量 | `embeddingModelName` | `text-embedding-v3`（基础文档问答默认）、`text-embedding-v4`、`qwen3.7-text-embedding` |
| 多模态向量 | `multimodalEmbeddingModelName` | `qwen3-vl-embedding`；音视频场景可选 |
| 重排序 | `rerankModelName` | `qwen3-rerank`（默认）、`qwen3-rerank-hybrid`；`gte-rerank`、`gte-rerank-hybrid` 后续停止更新，不建议使用 |
| Wiki 抽取 | `wikiConfig.extraction.synthesisModelId` | `qwen3.8-flash`、`qwen3.8-max`、`qwen3.7-plus`（区分大小写） |

> **注意**：`document` 类型下的 `visual_document_qa`（图文并茂回复）接口仍接受，但控制台已下线该入口，新建知识库不建议使用。

## 关键参数

### 创建：导入来源与存储

[创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) 合并了 CreateIndex 与 SubmitIndexJob，一次调用完成建库与导入。

- `sourceType` 决定校验分支，三选一：
  - `DATA_CENTER_FILE` → 必传 `docIds`（文件 ID 来自 addFile / listFile）
  - `DATA_CENTER_CATEGORY` → 必传 `categoryIds`（来自 listCategory）
  - `DATA_CENTER_STRUCTURED_TABLE` → 必传 `tableIds` + `columns`
- `dataSources[].sourceType` **不能**替代顶层 `sourceType`。
- `sinkType`：`DEFAULT` / `BUILT_IN` 为平台内置向量存储；`ADB` 需同时传 `sinkInstanceId` 与 `sinkRegion`。
- 规格：`pipelineCommercialType` 为 `standard`（默认）或 `enterprise`；旗舰版必填 `pipelineCommercialCu`（1–200），可选 `pipelineRetrieveRateLimitStrategy=downgrade`。
- `tableIds` 传多个时**仅取第一个**；`connectId`（替代旧字段 `datasourceCode`）、`database`、`table` 仅用于自定义数据库来源，不能替代 `tableIds`。

> **注意**：文件 ID 参数名是 `docIds`，不是 `file_ids` / `fileIds`；但校验失败时错误信息里显示的是 `file_ids`，排查时不要被误导。

### 创建：切片与检索

| 参数 | 默认 | 范围/约束 |
| --- | --- | --- |
| `chunkMode` | `auto` | `length` / `page` / `regex` / `h1`~`h5` |
| `chunkSize` | 500（基础文档问答） | 1–6000，建议 300–800；<100 时须设置更小的 `overlapSize` |
| `overlapSize` | 100 | 0–1024，且必须小于 `chunkSize`；等价别名 `chunkOverlap` |
| `separator` | — | 仅 `chunkMode=regex` 时必填，如 `(?<=。)` |
| `enableHeaders` | `false` | xlsx/xls 首行作为表头拼接到每个切片 |
| `rerankMinScore` | 0.01 | 0.01–1.00 |
| `rerankTopN` | 5 | 1–20，作为 Retrieve 默认值，可被请求中的 `RerankTopN` 覆盖 |
| `sparseSimilarityTopK` / `denseSimilarityTopK` | 各 100 | 各 0–100，两者之和 ≤200，且基础文档问答下之和 ≥ `rerankTopN` |
| `enableRewrite` | `true` | 多轮对话改写 |
| `rerankMode` / `rerankInstruct` | `qa` | `similar` / `custom`；指令仅 `custom` 生效 |

`metaExtractColumns` 最多 5 个字段，元素含 `key`（英文+下划线，1–50）、`desc`、`type`（`constant` / `variable` / `custom_prompt` / `regular` / `keywords`）、`value`、`enableSearch`、`enableLlm`。**仅在创建时生效，建库后无法通过更新接口补配**。

> **注意**：`enableHeaders` 在创建文档中定义为「xlsx/xls 首行作为表头」，而 [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) 的响应字段表将其描述为「切片是否保留标题层级信息」，两处语义不一致，以创建文档为准。

### Wiki 与本体知识图谱

开启前提：`pipelineCommercialType=enterprise` **且** `knowledgeScene=basic_document_qa`。创建时可通过 `wikiEnabled=true` 同步开启，也可事后通过更新接口开关。

必填组：`wikiAutoUpdate=true`（当前仅支持自动更新）、`wikiConfig.extraction.synthesisModelId`、`wikiConfig.extraction.extractionGranularity`（`focused` / `standard` / `exhaustive`，无默认值）。可选 `contentInstructions`、`extractionInstructions`，各不超过 4000 Unicode 字符。

创建与更新的语义差异：

| 行为 | 创建接口 | 更新接口 |
| --- | --- | --- |
| `wikiEnabled` 缺省 | 视为不开启 | 不改变开关状态 |
| 配置缺省 | 开启时必填全部必填项 | 已开启状态下缺省即不修改 |
| 指令类字段传空串 | — | 表示清空该项 |
| 生效方式 | 校验通过后建库成功，Wiki 异步开启 | 配置修改立即生效，开关异步 |

## 使用方式

### 创建图片问答知识库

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

### 分页查询

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "page_number=1" -d "page_size=20"
```

`page_size` 取值 1–100（默认 10）；`pipeline_name` 为名称模糊过滤，1–20 字符。响应 `rows[]` 回显嵌入模型、重排序配置、切片参数、`sinkType`、`metaExtractColumns` 等，可用于核对建库配置。

### 更新与删除

```bash
# 更新基础信息
curl -X POST "$BASE_URL/api/v1/indices/rag/index/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"id":"your-kb-id","rerankMinScore":0.01}'

# 关闭 Wiki（破坏性，见下文）
curl -X POST "$BASE_URL/api/v1/indices/rag/index/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"id":"your-kb-id","wikiEnabled":false}'

# 删除知识库（不可逆）
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"index_id":"your-kb-id"}'
```

[更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) 仅支持修改 `name`、`description`、`rerankMinScore` 及 Wiki 配置；`DenseSimilarityTopK`、`SparseSimilarityTopK`、`PipelineCommercialType` 等为 POP 专有字段，REST 接口不支持，请勿传入。

> **注意**：`rerankMinScore` 在创建接口标注取值范围为 0.01–1.00，在更新接口标注为 [0, 1]。跨接口设置阈值时建议取交集 0.01–1.00。

### 监控查询

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/monitor" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"indexId":"your-kb-id","startTimestamp":"1780900000","endTimestamp":"1781000000"}'
```

时间戳为**秒级**（非毫秒），字符串或整数均可；查询跨度不超过 30 天。返回存储上限/用量（GB）与 QPS 统计（`peakQps`、`totalRequests`、`avgQpsOfActiveSeconds`，以及按窗口聚合的 `monitorData`，含 `successData` / `limitData` / `failData` 分项）。详见 [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md)。

> **注意**：监控接口的响应示例中 `storageMonitorData`、`qpsMonitorData` 为空数组 `[]`，而字段说明将其定义为 object。解析时应兼容「无数据返回空数组、有数据返回对象」两种形态。

## 限制与注意事项

**导入与同步**
- 单次导入建议不超过 10000 个文件/类目内文件。
- 创建接口**不支持** `dataSync`，传 `dataSync:true` 不生效。类目新增文件后需调用「提交导入任务」按类目追加导入。
- 数据集中同名重新上传可能生成新的文件 ID，不会自动替换知识库中的旧文档；从数据集移除文件也不会从知识库删除，需在两侧分别删除。
- `createIndexType`、`channelType` 暂不开放，请勿传入。

> **注意**：列表接口的响应字段中包含 `dataSync`、`createIndexType`、`channelType`，但这些字段在公开创建接口中不可用或不开放，属于回显/内部字段，不要据此反推可写入。

**控制台报文 ≠ 公开 API**
- 控制台走内部网关与专用参数，鉴权、端点、参数契约均不同，请勿照抄浏览器网络请求。
- 控制台 `dataType` 对应 `structureType`；`cornerstoneParam` 为内部字段；`chunkOverlap` 与 `overlapSize` 等价。

**Wiki 相关高风险操作**
- 关闭 Wiki 会删除全部 Wiki Page 与本体知识图谱（含人工编辑与版本历史），不可恢复；重新开启需重新提供完整配置、全量重生成并再次计费，Page ID 重建、版本从 V1 开始。Wiki 检索服务实例与 `agent_id` 保留，重开完成后自动恢复可用。
- 关闭后重新开启不保留原配置，缺配置报 `Index.WikiConfigInvalid`。
- 未开启状态下只传 `wikiConfig` 不传 `wikiEnabled`：返回成功但静默不生效。
- `wikiConfig` 传空对象 `{}` 报 `Index.BadRequest.EmptyInput`；都不传或全为 `null` 才表示不修改。
- 开启/关闭异步且无状态查询接口，建议通过「查询 Agent 列表」（`search_type=wiki`）确认服务已发布，生成进度用「查询生成进度」查看。
- Wiki 配置校验失败时 `message` 中字段名为 snake_case。

**删除**
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) 会一并移除文档、切片与索引数据，不可逆，调用前确认无业务依赖。

**通用错误码**

| HTTP | code | 场景 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失或非法（含 `wikiAutoUpdate` 缺失） |
| 401 | `InvalidApiKey` | API Key 无效或缺失 |
| 400 | `Index.WikiEditionNotSupported` | 非旗舰版开启 Wiki |
| 400 | `Index.WikiSceneNotSupported` | 场景非 `basic_document_qa` |
| 400 | `Index.WikiConfigInvalid` | Wiki 配置键非法 |
| 409 | `Index.WikiOperationConflict` | 开启中要求关闭 / 关闭中要求开启 / 降配时正在开启 |
| 400 | `Index.BadRequest.EmptyInput` | `wikiConfig` 为空对象 |

排查问题时请保留响应中的 `request_id`。

## 来源文档

- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)



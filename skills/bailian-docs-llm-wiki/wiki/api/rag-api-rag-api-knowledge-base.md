# rag api rag api knowledge base

百炼 RAG API 的知识库（Knowledge Base）模块提供知识库全生命周期管理能力，涵盖创建并导入、列表查询、更新配置、删除以及监控数据获取五个接口。所有接口均基于 REST 风格，使用业务空间级 Endpoint 和 Bearer Token 鉴权。本文汇总各接口的核心参数、调用方式及注意事项，供开发者快速集成参考。

---

## 接口总览

| 操作 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 创建知识库并导入 | POST | `/api/v1/indices/rag/index/create_v2` | 一步完成创建 + 文件导入，可选开启 Wiki |
| 查询知识库列表 | GET | `/api/v1/indices/rag/index/list` | 分页查询，支持按名称模糊过滤 |
| 更新知识库 | POST | `/api/v1/indices/rag/index/update` | 修改名称、描述、重排阈值、Wiki 配置等 |
| 删除知识库 | POST | `/api/v1/indices/rag/index/delete` | 永久删除，不可恢复 |
| 获取监控数据 | POST | `/api/v1/indices/rag/index/monitor` | 查询存储用量与 QPS 统计 |

完整接口目录见 [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)。

**通用前提：** 已获取 API Key 和业务空间 ID，Base URL 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，请求头携带 `Authorization: Bearer $BAILIAN_API_KEY`。

---

## 创建知识库并导入

详见 [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。该接口合并了 CreateIndex 和 SubmitIndexJob，成功后返回 `data.pipelineId`（知识库 ID）和 `data.ingestionId`（导入任务 ID）。

### 知识库类型与场景

`knowledgeType` 和 `knowledgeScene` 必须**同时提供或同时省略**，否则报错。同时省略时系统按 `structureType` 采用默认配置。

| knowledgeType | structureType | 可用 knowledgeScene |
|---------------|---------------|---------------------|
| `document` | `unstructured` | `basic_document_qa`、`visual_perception_qa`、`lite_document_qa` |
| `table` | `structured` | `basic_table_qa` |
| `image` | `unstructured` | `image_qa` |
| `multimedia` | `unstructured` | `basic_multimedia_qa` |

> **注意**：`visual_document_qa`（图文并茂回复）接口仍接受但控制台已不再提供入口，不建议新建时使用。`lite_document_qa` 要求 `sinkType=BUILT_IN`；`visual_perception_qa` 和 `image_qa` 必须指定 `multimodalEmbeddingModelName`。

### 关键参数速查

**基本参数：**

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 1-20 字符，业务空间内唯一 |
| `structureType` | 是 | `unstructured` 或 `structured` |
| `sinkType` | 是 | `DEFAULT`/`BUILT_IN`（内置）、`ADB`（AnalyticDB，需传 `sinkInstanceId` + `sinkRegion`） |
| `sourceType` | 是 | `DATA_CENTER_FILE`（传 `docIds`）、`DATA_CENTER_CATEGORY`（传 `categoryIds`）、`DATA_CENTER_STRUCTURED_TABLE`（传 `tableIds` + `columns`） |
| `embeddingModelName` | 否 | 如 `text-embedding-v3`、`text-embedding-v4`、`qwen3.7-text-embedding`，默认 `text-embedding-v3` |
| `pipelineCommercialType` | 否 | `standard`（默认）或 `enterprise`（旗舰版，需传 `pipelineCommercialCu` 1-200） |

> **注意**：文件 ID 参数名为 `docIds`，不是 `file_ids` 或 `fileIds`。校验失败时错误信息中却显示 `file_ids`，注意区分。建议单次导入不超过 10000 个文件。

**切片参数：**

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `chunkMode` | `auto` | 可选 `length`、`page`、`regex`、`h1`~`h5` |
| `chunkSize` | 500 | 取值 1-6000，建议 300-800 |
| `overlapSize` | 100 | 取值 0-1024，必须小于 `chunkSize` |
| `separator` | — | 仅 `chunkMode=regex` 时必填 |

**检索与重排参数：**

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `rerankModelName` | `qwen3-rerank` | 也支持 `qwen3-rerank-hybrid`；`gte-rerank` 系列后续停更，不建议使用 |
| `rerankMinScore` | 0.01 | 取值 0.01-1.00 |
| `rerankTopN` | 5 | 取值 1-20，Retrieve 时可覆盖 |
| `sparseSimilarityTopK` | 100 | 与 `denseSimilarityTopK` 之和 ≤ 200 |
| `denseSimilarityTopK` | 100 | 两者之和还须 ≥ `rerankTopN` |
| `enableRewrite` | `true` | 多轮对话改写 |

### Metadata 抽取

通过 `metaExtractColumns`（最多 5 个字段）在创建时为文档生成元数据，支持 `constant`、`variable`、`custom_prompt`、`regular`、`keywords` 五种取值方式。**仅在创建时生效，创建后不能通过更新接口补配。**

### Wiki 配置

旗舰版 + `basic_document_qa` 场景可在创建时开启 Wiki（`wikiEnabled=true`），需提供 `wikiConfig.extraction` 组，包括 `synthesisModelId`（可选 `qwen3.8-flash`/`qwen3.8-max`/`qwen3.7-plus`）和 `extractionGranularity`（`focused`/`standard`/`exhaustive`）。开启为异步操作，可通过查询 Agent 列表确认服务发布状态。

---

## 查询知识库列表

详见 [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)。

```bash
curl -G "$BASE_URL/api/v1/indices/rag/index/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -d "page_number=1" -d "page_size=20"
```

Query 参数：`page_number`（默认 1）、`page_size`（1-100，默认 10）、`pipeline_name`（按名称模糊过滤）。响应 `data.rows` 数组包含每个知识库的完整配置信息（嵌入模型、切片参数、重排配置、数据源等）。

---

## 更新知识库

详见 [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md)。

可修改字段：`name`、`description`、`rerankMinScore`，以及 Wiki 开关与配置。

> **注意**：更新接口的知识库 ID 参数名为 **`id`**，而删除接口为 **`index_id`**，监控接口为 **`indexId`**——三个接口命名各不相同，开发时务必注意区分。此外，`DenseSimilarityTopK`、`SparseSimilarityTopK`、`PipelineCommercialType` 等字段为 POP 专有，REST 更新接口不支持。

**Wiki 更新要点：**
- 已开启状态下修改只改传入的键，未传的保留原值
- 关闭后重新开启须重新提供完整 `wikiConfig.extraction`（关闭不保留原配置）
- 未开启状态下只传 `wikiConfig` 不传 `wikiEnabled` 会静默无效
- `wikiConfig` 传空对象 `{}` 报 `BadRequest.EmptyInput`

> **注意**：关闭 Wiki 会**永久删除**全部 Wiki Page 与本体知识图谱（含人工编辑和版本历史），无法恢复。再次开启需对全部文档重新生成并再次计费。

---

## 删除知识库

详见 [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md)。

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "your-kb-id"}'
```

**此操作不可逆**，知识库下所有文档、切片和索引数据将被一并移除。调用前请确认目标知识库已无业务依赖。

---

## 获取监控数据

详见 [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md)。

请求体需传 `indexId`、`startTimestamp`、`endTimestamp`。

> **注意**：时间戳为**秒级** Unix 时间戳（不是毫秒），结束时间最晚不超过起始时间 + 30 天。这与更新接口响应中的毫秒级时间戳（`updated_at`/`created_at`）不同，请勿混淆。

响应包含 `storageMonitorData`（存储上限与已用量，单位 GB）和 `qpsMonitorData`（峰值 QPS、请求总数、活跃秒平均 QPS，以及按时间窗口聚合的明细数据，含成功/限流/失败分类统计）。

---

## 限制与注意事项汇总

1. **参数命名不一致**：创建用 `docIds`，更新用 `id`，删除用 `index_id`，监控用 `indexId`。跨接口开发时需逐一核对。
2. **自动同步不支持**：创建接口不支持 `dataSync:true`，类目新增文件后需手动调用提交导入任务接口追加导入。同名重新上传可能生成新文件 ID，不会自动替换旧文档。
3. **Metadata 不可追加**：`metaExtractColumns` 仅创建时生效，后续无法通过更新接口补配。
4. **控制台报文 ≠ 公开 API**：控制台使用内部网关和专用参数（如 `dataType` 对应 `structureType`、`cornerstoneParam` 为内部字段），不要直接照抄控制台网络请求调用公开 API。
5. **`createIndexType`、`channelType` 暂不开放**，请勿传入。
6. **重排模型选型**：`gte-rerank` / `gte-rerank-hybrid` 后续停止更新，建议使用 `qwen3-rerank` 或 `qwen3-rerank-hybrid`。

## 来源文档

- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)



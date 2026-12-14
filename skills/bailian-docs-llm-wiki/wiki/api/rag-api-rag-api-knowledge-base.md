# rag api rag api knowledge base

百炼平台 RAG API 知识库模块提供了一套完整的 RESTful 接口，用于管理非结构化、结构化及多模态知识库的全生命周期。开发者可通过该模块实现知识库的创建与数据导入、列表查询、配置更新（含 Wiki 功能）、删除以及监控数据获取。所有接口均基于业务空间隔离，需配合有效的 API Key 进行鉴权调用。

## 核心功能与接口概览

知识库管理主要包含以下五个核心操作，详细参数定义请参考 [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) 中的子文档链接：

| 功能 | HTTP 方法 | 端点路径 | 说明 |
| :--- | :--- | :--- | :--- |
| **创建并导入** | POST | `/api/v1/indices/rag/index/create_v2` | 一步完成创建与文件导入，支持开启 Wiki 生成 |
| **查询列表** | GET | `/api/v1/indices/rag/index/list` | 分页查询当前业务空间下的知识库基本信息 |
| **更新配置** | POST | `/api/v1/indices/rag/index/update` | 修改名称、描述、重排序阈值及 Wiki 开关 |
| **删除知识库** | POST | `/api/v1/indices/rag/index/delete` | 永久删除知识库及其所有关联数据 |
| **获取监控** | POST | `/api/v1/indices/rag/index/monitor` | 查询存储用量和 QPS 性能指标 |

## 关键参数详解

### 1. 创建知识库 (`create_v2`)

创建接口合并了索引创建与数据提交任务，返回 `pipelineId`（知识库 ID）和 `ingestionId`（导入任务 ID）。

*   **结构类型 (`structureType`)**：必填。取值 `unstructured`（文档/图片/音视频）或 `structured`（表格）。
*   **知识库类型 (`knowledgeType`) 与场景 (`knowledgeScene`)**：可选但建议成对使用。若省略，系统根据 `structureType` 采用默认配置。
    *   `document`: 支持 `basic_document_qa`, `visual_perception_qa`, `lite_document_qa`。
    *   `image`: 固定为 `image_qa`，必须指定 `multimodalEmbeddingModelName`。
    *   `table`: 固定为 `basic_table_qa`。
*   **向量存储 (`sinkType`)**：必填。`DEFAULT`/`BUILT_IN` 为平台内置；`ADB` 需额外传入 `sinkInstanceId` 和 `sinkRegion`。注意 `lite_document_qa` 仅支持 `BUILT_IN`。
*   **数据源 (`sourceType`)**：必填。决定导入方式：
    *   `DATA_CENTER_FILE`: 需传 `docIds`（注意：请求体字段名为 `docIds`，但错误提示中可能显示为 `file_ids`）。
    *   `DATA_CENTER_CATEGORY`: 需传 `categoryIds`。
    *   `DATA_CENTER_STRUCTURED_TABLE`: 需传 `tableIds` 和 `columns`。
*   **切片配置**：支持 `chunkMode` (auto/length/page/regex/h1-h5)，`chunkSize` (默认 500, 范围 1-6000)，`overlapSize` (默认 100)。
*   **Wiki 配置**：仅旗舰版 (`enterprise`) 且基础文档问答场景可用。需设置 `wikiEnabled=true` 并提供 `wikiConfig.extraction` 相关参数（如 `synthesisModelId`, `extractionGranularity`）。详见 [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。

> **注意**：控制台浏览器网络请求中的参数（如 `dataType`, `cornerstoneParam`）与公开 API 契约不同，请勿直接照抄控制台报文。此外，本接口不支持通过 `dataSync` 自动同步新增文件，类目下新增文件需单独调用提交导入任务接口。

### 2. 更新知识库 (`update`)

用于修改知识库的基本属性和检索策略。

*   **ID 字段**：必填，字段名为 `id`（而非 `index_id` 或 `indexId`）。
*   **可修改项**：`name`, `description`, `rerankMinScore`。
*   **不可修改项**：`DenseSimilarityTopK`, `SparseSimilarityTopK`, `PipelineCommercialType` 等 POP 专有字段在 REST 接口中不支持传入。
*   **Wiki 变更**：
    *   关闭 Wiki (`wikiEnabled=false`) 会**永久删除**已生成的 Wiki Page 和知识图谱，无法恢复。
    *   重新开启 Wiki 时，必须重新提供完整的 `wikiConfig.extraction` 配置，否则报错。
    *   详见 [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md)。

### 3. 查询与监控

*   **列表查询**：支持按 `page_number`, `page_size` 分页，以及 `pipeline_name` 模糊搜索。响应中包含嵌入模型、重排序模型及切片配置等信息。详见 [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md)。
*   **监控数据**：查询存储用量（GB）和 QPS 指标。**时间戳必须为秒级 Unix 时间戳**（非毫秒），建议以字符串格式传入以避免精度问题。详见 [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md)。

## 限制与注意事项

1.  **参数命名陷阱**：
    *   创建接口中文件 ID 列表字段名为 `docIds`，但校验失败时的错误信息可能提及 `file_ids`。
    *   更新接口中知识库 ID 字段名为 `id`，而删除接口中为 `index_id`。请严格区分各接口的入参名称。
2.  **模型依赖**：
    *   使用 `visual_perception_qa` 或 `image_qa` 场景时，必须显式指定 `multimodalEmbeddingModelName`（如 `qwen3-vl-embedding`），否则报 `invalid multi embedding model`。
    *   基础文档问答默认使用 `text-embedding-v3`，建议新库指定 `text-embedding-v4` 以获得更好效果。
3.  **数据一致性**：
    *   删除知识库是不可逆操作，将移除所有文档、切片和索引数据。
    *   数据集内同名文件重新上传会生成新的 File ID，不会自动替换知识库中的旧文档引用；删除文件需在数据集和知识库中分别执行。
4.  **版本差异**：
    *   `lite_document_qa`（极速问答）场景强制要求 `sinkType=BUILT_IN`，使用 `DEFAULT` 会报错。
    *   `visual_document_qa` 场景虽在 API 中仍被接受，但控制台已不再提供入口，不建议在新建知识库时使用。

## 来源文档

- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)



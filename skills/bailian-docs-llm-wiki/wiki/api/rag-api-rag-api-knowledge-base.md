# rag api rag api knowledge base

百炼平台 RAG API 知识库模块提供了一套完整的 RESTful 接口，用于管理非结构化、结构化及多模态知识库的生命周期。开发者可通过该模块实现知识库的创建与数据导入、配置更新、列表查询、监控数据获取以及永久删除等操作，支持灵活配置向量模型、切片策略及检索重排参数。

## 核心功能与接口概览

知识库管理主要包含以下五个核心操作，所有接口均需通过 `Authorization: Bearer <API_KEY>` 进行鉴权，基础 URL 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。

| 功能 | HTTP 方法 | 端点路径 | 说明 |
| :--- | :--- | :--- | :--- |
| **创建并导入** | POST | `/api/v1/indices/rag/index/create_v2` | 一步完成创建和文件导入，返回知识库 ID 和任务 ID |
| **查询列表** | GET | `/api/v1/indices/rag/index/list` | 分页查询业务空间下的知识库及其配置信息 |
| **更新配置** | POST | `/api/v1/indices/rag/index/update` | 修改名称、描述、重排序阈值及 Wiki 配置 |
| **获取监控** | POST | `/api/v1/indices/rag/index/monitor` | 查询存储用量和 QPS 性能指标 |
| **删除知识库** | POST | `/api/v1/indices/rag/index/delete` | 永久删除知识库及其所有关联数据（不可逆） |

详细接口定义请参考 [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md)。

## 关键参数与配置详解

### 1. 创建知识库 (`create_v2`)

创建接口合并了索引创建与数据提交，核心参数包括结构类型、嵌入模型及数据源配置。

*   **结构与类型匹配**：
    *   `structureType`: 必填，取值 `unstructured`（文档/图片/音视频）或 `structured`（表格）。
    *   `knowledgeType` & `knowledgeScene`: 可选但需成对出现。例如 `document` 类型下可指定 `basic_document_qa` 或 `image_qa`。若省略，系统根据 `structureType` 采用默认配置。
    *   **注意**：`lite_document_qa` 场景强制要求 `sinkType=BUILT_IN`；`visual_perception_qa` 和 `image_qa` 必须指定 `multimodalEmbeddingModelName`（如 `qwen3-vl-embedding`）。

*   **数据导入模式 (`sourceType`)**：
    *   `DATA_CENTER_FILE`: 按文件 ID 导入，需传 `docIds`。
    *   `DATA_CENTER_CATEGORY`: 按类目 ID 导入，需传 `categoryIds`。
    *   `DATA_CENTER_STRUCTURED_TABLE`: 按结构化表导入，需传 `tableIds` 和 `columns`。

*   **切片与解析**：
    *   `chunkMode`: 支持 `auto`, `length`, `page`, `regex`, `h1`~`h5`。
    *   `chunkSize`: 默认 500，建议范围 300-800。
    *   `overlapSize`: 默认 100，必须小于 `chunkSize`。

*   **Wiki 增强（仅旗舰版）**：
    *   当 `pipelineCommercialType=enterprise` 且场景为基础文档问答时，可通过 `wikiEnabled=true` 开启 Wiki 生成。需同时配置 `wikiConfig.extraction.synthesisModelId` 等参数。详见 [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)。

### 2. 更新知识库 (`update`)

更新接口主要用于修改元数据和检索策略，不支持修改底层数据结构或嵌入模型。

*   **ID 字段差异**：请求体中的知识库 ID 字段名为 `id`，而非 `index_id` 或 `indexId`。
*   **可修改项**：
    *   `name`, `description`: 基本信息。
    *   `rerankMinScore`: 重排序最低分数阈值，范围 [0, 1]。
    *   **Wiki 配置**：支持开启、关闭或修改 Wiki 抽取模型及粒度。
        *   **警告**：关闭 Wiki 会删除已生成的所有页面和图谱，无法恢复。重新开启需重新计费并全量重建。
        *   **陷阱**：未开启状态下只传 `wikiConfig` 不传 `wikiEnabled` 将静默无效；关闭后重新开启必须提供完整的 `wikiConfig.extraction` 对象。
*   **POP 专有字段限制**：REST 接口不支持 `DenseSimilarityTopK`、`SparseSimilarityTopK` 等 POP 专有字段，请勿传入。详见 [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md)。

### 3. 查询与监控

*   **查询列表 (`list`)**：
    *   支持通过 `pipeline_name` 模糊搜索。
    *   响应中包含详细的配置回显，如 `embeddingModelName`、`rerankModelName`、`chunkSize` 等，便于校验当前状态。
*   **获取监控 (`monitor`)**：
    *   **时间戳单位**：务必使用**秒级** Unix 时间戳（字符串或整数均可），而非毫秒。
    *   **查询范围**：结束时间最晚不超过起始时间 + 30 天。
    *   返回数据包括存储用量（GB）和 QPS 统计（峰值、平均、成功/失败/限流分布）。

## 使用方式示例

### 创建图片问答知识库

```json
POST /api/v1/indices/rag/index/create_v2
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

### 更新重排序阈值

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "id": "your-kb-id",
    "rerankMinScore": 0.2
  }'
```

### 查询监控数据

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/monitor" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "indexId": "your-kb-id",
    "startTimestamp": "1780900000",
    "endTimestamp": "1781000000"
  }'
```

## 限制与注意事项

1.  **参数命名不一致性**：
    > **注意**：不同接口对知识库 ID 的参数名定义不同。创建接口返回 `data.pipelineId`，更新接口入参为 `id`，删除接口入参为 `index_id`，监控接口入参为 `indexId`。调用时请严格参照各接口文档，避免混淆。

2.  **错误信息误导**：
    > **注意**：在创建知识库时，如果 `docIds` 校验失败，错误信息中可能会提示参数名为 `file_ids`，但实际请求体中必须使用 `docIds`。请以文档定义的参数名为准。

3.  **控制台报文差异**：
    > **注意**：浏览器控制台捕获的网络请求可能包含内部网关专用参数（如 `cornerstoneParam`、`dataType` 对应 `structureType` 等），这些参数不属于公开 API 契约。直接照抄控制台报文调用公开 API 可能导致鉴权失败或参数错误。

4.  **数据同步机制**：
    *   本接口不支持通过 `dataSync` 参数开启自动同步。
    *   类目新增文件后，需单独调用“提交导入任务”接口追加导入。
    *   数据集同名重新上传不会自动替换知识库旧文档，需手动处理删除与新增。

5.  **废弃模型提示**：
    *   重排序模型 `gte-rerank` 和 `gte-rerank-hybrid` 后续将停止更新，建议使用默认的 `qwen3-rerank` 或 `qwen3-rerank-hybrid`。

## 来源文档

- [知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-knowledge-base)
- [创建知识库并导入](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-create-index)
- [更新知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-index)
- [查询知识库列表](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-list-indices.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-indices)
- [获取知识库监控数据](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-get-index-monitor)
- [删除知识库](../../raw/application-api-reference/rag-api/rag-api-knowledge-base/rag-api-delete-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-index)



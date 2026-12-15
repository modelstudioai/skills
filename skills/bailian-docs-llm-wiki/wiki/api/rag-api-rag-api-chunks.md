# rag api rag api chunks

百炼 RAG API 提供了一套完整的切片（Chunk）管理接口，支持对知识库中的文本、表格及图片数据进行新增、查询、更新和删除操作。开发者可通过这些接口精细控制检索单元的内容与状态，实现动态数据维护。所有接口均基于 RESTful 风格设计，需配合有效的 Endpoint 与鉴权配置使用。

## 功能概览

切片管理模块包含以下四个核心子接口：
*   **新增切片**：向指定知识库添加新的内容片段。
*   **查询切片列表**：分页获取知识库内的切片详情及元数据。
*   **更新切片**：修改现有切片的内容、标题或检索状态。
*   **删除切片**：批量移除不再需要的切片数据。

详细接口定义可参考 [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) 索引页。

## 关键参数与通用规范

### 基础配置
所有请求均需通过 Header 传递 `Authorization: Bearer $BAILIAN_API_KEY` 和 `Content-Type: application/json`。
*   **Base URL**: `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`
*   **知识库 ID (`pipelineId` / `indexId`)**: 创建知识库时返回的唯一标识，几乎所有切片操作均需传入此参数以定位目标库。

### 切片内容限制
不同操作对切片内容有特定的长度约束，开发时需严格校验：
*   **新增切片**：`content` 字段最大长度为 **6000** 字符。
*   **更新切片**：`content` 字段长度必须在 **10-6000** 字符之间，且不能超过创建知识库时设定的最大分段长度。

> **注意**：在 [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) 文档中未明确提及最小长度限制，但在 [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) 中明确要求最小为 10 字符。建议在实际业务逻辑中统一遵循“非空且不超过 6000”的原则，若涉及更新操作则务必确保满足最小长度要求，以免报错。

## 接口详解

### 1. 新增切片 (Add Chunk)
用于向知识库注入新数据。支持文档搜索类（document）、数据查询类（table）和图片问答类（image）知识库，**不支持**音视频搜索类（multimedia）。

*   **Endpoint**: `POST /api/v1/indices/rag/index/chunk/create`
*   **前置条件**: 目标文档必须已完成导入（状态为 `FINISH`），否则调用会失败。
*   **幂等性与限流**: 该接口具有幂等性，但频繁调用会被限流，频率请勿超过 **10 次/秒**。
*   **数据结构差异**:
    *   **Document 类型**: `field` 对象包含固定 Key，如 `content` (必填), `title`, `image_urls`。
    *   **Table/Image 类型**: `field` 对象的 Key 由 Excel 列标题决定，Value 为对应列值。参与检索的表头为必填项。

更多细节请参考 [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md)。

### 2. 查询切片列表 (List Chunks)
用于检索知识库中已有的切片信息，常用于调试或前端展示。

*   **Endpoint**: `POST /api/v1/indices/rag/index/chunklist`
*   **过滤逻辑**:
    *   `docId`: 按文档 ID 过滤。**注意**：对于文档搜索类和音视频搜索类知识库，此参数必传；对于数据查询类和图片问答类知识库，无需传入。
    *   `pageNum` / `pageSize`: 支持分页，默认每页 20 条，最大 100 条。
*   **响应结构**: 返回 `data.nodes` 数组，每个节点包含 `metadata`，其中 `_id` 为切片全局唯一标识，后续更新或删除操作需依赖此 ID。

### 3. 更新切片 (Update Chunk)
修改特定切片的属性。

*   **Endpoint**: `POST /api/v1/indices/rag/index/chunk/update`
*   **必填参数**:
    *   `chunkId`: 切片 ID（来自 List 接口的 `node.metadata._id`）。
    *   `dataId`: 文件 ID。
    *   `content`: 新的切片内容。
    *   `isDisplayedChunkContent`: 布尔值，控制该切片是否参与检索。设为 `false` 可实现“软隐藏”，保留数据但不影响召回结果。
*   **标题处理**: `title` 为选填。传入空字符串可清空标题；不传则保持原标题不变。

### 4. 删除切片 (Delete Chunk)
批量删除切片。

*   **Endpoint**: `POST /api/v1/indices/rag/index/chunk/delete`
*   **限制**: 单次请求最多删除 **10** 个切片。
*   **风险警告**: 此操作**不可逆**，删除后数据无法恢复。建议在调用前通过 List 接口确认 `chunkIds` 的正确性。

## 错误码与排查

常见 HTTP 错误码如下：

| HTTP 状态码 | 错误码 | 说明 |
| :--- | :--- | :--- |
| 400 | `Index.InvalidParameter` | 请求参数缺失或无效（如 content 超长、ID 格式错误等） |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失 |

**特殊错误提示解读**：
在新增切片时，如果目标文档仍在导入中，可能会收到 `Required parameter(dataId) missing or invalid` 的错误。这通常不代表 `dataId` 本身有误，而是指文档尚未就绪，请先检查文档状态是否为 `FINISH`。

## 来源文档

- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)



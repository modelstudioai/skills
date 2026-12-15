# rag api rag api wiki generation

百炼 RAG API 的 Wiki 生成模块提供了一套完整的接口，用于管理知识库中自动生成的结构化 Wiki 内容。开发者可以通过这些接口查询生成进度、取消任务、浏览目录结构、获取链接图谱以及查看统计信息，从而实现对 Wiki 生命周期的精细化控制与可视化展示。

## 核心功能与接口概览

Wiki 生成功能主要包含以下五个核心子模块，所有接口均基于 `POST` 方法调用：

1.  **查询生成进度**：按文档级状态统计知识库内的文档数量，监控生成任务的实时进展。
2.  **取消生成**：中断当前正在进行的 Wiki 生成任务，将处理中的文档撤下。
3.  **查询目录列表**：逐层查询 Wiki 目录结构，返回页面数及下级目录标记。
4.  **查询链接图谱**：获取 Wiki 页面之间的有向链接关系及图谱规模统计。
5.  **查询 Wiki 总览**：获取 Wiki 简介及按页面类型分组的目录条目，适合渲染首屏。
6.  **查询统计信息**：获取页面总数、类型分布、链接数及孤立页数量等宏观指标。

详细的功能列表与导航可参考 [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md)。

## 关键参数说明

所有 Wiki 相关接口的请求体中，`index_id` 均为必填字段，其值为创建知识库时返回的 `data.pipelineId`。不同接口根据业务场景支持特定的可选参数：

### 通用参数
*   **`index_id`** (string, 必填): 知识库唯一标识。

### 特定接口参数
*   **查询目录列表** (`/api/v1/indices/wiki/folders/list`)
    *   `parent_id`: 上级目录 ID，不传则查询根目录。
    *   `page_types`: 过滤页面类型（如 `SUMMARY`, `ENTITY`, `CONCEPT`, `INDEX`）。
*   **查询链接图谱** (`/api/v1/indices/wiki/graph`)
    *   `mode`: 图谱模式，支持 `OVERVIEW`（全库概览）和 `CENTERED`（以某页面为中心）。
    *   `center_slug`: 中心页面路径标识，`CENTERED` 模式下必填。
    *   `depth`: 向外扩展层数，仅 `CENTERED` 模式生效，范围 1-3。
    *   `limit`: 返回节点数上限，默认 500，最大 2000。
*   **查询 Wiki 总览** (`/api/v1/indices/wiki/index`)
    *   `page_types`: 指定返回的分组类型，默认返回摘要、实体、概念三类。
    *   `cursor`: 分页游标，用于翻页。
    *   `limit`: 每个分组本次最多返回条数，默认 50，最大 200。

> **注意**：在 [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) 中，响应字段 `status_code` 代表业务状态码，而非 HTTP 传输层状态码。判定调用是否成功应以 `success` 布尔字段为准。

## 使用方式示例

以下示例展示了如何调用“查询生成进度”接口来监控知识库的 Wiki 生成状态。请确保已配置正确的 `BASE_URL` 和 `BAILIAN_API_KEY`。

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/progress" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt"
}'
```

成功响应将返回各状态下的文档计数，例如：
```json
{
  "data": {
    "pending": 3,      // 待提交
    "processing": 5,   // 生成中
    "ready": 40,       // 生成成功
    "failed": 2        // 生成失败
  }
}
```

对于需要浏览具体内容的场景，可使用 [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) 接口逐层展开目录树，或通过 [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) 获取页面间的关联关系以构建知识网络视图。

## 限制与注意事项

1.  **前置条件**：除“查询生成进度”外，其他接口要求知识库必须已开启 Wiki 功能。若未开启，调用时会返回 `Index.WikiNotEnabled` 错误。开启方法参见创建或更新知识库的相关文档。
2.  **异步取消机制**：调用 [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) 接口仅代表受理请求，撤销过程是异步的。期间文档状态会变为 `cancelling`，最终落回 `pending`、`ready` 或 `failed`。在取消尚未结束前，新的提交操作可能会返回 `Index.WikiCancelInProgress` 错误。
3.  **图谱截断**：在查询链接图谱时，如果节点数超过 `limit` 设置，响应中的 `meta.truncated` 将为 `true`。此时返回的数据不完整，建议调大 `limit` 或使用 `CENTERED` 模式缩小查询范围。
4.  **失败重试**：生成失败的文档（`failed` 状态）不会自动重新生成，需要开发者手动通过文档提交接口重新触发。
5.  **错误处理**：常见错误包括 `Index.InvalidParameter`（参数非法）、`Index.IndexNotExist`（知识库不存在）以及 `Index.IndexFrozen`（知识库冻结）。排查问题时请务必记录并保留响应中的 `request_id`。

## 来源文档

- [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress)
- [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-generation)
- [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders)
- [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel)
- [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph)
- [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-index)
- [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats)



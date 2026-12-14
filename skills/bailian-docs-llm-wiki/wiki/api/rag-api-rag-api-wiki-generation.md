# rag api rag api wiki generation

百炼 RAG API 的 Wiki 生成模块提供了一套完整的接口，用于管理知识库中基于文档自动生成的结构化 Wiki 页面。开发者可以通过这些接口监控生成进度、取消任务、查询目录结构、获取链接图谱以及查看统计信息，从而实现对知识库内容组织状态的全面掌控。

## 核心功能与接口概览

Wiki 生成功能主要包含以下五个核心操作，所有接口均使用 `POST` 方法，基础路径为 `/api/v1/indices/wiki/`：

| 功能 | 接口路径 | 描述 |
| :--- | :--- | :--- |
| **查询生成进度** | `/progress` | 按状态统计知识库内文档的 Wiki 生成情况 [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) |
| **取消生成** | `/cancel` | 中断当前正在进行的 Wiki 生成任务 |
| **查询目录列表** | `/folders/list` | 逐层查询 Wiki 目录结构及页面数量 |
| **查询链接图谱** | `/graph` | 获取 Wiki 页面间的引用关系网络 |
| **查询 Wiki 总览** | `/index` | 获取 Wiki 简介及按类型分组的目录条目 |
| **查询统计信息** | `/stats` | 获取页面总数、类型分布及孤立页等宏观数据 |

> **注意**：除“查询生成进度”外，其他接口通常要求知识库已开启 Wiki 功能。若未开启，调用时会返回 `Index.WikiNotEnabled` 错误。

## 关键参数说明

### 通用请求参数
所有接口均需传入 `index_id`（知识库 ID），该值对应创建知识库时返回的 `data.pipelineId`。

### 特定接口参数详解

#### 1. 查询生成进度 (`/progress`)
此接口不要求知识库必须开启 Wiki，可用于检查任何知识库的状态。响应中的 `data` 字段包含六档状态计数：
*   `none`: 无需处理的文档数。
*   `pending`: 待提交（新导入或撤销后）的文档数。
*   `processing`: 正在生成的文档数。
*   `cancelling`: 取消处理中的文档数。
*   `ready`: 生成成功的文档数。
*   `failed`: 生成失败的文档数（需手动重新提交）。

#### 2. 查询目录列表 (`/folders/list`)
支持通过 `parent_id` 实现层级遍历，通过 `page_types` 过滤特定类型的页面（如 `SUMMARY`, `ENTITY`, `CONCEPT`, `INDEX`）。返回结果包含每个目录的 `folder_id`、`name`、`path` 以及符合筛选条件的 `page_count`。

#### 3. 查询链接图谱 (`/graph`)
提供两种模式：
*   `OVERVIEW`: 返回全库概览。
*   `CENTERED`: 以 `center_slug` 为中心，扩展 `depth` 层（默认 1，最大 3）的子图。
*   **限制**: `limit` 控制返回节点数上限（默认 500，最大 2000）。若达到上限，`meta.truncated` 将为 `true`，此时建议调大 limit 或使用 `CENTERED` 模式缩小范围 [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md)。

#### 4. 查询 Wiki 总览 (`/index`)
适合渲染首屏目录。支持分页，通过 `cursor` 和 `limit` 控制每页条数。各分组（如 `CONCEPT`）独立维护 `next_cursor`，翻页时需将目标分组的游标原样传回。

## 使用方式示例

以下以“查询生成进度”为例，展示标准调用流程：

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/progress" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt"
}'
```

其中 `$BASE_URL` 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。

对于需要开启 Wiki 功能的接口（如取消生成），请确保在创建或更新知识库时已启用相关配置。

## 限制与注意事项

1.  **异步特性**：
    *   “取消生成”接口返回仅代表受理成功，实际撤销是异步过程。期间文档状态会变为 `cancelling`，最终落回 `pending`、`ready` 或 `failed`。需轮询“查询生成进度”接口观察最终状态 [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md)。
    *   在取消尚未结束时，尝试提交新的 Wiki 生成任务可能会返回 `Index.WikiCancelInProgress` 错误。

2.  **失败重试机制**：
    *   状态为 `failed` 的文档不会自动重试，开发者需通过“指定文档提交 Wiki 生成”接口手动重新触发。

3.  **数据一致性**：
    *   “查询统计信息”中的 `orphan_count` 指没有任何页面链入的非 `INDEX` 类型页面，可用于优化知识图谱的连接性。
    *   “查询链接图谱”中的 `link_count` 是全局统计值，可能大于当前子图中实际返回的连边数。

4.  **错误处理**：
    *   常见错误码包括 `Index.InvalidParameter`（参数非法）、`Index.IndexNotExist`（知识库不存在）、`Index.WikiNotEnabled`（未开启 Wiki）等。排查问题时请务必记录并反馈响应中的 `request_id`。

## 来源文档

- [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-generation)
- [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress)
- [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel)
- [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders)
- [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph)
- [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-index)
- [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats)



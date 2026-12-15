# rag api rag api wiki pages

百炼平台 RAG API 的 Wiki 页面管理模块提供了一套完整的 RESTful 接口，用于对知识库中的结构化 Wiki 内容进行全生命周期管理。开发者可以通过这些接口实现页面的查询、创建、更新、删除以及历史版本的追溯与回滚，从而构建动态维护的知识图谱或文档中心。

## 核心功能与接口概览

Wiki 页面管理主要包含**读取**（列表/详情/版本）和**写入**（新建/更新/删除/回滚）两大类操作。所有接口均基于 `POST` 方法，需配置正确的 Endpoint 与鉴权信息。

### 1. 读取类接口
*   **查询页面列表**：支持按类型、目录、关键词过滤及排序，返回元数据但不含正文。详见 [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md)。
*   **查询页面详情**：获取指定 `slug` 页面的完整内容、来源文档及链接关系。详见 [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md)。
*   **查询版本列表**：分页获取页面的历史版本记录，仅包含版本号、标题和编辑方式。详见 [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md)。
*   **查询版本详情**：获取特定历史版本的完整内容快照。注意：此接口仅用于查询历史版本，当前版本请使用“查询页面详情”。详见 [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md)。

### 2. 写入类接口
*   **新建页面**：手动创建概念页（CONCEPT）或实体页（ENTITY）。摘要页和总览页由系统自动生成，不支持手动新建。详见 [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md)。
*   **更新页面**：修改现有页面的标题、摘要或正文。支持乐观锁并发控制。详见 [更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md)。
*   **删除页面**：移除指定页面及其在检索结果中的存在。详见 [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md)。
*   **回滚页面**将页面恢复至指定的历史版本状态，这会生成一个新的版本号而非覆盖旧版本。详见 [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md)。

## 关键参数说明

在使用上述接口时，以下参数是定位和操作页面的核心标识：

| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `index_id` | string | 是 | 知识库 ID，即创建知识库时返回的 `data.pipelineId`。 |
| `slug` | string | 视接口而定 | 页面路径标识，知识库内唯一。**区分大小写**。最长 255 字节。建议全小写，因为正文中的链接目标会归一化为小写。 |
| `wiki_page_id` | string | 视接口而定 | 页面的稳定内部 ID。在更新、删除和回滚操作中，必须与 `slug` 一起传入以精确定位页面。 |
| `version` / `current_version` | integer | 是 (写操作) | 用于并发校验的版本号。执行更新、删除或回滚前，必须先通过“查询页面详情”获取当前最新版本号并传入。若版本不一致，请求将被拒绝。 |
| `page_type` | string | 是 (新建) | 页面类型。手动新建仅支持 `CONCEPT`（概念页）和 `ENTITY`（实体页）。 |

> **注意**：在 [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md) 中，如果传入的是页面当前的版本号，接口会返回 `Index.WikiRevisionNotFound` 错误。当前版本的内容应始终通过 [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) 获取。

## 使用方式与最佳实践

### 基础调用结构
所有接口均需携带 Bearer Token 进行鉴权，请求体为 JSON 格式。

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/pages/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "query": "检索",
    "page_types": ["CONCEPT"],
    "page_number": 1,
    "page_size": 10
}'
```
其中 `$BASE_URL` 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。

### 页面链接机制
在 Markdown 格式的 `content` 字段中，可以使用双括号语法建立页面间的引用关系：
*   `slug`：直接链接到目标页面。
*   `显示文字`：链接到目标页面并自定义显示文本。
系统会自动解析这些链接，并在响应中通过 `out_links`（链出）和 `in_links`（链入）字段返回关联关系。

### 并发控制流程
对于更新、删除和回滚操作，推荐遵循以下流程以避免冲突：
1.  调用 **查询页面详情** 获取最新的 `version`。
2.  执行业务逻辑修改内容。
3.  调用 **更新/删除/回滚** 接口，传入步骤 1 获取的 `version`。
4.  若收到 `Index.WikiPageVersionConflict` 错误，说明页面在此期间已被其他进程修改，需重新从步骤 1 开始。

## 限制与注意事项

1.  **前置条件**：知识库必须已开启 Wiki 功能。若未开启，所有接口将返回 `Index.WikiNotEnabled` 错误。
2.  **生成状态锁定**：当知识库正在执行 Wiki 生成任务时，任何写入操作（新建、更新、删除、回滚）都会失败，返回 `Index.WikiGenerationInProgress`。请等待生成完成后再进行操作。
3.  **Slug 不可变**：`slug` 一旦创建便不可修改。若需更改页面路径，只能删除旧页面并创建新页面。
4.  **历史版本清理**：历史版本并非永久保留，系统会根据策略清理旧版本。因此，`version` 号不保证连续，且较早的历史版本可能无法通过 [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md) 获取。
5.  **错误处理**：通用鉴权错误和服务开通错误请参考 Knowledge API 错误码文档。业务特定错误如 `Index.WikiPageAlreadyExist`（Slug 重复）、`Index.WikiFolderNotFound`（目录不存在）等需根据具体场景处理。

## 来源文档

- [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-pages)
- [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-revisions)
- [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-revision)
- [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-page)
- [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-create-page)
- [更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-update-page)
- [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-delete-page)
- [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-revert-page)
- [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-pages)



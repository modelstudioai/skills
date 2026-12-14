# rag api rag api wiki pages

百炼平台 RAG API 的 Wiki 页面管理模块提供了一套完整的 CRUD 接口，用于对知识库中自动生成的 Wiki 页面进行查询、创建、更新、删除及版本回滚操作。该模块支持按类型、目录和关键词检索页面，并具备严格的并发控制机制以确保数据一致性。开发者可通过这些接口实现自定义的知识库内容维护与自动化编辑流程。

## 核心功能与接口概览

Wiki 页面管理主要包含以下三类操作：
1. **查询类**：获取页面列表（支持过滤与排序）、查看页面详情、查询历史版本列表及特定版本详情。
2. **写入类**：新建页面（仅限概念页与实体页）、更新页面内容（标题、摘要、正文）。
3. **维护类**：删除页面、将页面回滚至指定历史版本。

所有接口均基于 `POST` 方法调用，基础路径为 `/api/v1/indices/wiki/...`。详细的功能索引可参考 [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md)。

## 关键参数说明

### 通用必填参数
*   `index_id`: 知识库 ID，即创建知识库时返回的 `data.pipelineId`。
*   `slug`: 页面路径标识，在知识库内唯一。**注意**：`slug` 区分大小写，且在更新、删除、回滚操作中，必须与 `wiki_page_id` 对应同一页面，否则报错。

### 页面类型 (`page_type`)
系统支持四种页面类型，但手动创建时仅允许部分类型：
*   `SUMMARY`: 摘要页（由生成产出，不可手动新建）
*   `ENTITY`: 实体页（可手动新建）
*   `CONCEPT`: 概念页（可手动新建）
*   `INDEX`: 总览页（由生成产出，不可手动新建）

### 并发控制参数 (`version`)
在执行更新、删除或回滚操作时，必须传入 `version` 字段。该值应为操作前从“查询页面详情”接口获取的最新版本号。若传入的版本号与服务端当前版本不一致，请求将被拒绝并返回 `Index.WikiPageVersionConflict` 错误，以防止覆盖他人修改。

## 使用方式与最佳实践

### 1. 查询页面列表
使用 `/api/v1/indices/wiki/pages/list` 接口分页获取页面元数据。列表接口不返回正文内容，仅包含标题、摘要、别名等基本信息。支持通过 `query` 参数对标题、正文和别名进行模糊匹配，或通过 `folder_id` 限定目录范围。具体参数定义见 [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md)。

### 2. 获取页面详情
使用 `/api/v1/indices/wiki/pages/get` 接口根据 `slug` 获取页面的完整 Markdown 正文、来源文档链接及内部链接关系（`out_links`, `in_links`）。这是获取页面具体内容以进行后续编辑的必要步骤。详见 [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md)。

### 3. 更新页面内容
使用 `/api/v1/indices/wiki/pages/update` 接口修改页面的 `title`、`summary` 或 `content`。
*   **局部更新**：未传入的字段保持原值不变。
*   **清空字段**：传入空字符串 `""` 表示清空该字段。
*   **链接重算**：若更新 `content`，系统会自动解析其中的 `slug` 语法并重算页面间的链接关系。
*   **限制**：`slug`、`page_type`、`aliases` 和所在目录不可通过此接口修改。

### 4. 版本管理与回滚
*   **查询历史**：通过 `/api/v1/indices/wiki/revisions/list` 获取历史版本列表，再通过 `/api/v1/indices/wiki/revisions/get` 查看特定历史版本的详情。
*   **执行回滚**：使用 `/api/v1/indices/wiki/pages/revert` 将页面恢复到指定的 `target_version`。回滚操作不会删除历史版本，而是创建一个新版本（`edit_type` 为 `REVERT`），其内容与目标历史版本一致。

## 限制与注意事项

> **注意**：
> 1. **前置条件**：调用任何 Wiki 接口前，必须确保知识库已开启 Wiki 功能。若未开启，将返回 `Index.WikiNotEnabled` 错误。
> 2. **生成状态冲突**：当知识库正在自动生成 Wiki 内容时（状态为 `Index.WikiGenerationInProgress`），禁止执行创建、更新、删除或回滚操作。需等待生成任务完成后再进行编辑。
> 3. **Slug 规范**：新建页面时，`slug` 只能包含字母、数字和连字符，可用单个 `/` 分段，且不能以 `/` 开头或结尾。建议全小写，因为正文中的链接目标会被归一化为小写。
> 4. **超时处理**：遇到 `Index.WikiOperationTimeout` 或 `Index.WikiPageWriteTimeout` 时，结果状态未知。建议先调用查询接口刷新页面状态，确认操作是否生效后再决定是否重试，避免重复创建或数据不一致。
> 5. **来源文档依赖**：若页面的来源文档处于非“生成完成”状态，尝试编辑或删除该页面可能会触发 `Index.WikiPageSourceEvidenceConflict` 错误。

## 来源文档

- [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-pages)
- [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-page)
- [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-pages)
- [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-revisions)
- [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-revision)
- [更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-update-page)
- [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-create-page)
- [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-delete-page)
- [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-revert-page)



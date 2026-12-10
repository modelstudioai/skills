# rag api rag api wiki pages

Wiki 页面管理是百炼知识库（Knowledge API）中用于读写 Wiki 页面及其历史版本的一组接口，覆盖页面的列表查询、详情读取、新建、更新、删除、回滚，以及历史版本的列表与详情查询。所有接口均为 `POST`，以 `index_id`（知识库 ID）+ `slug`（页面路径标识）定位资源，写入操作统一使用版本号做乐观并发校验。本页汇总各接口的参数、约束与错误处理要点，具体字段以各原始接口文档为准。

## 接口一览

入口目录见 [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md)。

| 功能 | 路径 | 说明 |
| --- | --- | --- |
| 查询页面列表 | `/api/v1/indices/wiki/pages/list` | 分页 + 类型/目录/关键词过滤，不返回正文 |
| 查询页面详情 | `/api/v1/indices/wiki/pages/get` | 按 `slug` 取正文、摘要、来源文档与链接关系 |
| 查询版本列表 | `/api/v1/indices/wiki/revisions/list` | 历史版本，按版本号倒序，不含正文 |
| 查询版本详情 | `/api/v1/indices/wiki/revisions/get` | 按 `slug` + `version` 取某历史版本内容 |
| 新建页面 | `/api/v1/indices/wiki/pages/create` | 仅支持 `CONCEPT` / `ENTITY`，初始版本 1 |
| 更新页面 | `/api/v1/indices/wiki/pages/update` | 改标题/摘要/正文，需传 `version` |
| 删除页面 | `/api/v1/indices/wiki/pages/delete` | 需传 `version`，成功不返回 `data` |
| 回滚页面 | `/api/v1/indices/wiki/pages/revert` | 需传 `target_version` + `current_version` |

## 前提与调用方式

- 知识库必须已开启 Wiki：新建知识库时开启，存量知识库通过更新知识库接口开启；未开启时所有接口返回 `Index.WikiNotEnabled`。
- `index_id` 即创建知识库返回的 `data.pipelineId`。
- Endpoint：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID）；鉴权头 `Authorization: Bearer $BAILIAN_API_KEY`。

典型读取链路：`pages/list` 拿到 `slug` 与 `wiki_page_id` → `pages/get` 拿到 `content` 与 `version` → 携带 `version` 调用写接口。

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/pages/get" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt", "slug": "concept/rag"}'
```

判定调用结果以响应体的 `success` 为准；`status_code` 是业务状态码，不代表 HTTP 状态码。排查问题时提供 `request_id`。

## 页面模型与关键参数

**页面类型（`page_type`，大小写敏感）**：`SUMMARY` 摘要页、`ENTITY` 实体页、`CONCEPT` 概念页、`INDEX` 总览页。其中只有 `CONCEPT` 与 `ENTITY` 可手动新建，`SUMMARY` / `INDEX` 由生成产出。页面类型创建后不可修改。

**`slug`**：知识库内唯一，创建后不可修改，区分大小写，最长 255 字节（UTF-8）。仅允许字母、数字、连字符，可用单个 `/` 分段，`/` 不能在首尾或连续。建议全小写——正文链接中的目标会被归一为小写。详见 [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md)。

**版本与并发校验**：`version` 从 1 起，更新与回滚后递增；历史版本会被保留策略清理，版本号不保证连续。更新/删除传 `version`，回滚传 `current_version`，都必须是操作前读到的当前版本号，不一致返回 `Index.WikiPageVersionConflict`（409）。写接口还要求 `slug` 与 `wiki_page_id` 对应同一页面，否则同样报该错误码。

**目录**：`folder_id` 取自 Wiki 目录列表接口。查询列表时不传 = 全部目录，空串 = 仅根目录（只含直属页面，不含子目录），两者语义不同；新建时不传或空串均落在根目录。`category_path` 为目录名层级路径，根目录页面为 `[]`。

**正文与链接**：`content` 为 Markdown，最长 50000 字符；正文中用双中括号包裹目标 `slug`（可追加 `|显示文字`）指向其他页面，这些引用构成 `out_links` / `in_links`。更新时只要传了 `content`，就按新正文重算链接关系。

**长度限制汇总**：`title` ≤ 512 字节且不可空白；`summary` ≤ 2000 字符；`content` ≤ 50000 字符；列表 `query` ≤ 1024 字节。

### 查询页面列表参数

参见 [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md)。

| 参数 | 必填 | 要点 |
| --- | --- | --- |
| `index_id` | 是 | 知识库 ID |
| `page_types` | 否 | 数组，空/不传 = 全部；取值大小写敏感，重复值去重 |
| `folder_id` | 否 | 不传 = 全部目录；空串 = 仅根目录 |
| `query` | 否 | 对标题、正文、别名做不区分大小写包含匹配，**不匹配摘要**；与其他条件 AND |
| `sort_by` | 否 | `UPDATED_AT` / `CREATED_AT` / `TITLE` / `PAGE_TYPE` |
| `sort_order` | 否 | `DESC` / `ASC` |
| `page_number` | 否 | 默认 1，范围 1–5000；超出总页数返回空 `rows`，不报错 |
| `page_size` | 否 | 默认 20，范围 1–200；越界报错，不静默截断 |

响应 `rows` 元素含 `wiki_page_id`、`slug`、`title`、`page_type`、`summary`、`aliases`、`folder_id`、`category_path`、`version`、`created_at`、`updated_at`（时间为毫秒级 Unix 时间戳），不含正文。

### 版本查询

- [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md)：按版本号倒序，返回 `version`、`title`、`edit_type`、`edited_at`，不含正文；分页参数同上（1–5000 / 1–200）。
- [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md)：只能查历史版本，传入当前版本号返回 `Index.WikiRevisionNotFound`；响应仅含该版本自身内容（`title`、`page_type`、`summary`、`content`、`aliases`、`edit_type`、`edited_at`），不含来源文档、目录与链接关系。
- `edit_type` 取值：`AUTO` 自动生成、`AGENT` Agent 对话工具修改、`USER` 人工编辑、`REVERT` 回滚产生。

> **注意**：版本列表文档声明"不含页面当前版本"，但其响应示例中出现了 `version: 2`，而同一页面在详情接口中的当前版本也是 2。实际是否包含当前版本请以线上返回为准，不要依赖"列表首项一定是历史版本"的假设；需要当前内容一律走 `pages/get`。

## 写入接口要点

**新建**（[新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md)）：必填 `index_id`、`slug`、`title`、`page_type`；可选 `content`、`summary`、`folder_id`。成功返回完整页面，`version = 1`，页面立即参与 Wiki 检索。`slug` 被占用返回 `Index.WikiPageAlreadyExist`。

**更新**（[更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md)）：必填 `index_id`、`wiki_page_id`、`slug`、`version`。`title` / `summary` / `content` 三项独立：不传保持原值，`summary`、`content` 传空串表示清空，`title` 传了就不能空白。页面类型、别名、所在目录不可修改，`slug` 不能用于改名。提交内容与当前内容完全一致时不产生新版本。

**删除**（[删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md)）：必填 `index_id`、`wiki_page_id`、`slug`、`version`。成功不返回 `data`，以 `success` 判定；删除后页面不再出现在列表与检索结果中。

**回滚**（[回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md)）：必填 `index_id`、`wiki_page_id`、`slug`、`target_version`、`current_version`。恢复目标版本的标题、摘要、正文、页面类型与别名，并**产生一个新版本**（返回的 `version` 大于回滚前版本，而非 `target_version`），历史版本本身不变。`target_version` 必须是与当前版本不同的历史版本，相同则报 `Index.InvalidParameter`。

## 限制与注意事项

- 页面新建后 `slug`、`page_type`、`aliases`、`folder_id` 均不可通过更新接口修改；需要换路径只能新建 + 删除。
- 新建页面后立即参与检索；写入生效存在同步过程，超时类错误不代表失败或成功。
- 知识库正在生成 Wiki、或页面来源文档未处于生成完成状态时，写入会被拒绝（409）。
- 历史版本会被清理，版本号不保证连续；不要缓存版本号长期用于回滚。
- 列表接口不返回正文，详情接口不返回历史版本内容，版本详情不返回来源文档与链接关系——按需组合调用。

> **注意**：根目录页面的 `folder_id` 表示方式在不同接口间不一致：查询列表/详情文档说明"根目录页面不返回该字段"，而新建/更新/回滚的响应字段说明与示例中根目录页面返回空串 `""`。客户端解析时应同时兼容"字段缺失"与"空串"两种情况。

> **注意**：`parent_slug` 只出现在新建/更新/回滚的响应中，查询页面详情的响应字段表未列出该字段；不要假设读取接口一定返回它。

## 错误码与重试策略

通用错误码（400）：`Index.InvalidParameter`、`Index.IndexNotExist`、`Index.IndexFrozen`、`Index.WikiNotEnabled`，以及按接口出现的 `Index.WikiPageNotFound`、`Index.WikiFolderNotFound`、`Index.WikiRevisionNotFound`、`Index.WikiResourceNotFound`、`Index.WikiPageAlreadyExist`。

写接口特有：

| HTTP | 错误码 | 处理建议 |
| --- | --- | --- |
| 409 | `Index.WikiPageVersionConflict` | 重新读取最新版本后重试；也检查 `slug` 与 `wiki_page_id` 是否匹配 |
| 409 | `Index.WikiGenerationInProgress` | 等生成完成后重试 |
| 409 | `Index.WikiPageSourceEvidenceConflict` | 等来源文档生成完成后重试 |
| 409 | `Index.WikiPageConflictUnknown` | 按 `message` 定位原因 |
| 408 | `Index.WikiOperationTimeout` / `Index.WikiPageWriteTimeout` | 结果未确认，先刷新页面状态再决定是否重试 |
| 502 | `Index.WikiPageSyncFailed` | 变更已回滚、未保存，可直接重试 |
| 502 | `Index.WikiPageSyncUnconfirmed` | 是否生效未确认，先刷新状态再决定重试 |

重试原则：408 与 `SyncUnconfirmed` 属于"结果未知"，必须先读取页面当前状态（`pages/get`）再决定，避免重复写入或误判失败；`SyncFailed` 可直接重试；版本冲突需重新取 `version` 后再提交。

## 来源文档

- [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-pages)
- [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-pages)
- [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-page)
- [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-revision)
- [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-revisions)
- [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-create-page)
- [更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-update-page)
- [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-delete-page)
- [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-revert-page)



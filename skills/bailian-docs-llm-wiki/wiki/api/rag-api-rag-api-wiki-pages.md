# rag api rag api wiki pages

Wiki 页面管理是百炼知识库（Knowledge API）中用于读写 Wiki 结构化知识的一组接口，覆盖页面的查询、新建、更新、删除、回滚，以及历史版本的列表与详情查询。所有接口均为 `POST`，以 `index_id`（知识库 ID）+ `slug`（页面路径标识）定位资源，写操作统一使用版本号做乐观并发校验。接口清单见 [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md)。

## 前提与通用约定

- 已完成 Endpoint 与鉴权配置：`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，请求头 `Authorization: Bearer $BAILIAN_API_KEY`、`Content-Type: application/json`。
- 知识库必须已开启 Wiki，否则所有接口返回 `Index.WikiNotEnabled`。可在创建知识库时开启，存量知识库通过更新知识库开启。
- `index_id` 即创建知识库返回的 `data.pipelineId`。
- 判定调用结果以响应体的 `success` 为准；`status_code` 是业务状态码，不代表 HTTP 状态码。排查问题请提供 `request_id`。
- 所有时间字段（`created_at`、`updated_at`、`edited_at`）为毫秒级 Unix 时间戳。

## 页面类型与可执行操作

| 页面类型 | 取值 | 是否可手动新建 |
| --- | --- | --- |
| 摘要页 | `SUMMARY` | 否，由生成产出 |
| 总览页 | `INDEX` | 否，由生成产出 |
| 概念页 | `CONCEPT` | 是 |
| 实体页 | `ENTITY` | 是 |

枚举取值一律大小写敏感。页面正文为 Markdown，正文中用双方括号语法（`slug` 或 `显示文字`）指向其他页面，这些链接构成 `out_links` / `in_links` 关系；更新正文会按新内容重算链接关系。

## 接口一览

| 操作 | 路径 | 说明 |
| --- | --- | --- |
| 查询页面列表 | `/api/v1/indices/wiki/pages/list` | 分页 + 类型/目录/关键词过滤，不返回正文 |
| 查询页面详情 | `/api/v1/indices/wiki/pages/get` | 按 `slug` 返回正文、来源文档、链接关系 |
| 查询版本列表 | `/api/v1/indices/wiki/revisions/list` | 按版本号倒序，仅版本号/标题/产生方式 |
| 查询版本详情 | `/api/v1/indices/wiki/revisions/get` | 按 `slug` + `version` 取历史版本正文 |
| 新建页面 | `/api/v1/indices/wiki/pages/create` | 仅 `CONCEPT` / `ENTITY`，版本号从 1 起 |
| 更新页面 | `/api/v1/indices/wiki/pages/update` | 改标题/摘要/正文 |
| 删除页面 | `/api/v1/indices/wiki/pages/delete` | 成功不返回 `data` |
| 回滚页面 | `/api/v1/indices/wiki/pages/revert` | 回滚生成新版本 |

字段与错误码细节分别见 [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md)、[查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md)、[更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) 与 [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md)。

## 关键参数

### 定位与并发

| 字段 | 适用接口 | 说明 |
| --- | --- | --- |
| `index_id` | 全部 | 知识库 ID，必填 |
| `slug` | 除列表外全部 | 知识库内唯一，区分大小写，最长 255 字节（UTF-8），按原样回传 |
| `wiki_page_id` | update / delete / revert | 页面稳定标识，必须与 `slug` 对应同一页面，否则 `Index.WikiPageVersionConflict` |
| `version` | update / delete | 编辑前读到的当前版本号，最小值 1，用于并发校验 |
| `current_version` | revert | 回滚前读到的当前版本号 |
| `target_version` | revert | 目标历史版本号，必须与 `current_version` 不同 |
| `version` | revisions/get | 要查询的**历史**版本号，传当前版本号会报 `Index.WikiRevisionNotFound` |

### 内容字段

| 字段 | 约束 |
| --- | --- |
| `slug`（create） | 仅字母、数字、连字符，可用单个 `/` 分段；`/` 不能在首尾或连续；创建后不可修改；建议全小写（正文链接目标会归一为小写） |
| `title` | 必填（create）；不能为空白；最长 512 字节（UTF-8） |
| `content` | Markdown，最长 50000 字符；update 传空串表示清空 |
| `summary` | 最长 2000 字符；update 传空串表示清空 |
| `page_type` | create 必填且仅 `CONCEPT` / `ENTITY`；创建后不可修改 |
| `folder_id` | create 可选，不传或空串落在根目录；取自查询 Wiki 目录列表 |
| `aliases` | 只读，页面别名，无别名时为 `[]`；不可通过 update 修改 |

### 列表过滤与分页

- `page_types`：数组，不传或空数组表示全部类型，重复值去重。
- `folder_id`：只返回该目录**直属**页面，不含子目录；**不传 = 全部目录，空串 = 只查根目录**，语义不同。
- `query`：对标题、正文、别名做不区分大小写的包含匹配，**不匹配摘要**；与其他条件为 AND；最长 1024 字节。
- `sort_by`：`UPDATED_AT` / `CREATED_AT` / `TITLE` / `PAGE_TYPE`；`sort_order`：`DESC` / `ASC`。
- `page_number`：默认 1，范围 1–5000；超过总页数返回空 `rows`，不报错。
- `page_size`：默认 20，范围 1–200；**越界报错，不静默截断**。

## 使用方式

### 读取流程

1. `pages/list` 拿到 `slug`、`wiki_page_id`、`version`（列表不含正文）。
2. `pages/get` 按 `slug` 取 `content`、`source_docs`、`out_links` / `in_links`、`edit_type`。
3. 需要历史内容时：`revisions/list` 拿版本号 → `revisions/get` 取该版本正文。

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/pages/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"x7k2m9q4zt","query":"检索","page_types":["CONCEPT"],"page_number":1,"page_size":10}'
```

### 写入流程（读—改—提交）

写操作前必须先读取当前 `version`，提交时携带；期间页面被他人修改则返回 409 `Index.WikiPageVersionConflict`，需重新读取后重试。

```bash
# 更新正文（version 取自 pages/get）
curl -X POST "$BASE_URL/api/v1/indices/wiki/pages/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"x7k2m9q4zt","wiki_page_id":"bdc0a783-...","slug":"concept/rag","version":2,"content":"# 检索增强生成\n\n先检索再生成。"}'
```

- 新建：`pages/create`，成功返回完整页面，`version` 为 1，页面立即参与 Wiki 检索。
- 更新：`title` / `summary` / `content` 三项独立，不传保持原值；提交内容与当前完全一致时不产生新版本。
- 删除：`pages/delete`，成功后页面不再出现在列表与检索结果中，响应无 `data`。
- 回滚：`pages/revert`，恢复目标版本的标题、摘要、正文、页面类型与别名，并**产生一个新版本**（返回的 `version` 大于回滚前版本，不是 `target_version`），历史版本本身不变。

## 限制和注意事项

- **不可修改项**：`slug`（不能用于改名）、`page_type`、`aliases`、所在目录均无法通过 `pages/update` 修改。
- **生成期间禁写**：知识库正在生成 Wiki 或页面有未完成发布时，写操作返回 409 `Index.WikiGenerationInProgress`；来源文档未处于生成完成状态时返回 409 `Index.WikiPageSourceEvidenceConflict`。
- **超时与同步失败的重试语义不同**：408 `Index.WikiOperationTimeout` / `Index.WikiPageWriteTimeout` 与 502 `Index.WikiPageSyncUnconfirmed` 表示结果未确认，必须先刷新页面状态再决定是否重试；502 `Index.WikiPageSyncFailed` 表示变更已回滚未生效，可直接重试。
- **版本号不保证连续**：历史版本会被保留策略清理，`revisions/get` 对已清理版本返回 `Index.WikiRevisionNotFound`。
- **历史版本内容不完整**：`revisions/get` 只返回该版本自身保存的内容，不含来源文档、目录与页面链接。
- **根目录表示法**：`pages/list` 与 `pages/get` 对根目录页面**不返回** `folder_id`，`category_path` 为 `[]`；写接口返回 `folder_id` 为空串。解析时需兼容字段缺失。
- **写响应字段少于读响应**：create / update / revert 的 `data` 含 `parent_slug`，但不含 `created_at`、`edit_type`、`source_docs`；需要这些字段请再调 `pages/get`。

> **注意**：`revisions/list` 文档说明"列表不含页面当前版本"，但 [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md) 的示例返回了 `version: 2`，而 [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) 中同一页面的当前版本也是 2；同时 `revisions/get` 明确拒绝当前版本号。两处描述与示例存在冲突，实际实现请以返回结果为准，不要依赖"列表首项即当前版本"或"列表一定排除当前版本"的假设。

> **注意**：`folder_id` 的空值约定在不同文档中不一致——读接口为"根目录不返回该字段"，写接口为"根目录返回空串"。此外 [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) 的示例中，同一 `slug` 的页面回滚后 `folder_id` 变为空串、`category_path` 变为 `[]`，而回滚说明只恢复标题/摘要/正文/类型/别名，未提及目录变更。跨接口比对目录归属时建议以 `pages/get` 的结果为准。

> **注意**：[更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) 的"清空摘要"示例仅提交 `summary: ""`，但响应中 `out_links` 由有值变为 `[]`，与"不传 `content` 保持原值、不重算链接"的说明不符，疑为示例笔误。

## 错误码速查

| HTTP | 错误码 | 常见原因 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 参数缺失/非法/越界；`slug` 格式非法；`page_type` 不可新建；`target_version` 与 `current_version` 相同 |
| 400 | `Index.IndexNotExist` / `Index.IndexFrozen` | 知识库不存在、不在当前业务空间、已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiPageNotFound` | `slug` 或 `wiki_page_id` 对应页面不存在 |
| 400 | `Index.WikiPageAlreadyExist` | 新建时 `slug` 已被占用 |
| 400 | `Index.WikiFolderNotFound` | `folder_id` 不存在 |
| 400 | `Index.WikiRevisionNotFound` | 历史版本不存在/已清理，或传入了当前版本号 |
| 400 | `Index.WikiResourceNotFound` | Wiki 内容不存在，具体见 `message` |
| 408 | `Index.WikiOperationTimeout` / `Index.WikiPageWriteTimeout` | 结果未确认，先刷新状态 |
| 409 | `Index.WikiPageVersionConflict` | 版本号过期，或 `slug` 与 `wiki_page_id` 不匹配 |
| 409 | `Index.WikiGenerationInProgress` / `Index.WikiPageSourceEvidenceConflict` / `Index.WikiPageConflictUnknown` | 生成中、来源文档未就绪、其他写入冲突 |
| 502 | `Index.WikiPageSyncFailed` / `Index.WikiPageSyncUnconfirmed` | 已回滚可重试 / 生效未确认需先刷新 |

通用鉴权与服务开通错误码见 Knowledge API 错误码文档。

## 来源文档

- [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-pages)
- [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-pages)
- [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-page)
- [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-revisions)
- [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-revision)
- [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-create-page)
- [更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-update-page)
- [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-delete-page)
- [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-revert-page)



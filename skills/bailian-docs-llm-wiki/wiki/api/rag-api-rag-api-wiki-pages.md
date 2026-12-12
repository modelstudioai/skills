# rag api rag api wiki pages

Wiki 页面管理是百炼 Knowledge API 中用于读写知识库 Wiki 内容的一组接口，覆盖页面的查询、新建、更新、删除，以及历史版本的查询与回滚。所有接口均为 `POST`，以 `index_id`（知识库 ID）定位知识库，以 `slug` / `wiki_page_id` 定位页面，并通过版本号做乐观并发校验。本页汇总各接口的路径、关键参数、调用流程与写入冲突的处理方式，详细字段定义见 [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md) 下的各子文档。

## 前提条件

- 已配置 Endpoint 与鉴权：`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），请求头 `Authorization: Bearer $BAILIAN_API_KEY`、`Content-Type: application/json`。
- 目标知识库已开启 Wiki：可在创建知识库时开启，存量知识库通过更新知识库接口开启；未开启时所有接口返回 `Index.WikiNotEnabled`。
- `index_id` 即创建知识库返回的 `data.pipelineId`。

## 接口一览

| 功能 | 路径 | 说明 |
| --- | --- | --- |
| 查询页面列表 | `/api/v1/indices/wiki/pages/list` | 分页 + 类型/目录/关键词过滤，不返回正文 |
| 查询页面详情 | `/api/v1/indices/wiki/pages/get` | 按 `slug` 返回正文、摘要、来源文档与链接关系 |
| 查询版本列表 | `/api/v1/indices/wiki/revisions/list` | 按版本号倒序，仅含版本号、标题、产生方式 |
| 查询版本详情 | `/api/v1/indices/wiki/revisions/get` | 按 `slug` + `version` 返回历史版本内容 |
| 新建页面 | `/api/v1/indices/wiki/pages/create` | 仅支持 `CONCEPT` / `ENTITY`，初始版本 1 |
| 更新页面 | `/api/v1/indices/wiki/pages/update` | 改标题/摘要/正文，需回传 `version` |
| 删除页面 | `/api/v1/indices/wiki/pages/delete` | 需回传 `version`，成功不返回 `data` |
| 回滚页面 | `/api/v1/indices/wiki/pages/revert` | 回滚产生新版本，历史版本不变 |

### 页面类型与产生方式

- `page_type`：`SUMMARY`（摘要页）、`ENTITY`（实体页）、`CONCEPT`（概念页）、`INDEX`（总览页）。取值大小写敏感；**手动新建仅允许 `CONCEPT` 与 `ENTITY`**，摘要页与总览页由生成产出。
- `edit_type`：`AUTO`（自动生成）、`AGENT`（Agent 对话工具修改）、`USER`（人工编辑）、`REVERT`（回滚产生）。

## 关键参数

### 查询类

| 参数 | 适用接口 | 约束 |
| --- | --- | --- |
| `slug` | get / revisions.* / update / delete / revert | 知识库内唯一，区分大小写，按原样传回，≤ 255 字节（UTF-8） |
| `page_types` | pages/list | `array<string>`，不传或空数组表示全部；重复值去重 |
| `folder_id` | pages/list | 只返回该目录**直属**页面；不传=全部目录，空串=仅根目录 |
| `query` | pages/list | 对标题、正文、别名做不区分大小写包含匹配（**不匹配摘要**），与其他条件 AND，≤ 1024 字节 |
| `sort_by` / `sort_order` | pages/list | `UPDATED_AT` / `CREATED_AT` / `TITLE` / `PAGE_TYPE`；`DESC` / `ASC` |
| `page_number` / `page_size` | 两个 list 接口 | 默认 `1` / `20`；范围 1–5000 / 1–200。页码超总页数返回空 `rows`，`page_size` 越界报错 |
| `version` | revisions/get | 历史版本号，最小 1；传当前版本号返回 `Index.WikiRevisionNotFound` |

### 写入类

| 参数 | 说明 |
| --- | --- |
| `wiki_page_id` + `slug` | update / delete / revert 必须同时传，且对应同一页面，否则 `Index.WikiPageVersionConflict`；`slug` 不能用于改名 |
| `version` | update / delete 的并发校验值，须为操作前读到的当前版本号 |
| `current_version` / `target_version` | revert 的并发校验值与目标历史版本，两者不能相同 |
| `title` | ≤ 512 字节，不能为空白；update 中不传保持原值 |
| `summary` | ≤ 2000 字符；update 中传空串表示清空 |
| `content` | Markdown，≤ 50000 字符；update 中传空串清空，传入即按新正文重算链接关系 |
| `folder_id` | create 时可选，不传或空串落在根目录 |

正文中用 `slug` 或 `显示文字` 指向其他页面，这些链接构成 `out_links` / `in_links`。`slug` 只允许字母、数字、连字符，可用单个 `/` 分段（不能在首尾、不能连续），建议全小写——正文链接目标会归一为小写。详见 [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md)。

## 使用方式

### 典型读取流程

1. `pages/list` 拿到 `slug`、`wiki_page_id`、`version`（列表不含正文）。
2. `pages/get` 按 `slug` 取正文、`source_docs`、`in_links` / `out_links`。
3. 需要历史内容时：`revisions/list` 拿版本号 → `revisions/get` 取该版本正文。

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

### 典型写入流程（读—改—写）

```bash
# 1. 读取当前 version（pages/get）
# 2. 携带该 version 提交更新
curl -X POST "$BASE_URL/api/v1/indices/wiki/pages/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "wiki_page_id": "bdc0a783-68e6-4de5-ab82-65e5c46a6706",
    "slug": "concept/rag",
    "version": 2,
    "content": "# 检索增强生成\n\n先检索再生成，可配合 重排序。"
}'
```

- 更新成功返回完整页面，`version` 递增；提交内容与当前内容完全一致时**不产生新版本**。
- 遇到 `Index.WikiPageVersionConflict`（409）说明期间页面被改动，需重新 `pages/get` 后重试。
- 回滚：`target_version` 取自版本列表，`current_version` 取自页面详情；返回的 `version` 是**回滚产生的新版本号**，不是目标历史版本号，参见 [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md)。
- 删除成功不返回 `data`，以 `success` 判定结果，参见 [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md)。

### 响应判定

统一以响应体的 `success` 判定调用结果；`status_code` 是业务状态码，不代表 HTTP 状态码；排查问题时提供 `request_id`。分页结果用 `total_count` 计算总页数，无数据时 `rows` 为 `[]`。

## 限制与注意事项

- **不可修改项**：`slug` 创建后不可修改；`page_type`、`aliases`、所在目录不能通过 `pages/update` 修改。
- **检索生效**：新建页面后立即参与 Wiki 检索；删除后不再出现在列表与检索结果中。
- **版本保留**：历史版本会被保留策略清理，版本号不保证连续；`revisions/get` 只能查历史版本，且响应不含来源文档、目录与页面链接。
- **空值语义**：`folder_id` 不传与空串在 `pages/list` 中语义不同（全部目录 vs 仅根目录）；`summary` / `content` 在 update 中“不传”与“空串”分别为保持原值与清空。
- **时间字段**：`created_at` / `updated_at` / `edited_at` 均为毫秒级 Unix 时间戳。

> **注意**：根目录页面的 `folder_id` 表述不一致。[查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md) 与 [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) 说明“根目录页面不返回该字段”，而 create / update / revert 的响应字段说明为“根目录页面为空串”。客户端应同时兼容“字段缺失”和“空串”两种情况。

> **注意**：[查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md) 声明“列表不含页面当前版本”，但其示例中返回了 `version: 2`，而同一页面在查询页面详情示例中的当前版本也是 `2`。以文字约定为准，并在调用 `revisions/get` 前排除当前版本号，避免 `Index.WikiRevisionNotFound`。

> **注意**：`pages/update` 声明 `page_type` 不可修改，但 `pages/revert` 会恢复目标版本的 `page_type` 与 `aliases`。若需变更这两项，只能通过回滚到相应历史版本实现；回滚不恢复所在目录（示例中回滚后 `folder_id` 为空串、`category_path` 为 `[]`）。

> **注意**：写入类接口的响应 `data` 字段少于 `pages/get`：不含 `created_at`、`edit_type`、`source_docs`。需要这些信息时请在写入后重新调用 `pages/get`。

### 写入错误处理建议

| HTTP | 错误码 | 处理 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 按 `message` 定位字段（长度、`slug` 格式、`page_type` 取值、`target_version` 与 `current_version` 相同等） |
| 400 | `Index.IndexNotExist` / `Index.IndexFrozen` / `Index.WikiNotEnabled` | 校验知识库归属、状态与 Wiki 开关 |
| 400 | `Index.WikiPageNotFound` / `Index.WikiRevisionNotFound` / `Index.WikiFolderNotFound` / `Index.WikiPageAlreadyExist` | 重新拉取页面、版本或目录列表；`slug` 冲突时改用更新 |
| 409 | `Index.WikiGenerationInProgress` | 知识库正在生成 Wiki（或页面有未完成发布），生成完成后再写 |
| 409 | `Index.WikiPageVersionConflict` | 版本不一致或 `slug` 与 `wiki_page_id` 不匹配，重读后重试 |
| 409 | `Index.WikiPageSourceEvidenceConflict` | 来源文档未处于生成完成状态，等待后重试 |
| 408 | `Index.WikiOperationTimeout` / `Index.WikiPageWriteTimeout` | 结果未确认，**先刷新页面状态再决定是否重试**，避免重复写入 |
| 502 | `Index.WikiPageSyncFailed` | 变更已回滚未生效，可直接重试 |
| 502 | `Index.WikiPageSyncUnconfirmed` | 生效与否未确认，先刷新状态再决定重试 |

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



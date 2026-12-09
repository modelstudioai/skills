# rag api rag api wiki pages

Wiki 页面管理 API 提供对百炼知识库中 Wiki 页面的完整 CRUD 操作与版本管理能力，涵盖页面列表查询、详情获取、新建、更新、删除、回滚以及历史版本查询共 8 个接口。所有接口均为 POST 方法，基于已开启 Wiki 功能的知识库运作，支持乐观并发控制与页面间链接关系维护。开发者可通过这组 API 实现知识库内容的程序化管理与自动化编辑流程。

---

## 前提条件

- 已完成 Endpoint 与鉴权配置（`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，使用 Bearer Token 认证）。
- 目标知识库已开启 Wiki 功能。可在创建知识库时开启，存量知识库通过更新知识库接口开启。
- `index_id` 即创建知识库返回的 `data.pipelineId`。

---

## 支持的页面类型

| 类型标识 | 说明 | 可手动新建 |
|----------|------|-----------|
| `CONCEPT` | 概念页 | ✅ |
| `ENTITY` | 实体页 | ✅ |
| `SUMMARY` | 摘要页 | ❌（由生成产出） |
| `INDEX` | 总览页 | ❌（由生成产出） |

取值大小写敏感。详见 [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md)。

---

## 接口总览

| 操作 | Endpoint | 说明 |
|------|----------|------|
| 查询页面列表 | `/api/v1/indices/wiki/pages/list` | 分页查询，支持类型/目录/关键词过滤与排序 |
| 查询页面详情 | `/api/v1/indices/wiki/pages/get` | 按 slug 获取正文、来源文档与链接关系 |
| 新建页面 | `/api/v1/indices/wiki/pages/create` | 创建概念页或实体页，版本号从 1 起 |
| 更新页面 | `/api/v1/indices/wiki/pages/update` | 修改标题/摘要/正文，需传 version 做并发校验 |
| 删除页面 | `/api/v1/indices/wiki/pages/delete` | 删除后不再出现在列表与检索结果中 |
| 回滚页面 | `/api/v1/indices/wiki/pages/revert` | 恢复到指定历史版本，产生新版本号 |
| 查询版本列表 | `/api/v1/indices/wiki/revisions/list` | 分页查询历史版本（不含当前版本） |
| 查询版本详情 | `/api/v1/indices/wiki/revisions/get` | 获取某历史版本的正文内容 |

---

## 关键参数与约束

### 页面定位

写入类接口（更新、删除、回滚）需同时传入 `wiki_page_id` 和 `slug`，两者必须对应同一页面，不匹配时返回 `Index.WikiPageVersionConflict`。`slug` 创建后不可修改，不能用于改名。

### 并发控制（乐观锁）

[更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) 和 [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md) 要求传入操作前读到的 `version`；[回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) 使用 `current_version` 字段。若页面在此期间被其他请求修改，本次操作将被拒绝（HTTP 409），需重新读取最新版本再提交。

### slug 格式规则

- 只允许字母、数字与连字符，可用单个 `/` 分段
- `/` 不能出现在首尾、不能连续
- 区分大小写，建议全小写（正文链接中的目标会归一为小写）
- 最长 255 字节（UTF-8）

### 正文与链接

正文为 Markdown 格式，最长 50000 字符。使用 `slug` 或 `显示文字` 语法指向其他页面，系统自动维护 `out_links` / `in_links` 关系。更新正文时会重算链接关系。

### 分页参数

| 参数 | 默认值 | 范围 |
|------|--------|------|
| `page_number` | 1 | 1–5000 |
| `page_size` | 20 | 1–200（越界报错，不静默截断） |

### 列表过滤（查询页面列表）

- `page_types`：按类型过滤，空数组或不传表示全部
- `folder_id`：按目录过滤，不传=全部目录，空串=仅根目录（语义不同）
- `query`：对标题、正文与别名做不区分大小写的包含匹配，最长 1024 字节
- `sort_by`：`UPDATED_AT` / `CREATED_AT` / `TITLE` / `PAGE_TYPE`
- `sort_order`：`DESC` / `ASC`

---

## 版本管理机制

- 新建页面版本号为 1，每次有效更新递增。传入内容与当前完全一致时不产生新版本。
- 回滚产生新版本（版本号 > 回滚前版本），历史版本本身不变。
- 历史版本会被保留策略清理，版本号不保证连续。
- 版本列表不含当前版本；查询版本详情只能查历史版本，传入当前版本号返回 `Index.WikiRevisionNotFound`。
- `edit_type` 标识版本产生方式：`AUTO`（自动生成）、`AGENT`（Agent 对话工具修改）、`USER`（人工编辑）、`REVERT`（回滚产生）。

> **注意**：查询版本列表返回的是历史版本（不含当前版本），而查询页面列表返回的 `version` 是当前版本号。两者含义不同，不要混淆。当前版本内容通过"查询页面详情"获取，历史版本内容通过"查询版本详情"获取。

---

## 使用示例

### 查询概念页列表

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/pages/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "page_types": ["CONCEPT"],
    "query": "检索",
    "page_number": 1,
    "page_size": 10
}'
```

### 新建概念页

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/pages/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "slug": "concept/rerank",
    "title": "重排序",
    "page_type": "CONCEPT",
    "summary": "对召回结果按相关性重新排序。",
    "content": "# 重排序\n\n先召回候选，再用重排序模型打分排序。参见 检索增强生成。"
}'
```

### 更新页面正文（带并发校验）

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/pages/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "wiki_page_id": "bdc0a783-68e6-4de5-ab82-65e5c46a6706",
    "slug": "concept/rag",
    "version": 2,
    "content": "# 检索增强生成\n\n先从知识库检索相关内容，再交给模型生成回答。"
}'
```

---

## 限制与注意事项

1. **Wiki 生成期间不可编辑**：知识库正在生成 Wiki 时，新建/更新/删除/回滚均返回 HTTP 409 `Index.WikiGenerationInProgress`，需等生成完成。
2. **来源文档状态冲突**：页面的来源文档不在生成完成状态时，更新/删除/回滚返回 `Index.WikiPageSourceEvidenceConflict`。
3. **超时处理**：HTTP 408 错误（`WikiOperationTimeout` / `WikiPageWriteTimeout`）表示结果未确认，应先刷新页面状态再决定是否重试，避免重复写入。
4. **同步失败**：HTTP 502 `WikiPageSyncFailed` 表示变更已回滚未保存，可直接重试；`WikiPageSyncUnconfirmed` 需先确认状态。
5. **页面类型与目录不可修改**：更新接口只能改标题、摘要和正文，`page_type`、`aliases`、`folder_id` 均不可通过更新接口变更。
6. **列表不返回正文**：查询页面列表只返回元数据，正文需通过查询页面详情按 `slug` 单独获取。
7. **判定调用结果以 `success` 字段为准**，`status_code` 是业务状态码，不代表 HTTP 传输层状态码。

> **注意**：新建页面响应中包含 `parent_slug` 字段，但查询页面详情和查询页面列表的响应中不包含该字段。如需获取父页面信息，请以新建/更新/回滚接口的响应为准。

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



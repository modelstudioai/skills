# rag api rag api wiki pages

Wiki 页面管理 API 用于对已开启 Wiki 的知识库进行页面的增删改查与版本回滚。共提供 8 个接口，覆盖页面列表查询、详情获取、历史版本浏览、新建/更新/删除页面及回滚操作。所有接口均为 POST 方法，需完成 Endpoint 与鉴权配置后方可调用。

## 前提条件

- 已完成 Endpoint 与鉴权配置（参见 API 总览与认证文档）。
- 知识库已开启 Wiki 功能：可在创建知识库时开启，存量知识库可通过更新知识库接口开启。

## 接口总览

| 接口 | 路径 | 用途 |
|------|------|------|
| [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md) | `/api/v1/indices/wiki/pages/list` | 分页查询页面，支持类型/目录/关键词过滤与排序 |
| [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) | `/api/v1/indices/wiki/pages/get` | 按 slug 获取正文、摘要、来源文档与链接关系 |
| [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md) | `/api/v1/indices/wiki/revisions/list` | 分页查询历史版本（不含当前版本） |
| [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md) | `/api/v1/indices/wiki/revisions/get` | 按版本号获取某历史版本的正文内容 |
| [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md) | `/api/v1/indices/wiki/pages/create` | 新建概念页或实体页 |
| [更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) | `/api/v1/indices/wiki/pages/update` | 修改标题、摘要或正文 |
| [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md) | `/api/v1/indices/wiki/pages/delete` | 删除指定页面 |
| [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) | `/api/v1/indices/wiki/pages/revert` | 恢复到指定历史版本（产生新版本号） |

## 页面类型

系统支持四种页面类型（取值大小写敏感）：

| 类型 | 说明 | 可手动新建 |
|------|------|-----------|
| `CONCEPT` | 概念页 | ✅ |
| `ENTITY` | 实体页 | ✅ |
| `SUMMARY` | 摘要页 | ❌（由生成产出） |
| `INDEX` | 总览页 | ❌（由生成产出） |

## 关键参数说明

### 通用必填参数

- **`index_id`**（string）：知识库 ID，即创建知识库返回的 `data.pipelineId`。

### 页面定位参数

写入类接口（更新/删除/回滚）需要同时传入 `wiki_page_id` 和 `slug`，两者必须对应同一页面，不匹配时返回 `Index.WikiPageVersionConflict`。

### 并发控制（乐观锁）

更新、删除和回滚均需传入操作前读到的当前版本号（`version` 或 `current_version`）。若页面在此期间被其他操作修改，本次请求将被拒绝（409），需重新读取最新版本再提交。

### 分页参数

| 参数 | 默认值 | 范围 |
|------|--------|------|
| `page_number` | 1 | 1–5000 |
| `page_size` | 20 | 1–200（越界报错，不静默截断） |

### 查询过滤参数（仅 list 接口）

- **`page_types`**：按类型过滤，空数组或不传表示全部。
- **`folder_id`**：按目录过滤。不传 = 全部目录；空串 = 仅根目录（语义不同）。
- **`query`**：关键词，对标题/正文/别名做不区分大小写的包含匹配，最长 1024 字节。
- **`sort_by`**：`UPDATED_AT` / `CREATED_AT` / `TITLE` / `PAGE_TYPE`。
- **`sort_order`**：`DESC` / `ASC`。

### slug 格式要求

只允许字母、数字与连字符，可用单个 `/` 分段（不能首尾或连续），区分大小写，建议全小写。最长 255 字节。创建后不可修改。

## 使用方式

### 请求格式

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

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。

### 典型工作流

1. **浏览页面**：调用 list 获取页面列表 → 用 slug 调用 get 获取正文。
2. **编辑页面**：get 读取当前 version → update 传入该 version + 新内容 → 成功后 version 递增。
3. **查看历史**：revisions/list 获取历史版本号 → revisions/get 获取历史正文。
4. **回滚**：确认 target_version → revert 传入 current_version + target_version → 产生新版本。

### 响应判定

以响应体中的 **`success`** 字段（boolean）判定调用结果，`status_code` 为业务状态码而非 HTTP 状态码。

## 限制和注意事项

> **注意**：查询版本列表返回的是**历史版本**，不含页面当前版本。查询版本详情也只能查历史版本，传入当前版本号会返回 `Index.WikiRevisionNotFound`。当前版本内容需通过查询页面详情获取。

> **注意**：历史版本会被保留策略清理，版本号不保证连续。回滚前应先通过版本列表确认可用的历史版本。

- **写入冲突**：知识库正在生成 Wiki 时，所有写入操作（新建/更新/删除/回滚）均返回 409 `Index.WikiGenerationInProgress`，需等生成完成。
- **超时处理**：收到 408 错误时结果未确认，应先刷新页面状态再决定是否重试；收到 502 `WikiPageSyncFailed` 表示变更已回滚可直接重试，`WikiPageSyncUnconfirmed` 则需先确认状态。
- **正文长度**：content 最长 50000 字符，summary 最长 2000 字符，title 最长 512 字节。
- **页面链接**：正文中使用 `slug` 或 `显示文字` 语法建立页面间链接关系，更新正文时会重算链接。
- **不可修改项**：页面类型（page_type）、别名（aliases）、所在目录（folder_id）在创建后不可通过 update 接口修改；slug 创建后不可变更。
- **删除不可逆**：删除后页面不再出现在列表与检索结果中，无回收站机制。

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



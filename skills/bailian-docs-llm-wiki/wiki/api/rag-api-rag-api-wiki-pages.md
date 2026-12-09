# rag api rag api wiki pages

Wiki 页面管理 API 提供对知识库中 Wiki 页面的完整生命周期管理能力，包括查询、新建、更新、删除与版本回滚。所有接口均为 POST 请求，使用统一的 Endpoint 与鉴权机制，适用于已开启 Wiki 功能的百炼知识库。本文汇总各接口的核心参数、调用方式与注意事项，帮助开发者快速集成。

## 功能概览

Wiki 页面管理包含以下 8 个接口，详见 [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md)：

| 操作 | 路径 | 说明 |
|------|------|------|
| 查询页面列表 | `/api/v1/indices/wiki/pages/list` | 分页查询，支持类型、目录与关键词过滤 |
| 查询页面详情 | `/api/v1/indices/wiki/pages/get` | 按 slug 获取正文、摘要、来源文档与链接关系 |
| 新建页面 | `/api/v1/indices/wiki/pages/create` | 创建概念页或实体页，立即参与检索 |
| 更新页面 | `/api/v1/indices/wiki/pages/update` | 修改标题、摘要或正文，带乐观锁并发校验 |
| 删除页面 | `/api/v1/indices/wiki/pages/delete` | 删除后不再出现在列表与检索结果中 |
| 回滚页面 | `/api/v1/indices/wiki/pages/revert` | 恢复到指定历史版本，产生新版本号 |
| 查询版本列表 | `/api/v1/indices/wiki/revisions/list` | 分页查询历史版本（不含当前版本） |
| 查询版本详情 | `/api/v1/indices/wiki/revisions/get` | 按版本号获取历史版本的正文内容 |

### 页面类型

系统支持四种页面类型：

- **CONCEPT**（概念页）— 可手动新建
- **ENTITY**（实体页）— 可手动新建
- **SUMMARY**（摘要页）— 仅由生成产出，不可手动新建
- **INDEX**（总览页）— 仅由生成产出，不可手动新建

### 版本产生方式（edit_type）

每个版本标记其产生方式：`AUTO`（自动生成）、`AGENT`（Agent 对话工具修改）、`USER`（人工编辑）、`REVERT`（回滚产生）。

## 关键参数

### 公共必填参数

所有接口均需传入 `index_id`（知识库 ID，即创建知识库返回的 `data.pipelineId`），且该知识库必须已开启 Wiki。

### 页面定位

写操作（更新、删除、回滚）需同时传入 `wiki_page_id` 和 `slug`，两者必须对应同一页面，不匹配时返回 `Index.WikiPageVersionConflict`。读操作（查询详情、版本列表等）仅需 `slug`。

### 并发校验（乐观锁）

更新、删除与回滚接口均要求传入操作前读取到的当前版本号（`version` 或 `current_version`）。若页面在此期间被其他操作修改，本次写入将被拒绝（409），需重新读取最新版本再提交。详见 [更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) 中的并发校验说明。

### 字段长度限制

| 字段 | 限制 |
|------|------|
| `slug` | 最长 255 字节（UTF-8），只允许字母、数字、连字符与单个 `/` 分段 |
| `title` | 最长 512 字节（UTF-8） |
| `content` | 最长 50000 字符，Markdown 格式 |
| `summary` | 最长 2000 字符 |
| `query`（列表过滤） | 最长 1024 字节（UTF-8） |

### 分页参数

列表类接口支持 `page_number`（1–5000，默认 1）和 `page_size`（1–200，默认 20）。页码超出总页数时返回空数组，不报错；`page_size` 越界则报错，不静默截断。

## 使用方式

### Endpoint 与鉴权

```
BASE_URL = https://{workspace_id}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer $BAILIAN_API_KEY
Content-Type: application/json
```

`{workspace_id}` 为业务空间 ID，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

### 典型调用流程

1. **查询页面列表** → 获取 `slug`、`wiki_page_id`、`version`
2. **查询页面详情** → 获取完整正文与来源文档
3. **更新页面** → 传入读到的 `version` 做并发校验，修改 content/summary/title
4. **回滚页面** → 先通过版本列表确认可回滚的历史版本号，再传入 `target_version` 和 `current_version`

### 请求示例：新建概念页

参考 [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md)：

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
    "content": "# 重排序\n\n先召回候选，再用重排序模型打分排序。",
    "folder_id": "cbb27b51-5a37-4fc9-9959-17276307a8f9"
}'
```

### 请求示例：更新页面正文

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

### 页面内链接语法

在 `content` 中使用 `slug` 或 `显示文字` 指向其他页面，系统会自动解析并维护 `out_links` / `in_links` 关系。更新正文时会按新内容重算链接。

## 限制和注意事项

### 前提条件

- 知识库必须已开启 Wiki 功能（创建时开启或通过更新知识库接口开启），否则返回 `Index.WikiNotEnabled`。
- 知识库不能处于冻结状态（`Index.IndexFrozen`）。

### 写入冲突与超时处理

| 错误码 | HTTP 状态码 | 处理建议 |
|--------|------------|----------|
| `Index.WikiGenerationInProgress` | 409 | 知识库正在生成 Wiki，等生成完成后再操作 |
| `Index.WikiPageVersionConflict` | 409 | 版本不一致或 slug/id 不匹配，重新读取后重试 |
| `Index.WikiPageSourceEvidenceConflict` | 409 | 来源文档未完成生成，等待后重试 |
| `Index.WikiOperationTimeout` | 408 | 结果未确认，先刷新页面状态再决定是否重试 |
| `Index.WikiPageSyncFailed` | 502 | 变更已回滚未保存，可直接重试 |
| `Index.WikiPageSyncUnconfirmed` | 502 | 是否生效未确认，先刷新状态再决定 |

> **注意**：超时（408）和同步未确认（502 `SyncUnconfirmed`）场景下，操作可能已生效也可能未生效，切勿盲目重试——应先通过查询页面详情确认当前状态，再决定下一步操作。而 `SyncFailed` 明确表示变更已回滚，可安全重试。

### 版本相关

- 历史版本会被保留策略清理，版本号不保证连续。
- 查询版本列表**不含当前版本**，当前版本内容需通过查询页面详情获取。
- 查询版本详情只能查历史版本，传入当前版本号会返回 `Index.WikiRevisionNotFound`。
- 回滚产生的新版本号大于回滚前的版本号，不是目标历史版本号。

### slug 规则

- 创建后不可修改，不能用于改名。
- 区分大小写，但正文链接中的目标会归一为小写，建议 slug 全小写。
- `/` 不能出现在首尾，也不能连续出现。

### 更新语义

- `title`、`summary`、`content` 三项独立：不传保持原值，`summary` 和 `content` 传空串表示清空。
- 传入内容与当前完全一致时不产生新版本。
- 页面类型（`page_type`）、别名（`aliases`）与所在目录（`folder_id`）不可通过更新接口修改。

### 目录过滤语义

在查询页面列表中，`folder_id` 不传表示全部目录，传空串 `""` 表示只查根目录——两者语义不同，开发时需注意区分。

## 来源文档

- [Wiki 页面管理](../../raw/application-api-reference/rag-api/rag-api-wiki-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-pages)
- [查询页面详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-page)
- [查询版本列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-revisions)
- [查询页面列表](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-pages)
- [新建页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-create-page)
- [查询版本详情](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-get-revision)
- [更新页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-update-page)
- [回滚页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-revert-page)
- [删除页面](../../raw/application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-delete-page)



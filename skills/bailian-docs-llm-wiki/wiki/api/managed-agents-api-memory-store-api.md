# managed agents api memory store api

Memory Store（记忆库）是 Managed Agents 中跨会话持久化的挂载资源，内部组织为带路径的文件树；创建会话时挂载后，智能体通过文件工具读写，内容在会话结束后仍然保留。该组 API 提供三层资源的管理能力：记忆库（`memory_store`）、记忆文件（`memory`）、记忆历史版本（`memory_version`），均为 REST 风格的资源管理接口，不涉及模型选择或推理参数。整体资源关系见 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md)。

## 资源模型

| 资源 | ID 前缀 | `type` | 说明 |
| --- | --- | --- | --- |
| 记忆库 | `memstore_xxx` | `memory_store` | 容器，含 `name`/`description`/`metadata`，可归档 |
| 记忆文件 | `mem_xxx` | `memory` | 库内一个带路径的 UTF-8 文本文件 |
| 记忆版本 | `memver_xxx` | `memory_version` | 每次 created/modified/deleted 产生的快照 |

所有时间字段为 ISO 8601 UTC；`archived_at`、`redacted_at` 在未发生时省略或为 `null`。

## 前提与鉴权

需先完成 Endpoint 与鉴权配置（参见 Managed Agents API 总览与认证）。请求统一使用：

```bash
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
-H 'Content-Type: application/json'   # 带请求体时
```

Base URL 为 `$AGENTSTUDIO_URL`，资源按工作空间隔离，跨空间访问返回 404。

## 接口一览

| 操作 | 方法与路径 |
| --- | --- |
| 创建记忆库 | `POST /memory_stores` |
| 列出记忆库 | `GET /memory_stores` |
| 获取记忆库 | `GET /memory_stores/{memory_store_id}` |
| 更新记忆库 | `POST /memory_stores/{memory_store_id}` |
| 归档记忆库 | `POST /memory_stores/{memory_store_id}/archive` |
| 创建记忆 | `POST /memory_stores/{memory_store_id}/memories` |
| 列出记忆 | `GET /memory_stores/{memory_store_id}/memories` |
| 获取记忆 | `GET /memory_stores/{memory_store_id}/memories/{memory_id}` |
| 更新记忆 | `POST /memory_stores/{memory_store_id}/memories/{memory_id}` |
| 删除记忆 | `DELETE /memory_stores/{memory_store_id}/memories/{memory_id}` |
| 列出版本 | `GET /memory_stores/{memory_store_id}/memory_versions` |
| 获取版本 | `GET /memory_stores/{memory_store_id}/memory_versions/{memory_version_id}` |
| 擦除版本正文 | `POST /memory_stores/{memory_store_id}/memory_versions/{memory_version_id}/redact` |

更新操作使用 `POST` 而非 `PUT`/`PATCH`；归档、擦除为子资源动作型 `POST`。

## 关键参数

### 记忆库

- `name`：string，创建必填，1–255 字符；更新时可选。
- `description`：string，可选，未填写返回空字符串。
- `metadata`：object，可选，业务自定义键值对，缺省为空对象。
- 列表查询：`include_archived`（boolean，默认 `false` 只返回未归档）、`limit`（1–100，默认 20）、`page`（游标）。列表按创建时间倒序，详见 [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md)。

### 记忆文件

- `path`：创建必填，必须以 `/` 开头，例如 `/notes/project.md`；更新时传入即为重命名，`memory_id` 不变。
- `content`：创建必填，UTF-8 文本，允许空字符串，**最大 102400 bytes**；更新时可选。
- `precondition`：更新时可选的乐观锁，携带读取到的 `content_sha256`，内容已被他人修改则返回 409。参见 [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md)。

```json
{"content": "...", "precondition": {"type": "content_sha256", "content_sha256": "<读取时的 sha256>"}}
```

- 响应中的 `content_sha256`、`content_size_bytes`、`memory_version_id` 分别用于条件更新、体积校验与版本定位。

### 列表过滤、view 与分页

记忆列表（[列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md)）按路径排序，支持：

- `path_prefix`：目录前缀，需以 `/` 开头和结尾（如 `/notes/`），最大 1024 UTF-8 bytes。
- `depth`：`0` 递归列举全部文件（默认）；`1` 只列当前层文件，子目录通过响应的 `prefixes` 返回。
- `view`：`basic` 不含正文（默认）；`full` 含正文。
- `limit`：`basic` 为 1–100（默认 20）；`full` 为 1–20。
- `page`：游标，翻页时须保持其余查询参数与 `limit` 不变。

版本列表额外支持 `memory_id`（不传则返回整库版本）、`operation`（`created`/`modified`/`deleted`）、`created_at.gte` / `created_at.lte`（含边界，ISO 8601 UTC），按创建时间倒序。

## 使用方式

典型流程：建库 → 写入记忆 → 会话挂载 → 读取/条件更新 → 审计版本。

```bash
# 1. 创建记忆库
curl -X POST "$AGENTSTUDIO_URL/memory_stores" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name": "项目知识库","description": "项目约定、决策记录与排查笔记"}'

# 2. 写入记忆文件
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"path": "/notes/project.md","content": "# 项目约定\n"}'

# 3. 只列当前层目录结构（不取正文）
curl "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories?path_prefix=/notes/&depth=1&view=basic" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 4. 读取单条（含正文与 sha256），再带 precondition 更新
curl "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

分页循环：首次不传 `page`，之后用上一次响应的 `next_page` 作为 `page`，直到 `next_page` 为 `null` 或字段缺失。

## 版本、删除与擦除

- 删除记忆：`DELETE .../memories/{memory_id}`，返回 `{"id": "mem_xxx", "type": "memory_deleted"}`，同时产生 `deleted` 版本；**历史版本仍可通过版本接口查询**。
- 获取版本：返回该版本快照的 `path`、`operation`、`content_sha256` 等；`view=full` 或单条读取时，未擦除的版本才返回 `content`。
- 擦除版本正文：`POST .../memory_versions/{id}/redact`，**不可逆**，重复调用幂等；擦除后版本元数据保留，`redacted_at` 被置位，响应与后续读取不再包含 `content`。用于合规删除敏感内容，见 [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md)。

## 限制与注意事项

- 单个记忆正文上限 102400 UTF-8 bytes；`path_prefix` 上限 1024 UTF-8 bytes；记忆库名称 1–255 字符。
- `view=full` 时 `limit` 上限降为 20，批量拉取正文需更多次翻页；大目录建议先用 `depth=1` + `basic` 遍历结构。
- 对已归档记忆库写入、路径冲突、乐观锁冲突均返回 409（`memory_path_conflict_error` 等）。归档接口只有 `archive`，文档未提供取消归档接口。
- 删除记忆不等于删除数据：需要彻底清除正文时必须对相应版本调用 `redact`。
- 并发写入务必使用 `precondition`，否则后写覆盖先写。

> **注意**：[列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) 声明 `view=basic`（默认）不返回 `content`，但同页响应示例却包含 `content` 字段。以参数说明为准，客户端不要依赖默认列表返回正文。

> **注意**：[创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) 与 [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) 的示例中，`content_sha256` 均为 `e3b0c44b...b855`（空字符串的 SHA256），与非空 `content` 及 `content_size_bytes: 47` 不一致；更新示例在正文变更后仍返回旧哈希。这些示例值不可作为校验依据，实际应使用接口返回的哈希做乐观锁。

> **注意**：[更新 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-update.md) 的错误码表列出了 409 `memory_path_conflict_error`（路径冲突/条件更新冲突），但该接口只修改 `name`/`description`/`metadata`，无路径与 precondition 参数，疑为记忆类接口错误码表的复用，实现时以实际返回为准。

> **注意**：末页判定在不同文档中表述不一致——记忆库列表为“不含 `next_page` 或为 `null`”，记忆/版本列表为“无更多数据时不含该字段”。健壮的客户端应同时处理“字段缺失”和“值为 null”两种情况。

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 参数、路径、`limit` 或分页游标非法 |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 身份或资源访问权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、条件更新冲突或向已归档记忆库写入 |

其中 400 仅出现在创建/更新/列表类接口，409 仅出现在写入类接口；纯读取与删除接口通常只返回 401/403/404。

## 来源文档

- [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-api)
- [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-create)
- [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-list)
- [获取 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-get)
- [归档 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-archive)
- [创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-create)
- [获取 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-get)
- [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-list)
- [删除 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-delete)
- [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-list)
- [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-update)
- [获取 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-get)
- [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-redact)
- [更新 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-update)



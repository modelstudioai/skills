# managed agents api memory store api

Memory Store（记忆库）是 Managed Agents 中跨会话持久化的挂载资源，内部组织为带路径的文件树：创建会话时挂载，智能体通过文件工具读写，内容在会话结束后保留。本页汇总记忆库、记忆文件（Memory）与历史版本（Memory Version）三层资源的 REST 接口、关键参数、调用方式与限制，便于开发者实现长期工作笔记、项目约定沉淀等场景。接口总览见 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md)。

## 资源模型

| 资源 | ID 前缀 | `type` | 说明 |
| --- | --- | --- | --- |
| Memory Store | `memstore_xxx` | `memory_store` | 记忆库容器，含 `name`/`description`/`metadata`，可归档 |
| Memory | `mem_xxx` | `memory` | 记忆库内的一个文件，由 `path` + `content` 构成 |
| Memory Version | `memver_xxx` | `memory_version` | 每次 created / modified / deleted 产生的快照，可擦除正文 |

所有资源均带 `created_at` / `updated_at`（ISO 8601 UTC）；记忆库额外有 `archived_at`，版本额外有 `redacted_at`，未发生时省略或为 `null`。记忆对象通过 `content_sha256`、`content_size_bytes`、`memory_version_id` 描述当前正文与版本。

## 接口一览

### Memory Store

| 操作 | 方法与路径 | 文档 |
| --- | --- | --- |
| 创建 | `POST /memory_stores` | [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md) |
| 列出 | `GET /memory_stores` | [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md) |
| 获取 | `GET /memory_stores/{memory_store_id}` | [获取 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-get.md) |
| 更新 | `POST /memory_stores/{memory_store_id}` | [更新 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-update.md) |
| 归档 | `POST /memory_stores/{memory_store_id}/archive` | [归档 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-archive.md) |

### Memory

| 操作 | 方法与路径 | 文档 |
| --- | --- | --- |
| 创建 | `POST /memory_stores/{id}/memories` | [创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) |
| 列出 | `GET /memory_stores/{id}/memories` | [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) |
| 获取 | `GET /memory_stores/{id}/memories/{memory_id}` | [获取 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-get.md) |
| 更新 | `POST /memory_stores/{id}/memories/{memory_id}` | [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) |
| 删除 | `DELETE /memory_stores/{id}/memories/{memory_id}` | [删除 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-delete.md) |

### Memory Version

| 操作 | 方法与路径 | 文档 |
| --- | --- | --- |
| 列出 | `GET /memory_stores/{id}/memory_versions` | [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) |
| 获取 | `GET /memory_stores/{id}/memory_versions/{memory_version_id}` | [获取 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-get.md) |
| 擦除 | `POST /memory_stores/{id}/memory_versions/{memory_version_id}/redact` | [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) |

> **注意**：更新类接口（记忆库、记忆）使用 `POST` 而非 `PATCH`/`PUT`；删除记忆使用 `DELETE`，记忆库本身没有删除接口，只能归档。

## 关键参数

### 创建 / 更新记忆库

- `name`：string，创建必填、更新可选，1–255 字符。
- `description`：string，可选，未填写时返回空字符串。
- `metadata`：object，可选，业务自定义键值对，缺省为空对象。

### 创建 / 更新记忆

- `path`：string，创建必填；必须以 `/` 开头，例如 `/notes/project.md`。更新时传入即为重命名，**记忆 ID 保持不变**。
- `content`：string，创建必填（允许空字符串），UTF-8 文本，最大 **102400 bytes**；更新时可选。
- `precondition`：object，仅更新时可用，形如 `{"type": "content_sha256", "content_sha256": "<读取时的哈希>"}`，作为乐观锁；正文已被他人修改时返回 409 冲突。正文与路径可在一次请求中原子修改。

### 列表与分页

记忆库列表（[列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md)）按创建时间倒序：

- `include_archived`：boolean，默认 `false` 只返回未归档。
- `limit`：1–100，默认 20。
- `page`：分页游标，首次不传，后续传上一次响应的 `next_page`。

记忆列表（[列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md)）按路径排序：

- `path_prefix`：目录前缀过滤，需以 `/` 开头和结尾（如 `/notes/`），最大 1024 UTF-8 bytes。
- `depth`：`0` 递归列举全部文件（默认）；`1` 只列当前层文件，子目录通过响应中的 `prefixes` 返回。
- `view`：`basic` 不含正文（默认）；`full` 含正文。
- `limit`：`basic` 为 1–100（默认 20）；`full` 为 1–20。

版本列表（[列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md)）按创建时间倒序，额外支持：

- `memory_id`：只返回该记忆的版本，不传则返回整个记忆库的版本。
- `operation`：`created` / `modified` / `deleted` 过滤。
- `created_at.gte` / `created_at.lte`：版本产生时间闭区间，ISO 8601 UTC。
- `view`：`basic`（默认，不含正文）/ `full`（返回未擦除的正文）。

翻页时必须保持全部查询条件与 `limit` 不变，否则游标可能失效（400 `invalid_request_error`）。

## 使用方式

前置条件：已完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL`、`Authorization: Bearer $DASHSCOPE_API_KEY`），详见各接口文档的「前提」小节。

1）创建记忆库：

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name": "项目知识库","description": "项目约定、决策记录与排查笔记"}'
```

2）写入记忆文件：

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"path": "/notes/project.md","content": "# 项目约定\n默认开发环境为预发环境。\n"}'
```

3）读取正文并拿到 `content_sha256`，用于条件更新：

```bash
curl "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"content": "# 项目约定\n变更需要补充回归测试。\n","precondition": {"type": "content_sha256","content_sha256": "<读取到的哈希>"}}'
```

4）审计与合规：列出某记忆的历史版本，必要时擦除敏感版本正文：

```bash
curl "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memory_versions?memory_id=mem_xxx&operation=modified&view=full&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memory_versions/memver_xxx/redact" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

5）不再使用时归档记忆库：`POST /memory_stores/memstore_xxx/archive`。

## 限制和注意事项

- **正文大小**：单个记忆正文上限 102400 UTF-8 bytes，按字节而非字符计算；`content_size_bytes` 返回实际字节数。
- **路径唯一性**：同一记忆库内路径冲突返回 409 `memory_path_conflict_error`；重命名同样受此约束。
- **归档后只读**：对已归档记忆库写入返回 409；归档记忆库默认不出现在列表中，需 `include_archived=true`。
- **删除不等于清除**：删除记忆会返回 `{"id": "mem_xxx", "type": "memory_deleted"}` 并产生 `deleted` 版本，历史正文仍可通过版本接口读取；如需彻底清除正文，必须对相应版本调用 redact。
- **擦除不可逆**：redact 幂等，重复调用安全；擦除后版本对象不再包含 `content`，并带上 `redacted_at`。
- **并发写入**：多智能体/多进程共享同一记忆库时，建议始终使用 `precondition` 乐观锁，避免覆盖写入。
- **性能**：批量遍历用 `view=basic`（不返回正文），仅在需要正文时用 `view=full`，且 `full` 的 `limit` 上限为 20。
- **权限边界**：资源不属于当前工作空间时统一返回 404 `not_found_error`，而非 403。

常见错误码：

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 参数、路径、limit 或分页游标非法 |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 身份或资源访问权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、条件更新冲突或对已归档记忆库写入 |

> **注意**：文档示例存在不一致，实现时以字段说明为准。① [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) 声明 `view=basic`（默认）不返回 `content`，但响应示例中仍带 `content`；② [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) 的响应字段列表不含 `content`，而创建/获取接口包含，更新后如需正文请重新读取；③ 示例中的 `content_sha256` 为空字符串的 SHA256 值，与非空 `content` 及 `content_size_bytes: 47` 不匹配，请勿直接复制示例哈希做乐观锁。

> **注意**：`next_page` 的末页表示在不同文档中描述不一致——记忆库/记忆列表写作「不含该字段或为 `null`」，版本列表写作「不含该字段」。客户端应同时兼容「字段缺失」与「值为 null」两种情况。

> **注意**：409 冲突仅出现在创建/更新记忆与更新记忆库的错误码表中；[归档 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-archive.md) 未列出 409，重复归档的行为请以实际返回为准。

## 来源文档

- [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-api)
- [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-create)
- [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-list)
- [获取 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-get)
- [更新 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-update)
- [归档 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-archive)
- [创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-create)
- [获取 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-get)
- [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-update)
- [删除 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-delete)
- [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-list)
- [获取 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-get)
- [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-redact)
- [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-list)



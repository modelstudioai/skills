# managed agents api memory store api

Memory Store（记忆库）是 Managed Agents 中跨会话持久化的挂载资源，内部结构为带路径的文件树。创建会话时挂载记忆库后，智能体通过文件工具读写其中的记忆文件，内容在会话结束后仍保留。本页汇总记忆库、记忆文件（Memory）与历史版本（Memory Version）三层资源的 REST 接口、关键参数与使用约束。

## 资源模型

| 资源 | ID 前缀 | type | 说明 |
| --- | --- | --- | --- |
| Memory Store | `memstore_xxx` | `memory_store` | 记忆库容器，含 name / description / metadata，可归档 |
| Memory | `mem_xxx` | `memory` | 库内一个文件，由 `path`（以 `/` 开头）定位，正文为 UTF-8 文本 |
| Memory Version | `memver_xxx` | `memory_version` | 每次 created / modified / deleted 操作产生的快照，可擦除正文 |

整体资源关系与接口清单见 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md)。所有接口均需先完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`）。

## 接口一览

### Memory Store

| 操作 | 方法与路径 |
| --- | --- |
| 创建 | `POST /memory_stores` |
| 列出 | `GET /memory_stores` |
| 获取 | `GET /memory_stores/{memory_store_id}` |
| 更新 | `POST /memory_stores/{memory_store_id}` |
| 归档 | `POST /memory_stores/{memory_store_id}/archive` |

### Memory

| 操作 | 方法与路径 |
| --- | --- |
| 创建 | `POST /memory_stores/{memory_store_id}/memories` |
| 列出 | `GET /memory_stores/{memory_store_id}/memories` |
| 获取 | `GET /memory_stores/{memory_store_id}/memories/{memory_id}` |
| 更新（改正文/重命名） | `POST /memory_stores/{memory_store_id}/memories/{memory_id}` |
| 删除 | `DELETE /memory_stores/{memory_store_id}/memories/{memory_id}` |

### Memory Version

| 操作 | 方法与路径 |
| --- | --- |
| 列出 | `GET /memory_stores/{memory_store_id}/memory_versions` |
| 获取 | `GET /memory_stores/{memory_store_id}/memory_versions/{memory_version_id}` |
| 擦除正文 | `POST /memory_stores/{memory_store_id}/memory_versions/{memory_version_id}/redact` |

> **注意**：更新类接口统一使用 `POST`（而非 `PUT`/`PATCH`），删除仅 Memory 提供 `DELETE`；记忆库只支持归档，文档中未提供取消归档或删除记忆库的接口。

## 关键参数

### 创建 / 更新记忆库

- `name`：string，创建必填、更新可选，1–255 字符。
- `description`：string，可选，未填写时返回空字符串。
- `metadata`：object，可选，业务自定义键值对，缺省为空对象。

字段定义与响应结构见 [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md)。响应统一包含 `id`、`type`、`name`、`description`、`metadata`、`created_at`、`updated_at`，以及 `archived_at`（未归档时省略或为 `null`）。

### 记忆文件写入

- `path`：创建必填，以 `/` 开头，例如 `/notes/project.md`；更新时传入即为重命名，**记忆 ID 保持不变**。
- `content`：UTF-8 文本，创建必填（允许空字符串），最大 **102400 UTF-8 bytes**。
- `precondition`：更新时可选的乐观锁，形如 `{"type": "content_sha256", "content_sha256": "<读取时的哈希>"}`；正文已被他人修改时返回 409 冲突。

响应中的 `content_sha256` 可作为下一次条件更新的凭据，`memory_version_id` 指向当前版本。详见 [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md)。

### 列表与分页

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `include_archived` | 列出 Memory Store | 默认 `false` 仅未归档；`true` 含已归档 |
| `path_prefix` | 列出 Memory | 目录前缀，需以 `/` 开头和结尾（如 `/notes/`），最大 1024 UTF-8 bytes |
| `depth` | 列出 Memory | `0` 递归全部文件（默认）；`1` 仅当前层，子目录通过 `prefixes` 返回 |
| `view` | 列出 Memory / Version | `basic` 不含正文（默认）；`full` 含正文 |
| `limit` | 全部列表 | `basic`：1–100，默认 20；`full`：1–20；记忆库列表：1–100，默认 20 |
| `page` | 全部列表 | 游标，首次不传，后续传上次响应的 `next_page` |
| `memory_id` / `operation` / `created_at.gte` / `created_at.lte` | 列出 Memory Version | 按记忆、操作类型、产生时间区间（ISO 8601 UTC，含边界）过滤 |

排序规则：记忆库与版本按创建时间倒序，记忆文件按路径排序。**翻页时必须保持其余查询参数与 `limit` 不变**，否则游标非法（400）。参数细节见 [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) 与 [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md)。

## 使用方式

### 1. 创建记忆库并写入记忆

```bash
# 创建记忆库
curl -X POST "$AGENTSTUDIO_URL/memory_stores" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name": "项目知识库","description": "项目约定、决策记录与排查笔记"}'

# 在库内新建记忆文件
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"path": "/notes/project.md","content": "# 项目约定\n默认开发环境为预发环境。\n"}'
```

### 2. 读取目录与正文

```bash
# 只看 /notes/ 当前层（子目录在 prefixes 中返回）
curl "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories?path_prefix=/notes/&depth=1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 读取单条记忆（始终含 content）
curl "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 3. 带乐观锁的更新

先读取拿到 `content_sha256`，再以其作为 `precondition` 提交，避免并发覆盖：

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"content": "# 项目约定\n变更需要补充回归测试。\n","precondition": {"type": "content_sha256","content_sha256": "<读取时的 sha256>"}}'
```

### 4. 版本审计与合规擦除

```bash
# 查询某个记忆的修改历史
curl "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memory_versions?memory_id=mem_xxx&operation=modified" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 擦除敏感版本正文（不可逆、幂等）
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memory_versions/memver_xxx/redact" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除记忆使用 `DELETE .../memories/{memory_id}`，返回 `{"id": "mem_xxx", "type": "memory_deleted"}`，同时产生 `deleted` 版本，历史版本仍可通过版本接口查询（见 [删除 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-delete.md)）。

## 限制和注意事项

- **正文大小**：单个记忆正文上限 102400 UTF-8 bytes；`path_prefix` 上限 1024 UTF-8 bytes；记忆库名称 1–255 字符。
- **分页上限**：`view=full` 时 `limit` 最大 20，`basic` 最大 100；批量拉正文请优先使用 `basic` 列表 + 单条读取。
- **归档后不可写**：对已归档记忆库执行写入返回 409（`memory_path_conflict_error` 等）；归档记忆库默认不出现在列表结果中，需显式 `include_archived=true`。
- **擦除不可逆**：`redact` 只清除该版本正文，版本元数据（`path`、`operation`、`created_at`）保留，响应及后续读取不再包含 `content`，`redacted_at` 记录擦除时间；重复调用幂等。参见 [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md)。
- **删除 ≠ 数据清除**：删除记忆只影响当前文件，历史正文仍在版本中，合规删除需对相应版本逐个 `redact`。
- **路径唯一性**：同库内路径冲突返回 409；重命名与改正文可在一次更新中原子完成。

> **注意**：文档间存在若干表述不一致，集成时建议以实际接口返回为准：
> 1. [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) 说明 `view=basic`（默认）不返回 `content`，但其响应示例中却包含 `content` 字段；不要依赖默认列表返回正文。
> 2. 末页判定不统一：记忆库列表用 `next_page: null` 表示末页，而 Memory / Version 列表描述为"无更多数据时不含该字段"。客户端应同时兼容"字段缺失"与"值为 null"两种情况。
> 3. [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) 的响应字段列表不含 `content`，与创建/获取接口的字段集不同；更新后若需正文请重新读取。
> 4. 各文档示例中的 `content_sha256`（`e3b0c44b...b855`）实为空字符串的 SHA256，与示例 `content_size_bytes` 不匹配，仅为占位值，请勿用于校验逻辑测试。

## 错误码

| 状态码 | 错误码 | 说明 | 常见触发 |
| --- | --- | --- | --- |
| 400 | `invalid_request_error` | 参数、路径、limit 或分页游标非法 | 超限 `limit`、`path_prefix` 格式错误、翻页时变更查询条件 |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 | 未带 `Authorization` 头 |
| 403 | `permission_error` | 身份或资源访问权限不足 | 跨工作空间访问 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 | ID 错误或资源已删除 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、条件更新冲突或对已归档记忆库写入 | 创建/更新记忆、更新记忆库 |

写接口（创建/更新记忆、更新记忆库）会返回 400 与 409；纯读取、归档、删除、擦除接口文档中仅列出 401/403/404。

## 来源文档

- [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-api)
- [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-create)
- [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-list)
- [获取 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-get)
- [更新 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-update)
- [归档 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-archive)
- [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-list)
- [获取 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-get)
- [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-update)
- [删除 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-delete)
- [获取 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-get)
- [创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-create)
- [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-list)
- [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-redact)



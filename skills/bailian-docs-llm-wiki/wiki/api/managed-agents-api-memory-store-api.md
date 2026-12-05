# managed agents api memory store api

Memory Store API 是百炼 Managed Agents 提供的跨会话持久化记忆服务，用于保存智能体的长期工作笔记。它采用「记忆库 → 记忆文件 → 历史版本」三层模型，内部表现为带路径的文件树；创建会话时挂载后，智能体通过文件工具读写，内容在会话之间保留。本页汇总记忆库、记忆与版本三类资源的端点、关键参数和使用约束，便于开发者快速集成。

## 核心概念与数据模型

根据 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md)，记忆服务由三层构成：

| 层级 | 说明 | ID 前缀 |
| --- | --- | --- |
| 记忆库（Memory Store） | 逻辑容器，含名称与描述，一个工作空间可创建多个 | `memstore_` |
| 记忆（Memory） | 记忆库内的一个文件，由路径 + UTF-8 文本正文组成（如 Markdown 笔记），每次增删改自动产生历史版本 | `mem_` |
| 版本（Version） | 记忆的历史快照，可查询、回看，支持擦除指定版本正文 | `memver_` |

**挂载机制**：记忆库仅在创建会话时通过 `resources` 指定挂载，权限为只读（仅检索）或读写（可写回）。挂载路径由服务端按记忆库名称生成，形如 `/mnt/memory/<名称>`。

> **注意**：记忆库只能在创建会话时挂载，会话创建后不可新增、卸载或修改挂载。需要调整挂载配置时，必须创建新会话。

## 前提与鉴权

所有接口需先完成 Endpoint 与鉴权配置（详见各文档引用的「API 总览与认证」）。请求统一使用 Bearer Token：

```bash
-H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

基址通过环境变量 `$AGENTSTUDIO_URL` 提供。

## 记忆库操作

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /memory_stores` | 返回 `memstore_` 前缀 ID |
| 列出 | `GET /memory_stores` | 按创建时间倒序分页，默认不含已归档 |
| 获取 | `GET /memory_stores/{memory_store_id}` | 获取元数据 |
| 更新 | `POST /memory_stores/{memory_store_id}` | 更新名称、描述、元数据 |
| 归档 | `POST /memory_stores/{memory_store_id}/archive` | 不可逆 |

### 关键参数

[创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md) 的请求体：

- `name`（string，必填）：名称，1–255 字符。
- `description`（string，可选）：用途说明，缺省为空字符串。
- `metadata`（object，可选）：业务自定义键值对，缺省为空对象。

[列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md) 的查询参数：

- `include_archived`（boolean，默认 false）：true 时同时返回已归档记忆库。
- `limit`（integer，1–100，默认 20）：单页条数。
- `page`（string）：分页游标，首次不传，后续传上次响应的 `next_page`。

响应中 `archived_at` 未归档时省略或为 null；`created_at` / `updated_at` 均为 ISO 8601 UTC。列表响应通过 `next_page`（null 表示末页）翻页。

### 归档语义

归档不可逆：归档后不可写入、不能绑定新会话，已有会话的挂载变为只读。归档后记忆库未删除时仍可读取记忆正文。

## 记忆操作

写入操作要求记忆库**未归档**。

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /memory_stores/{id}/memories` | 新建记忆文件 |
| 列出 | `GET /memory_stores/{id}/memories` | 按路径排序，支持前缀过滤；不支持正文关键词搜索 |
| 获取 | `GET /memory_stores/{id}/memories/{memory_id}` | 读取正文 |
| 更新 | `POST /memory_stores/{id}/memories/{memory_id}` | 改正文 / 重命名 / 原子同时修改 |
| 删除 | `DELETE /memory_stores/{id}/memories/{memory_id}` | 删除当前文件，历史版本保留 |

### 关键参数

[创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) 的请求体：

- `path`（string，必填）：以 `/` 开头，例如 `/notes/project.md`。
- `content`（string，必填）：UTF-8 文本，允许空字符串，**最大 102400 bytes**。

响应包含 `content_sha256`（正文哈希，可作乐观锁）、`content_size_bytes`、`memory_version_id`（当前版本 ID）。

[列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) 的查询参数：

- `path_prefix`（string）：目录前缀，以 `/` 开头和结尾（如 `/notes/`），最大 1024 UTF-8 bytes。
- `depth`（0 / 1）：0 递归列举全部文件（默认）；1 只列当前层，并通过 `prefixes` 返回子目录。
- `view`（basic / full）：basic 不含正文（默认）；full 含正文。
- `limit`：**basic 为 1–100（默认 20）；full 为 1–20**。
- `page`：翻页时保持其余查询参数与 limit 不变。

> **注意**：`view=full` 时 `limit` 上限降为 20，与 basic 模式的 100 不同。批量拉取正文时需相应减小分页大小。

### 条件更新（乐观锁）

[更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) 支持通过 `precondition` 实现乐观锁：携带读取时的 `content_sha256`，若内容已被他人修改则返回冲突（409）。`path` 与 `content` 均可选，可单独或原子同时修改；重命名时记忆 ID 保持不变。

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"content": "...", "precondition": {"type": "content_sha256", "content_sha256": "<读取时的哈希>"}}'
```

删除成功返回 `{"id": "mem_xxx", "type": "memory_deleted"}`，并产生 `deleted` 版本，历史版本仍可通过版本接口查询。

## 版本操作

版本查询**不要求当前记忆仍存在**（删除后仍可查历史）。

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 列出 | `GET /memory_stores/{id}/memory_versions` | 按创建时间倒序，支持按记忆、操作类型、时间范围过滤 |
| 获取 | `GET /memory_stores/{id}/memory_versions/{memory_version_id}` | 回看旧内容，不回滚当前记忆 |
| 擦除 | `POST /memory_stores/{id}/memory_versions/{memory_version_id}/redact` | 擦除指定版本正文，不可逆且不影响当前记忆 |

[列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) 的查询参数：

- `memory_id`：仅返回该记忆的版本，不传则返回整个记忆库。
- `operation`（created / modified / deleted）：按操作类型过滤。
- `created_at.gte` / `created_at.lte`：时间范围（含边界），ISO 8601 UTC。
- `view`（basic / full）：full 返回未擦除的正文；`limit` 同样遵循 basic 1–100、full 1–20。

[擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) 不可逆但**重复调用幂等**。擦除后版本响应不再含 `content` 字段，并带上 `redacted_at` 时间戳。

> **注意**：获取版本仅用于回看历史内容，不会回滚当前记忆；如需恢复旧内容，需自行读取版本正文后再调用更新 Memory 写回。

## 错误码

各接口共享以下错误码（具体接口支持的子集略有差异）：

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 参数、路径、limit 或分页游标非法 |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 身份或资源访问权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、条件更新冲突或对已归档记忆库写入 |

其中 409 主要出现在创建 / 更新记忆及更新记忆库场景；纯读取与删除接口通常只返回 401 / 403 / 404。

## 使用限制小结

- 单个记忆正文上限 **102400 UTF-8 bytes**；`path_prefix` 上限 1024 bytes。
- 记忆库名称 1–255 字符。
- 列表分页 `limit`：basic 1–100（默认 20），full 1–20。
- 记忆库归档不可逆；擦除版本正文不可逆。
- 挂载仅在创建会话时确定，之后不可变更。
- 列出记忆仅支持路径前缀过滤，**不支持按正文关键词搜索**。

## 来源文档

- [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-api)
- [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-create)
- [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-list)
- [获取 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-get)
- [更新 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-update)
- [归档 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-archive)
- [创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-create)
- [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-list)
- [获取 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-get)
- [删除 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-delete)
- [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-update)
- [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-list)
- [获取 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-get)
- [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-redact)



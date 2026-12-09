# managed agents api memory store api

Memory Store API 是百炼 Managed Agents 的记忆库管理接口，提供跨会话持久化的文件树存储。记忆库在创建会话时挂载，智能体通过文件工具读写其中的记忆文件（Memory），内容跨会话保留；每次写入产生可追溯的版本（Memory Version）。本文汇总三层资源的接口、关键参数与使用约束。

## 资源模型与前提

三层资源及其 ID 前缀：

| 资源 | type | ID 格式 | 说明 |
| --- | --- | --- | --- |
| Memory Store | `memory_store` | `memstore_xxx` | 记忆库，带路径的文件树容器 |
| Memory | `memory` | `mem_xxx` | 库内单个记忆文件，路径以 `/` 开头 |
| Memory Version | `memory_version` | `memver_xxx` | 记忆的不可变历史快照 |

所有接口共用同一 Endpoint 与鉴权方式：请求头 `Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`。调用前需完成 Endpoint 与鉴权配置，参见 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) 中指向的 API 总览与认证文档。时间字段统一为 ISO 8601 UTC。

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
| 更新 | `POST /memory_stores/{memory_store_id}/memories/{memory_id}` |
| 删除 | `DELETE /memory_stores/{memory_store_id}/memories/{memory_id}` |

### Memory Version

| 操作 | 方法与路径 |
| --- | --- |
| 列出 | `GET /memory_stores/{memory_store_id}/memory_versions` |
| 获取 | `GET /memory_stores/{memory_store_id}/memory_versions/{memory_version_id}` |
| 擦除正文 | `POST /memory_stores/{memory_store_id}/memory_versions/{memory_version_id}/redact` |

> **注意**：更新类操作（更新 Store、更新 Memory）使用 `POST` 而非 `PUT`/`PATCH`，归档与擦除同样走 `POST` 子路径。仅删除 Memory 使用 `DELETE`。

## 关键参数

### Memory Store 字段

- `name`（string，创建必填）：1–255 字符。
- `description`（string，可选）：用途说明，未填写返回空字符串。
- `metadata`（object，可选）：业务自定义键值对，缺省为空对象。
- `archived_at`（string | null）：归档时间，未归档时省略或为 null。

列出接口支持 `include_archived`（默认 false，只返回未归档）、`limit`（1–100，默认 20）、`page`（游标）。详见 [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md)。

### Memory 字段

- `path`（string，创建必填）：库内路径，必须以 `/` 开头，如 `/notes/project.md`。
- `content`（string，创建必填）：UTF-8 文本，允许空字符串，**最大 102400 bytes**。
- `content_sha256`：正文 SHA256，用作条件更新的乐观锁。
- `content_size_bytes`、`memory_version_id`：正文字节数与当前版本 ID。

列出接口的过滤与视图参数（见 [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md)）：

| 参数 | 取值 | 说明 |
| --- | --- | --- |
| `path_prefix` | 以 `/` 开头和结尾 | 目录前缀过滤，最大 1024 UTF-8 bytes |
| `depth` | `0` / `1` | 0 递归全部（默认）；1 仅当前层，子目录通过 `prefixes` 返回 |
| `view` | `basic` / `full` | basic 不含正文（默认）；full 含正文 |
| `limit` | basic 1–100（默认 20）；full 1–20 | 视图不同上限不同 |

### Memory Version 查询参数

`memory_id`（限定单条记忆）、`operation`（`created` / `modified` / `deleted`）、`created_at.gte` / `created_at.lte`（时间闭区间）、`view`、`limit`、`page`。版本按创建时间倒序返回，`path` 为该版本快照中的路径，因此重命名后各版本路径可能不同。

## 使用方式

### 典型流程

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
  -d '{"path": "/notes/project.md","content": "# 项目约定\n默认开发环境为预发环境。\n"}'

# 3. 读取（单条读取始终返回 content）
curl "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 乐观锁并发更新

更新 Memory 时可携带读取到的 `content_sha256` 作为前置条件，内容已被他人修改则返回 409 冲突。`path` 与 `content` 可单独或同时提交，属原子修改；重命名不改变 `memory_id`。完整示例见 [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"content": "...","precondition": {"type": "content_sha256","content_sha256": "<读取时的哈希>"}}'
```

### 分页

首次请求不传 `page`，后续将上一次响应的 `next_page` 原样回传。翻页时必须保持其余查询条件与 `limit` 不变，否则返回 400。响应不含 `next_page` 或其值为 null 表示末页。

### 删除与擦除的区别

- 删除 Memory：移除当前文件并产生 `deleted` 版本，历史版本仍可通过版本接口查询，响应 `type` 为 `memory_deleted`。
- 擦除版本正文：`redact` 只清除指定版本的 `content`，**不可逆**，重复调用幂等；擦除后该版本不再返回 `content`，`redacted_at` 记录擦除时间。用于敏感信息合规清理，参见 [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md)。

## 错误码

| 状态码 | 错误码 | 触发场景 |
| --- | --- | --- |
| 400 | `invalid_request_error` | 参数、路径、limit 或分页游标非法 |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 身份或资源访问权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、条件更新冲突或对已归档记忆库写入 |

400 仅出现在创建/更新/列表类接口；409 仅出现在写入类接口（创建 Memory、更新 Memory、更新 Memory Store）。

## 限制与注意事项

- 单条记忆正文上限 102400 UTF-8 bytes；`path_prefix` 上限 1024 UTF-8 bytes；Store 名称 1–255 字符。
- `view=full` 时 `limit` 上限降为 20，批量拉取正文需更多次翻页；默认 `basic` 不返回 `content`，需要正文请显式指定 `view=full` 或使用单条获取接口。
- 记忆库归档后不可写入，写入返回 409；归档记忆库默认不出现在列表结果中，需 `include_archived=true`。原始文档未提供取消归档接口。
- 路径唯一：同库内重复 `path` 创建返回 `memory_path_conflict_error`。
- 版本擦除不可恢复，执行前应确认合规要求；擦除不影响其他版本与当前记忆正文。
- 资源隔离到工作空间，跨空间访问统一返回 404 而非 403。

> **注意**：[创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) 与 [获取 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-get.md) 的响应示例中，`content_sha256` 使用了空字符串的 SHA256 值（`e3b0c44b...`），与非空 `content` 及 `content_size_bytes: 47` 不一致，属示例数据笔误。实现乐观锁时请以接口实际返回的哈希为准，不要照抄示例常量。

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



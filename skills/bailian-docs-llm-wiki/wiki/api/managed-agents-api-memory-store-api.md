# managed agents api memory store api

Memory Store API 是百炼 Managed Agents 提供的跨会话持久化记忆服务，采用「记忆库 → 记忆文件 → 历史版本」三层模型。开发者通过 REST API 管理记忆库及其中的文件，智能体在会话中通过挂载路径以文件工具读写，内容跨会话保留。本文汇总全部端点、关键参数与使用约束。

## 核心概念

| 层级 | ID 前缀 | 说明 |
|------|---------|------|
| Memory Store（记忆库） | `memstore_` | 逻辑容器，含名称与描述；一个工作空间可创建多个 |
| Memory（记忆） | `mem_` | 记忆库内的一个文件，由路径 + UTF-8 正文组成 |
| Version（版本） | `memver_` | 每次创建/修改/删除自动产生的历史快照 |

记忆库通过**会话挂载**使用：创建会话时在 `resources` 中指定，权限为只读或读写。挂载路径由服务端生成，形如 `/mnt/memory/<名称>`。挂载仅在创建会话时设置，创建后不可新增、卸载或修改——需要调整时必须创建新会话。详见 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md)。

## API 端点总览

### 记忆库操作

| 操作 | 方法 & 端点 | 说明 |
|------|------------|------|
| 创建 | `POST /memory_stores` | 必填 `name`（1-255 字符），可选 `description`、`metadata` |
| 列出 | `GET /memory_stores` | 按创建时间倒序分页；`include_archived=true` 可包含已归档 |
| 获取 | `GET /memory_stores/{id}` | 返回元数据 |
| 更新 | `POST /memory_stores/{id}` | 可更新 `name`、`description`、`metadata` |
| 归档 | `POST /memory_stores/{id}/archive` | **不可逆**；归档后不可写入，已有会话挂载变为只读 |

### 记忆操作

| 操作 | 方法 & 端点 | 说明 |
|------|------------|------|
| 创建 | `POST /memory_stores/{id}/memories` | 必填 `path`（以 `/` 开头）、`content`（最大 102400 bytes） |
| 列出 | `GET /memory_stores/{id}/memories` | 支持 `path_prefix`、`depth`、`view` 过滤 |
| 获取 | `GET /memory_stores/{id}/memories/{mid}` | 返回含正文的完整记忆 |
| 更新 | `POST /memory_stores/{id}/memories/{mid}` | 可改 `content`、`path`（重命名）；支持乐观锁 |
| 删除 | `DELETE /memory_stores/{id}/memories/{mid}` | 删除当前文件，历史版本保留 |

### 版本操作

| 操作 | 方法 & 端点 | 说明 |
|------|------------|------|
| 列出 | `GET /memory_stores/{id}/memory_versions` | 支持按 `memory_id`、`operation`、时间范围过滤 |
| 获取 | `GET /memory_stores/{id}/memory_versions/{vid}` | 读取历史快照，不回滚当前记忆 |
| 擦除 | `POST /memory_stores/{id}/memory_versions/{vid}/redact` | 永久擦除版本正文，不可逆，幂等 |

## 关键参数详解

### 分页

所有列表接口使用游标分页：

- `limit`：单页条数，默认 20，范围 1-100（`view=full` 时上限 20）
- `page`：首次不传，后续传上一次响应的 `next_page`
- `next_page` 为 `null` 或不存在时表示末页

参考 [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md) 和 [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md)。

### 记忆列表过滤

| 参数 | 值 | 作用 |
|------|----|------|
| `path_prefix` | 以 `/` 开头和结尾，如 `/notes/` | 目录前缀过滤，最大 1024 bytes |
| `depth` | `0`（默认）/ `1` | 0 递归全部；1 仅当前层，子目录通过 `prefixes` 返回 |
| `view` | `basic`（默认）/ `full` | basic 不含正文；full 含正文 |

> **注意**：记忆列表不支持按正文关键词搜索，仅支持路径前缀过滤。如需全文检索，需在应用层自行实现。

### 乐观锁（条件更新）

[更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) 支持 `precondition` 字段实现并发安全：

```json
{
  "content": "新正文...",
  "precondition": {
    "type": "content_sha256",
    "content_sha256": "<读取时获得的哈希值>"
  }
}
```

若记忆在读取后被其他请求修改，服务端返回 `409` 冲突错误。`content_sha256` 可从创建、获取或列出（`view=full`）的响应中获得。

### 版本过滤

列出版本时可用参数：

- `memory_id`：限定某条记忆的版本
- `operation`：`created` / `modified` / `deleted`
- `created_at.gte` / `created_at.lte`：ISO 8601 UTC 时间范围
- `view`：`basic`（默认）/ `full`（含未擦除正文）

## 使用示例

### 创建记忆库并写入记忆

```bash
# 1. 创建记忆库
curl -X POST "$AGENTSTUDIO_URL/memory_stores" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name": "项目知识库", "description": "决策记录与排查笔记"}'

# 2. 写入一条记忆
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"path": "/notes/project.md", "content": "# 项目约定\n默认开发环境为预发环境。\n"}'
```

### 带乐观锁的更新

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memories/mem_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "content": "# 项目约定\n变更需要补充回归测试。\n",
    "precondition": {
      "type": "content_sha256",
      "content_sha256": "e3b0c44b98fc1c149afbf4c8996fb924..."
    }
  }'
```

### 擦除敏感历史版本

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores/memstore_xxx/memory_versions/memver_xxx/redact" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

擦除后该版本的 `content` 字段不再返回，`redacted_at` 记录擦除时间。操作不可逆但幂等，重复调用不会报错。

## 认证与错误码

所有接口使用 Bearer Token 认证：

```
Authorization: Bearer $DASHSCOPE_API_KEY
```

Endpoint 配置详见 API 总览与认证文档。

通用错误码：

| HTTP 状态码 | 错误码 | 含义 |
|------------|--------|------|
| 400 | `invalid_request_error` | 参数非法（路径格式、limit 越界、游标无效等） |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、乐观锁冲突或对已归档记忆库写入 |

## 限制与注意事项

1. **正文大小上限**：单条记忆 `content` 最大 **102400 UTF-8 bytes**（约 100 KB）。
2. **归档不可逆**：归档后记忆库不可写入、不能绑定新会话；已有会话的挂载降级为只读。归档前请确认无活跃写入需求。
3. **挂载不可变**：会话创建后无法新增或卸载记忆库挂载，需创建新会话。
4. **删除保留历史**：删除记忆仅移除当前文件，所有历史版本仍可通过版本接口查询。如需彻底清除敏感内容，须对每个版本调用擦除接口。
5. **版本擦除不影响当前记忆**：擦除操作仅作用于指定历史版本的正文，不会修改或删除当前记忆文件。
6. **`view=full` 分页上限更低**：含正文的列表请求 `limit` 上限为 20（而 `basic` 模式为 100），批量拉取时注意调整。

> **注意**：[更新 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-update.md) 的错误码表中列出了 `409 memory_path_conflict_error`，但该接口仅更新名称/描述/元数据，不涉及记忆路径操作。此错误码实际适用于记忆级别的写入操作（创建/更新 Memory），在记忆库更新场景下通常不会触发。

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
- [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-update)
- [删除 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-delete)
- [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-list)
- [获取 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-get)
- [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-redact)



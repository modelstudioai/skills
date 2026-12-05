# managed agents api memory store api

Memory Store API 是百炼 Managed Agents 提供的跨会话持久化记忆管理接口。记忆库内部为带路径的文件树，智能体通过文件工具读写内容，实现长期知识的跨会话保留。API 覆盖记忆库、记忆文件和历史版本三层资源的完整生命周期管理。

## 核心概念：三层记忆模型

根据 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) 的定义，记忆系统采用三层结构：

| 层级 | ID 前缀 | 说明 |
|------|---------|------|
| **记忆库（Memory Store）** | `memstore_` | 逻辑容器，含名称与描述；一个工作空间可创建多个 |
| **记忆（Memory）** | `mem_` | 记忆库内的文件，由路径 + UTF-8 文本正文组成（如 Markdown） |
| **版本（Version）** | `memver_` | 记忆的历史快照，每次创建/修改/删除自动产生 |

### 挂载机制

记忆库在**创建会话时**通过 `resources` 字段挂载，权限分为只读和读写两种。挂载路径由服务端生成，形如 `/mnt/memory/<名称>`。

> **注意**：记忆库仅在创建会话时挂载，创建后不可新增、卸载或修改挂载配置。需要调整时必须创建新会话。

## API 端点总览

所有接口基于 `$AGENTSTUDIO_URL`，使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 鉴权。

### 记忆库操作

| 操作 | 方法 | 端点 |
|------|------|------|
| 创建 | POST | `/memory_stores` |
| 列出 | GET | `/memory_stores` |
| 获取 | GET | `/memory_stores/{memory_store_id}` |
| 更新 | POST | `/memory_stores/{memory_store_id}` |
| 归档 | POST | `/memory_stores/{memory_store_id}/archive` |

### 记忆操作

| 操作 | 方法 | 端点 |
|------|------|------|
| 创建 | POST | `/memory_stores/{id}/memories` |
| 列出 | GET | `/memory_stores/{id}/memories` |
| 获取 | GET | `/memory_stores/{id}/memories/{memory_id}` |
| 更新 | POST | `/memory_stores/{id}/memories/{memory_id}` |
| 删除 | DELETE | `/memory_stores/{id}/memories/{memory_id}` |

### 版本操作

| 操作 | 方法 | 端点 |
|------|------|------|
| 列出 | GET | `/memory_stores/{id}/memory_versions` |
| 获取 | GET | `/memory_stores/{id}/memory_versions/{version_id}` |
| 擦除 | POST | `/memory_stores/{id}/memory_versions/{version_id}/redact` |

## 关键参数与约束

### 创建记忆库

参考 [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md)：

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name": "项目知识库", "description": "项目约定与决策记录"}'
```

- `name`（必填）：1–255 字符
- `description`（可选）：用途说明，缺省为空字符串
- `metadata`（可选）：自定义键值对，缺省为空对象

### 创建记忆文件

参考 [创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md)：

- `path`（必填）：以 `/` 开头，如 `/notes/project.md`
- `content`（必填）：UTF-8 文本，允许空字符串，**最大 102400 bytes**

### 更新记忆与乐观锁

[更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) 支持通过 `precondition` 实现乐观并发控制：

```json
{
  "content": "新正文内容",
  "precondition": {
    "type": "content_sha256",
    "content_sha256": "<读取时获得的哈希值>"
  }
}
```

当记忆内容已被其他写入修改时，返回 `409` 冲突错误。`path` 和 `content` 可单独或同时修改，操作原子执行。

### 列出记忆的分页与过滤

[列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) 支持以下查询参数：

| 参数 | 说明 |
|------|------|
| `path_prefix` | 目录前缀过滤，以 `/` 开头和结尾，最大 1024 UTF-8 bytes |
| `depth` | `0` 递归全部（默认）；`1` 仅当前层，子目录通过 `prefixes` 返回 |
| `view` | `basic` 不含正文（默认）；`full` 含正文 |
| `limit` | basic 模式 1–100（默认 20）；full 模式 1–20 |
| `page` | 分页游标，翻页时保持其余参数不变 |

> **注意**：列出记忆不支持按正文关键词搜索，仅支持路径前缀过滤。如需全文检索，需在应用层自行实现。

### 版本查询与过滤

[列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) 支持按 `memory_id`、`operation`（created / modified / deleted）、时间范围（`created_at.gte` / `created_at.lte`）过滤。版本查询不要求当前记忆仍存在——已删除的记忆其历史版本仍可访问。

## 归档与擦除

### 归档记忆库

调用 `POST /memory_stores/{id}/archive` 后：

- **不可逆**，无法取消归档
- 归档后不可写入新记忆、不能绑定新会话
- 已有会话的挂载变为只读
- 已归档记忆库中的记忆仍可读取

### 擦除版本正文

调用 `POST .../memory_versions/{id}/redact` 后：

- 指定版本的正文被永久清除，**不可逆**
- 重复调用幂等
- 不影响当前记忆的正文
- 擦除后版本元数据（路径、操作类型、时间等）仍保留

## 通用错误码

| HTTP 状态码 | 错误码 | 含义 |
|-------------|--------|------|
| 400 | `invalid_request_error` | 参数非法（路径格式、limit 越界、游标无效等） |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、乐观锁冲突或对已归档记忆库写入 |

## 使用注意事项

1. **写入前提**：所有记忆写入操作（创建、更新、删除）要求记忆库未归档。
2. **删除行为**：删除记忆会产生 `deleted` 类型的版本记录，历史版本保留可查。响应中 `type` 为 `memory_deleted`。
3. **分页一致性**：翻页时必须保持 `limit` 及其余查询参数不变，否则游标可能失效。
4. **正文大小限制**：单条记忆正文上限 102400 UTF-8 bytes（约 100 KB）。
5. **列表默认视图**：列出记忆和列出版本的 `view` 默认为 `basic`（不含正文），需要正文时显式传 `view=full`，此时 `limit` 上限降为 20。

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



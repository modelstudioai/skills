# managed agents api memory store api

Memory Store 是百炼平台 Managed Agents API 中用于实现跨会话持久化记忆的挂载资源，其内部结构为带路径的文件树。开发者可以通过 API 创建记忆库并管理其中的文件（Memory），智能体在会话中通过文件工具读写这些内容，从而实现长期工作笔记、项目约定或决策记录的保留与复用。

## 核心概念与层级结构

Memory Store API 采用两级资源模型：
1.  **Memory Store (记忆库)**：顶层容器，对应一个独立的知识空间。每个 Store 拥有唯一的 `id`（格式 `memstore_xxx`）、名称和元数据。
2.  **Memory (记忆文件)**：Store 内的具体文件，以路径（如 `/notes/project.md`）标识。每次对 Memory 的修改都会生成一个新的版本记录，支持历史追溯。

详细的功能列表包括 Store 的生命周期管理（创建、列出、获取、更新、归档）以及 Memory 及其版本的 CRUD 操作。参见 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) 了解整体架构概览。

## 关键参数说明

### Memory Store 参数
*   **name** (string, 必填): 记忆库名称，长度限制 1-255 字符。
*   **description** (string, 可选): 用途说明，未填写时返回空字符串。
*   **metadata** (object, 可选): 业务自定义键值对，用于标记团队、项目等业务属性。
*   **archived_at** (string | null): 归档时间戳。一旦归档，该 Store 将不可再写入新数据。

### Memory 文件参数
*   **path** (string, 必填): 文件在 Store 内的绝对路径，必须以 `/` 开头。例如 `/docs/api-spec.md`。
*   **content** (string, 必填): UTF-8 编码的文本内容。最大允许大小为 **102400 bytes**。
*   **precondition** (object, 可选): 用于乐观锁控制。包含 `type: "content_sha256"` 和当前的 `content_sha256` 哈希值。若服务端当前内容的哈希与传入值不一致，更新将失败并返回冲突错误。

### 分页与过滤参数
在列出接口中，常用参数包括：
*   **limit**: 单页条数。对于 Memory 列表，`view=basic` 时默认 20（最大 100）；`view=full` 时最大 20。
*   **page**: 分页游标，首次请求不传，后续使用响应中的 `next_page` 字段。
*   **path_prefix**: 目录前缀过滤，需以 `/` 开头和结尾。
*   **depth**: 列举深度。`0` 递归所有子文件，`1` 仅列举当前层并通过 `prefixes` 返回子目录。

## 使用方式与最佳实践

### 1. 创建与管理记忆库
首先调用 `POST /memory_stores` 创建基础容器。建议根据业务场景划分不同的 Store，例如“项目知识库”、“用户偏好设置”。

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name": "项目知识库", "description": "存放技术文档"}'
```

### 2. 读写记忆文件
使用 `POST /memory_stores/{id}/memories` 创建文件，或使用 `POST /memory_stores/{id}/memories/{memory_id}` 更新文件。更新时强烈建议使用 `precondition` 防止并发覆盖。

> **注意**：更新 Memory 时，如果携带了 `precondition` 且内容已被其他进程修改，API 将返回 `409 Conflict` 错误。开发者需在客户端捕获此错误并重新读取最新内容后重试。详见 [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md)。

### 3. 版本管理与擦除
所有写操作（创建、更新、删除）均会生成 `Memory Version`。
*   **查询历史**：通过 `GET /memory_stores/{id}/memory_versions` 查看变更轨迹。
*   **敏感信息擦除**：若某版本包含敏感数据，可调用 `POST .../redact` 永久擦除该版本的正文内容。此操作不可逆，但版本元数据仍保留。参见 [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md)。

### 4. 归档策略
当某个记忆库不再活跃时，调用 `POST /memory_stores/{id}/archive` 进行归档。归档后的 Store 无法接收新的写入请求，但仍可通过 `include_archived=true` 参数在列表中查询到，便于审计或恢复。

## 限制与注意事项

1.  **内容大小限制**：单个 Memory 文件的 `content` 最大为 102400 bytes。超出此限制将导致请求失败。
2.  **路径规范**：Memory 的 `path` 必须严格遵循 Unix 风格绝对路径，以 `/` 开头。不支持相对路径。
3.  **权限隔离**：所有操作均基于 API Key 所属的工作空间。尝试访问不属于当前工作空间的资源 ID 将返回 `404 Not Found` 或 `403 Forbidden`。
4.  **性能考量**：
    *   列出 Memory 时，若使用 `view=full`（返回正文），`limit` 上限仅为 20。建议在需要批量处理正文时，先通过 `view=basic` 获取 ID 列表，再逐个或分批获取详情。
    *   频繁的小文件写入可能产生大量版本记录，建议定期清理或归档旧 Store 以优化存储成本。
5.  **错误码通用性**：
    *   `400 invalid_request_error`: 参数非法（如路径格式错误、limit 超限）。
    *   `401 InvalidApiKey`: 鉴权失败。
    *   `403 permission_error`: 权限不足。
    *   `404 not_found_error`: 资源不存在。
    *   `409 memory_path_conflict_error`: 路径冲突或乐观锁失败。

> **注意**：部分文档示例中显示的日期为未来时间（如 2026 年），这仅为占位符，实际 API 返回的时间戳应为当前 UTC 时间。请以实际接口响应为准。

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
- [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-redact)
- [获取 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-get)
- [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-list)



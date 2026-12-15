# managed agents api memory store api

Memory Store API 为百炼平台上的智能体提供跨会话持久化的长期记忆能力。它采用类似文件系统的层级结构，支持创建、读写、版本管理及归档操作，使智能体能够保存工作笔记、项目约定及决策记录。所有接口均基于 RESTful 风格设计，需配合 Endpoint 与鉴权配置使用。

## 核心概念与资源模型

Memory Store（记忆库）是顶层容器，内部包含多个 Memory（记忆文件）。每个 Memory 具有唯一的路径（如 `/notes/project.md`）和正文内容。系统自动维护 Memory Version（历史版本），记录每次创建、修改或删除操作产生的快照，支持版本回溯与数据擦除。

> **注意**：根据 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) 文档描述，记忆库是“跨会话持久化的挂载资源”，在创建会话时挂载后，智能体通过文件工具进行读写。开发者需注意区分 API 层面的直接操作与会话内智能体的自动调用行为。

## 关键功能与接口说明

### 1. 记忆库管理 (Memory Store)

记忆库本身仅存储元数据（名称、描述、自定义 metadata），不直接存储正文。主要操作包括：

*   **创建与更新**：通过 `POST /memory_stores` 创建，或通过 `POST /memory_stores/{id}` 更新名称、描述及元数据。详见 [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md)。
*   **查询与列表**：支持分页列出当前工作空间下的记忆库，默认按创建时间倒序排列。可通过 `include_archived` 参数控制是否包含已归档的记忆库。
*   **归档**：调用 `POST /memory_stores/{id}/archive` 将记忆库标记为归档状态。归档后的记忆库不可再写入新的 Memory。

### 2. 记忆文件操作 (Memory)

Memory 是实际承载内容的单元，支持以下操作：

*   **创建与读取**：使用 `POST /memory_stores/{id}/memories` 创建新文件，指定 `path` 和 `content`。读取单个文件返回完整正文及 SHA256 哈希值。
*   **列表查询**：支持按路径前缀过滤 (`path_prefix`) 和目录深度 (`depth`) 查询。
    *   `depth=0`：递归列举所有文件。
    *   `depth=1`：仅列举当前层文件，并返回子目录前缀 (`prefixes`)。
    *   `view=basic`：默认模式，不返回正文以节省带宽；`view=full` 返回正文。
*   **更新与删除**：更新操作支持乐观锁机制，通过传入 `precondition.content_sha256` 防止并发冲突。删除操作会生成一个 `deleted` 类型的版本记录，但历史版本仍可通过版本接口查询。详见 [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md)。

### 3. 版本管理与数据擦除 (Memory Version)

系统自动为每次变更生成版本记录：

*   **版本列表**：可按 `memory_id`、操作类型 (`created/modified/deleted`) 或时间范围过滤历史版本。
*   **获取版本**：读取特定版本的快照内容。若版本已被擦除，则不包含 `content` 字段。
*   **擦除版本**：调用 `POST .../redact` 可永久移除指定版本的正文内容。此操作不可逆，且具备幂等性。适用于合规要求下的敏感数据清理场景。

## 关键参数与限制

| 参数/限制项 | 说明 |
| :--- | :--- |
| **Content Size** | 单个 Memory 的正文最大长度为 **102,400 bytes** (UTF-8)。超出限制将导致请求失败。 |
| **Path Format** | 记忆文件路径必须以 `/` 开头，例如 `/notes/project.md`。路径冲突时会返回 `409 Conflict`。 |
| **Pagination Limit** | 列表接口的 `limit` 参数默认为 20。<br>- `basic` 视图下范围为 1-100。<br>- `full` 视图下范围为 1-20（因包含正文，单页条数受限更严）。 |
| **Metadata** | 记忆库支持自定义键值对元数据 (`metadata`)，用于业务侧分类或标签管理，缺省为空对象。 |
| **Timestamps** | 所有时间字段均为 ISO 8601 UTC 格式字符串。 |

## 错误处理与注意事项

*   **权限与认证**：所有请求必须携带有效的 `Authorization: Bearer $DASHSCOPE_API_KEY`。缺失或无效 Key 返回 `401 InvalidApiKey`，权限不足返回 `403 permission_error`。
*   **资源不存在**：访问不属于当前工作空间或不存在的 ID 时，统一返回 `404 not_found_error`。
*   **并发冲突**：在更新 Memory 时，若未使用乐观锁或哈希值不匹配，可能引发数据覆盖风险。建议在高并发场景下始终携带 `precondition` 参数。
*   **归档状态影响**：尝试向已归档的 Memory Store 写入新 Memory 或更新现有 Memory 时，系统将拒绝操作并返回错误。

> **注意**：部分文档示例中响应字段 `archived_at` 在未归档时显示为省略或 null，而在某些旧版 SDK 或缓存中可能表现为空字符串。解析时应兼容多种空值表示形式。

## 来源文档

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
- [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-api)



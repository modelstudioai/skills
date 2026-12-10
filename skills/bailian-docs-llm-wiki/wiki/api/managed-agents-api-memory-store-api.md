# managed agents api memory store api

Memory Store API 是百炼 Managed Agents 中用于管理智能体长期记忆的 RESTful 接口集合。记忆库（Memory Store）作为跨会话持久化的挂载资源，内部以带路径的文件树组织记忆文件（Memory），支持完整的 CRUD 操作与版本历史追溯。开发者可通过该 API 创建、读写、归档记忆库及其中的记忆文件，并利用乐观锁和版本擦除机制保障数据一致性与合规性。

---

## 核心概念与资源模型

根据 [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) 的定义，记忆库是跨会话持久化的挂载资源，创建会话时挂载后，智能体通过文件工具读写，内容跨会话保留。API 涉及三层资源：

| 资源 | ID 格式 | 说明 |
|------|---------|------|
| **Memory Store**（记忆库） | `memstore_xxx` | 顶层容器，包含名称、描述、元数据 |
| **Memory**（记忆文件） | `mem_xxx` | 记忆库内的文件，以 `/` 开头的路径标识，正文为 UTF-8 文本 |
| **Memory Version**（记忆版本） | `memver_xxx` | 每次创建、修改、删除记忆时自动产生的不可变快照 |

---

## 前提条件

所有接口均需完成 Endpoint 与鉴权配置。请求头须携带：

```
Authorization: Bearer $DASHSCOPE_API_KEY
Content-Type: application/json   # 写操作
```

基础 URL 通过环境变量 `$AGENTSTUDIO_URL` 指定。

---

## Memory Store 管理接口

### 创建记忆库

详见 [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md)。

```
POST /memory_stores
```

**请求体参数：**

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | 是 | 记忆库名称，1–255 字符 |
| `description` | string | 否 | 用途说明，缺省为空字符串 |
| `metadata` | object | 否 | 业务自定义键值对，缺省为空对象 |

**示例：**

```bash
curl -X POST "$AGENTSTUDIO_URL/memory_stores" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"name": "项目知识库", "description": "项目约定与决策记录"}'
```

### 列出记忆库

```
GET /memory_stores
```

按创建时间倒序分页返回。查询参数：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `include_archived` | boolean | false | 是否包含已归档记忆库 |
| `limit` | integer | 20 | 单页条数，1–100 |
| `page` | string | — | 分页游标，首次不传，后续传 `next_page` |

### 获取 / 更新 / 归档记忆库

| 操作 | 方法 & 路径 | 要点 |
|------|-------------|------|
| 获取 | `GET /memory_stores/{memory_store_id}` | 返回完整元数据 |
| 更新 | `POST /memory_stores/{memory_store_id}` | 可修改 `name`、`description`、`metadata` |
| 归档 | `POST /memory_stores/{memory_store_id}/archive` | 设置 `archived_at`；归档后不可写入新记忆 |

> **注意**：更新接口使用 `POST` 而非 `PUT/PATCH`，这是该 API 的统一设计风格——所有写操作（创建、更新、归档、擦除）均使用 `POST`，仅删除使用 `DELETE`。

---

## Memory 文件管理接口

### 创建记忆文件

详见 [创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md)。

```
POST /memory_stores/{memory_store_id}/memories
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `path` | string | 是 | 以 `/` 开头，如 `/notes/project.md` |
| `content` | string | 是 | UTF-8 文本，允许空字符串，最大 **102400 bytes**（约 100 KB） |

响应中包含 `content_sha256`（正文哈希）和 `memory_version_id`（当前版本 ID），可用于后续乐观锁更新。

### 列出记忆文件

```
GET /memory_stores/{memory_store_id}/memories
```

支持丰富的查询参数：

| 参数 | 说明 |
|------|------|
| `path_prefix` | 目录前缀过滤，以 `/` 开头和结尾，如 `/notes/`；最大 1024 bytes |
| `depth` | `0`（默认）递归全部；`1` 仅当前层，子目录通过 `prefixes` 返回 |
| `view` | `basic`（默认，不含正文）/ `full`（含正文） |
| `limit` | basic 模式 1–100（默认 20）；full 模式 1–20 |
| `page` | 分页游标，翻页时须保持其余参数不变 |

> **注意**：`view=full` 时 `limit` 上限降为 20，与 `basic` 模式的 100 不同。这是因为 full 模式每条记录包含正文，响应体积显著增大。Memory Version 列表接口同样遵循此规则。

### 获取单个记忆

```
GET /memory_stores/{memory_store_id}/memories/{memory_id}
```

始终返回正文（`content`）。

### 更新记忆（含乐观锁）

```
POST /memory_stores/{memory_store_id}/memories/{memory_id}
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `path` | string | 否 | 新路径（重命名），记忆 ID 不变 |
| `content` | string | 否 | 新正文，最大 102400 bytes |
| `precondition` | object | 否 | 乐观锁，携带读取时的 `content_sha256` |

**乐观锁用法：**

```json
{
  "content": "更新后的正文...",
  "precondition": {
    "type": "content_sha256",
    "content_sha256": "<读取时获得的哈希值>"
  }
}
```

若内容已被其他请求修改，服务端返回 `409` 冲突错误，避免覆盖丢失。

### 删除记忆

```
DELETE /memory_stores/{memory_store_id}/memories/{memory_id}
```

删除后产生 `deleted` 类型的版本记录，历史版本仍可通过版本接口查询。响应类型为 `memory_deleted`。

---

## Memory Version 版本管理接口

每次对记忆文件的创建、修改、删除操作都会自动生成一个不可变版本快照。

### 列出版本

```
GET /memory_stores/{memory_store_id}/memory_versions
```

| 参数 | 说明 |
|------|------|
| `memory_id` | 可选，仅返回指定记忆的版本 |
| `operation` | 按操作类型过滤：`created` / `modified` / `deleted` |
| `created_at.gte` / `created_at.lte` | 时间范围过滤，ISO 8601 UTC |
| `view` | `basic`（默认）/ `full`（含未擦除正文） |
| `limit` | basic 1–100；full 1–20 |

### 获取单个版本

```
GET /memory_stores/{memory_store_id}/memory_versions/{memory_version_id}
```

返回该版本的完整快照，包括 `operation`、`path`、`content`（未擦除时）、`content_sha256` 等。

### 擦除版本正文

详见 [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md)。

```
POST /memory_stores/{memory_store_id}/memory_versions/{memory_version_id}/redact
```

- **不可逆操作**：擦除后正文永久移除，响应中不再包含 `content` 字段
- **幂等**：重复调用不会报错
- 擦除后 `redacted_at` 字段记录擦除时间
- 版本元数据（路径、哈希、大小等）仍保留

适用于合规场景下清除敏感数据。

---

## 通用响应字段

### Memory Store 对象

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | `memstore_xxx` |
| `type` | string | 固定 `memory_store` |
| `name` | string | 1–255 字符 |
| `description` | string | 未填写时为空字符串 |
| `metadata` | object | 自定义键值对 |
| `archived_at` | string \| null | 归档时间，未归档时省略或 null |
| `created_at` | string | ISO 8601 UTC |
| `updated_at` | string | ISO 8601 UTC |

### Memory 对象

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | `mem_xxx` |
| `type` | string | 固定 `memory` |
| `memory_store_id` | string | 所属记忆库 |
| `path` | string | 以 `/` 开头 |
| `content` | string | 正文（basic 列表不含） |
| `content_sha256` | string | SHA256 哈希，用作乐观锁 |
| `content_size_bytes` | integer | UTF-8 字节数 |
| `memory_version_id` | string | 当前版本 `memver_xxx` |
| `created_at` / `updated_at` | string | ISO 8601 UTC |

### Memory Version 对象

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | `memver_xxx` |
| `type` | string | 固定 `memory_version` |
| `memory_id` | string | 对应记忆 ID |
| `operation` | string | `created` / `modified` / `deleted` |
| `path` | string | 该版本快照中的路径 |
| `content` | string | 已擦除时不含此字段 |
| `redacted_at` | string \| null | 擦除时间 |
| `created_at` | string | 版本产生时间 |

---

## 错误码汇总

| HTTP 状态码 | 错误码 | 触发场景 |
|-------------|--------|----------|
| 400 | `invalid_request_error` | 参数非法、路径格式错误、limit 越界、分页游标无效 |
| 401 | `InvalidApiKey` | API Key 缺失、错误或失效 |
| 403 | `permission_error` | 身份或资源访问权限不足 |
| 404 | `not_found_error` | 资源不存在或不属于当前工作空间 |
| 409 | `memory_path_conflict_error` 等 | 路径冲突、乐观锁冲突、对已归档记忆库写入 |

---

## 限制与注意事项

1. **正文大小上限**：单个记忆文件正文最大 102400 bytes（约 100 KB），超出将返回 400 错误。
2. **归档后只读**：记忆库一旦归档，不可再创建或更新其中的记忆文件（返回 409）。如需查看已归档记忆库，列表接口需设置 `include_archived=true`。
3. **路径唯一性**：同一记忆库内路径不可重复，创建或重命名时路径冲突返回 409。
4. **分页一致性**：翻页时必须保持所有查询参数（包括 `limit`、`view`、过滤条件）与首次请求一致，否则游标可能失效。
5. **擦除不可逆**：版本正文擦除后无法恢复，请在调用前确认合规需求。擦除仅影响指定版本，不影响当前记忆文件的正文。
6. **乐观锁推荐**：并发场景下更新记忆时，建议始终携带 `precondition.content_sha256`，防止静默覆盖。

## 来源文档

- [创建 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-create)
- [Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-api)
- [获取 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-get)
- [列出 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-list)
- [更新 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-update)
- [归档 Memory Store](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-store-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-store-archive)
- [创建 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-create.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-create)
- [列出 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-list)
- [获取 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-get)
- [更新 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-update.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-update)
- [删除 Memory](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-delete)
- [获取 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-get.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-get)
- [列出 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-list.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-list)
- [擦除 Memory Version](../../raw/application-api-reference/managed-agents-api/memory-store-api/memory-version-redact.md) · [官网](https://help.aliyun.com/zh/model-studio/memory-version-redact)



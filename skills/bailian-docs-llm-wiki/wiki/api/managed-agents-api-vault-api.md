# managed agents api vault api

Vault（密钥库）是 Managed Agents API 中用于集中存储和管理 Credential 的保险箱容器。本文汇总 Vault 的六个管理接口（创建、获取、列出、更新、归档、删除）、统一的数据模型、关键参数与调用方式。Vault 本身只管理容器与元数据，具体的凭据条目由 Credential 相关接口维护。

## 接口一览

所有接口均以 `$AGENTSTUDIO_URL` 为基址，鉴权方式与其他 Managed Agents 接口一致（`Authorization: Bearer $DASHSCOPE_API_KEY`），Endpoint 与鉴权配置参见 API 总览与认证。完整接口清单见 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults` | 新建密钥库容器 |
| 获取 | `GET /vaults/{vault_id}` | 按 ID 查询详情 |
| 列出 | `GET /vaults` | 分页列出工作空间下的 Vault，默认不含已归档项 |
| 更新 | `POST /vaults/{vault_id}` | 补丁语义更新名称 / 元数据 |
| 归档 | `POST /vaults/{vault_id}/archive` | 软归档 |
| 删除 | `DELETE /vaults/{vault_id}` | 软删除，不可恢复 |

`vault_id` 为路径参数，格式固定为 `vlt_xxx`。

## 数据模型

除删除接口外，所有接口返回同一个 Vault 对象：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Vault ID，格式 `vlt_xxx` |
| `type` | string | 固定为 `vault` |
| `display_name` | string | 可读名称 |
| `metadata` | object | 业务自定义键值对 |
| `archived_at` | string \| null | 归档时间（ISO 8601），未归档为 `null` |
| `created_at` | string | 创建时间，ISO 8601 |
| `updated_at` | string | 最近更新时间，ISO 8601 |

删除接口返回的是精简的删除确认对象：`{"id": "vlt_xxx", "type": "vault_deleted"}`，`type` 变为 `vault_deleted`，不再包含 `display_name`、`metadata` 等字段。

## 关键参数

### 创建

见 [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md)。

- `display_name`（string，必填）：1–255 字符。
- `metadata`（object，可选）：业务自定义键值对，例如 `{"environment": "production"}`。

### 更新（补丁语义）

见 [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md)。

- `display_name` 与 `metadata` **至少提供一个**，否则返回 400 `InvalidParameter`。
- `display_name`：新名称，同样限制 1–255 字符。
- `metadata` 采用补丁语义：
  - 键的值设为字符串 → 追加或覆盖该键；
  - 键的值设为 `null` → 删除该键；
  - 未在请求中出现的键保持不变。

> **注意**：更新接口使用 `POST /vaults/{vault_id}` 而非 `PATCH`/`PUT`，但语义是补丁更新（不是整体替换）。请勿按 REST 惯例改用 `PATCH` 方法调用。

### 列出与分页

见 [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md)。

| 查询参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `include_archived` | boolean | `false` | 是否包含已归档 Vault |
| `limit` | integer | `20` | 每页数量，最大 `100` |
| `page` | string | — | 分页游标，取自上一页响应的 `next_page` |

响应结构为 `{"data": [Vault, ...], "next_page": string | null}`；`next_page` 为 `null` 表示没有更多数据。这是游标分页，不是 offset 分页，不要自行拼接页码。

## 使用方式

### 创建并写入元数据

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱",
    "metadata": { "environment": "production" }
  }'
```

### 遍历全部 Vault（含已归档）

```bash
curl "$AGENTSTUDIO_URL/vaults?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
# 若 next_page 非 null，则带上 page=<next_page> 继续请求
```

### 改名并删除一个元数据键

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱（已更名）",
    "metadata": {
      "environment": "production",
      "deprecated_key": null
    }
  }'
```

响应中的 `metadata` 只剩 `environment`，`deprecated_key` 已被移除。

### 归档与删除

```bash
# 归档：archived_at 被填入时间戳
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 删除：返回 vault_deleted
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

典型生命周期：创建 → 写入 Credential 并绑定会话 → 更新元数据 → 归档（下线但保留历史会话可用）→ 删除（彻底废弃）。

## 限制和注意事项

- **归档是软状态，不影响已绑定会话**：归档后 Vault 默认不出现在列表结果中，但已绑定的会话仍可继续使用其中的 Credential。需要显式列出时传 `include_archived=true`。参见 [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md)。
- **删除不可恢复**：删除为软删除实现，但对调用方而言是不可逆操作，返回 `vault_deleted` 后无法通过 API 恢复。生产环境建议先归档观察，再执行删除。参见 [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md)。

> **注意**：现有文档未提供“取消归档 / 恢复”接口，也未说明已归档 Vault 是否仍可被更新或再次归档。若业务需要回滚归档状态，请勿依赖未文档化的行为，应以创建新 Vault 并迁移 Credential 的方式实现。

> **注意**：更新接口的 `metadata` 补丁语义明确要求值为字符串或 `null`，而创建接口仅将 `metadata` 描述为通用 object。为避免歧义，建议统一使用扁平的字符串键值对，不要嵌套对象或数组。

- **名称长度**：`display_name` 在创建和更新时均为 1–255 字符。
- **分页上限**：`limit` 最大 100，超出会触发参数校验错误。
- **作用域**：列表接口按工作空间维度返回结果，跨工作空间不可见。

## 错误码

六个接口共享同一组基础错误码：

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 必填参数缺失或取值非法（如 `display_name` 超长、更新时两个字段都未提供、`limit` 越界） |
| 401 | `InvalidApiKey` | API Key 无效 |

文档未列出 404 等针对 `vault_id` 不存在的错误码，客户端应对非 2xx 响应做统一兜底处理，不要仅按上表分支判断。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)



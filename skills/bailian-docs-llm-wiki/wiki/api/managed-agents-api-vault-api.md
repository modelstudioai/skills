# managed agents api vault api

Vault（密钥库）是 Managed Agents API 中用于集中存储和管理 Credential 的保险箱容器。本页汇总 Vault 的六个操作接口（创建、获取、列出、更新、归档、删除）的路径、参数、响应结构与错误码，便于开发者快速集成。所有接口共用同一套 Endpoint 与鉴权配置，详见 API 总览与认证文档。

## 功能概览

Vault API 提供保险箱容器的生命周期管理，接口清单见 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)：

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults` | 新建 Vault |
| 获取 | `GET /vaults/{vault_id}` | 按 ID 查询单个 Vault |
| 列出 | `GET /vaults` | 分页列出工作空间下的 Vault，默认不含已归档项 |
| 更新 | `POST /vaults/{vault_id}` | 补丁语义更新名称或元数据 |
| 归档 | `POST /vaults/{vault_id}/archive` | 软归档，默认从列表隐藏 |
| 删除 | `DELETE /vaults/{vault_id}` | 软删除，不可恢复 |

> **注意**：更新接口采用补丁（patch）语义，但 HTTP 方法是 `POST /vaults/{vault_id}`，而非 `PATCH`。请勿按 REST 惯例自行改用 PATCH。

## 前提与鉴权

- 已完成 Endpoint 与鉴权配置（参见 API 总览与认证）。
- 请求头统一携带 `Authorization: Bearer $DASHSCOPE_API_KEY`；带请求体的接口还需 `Content-Type: application/json`。
- Base URL 使用环境变量 `$AGENTSTUDIO_URL`。

## 关键参数

### 路径参数

- `vault_id`（string，必填）：Vault ID，格式 `vlt_xxx`。除创建与列出外，其余接口均需要。

### 请求体（创建）

参见 [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md)：

- `display_name`（string，必填）：可读名称，1–255 字符。
- `metadata`（object，可选）：业务自定义键值对。

### 请求体（更新）

参见 [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md)：

- `display_name`（string，可选）：新名称，1–255 字符。
- `metadata`（object，可选）：补丁语义——键值为字符串表示追加或覆盖，键值为 `null` 表示删除该键。
- 约束：`display_name` 与 `metadata` **至少提供一个**。

### 查询参数（列出）

参见 [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md)：

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `include_archived` | boolean | `false` | 是否包含已归档 Vault |
| `limit` | integer | `20` | 每页数量，最大 `100` |
| `page` | string | — | 分页游标，取自上一页响应的 `next_page` |

## Vault 对象结构

创建、获取、更新、归档接口返回同构的 Vault 对象；列出接口返回其数组。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Vault ID，格式 `vlt_xxx` |
| `type` | string | 固定为 `vault` |
| `display_name` | string | 可读名称 |
| `metadata` | object | 业务自定义键值对 |
| `archived_at` | string \| null | 归档时间（ISO 8601），未归档为 `null` |
| `created_at` | string | 创建时间，ISO 8601 |
| `updated_at` | string | 最近更新时间，ISO 8601 |

列出接口额外返回 `data`（Vault 对象数组）与 `next_page`（string | null，无更多数据时为 `null`）。

删除接口返回精简结构：`id` 与 `type`，其中 `type` 固定为 `vault_deleted`。

## 使用方式

### 创建

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱",
    "metadata": { "environment": "production" }
  }'
```

### 分页遍历（含已归档）

```bash
curl "$AGENTSTUDIO_URL/vaults?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

后续页将上一次响应的 `next_page` 作为 `page` 传入，直到 `next_page` 为 `null`。

### 更新元数据（删除某个键）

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

### 归档与删除

```bash
# 归档
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 删除
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

获取单个 Vault 的示例见 [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md)。

## 错误码

六个接口的文档错误码一致：

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

> **注意**：原始文档未列出 404（`vault_id` 不存在）等场景的错误码，实际集成时建议对非 2xx 响应做通用兜底处理，不要仅依赖上表两种错误码。

## 限制与注意事项

- **名称长度**：`display_name` 限制 1–255 字符，创建时必填，更新时若提供也需满足该约束。
- **分页上限**：`limit` 最大 100；游标式分页，不支持偏移量翻页。
- **默认过滤归档项**：列出接口默认不返回已归档 Vault，需显式传 `include_archived=true`。
- **归档 ≠ 停用**：据 [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md)，归档后 Vault 默认不出现在列表中，但**已绑定会话仍可使用其 Credential**。若目的是彻底切断使用，需评估删除操作。
- **删除不可恢复**：[删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) 描述为"软删除"，同时明确"操作不可恢复"。

> **注意**：删除接口同时使用"软删除"与"不可恢复"两种表述，语义上存在张力（软删除通常暗示可还原）。文档未提供恢复接口，实践中应按**永久删除**对待；对仅需临时下线的场景，优先使用归档。

- **更新为增量语义**：`metadata` 不会整体替换，未提及的键保持不变；删除键必须显式置 `null`，传空对象 `{}` 不会清空元数据。
- **时间字段**：所有时间均为 ISO 8601 字符串（UTC，形如 `2026-06-20T10:00:00Z`），`archived_at` 是唯一可为 `null` 的时间字段。

## 来源文档

- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)



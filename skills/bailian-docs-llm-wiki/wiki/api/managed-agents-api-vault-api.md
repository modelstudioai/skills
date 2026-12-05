# managed agents api vault api

Vault（密钥库）API 是 Managed Agents API 的一部分，提供保险箱容器的创建、查询、更新、归档与删除操作。Vault 作为 Credential 的容器，用于集中存储和管理密钥；本文汇总各端点的路径、参数、响应结构与使用注意事项，便于开发者快速集成。

## 功能概览

根据 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)，Vault API 共包含 6 个操作：

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 Vault | `POST /vaults` | 创建一个 Vault，用于集中存储和管理 Credential |
| 获取 Vault | `GET /vaults/{vault_id}` | 根据 ID 获取单个 Vault 的详细信息 |
| 列出 Vault | `GET /vaults` | 分页列出工作空间下的 Vault，默认不包含已归档项 |
| 更新 Vault | `POST /vaults/{vault_id}` | 补丁语义更新名称或元数据 |
| 归档 Vault | `POST /vaults/{vault_id}/archive` | 软归档，已绑定会话不受影响 |
| 删除 Vault | `DELETE /vaults/{vault_id}` | 硬删除，不可恢复，密钥库内全部 Credential 一并删除 |

**前提条件**：所有接口均需先完成 Endpoint 与鉴权配置（参见 API 总览与认证文档）。请求通过 `Authorization: Bearer $DASHSCOPE_API_KEY` 头携带 API Key，Base URL 为 `$AGENTSTUDIO_URL`。

## Vault 对象结构

除删除接口外，各接口返回统一的 Vault 对象：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Vault ID，格式 `vlt_xxx` |
| `type` | string | 固定为 `vault` |
| `display_name` | string | Vault 可读名称 |
| `metadata` | object | 业务自定义键值对 |
| `archived_at` | string \| null | 归档时间（ISO 8601），未归档时为 `null` |
| `created_at` | string | 创建时间，ISO 8601 |
| `updated_at` | string | 最近更新时间，ISO 8601 |

## 关键参数

### 创建（POST /vaults）

- `display_name`（string，必填）：可读名称，1–255 字符。
- `metadata`（object，可选）：业务自定义键值对元数据。

### 列出（GET /vaults）

详见 [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md)：

- `include_archived`（boolean，可选）：是否包含已归档 Vault，默认 `false`。
- `limit`（integer，可选）：每页数量，默认 20，最大 100。
- `page`（string，可选）：分页游标，取自上一页响应的 `next_page` 值。

响应包含 `data`（Vault 对象数组）和 `next_page`（下一页游标，无更多数据时为 `null`）。遍历全量数据时循环取 `next_page` 传入 `page`，直到其为 `null`。

### 更新（POST /vaults/{vault_id}）

`display_name` 和 `metadata` **至少提供一个**。`metadata` 采用补丁语义：

- 键设为字符串 → 追加或覆盖该键；
- 键设为 `null` → 删除该键。

### 路径参数

获取、更新、归档、删除接口均需路径参数 `vault_id`（string，必填，格式 `vlt_xxx`）。

## 使用方式

以下示例覆盖典型生命周期操作。

**创建：**

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱",
    "metadata": { "environment": "production" }
  }'
```

**列出（含已归档项）：**

```bash
curl "$AGENTSTUDIO_URL/vaults?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

**更新（改名并删除一个元数据键）：**

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱（已更名）",
    "metadata": { "environment": "production", "deprecated_key": null }
  }'
```

**归档：**

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

归档成功后 `archived_at` 被填入归档时间，其余字段不变。

**删除：**

```bash
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除接口返回精简对象，仅含 `id` 与 `type`（固定为 `vault_deleted`）：

```json
{ "id": "vlt_xxx", "type": "vault_deleted" }
```

## 归档与删除的区别

- **归档是软操作**：`archived_at` 填入归档时间后，Vault 默认不出现在列表中（除非传 `include_archived=true`），但**已绑定会话仍可使用其 Credential**。适合下线不再新增使用、但仍有存量会话依赖的密钥库。
- **删除是硬删除**：不可恢复，且**密钥库内的全部 Credential 一并删除**。执行前请确认无会话依赖。

> **注意**：[删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) 的正文描述为"软删除指定 Vault"，而 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) 总览明确删除为"硬删除，不可恢复，密钥库内全部 Credential 一并删除"。两处表述矛盾，以总览的硬删除语义为准做风险评估：删除操作应视为不可恢复，需要保留数据时请使用归档而非删除。

## 限制和注意事项

- `display_name` 长度限制为 1–255 字符。
- 列表分页 `limit` 最大 100，默认 20；默认过滤已归档项。
- 更新接口为补丁语义，不会整体替换 `metadata`；删除某个键需显式将其值设为 `null`。
- 更新请求中 `display_name` 与 `metadata` 至少提供一个，否则返回参数错误。
- 所有接口共用以下错误码：

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 必填参数缺失或无效 |
| 401 | `InvalidApiKey` | API Key 无效 |

- 归档不影响已绑定会话的 Credential 使用；如需彻底清除密钥，必须调用删除接口并接受连带删除全部 Credential 的后果。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)



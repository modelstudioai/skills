# managed agents api vault api

Vault（密钥库）是 Managed Agents API 中用于集中存储和管理 Credential 的保险箱容器。本文汇总 Vault 的六个管理接口（创建、获取、列出、更新、归档、删除）的路径、参数、响应结构与调用约束，便于快速集成。所有接口均需先完成 Endpoint 与鉴权配置（参见 API 总览与认证）。

## 功能概览

Vault 本身只承载容器级元数据，Credential 存放在 Vault 内部。完整接口清单见 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults` | 新建密钥库容器 |
| 获取 | `GET /vaults/{vault_id}` | 按 ID 查询单个 Vault |
| 列出 | `GET /vaults` | 分页列出工作空间下的 Vault |
| 更新 | `POST /vaults/{vault_id}` | 补丁语义更新名称/元数据 |
| 归档 | `POST /vaults/{vault_id}/archive` | 软归档，可逆的"下线" |
| 删除 | `DELETE /vaults/{vault_id}` | 软删除，不可恢复 |

## 鉴权与请求约定

- Base URL 使用环境变量 `$AGENTSTUDIO_URL`。
- 请求头：`Authorization: Bearer $DASHSCOPE_API_KEY`；带请求体时附加 `Content-Type: application/json`。
- Vault ID 格式固定为 `vlt_xxx`，作为路径参数 `vault_id` 传入。

## 关键参数

### 创建（POST /vaults）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `display_name` | string | 是 | 可读名称，1–255 字符 |
| `metadata` | object | 否 | 业务自定义键值对 |

详见 [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md)。

### 列出（GET /vaults）

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `include_archived` | boolean | `false` | 是否包含已归档 Vault |
| `limit` | integer | `20` | 每页数量，最大 `100` |
| `page` | string | — | 分页游标，取上一页响应的 `next_page` |

响应为 `{ "data": [...], "next_page": string | null }`，`next_page` 为 `null` 表示无更多数据。详见 [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md)。

### 更新（POST /vaults/{vault_id}）

- `display_name` 与 `metadata` **至少提供一个**。
- `metadata` 为补丁语义：键值设为字符串则追加或覆盖，设为 `null` 则删除该键。

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱（已更名）",
    "metadata": { "environment": "production", "deprecated_key": null }
  }'
```

详见 [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md)。

> **注意**：更新接口使用 `POST /vaults/{vault_id}` 而非 `PATCH`/`PUT`，但语义是部分更新（补丁），不要按全量替换实现客户端逻辑；未传的字段保持原值。

## Vault 对象结构

创建、获取、列出、更新、归档接口返回同一结构：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Vault ID，`vlt_xxx` |
| `type` | string | 固定 `vault` |
| `display_name` | string | 可读名称 |
| `metadata` | object | 业务自定义键值对 |
| `archived_at` | string \| null | 归档时间（ISO 8601），未归档为 `null` |
| `created_at` | string | 创建时间，ISO 8601 |
| `updated_at` | string | 最近更新时间，ISO 8601 |

删除接口返回精简结构：`{ "id": "vlt_xxx", "type": "vault_deleted" }`。

## 使用方式

典型生命周期：创建 → 绑定 Credential 与会话 → 按需更新元数据 → 归档下线 → 删除清理。

```bash
# 创建
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"display_name":"生产环境密钥箱","metadata":{"environment":"production"}}'

# 获取
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 列出（含归档）
curl "$AGENTSTUDIO_URL/vaults?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 归档
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 删除
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

分页遍历：首次不传 `page`，随后将上一次响应的 `next_page` 作为 `page` 传入，直到返回 `null`。

## 限制与注意事项

- `display_name` 长度限制 1–255 字符；`limit` 上限 100，超出会返回 `400 InvalidParameter`。
- 列表默认过滤已归档 Vault，排查"Vault 消失"问题时先确认 `include_archived=true`。
- 归档为软归档：归档后默认不出现在列表中，但**已绑定会话仍可继续使用其 Credential**（见 [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md)）。因此归档不能当作立即吊销凭据的手段。
- 删除不可恢复，调用前应确认无会话依赖；删除成功以 `type = vault_deleted` 判定，而非 HTTP 204 空响应。
- 所有接口共用错误码：`400 InvalidParameter`（参数缺失或非法）、`401 InvalidApiKey`（API Key 无效）。文档未列出 404/409 等状态码，客户端应对非 2xx 做通用兜底处理。

> **注意**：[删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) 描述为"软删除"但同时声明"操作不可恢复"，与归档的可逆软状态语义不同；文档也未说明删除后已绑定会话的行为。生产环境建议先归档观察，再执行删除。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)



# managed agents api vault api

Vault（密钥库）API 是 Managed Agents API 的一部分，提供保险箱容器的创建、查询、更新、归档与删除能力。Vault 作为 Credential 的容器，用于集中存储和管理密钥，便于在多个会话间复用凭证。本文汇总各端点的路径、参数与响应结构，供开发者快速接入。

## 功能概览

根据 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)，密钥库支持以下六类操作：

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults` | 新建 Vault |
| 获取 | `GET /vaults/{vault_id}` | 按 ID 查询单个 Vault |
| 列出 | `GET /vaults` | 分页列出工作空间下的 Vault，默认不含已归档项 |
| 更新 | `POST /vaults/{vault_id}` | 补丁语义更新名称或元数据 |
| 归档 | `POST /vaults/{vault_id}/archive` | 软归档，已绑定会话不受影响 |
| 删除 | `DELETE /vaults/{vault_id}` | 硬删除，不可恢复，内部全部 Credential 一并删除 |

所有接口的前提均为已完成 Endpoint 与鉴权配置（参见 API 总览与认证）。请求统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 头，基址为 `$AGENTSTUDIO_URL`。

## 关键参数

### 创建 Vault

参考 [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md)：

- `display_name`（string，必填）：可读名称，1–255 字符。
- `metadata`（object，可选）：业务自定义键值对。

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱",
    "metadata": { "environment": "production" }
  }'
```

### 列出 Vault

参考 [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md)，查询参数：

- `include_archived`（boolean，可选）：是否包含已归档项，默认 `false`。
- `limit`（integer，可选）：每页数量，默认 20，最大 100。
- `page`（string，可选）：分页游标，取自上一页响应的 `next_page`。

响应含 `data`（Vault 对象数组）与 `next_page`（下一页游标，无更多数据时为 `null`）。翻页时把上一次返回的 `next_page` 作为 `page` 传入即可。

### 更新 Vault

参考 [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md)，采用补丁语义，`display_name` 与 `metadata` 至少提供一个：

- `display_name`（string，可选）：新名称，1–255 字符。
- `metadata`（object，可选）：键设为字符串则追加或覆盖；设为 `null` 则删除该键。

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱（已更名）",
    "metadata": { "environment": "production", "deprecated_key": null }
  }'
```

上例中 `deprecated_key` 被置为 `null`，因此从 metadata 中移除。

### 获取 / 归档 / 删除

- 获取：`GET /vaults/{vault_id}`，路径参数 `vault_id`（格式 `vlt_xxx`）。
- 归档：`POST /vaults/{vault_id}/archive`，成功后 `archived_at` 填入归档时间。
- 删除：`DELETE /vaults/{vault_id}`，响应仅含 `id` 与 `type`（固定为 `vault_deleted`）。

## 响应结构

除删除外，各接口返回统一的 Vault 对象：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Vault ID，格式 `vlt_xxx` |
| `type` | string | 固定为 `vault` |
| `display_name` | string | 可读名称 |
| `metadata` | object | 业务自定义键值对 |
| `archived_at` | string \| null | 归档时间，未归档为 `null` |
| `created_at` | string | 创建时间，ISO 8601 |
| `updated_at` | string | 最近更新时间，ISO 8601 |

删除接口的响应为 `{ "id": "vlt_xxx", "type": "vault_deleted" }`。

## 归档与删除的区别

- **归档**是软操作：`archived_at` 被填入时间后，默认不出现在列表中（除非传 `include_archived=true`），但已绑定会话仍可使用其 Credential。
- **删除**是硬删除：不可恢复，密钥库内全部 Credential 一并删除。

> **注意**：[删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) 正文将其描述为"软删除指定 Vault，操作不可恢复"，而 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) 概述明确删除为"硬删除，不可恢复，密钥库内的全部 Credential 一并删除"。二者措辞矛盾，应以概述中的硬删除语义为准：删除会级联清除全部 Credential 且无法恢复，请勿与可逆的归档混淆。

## 错误码

各接口共用以下错误码：

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 必填参数缺失或非法 |
| 401 | `InvalidApiKey` | API-key 无效 |

## 使用建议

- 需要临时下线但保留凭证可用性时用归档，确认彻底废弃时再用删除。
- 更新 metadata 时注意补丁语义：不传的键保持不变，传 `null` 才会删除。
- 列表遍历务必依据 `next_page` 判断是否还有数据，避免漏读；如需审计已归档项，显式设置 `include_archived=true`。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)



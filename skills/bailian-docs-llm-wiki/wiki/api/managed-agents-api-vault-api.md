# managed agents api vault api

Vault（密钥库）API 是百炼 Managed Agents API 的一部分，提供保险箱容器的创建、查询、更新、归档与删除能力。Vault 用于集中存储和管理 Credential（凭据），供 Agent 会话在运行时引用。所有接口基于 REST 风格，使用 DashScope API Key 进行 Bearer Token 鉴权。

## 功能概览

[Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) 提供以下六个操作：

| 操作 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| 创建 Vault | `POST` | `/vaults` | 新建密钥库容器 |
| 获取 Vault | `GET` | `/vaults/{vault_id}` | 按 ID 查询单个 Vault |
| 列出 Vault | `GET` | `/vaults` | 分页列出工作空间下的 Vault |
| 更新 Vault | `POST` | `/vaults/{vault_id}` | 补丁语义更新名称或元数据 |
| 归档 Vault | `POST` | `/vaults/{vault_id}/archive` | 软归档，已绑定会话仍可使用其 Credential |
| 删除 Vault | `DELETE` | `/vaults/{vault_id}` | 软删除，不可恢复 |

> **注意**：更新 Vault 使用的是 `POST` 而非 `PATCH`，但请求体遵循补丁语义（metadata 中键设为字符串则追加/覆盖，设为 `null` 则删除该键）。请勿与常规 RESTful PATCH 混淆。

## 前提条件

调用任何 Vault API 前，需完成 Endpoint 与鉴权配置。请求头统一携带：

```
Authorization: Bearer $DASHSCOPE_API_KEY
```

其中 `$AGENTSTUDIO_URL` 为 Managed Agents API 的基础地址，具体值参见 API 总览与认证文档。

## 核心数据结构

所有非删除操作的响应均返回统一的 Vault 对象：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Vault ID，格式 `vlt_xxx` |
| `type` | string | 固定为 `vault`（删除响应为 `vault_deleted`） |
| `display_name` | string | 可读名称，1–255 字符 |
| `metadata` | object | 业务自定义键值对 |
| `archived_at` | string \| null | 归档时间（ISO 8601），未归档时为 `null` |
| `created_at` | string | 创建时间（ISO 8601） |
| `updated_at` | string | 最近更新时间（ISO 8601） |

## 关键参数与使用方式

### 创建 Vault

[创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) 时，`display_name` 为必填项（1–255 字符），`metadata` 可选。

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱",
    "metadata": { "environment": "production" }
  }'
```

### 列出 Vault（分页）

[列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) 支持以下查询参数：

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `include_archived` | boolean | `false` | 是否包含已归档 Vault |
| `limit` | integer | `20` | 每页数量，最大 100 |
| `page` | string | — | 分页游标，取自上一页响应的 `next_page` |

响应中 `next_page` 为 `null` 时表示无更多数据。

```bash
curl "$AGENTSTUDIO_URL/vaults?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 更新 Vault（补丁语义）

[更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) 要求 `display_name` 和 `metadata` 至少提供一个。metadata 采用补丁语义：

- 键值为字符串 → 追加或覆盖该键
- 键值为 `null` → 删除该键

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

- **归档**（[归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md)）：软归档后 Vault 默认不出现在列表中，但已绑定的会话仍可继续使用其中的 Credential。响应中 `archived_at` 会被填入归档时间。
- **删除**（[删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md)）：软删除且**不可恢复**。响应仅返回 `id` 和 `type: "vault_deleted"`，不再包含完整 Vault 对象。

> **注意**：归档是可逆的软状态变更（可通过 `include_archived=true` 重新查到），而删除是不可恢复的操作。生产环境中建议优先使用归档而非直接删除。

## 错误码

所有 Vault API 共享以下错误码：

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 必填参数缺失或参数值无效 |
| 401 | `InvalidApiKey` | API Key 无效或未提供 |

## 限制与注意事项

- `display_name` 长度限制为 1–255 字符。
- 列表接口单页最大返回 100 条，超出需通过游标分页。
- `metadata` 为自由键值对，更新时务必理解补丁语义，避免误删键。
- 删除操作不可恢复，调用前请确认 Vault 不再被任何活跃会话依赖。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)



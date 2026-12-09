# managed agents api vault api

Vault（密钥库）API 是百炼 Managed Agents API 的一部分，提供保险箱容器的创建、查询、更新、归档与删除能力。Vault 用于集中存储和管理 Credential，供 Agent 会话在运行时引用。所有接口基于 RESTful 风格，使用 DashScope API Key 进行 Bearer Token 鉴权。

## 功能概览

Vault API 共提供 6 个操作，详见 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)：

| 操作 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 创建 | `POST` | `/vaults` | 新建一个 Vault |
| 获取 | `GET` | `/vaults/{vault_id}` | 按 ID 查询单个 Vault |
| 列出 | `GET` | `/vaults` | 分页列出工作空间下的 Vault |
| 更新 | `POST` | `/vaults/{vault_id}` | 补丁语义更新名称或元数据 |
| 归档 | `POST` | `/vaults/{vault_id}/archive` | 软归档，列表默认隐藏 |
| 删除 | `DELETE` | `/vaults/{vault_id}` | 软删除，不可恢复 |

## 前提条件

调用前需完成 Endpoint 与鉴权配置。请求头统一携带：

```
Authorization: Bearer $DASHSCOPE_API_KEY
Content-Type: application/json   # POST 请求需要
```

基础地址通过环境变量 `$AGENTSTUDIO_URL` 指定。

## 核心数据结构

每个 Vault 对象包含以下字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | Vault ID，格式 `vlt_xxx` |
| `type` | string | 固定为 `vault`（删除响应中为 `vault_deleted`） |
| `display_name` | string | 可读名称，1–255 字符 |
| `metadata` | object | 业务自定义键值对 |
| `archived_at` | string \| null | 归档时间（ISO 8601），未归档时为 `null` |
| `created_at` | string | 创建时间，ISO 8601 |
| `updated_at` | string | 最近更新时间，ISO 8601 |

## 关键参数与使用方式

### 创建 Vault

参考 [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md)。

- **必填**：`display_name`（string，1–255 字符）
- **可选**：`metadata`（object，自定义键值对）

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

参考 [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md)。

| 查询参数 | 类型 | 默认值 | 说明 |
|----------|------|--------|------|
| `include_archived` | boolean | `false` | 是否包含已归档项 |
| `limit` | integer | 20 | 每页数量，最大 100 |
| `page` | string | — | 分页游标，取自上一页响应的 `next_page` |

响应结构为 `{ "data": [...], "next_page": "..." | null }`。当 `next_page` 为 `null` 时表示无更多数据。

### 更新 Vault（补丁语义）

参考 [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md)。

- `display_name` 和 `metadata` **至少提供一个**。
- `metadata` 采用补丁语义：键值为字符串则追加/覆盖，设为 `null` 则删除该键。

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "新名称",
    "metadata": { "new_key": "value", "old_key": null }
  }'
```

> **注意**：更新接口使用 `POST` 而非 `PATCH`，但实际行为是补丁语义（partial update），不会整体替换 metadata。开发者需注意这一设计差异。

### 归档与删除

- **归档**（[归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md)）：`POST /vaults/{vault_id}/archive`，软归档后列表默认不返回该项，但已绑定会话仍可使用其 Credential。
- **删除**（[删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md)）：`DELETE /vaults/{vault_id}`，软删除且**不可恢复**。响应仅返回 `{ "id": "vlt_xxx", "type": "vault_deleted" }`。

> **注意**：归档是可逆的软隐藏操作（可通过 `include_archived=true` 查看），而删除是不可恢复的操作。请在确认不再需要 Vault 及其关联 Credential 后再执行删除。

## 错误码

所有接口共享以下错误码：

| HTTP 状态码 | 错误码 | 说明 |
|-------------|--------|------|
| 400 | `InvalidParameter` | 必填参数缺失或格式无效 |
| 401 | `InvalidApiKey` | API Key 无效或未提供 |

## 限制与注意事项

1. **命名长度**：`display_name` 限制 1–255 字符。
2. **分页上限**：`limit` 最大 100，超出将返回 `InvalidParameter`。
3. **ID 格式**：Vault ID 统一为 `vlt_` 前缀，路径参数中需完整传入。
4. **归档后的可见性**：归档 Vault 默认从列表隐藏，需显式设置 `include_archived=true` 才能检索到。
5. **删除不可逆**：删除操作无法撤销，建议优先使用归档代替删除。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)



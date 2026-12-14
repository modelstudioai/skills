# managed agents api vault api

密钥库（Vault）API 用于集中存储和管理 Credential，支持保险箱容器的全生命周期操作。开发者可通过该 API 创建、查询、更新、归档及删除 Vault，实现敏感信息的安全隔离与高效管理。所有接口均基于 RESTful 风格设计，需配合 Endpoint 与鉴权配置使用。

## 核心功能与接口概览

Vault API 提供以下标准操作，详细参数定义请参考 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)：

| 操作 | HTTP 方法 | 路径 | 说明 |
| :--- | :--- | :--- | :--- |
| 创建 | `POST` | `/vaults` | 新建一个 Vault 容器 |
| 获取 | `GET` | `/vaults/{vault_id}` | 根据 ID 获取单个 Vault 详情 |
| 列出 | `GET` | `/vaults` | 分页列出工作空间下的 Vault |
| 更新 | `POST` | `/vaults/{vault_id}` | 补丁语义更新名称或元数据 |
| 归档 | `POST` | `/vaults/{vault_id}/archive` | 软归档，默认不出现在列表中 |
| 删除 | `DELETE` | `/vaults/{vault_id}` | 软删除，操作不可恢复 |

> **注意**：更新 Vault 使用的是 `POST` 方法而非标准的 `PUT` 或 `PATCH`，请开发者在集成时特别注意请求方法的匹配。

## 关键参数说明

### 通用字段
所有 Vault 对象包含以下基础字段：
-   `id`: Vault 唯一标识，格式为 `vlt_xxx`。
-   `type`: 固定值 `vault`（删除响应中为 `vault_deleted`）。
-   `display_name`: 可读名称，1-255 字符。
-   `metadata`: 业务自定义键值对，用于标记环境、用途等。
-   `archived_at`: 归档时间（ISO 8601），未归档时为 `null`。
-   `created_at` / `updated_at`: 创建与最近更新时间。

### 列表查询参数
调用 [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) 时，支持以下查询参数：
-   `include_archived` (boolean): 是否包含已归档项，默认 `false`。
-   `limit` (integer): 每页数量，默认 20，最大 100。
-   `page` (string): 分页游标，取自上一页响应的 `next_page` 字段。

### 更新逻辑细节
执行 [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) 时，`display_name` 和 `metadata` 至少提供一个。`metadata` 采用补丁语义：
-   设为字符串：追加或覆盖对应键。
-   设为 `null`：删除该键。

## 使用方式示例

### 创建 Vault
```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱",
    "metadata": {
      "environment": "production"
    }
  }'
```

### 归档 Vault
归档后，已绑定会话仍可使用其 Credential，但新列表查询默认不返回该项。参考 [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md)。
```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 删除 Vault
删除为软删除且不可恢复，响应体仅包含 ID 和类型标识。
```bash
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

## 限制与注意事项

1.  **鉴权前提**：所有接口调用前必须完成 Endpoint 配置及 API Key 鉴权，否则将返回 `401 InvalidApiKey`。
2.  **错误处理**：常见错误码包括 `400 InvalidParameter`（参数缺失或非法）和 `401 InvalidApiKey`。建议在生产环境中对非 2xx 状态码进行统一捕获与日志记录。
3.  **归档与删除的区别**：
    -   **归档**：软隐藏，历史会话凭证依然有效，适合临时停用或迁移场景。
    -   **删除**：软删除，操作不可逆，适合彻底废弃不再使用的密钥库。
4.  **分页机制**：列表接口采用游标分页（Cursor-based Pagination），通过 `next_page` 字段判断是否有后续数据，若为 `null` 则代表遍历结束。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)



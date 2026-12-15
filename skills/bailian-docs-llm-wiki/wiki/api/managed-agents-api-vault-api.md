# managed agents api vault api

密钥库（Vault）API 用于集中存储和管理 Credential，支持保险箱容器的全生命周期管理。开发者可通过该 API 执行 Vault 的创建、查询、更新、归档及删除操作，实现敏感信息的隔离与安全管控。所有接口均基于 RESTful 风格设计，需配合有效的 Endpoint 与鉴权配置使用。

## 核心功能与接口概览

Vault API 提供以下标准操作，详细参数定义请参考 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)：

*   **创建 Vault**：初始化一个新的密钥容器。
*   **获取 Vault**：根据 ID 检索单个 Vault 详情。
*   **列出 Vault**：分页查询工作空间下的 Vault 列表。
*   **更新 Vault**：修改 Vault 的名称或元数据。
*   **归档 Vault**：软归档指定 Vault，使其默认不出现在列表中。
*   **删除 Vault**：软删除指定 Vault，操作不可恢复。

## 关键参数说明

### 通用响应字段
所有涉及 Vault 对象的操作（创建、获取、列出、更新、归档）返回的 JSON 结构包含以下核心字段：

| 字段名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `id` | string | Vault 唯一标识符，格式为 `vlt_xxx` |
| `type` | string | 固定值 `vault`（删除操作除外，见下文） |
| `display_name` | string | Vault 的可读名称，1-255 字符 |
| `metadata` | object | 业务自定义键值对，用于标记环境、用途等 |
| `archived_at` | string \| null | 归档时间（ISO 8601），未归档时为 `null` |
| `created_at` | string | 创建时间（ISO 8601） |
| `updated_at` | string | 最近更新时间（ISO 8601） |

### 特定操作参数

#### 创建 Vault (`POST /vaults`)
*   **必填项**：`display_name` (string)。
*   **可选项**：`metadata` (object)。
*   参考文档：[创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md)

#### 列出 Vault (`GET /vaults`)
支持通过查询参数控制返回结果：
*   `include_archived` (boolean, 可选)：是否包含已归档的 Vault，默认为 `false`。
*   `limit` (integer, 可选)：每页返回数量，默认 20，最大 100。
*   `page` (string, 可选)：分页游标，取自上一页响应的 `next_page` 值。
*   参考文档：[列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md)

#### 更新 Vault (`POST /vaults/{vault_id}`)
采用补丁语义（Patch Semantics）：
*   `display_name` (string, 可选)：新的可读名称。
*   `metadata` (object, 可选)：
    *   若键设为字符串，则追加或覆盖该键值。
    *   若键设为 `null`，则删除该键。
*   **注意**：`display_name` 和 `metadata` 至少需要提供一个。
*   参考文档：[更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md)

## 使用方式示例

以下示例展示如何使用 cURL 调用 API。请确保环境变量 `$AGENTSTUDIO_URL` 和 `$DASHSCOPE_API_KEY` 已正确配置。

### 1. 创建 Vault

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

### 2. 归档 Vault

归档后，Vault 默认不会出现在 `GET /vaults` 的列表中（除非设置 `include_archived=true`），但已绑定会话仍可使用其 Credential。

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 3. 删除 Vault

删除操作为软删除，且**不可恢复**。响应中的 `type` 字段将变为 `vault_deleted`，与其他操作的 `vault` 不同。

```bash
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

> **注意**：在 [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) 中，成功响应的 `type` 字段值为 `vault_deleted`，而在其他 CRUD 操作中通常为 `vault`。请在解析响应时注意区分此差异。

## 限制与注意事项

1.  **鉴权要求**：所有请求必须携带有效的 Bearer Token (`Authorization: Bearer $DASHSCOPE_API_KEY`)。无效 Key 将返回 `401 InvalidApiKey`。
2.  **参数校验**：缺失必填参数或参数格式错误将返回 `400 InvalidParameter`。
3.  **归档行为**：归档是软状态变更，旨在隐藏列表视图但不立即销毁数据；删除则是最终态操作，虽为软删除但业务上视为不可逆。
4.  **Metadata 更新逻辑**：更新 Vault 时，`metadata` 遵循补丁语义。如需清空某个键，必须显式将其值设为 `null`，直接省略该键不会导致删除。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)



# openai compatible agents api openai compatible agents api vault

Vault 是百炼 OpenAI Compatible Agents API 中用于托管凭据（Credential）的容器资源，支持创建、获取、列出、更新、删除和归档等完整生命周期管理。Credential 目前仅支持 `environment_variable` 类型，可将密钥以环境变量形式注入 Agent 运行环境，并通过域名白名单控制出网范围。所有接口均通过 `Authorization: Bearer $DASHSCOPE_API_KEY` 认证，路径相对于 Base URL。

## 资源模型与功能概览

- **Vault**：Credential 的容器，包含 `id`、`name`、`metadata`、`created_at` 字段，对象类型固定为 `vault`。详见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md)。
- **Credential**：挂载在 Vault 下的凭据，对象类型为 `vault.credential`，包含 `auth`（认证配置）和 `networking`（目标域名配置）。详见 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。

### 接口一览

| 操作 | 方法与路径 | 成功状态码 |
| --- | --- | --- |
| 创建 Vault | `POST /vaults` | 201 |
| 获取 Vault | `GET /vaults/{vault_id}` | 200 |
| 列出 Vault | `GET /vaults` | 200 |
| 更新 Vault | `POST /vaults/{vault_id}` | 200 |
| 删除 Vault | `DELETE /vaults/{vault_id}` | 200 |
| 归档 Vault | `POST /vaults/{vault_id}/archive` | 200 |
| 创建 Credential | `POST /vaults/{vault_id}/credentials` | 201 |
| 获取 Credential | `GET /vaults/{vault_id}/credentials/{credential_id}` | 200 |
| 列出 Credential | `GET /vaults/{vault_id}/credentials` | 200 |
| 更新 Credential | `POST /vaults/{vault_id}/credentials/{credential_id}` | 200 |
| 删除 Credential | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 200 |
| 归档 Credential | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 200 |

> **注意**：更新操作使用 `POST` 而非 `PATCH`/`PUT`；归档接口（`/archive`）是百炼扩展，非 OpenAI 标准接口，且**没有恢复接口**。

## Vault 关键参数

### 创建与更新

根据 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md)：

- `name`（可选）：显示名称，去除首尾空白后 1–256 字节。省略时响应返回 `null`；显式传 `null` 返回 `400`。创建空对象 `{}` 生成匿名 Vault，不会自动生成名称。
- `metadata`（可选）：字符串键值对，最多 16 项；key 1–64 字符，value 最多 512 字符。省略或传 `null` 时响应为 `{}`。

[更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) 的语义差异：

- `name`：省略保持原值，传 `null` 清除名称。
- `metadata`：**整体替换，不合并**，未出现在新对象中的旧 key 会被删除；`{}` 清空；传 `null` 返回 `400`（与创建时不同）。
- 未知字段（如 `status`）返回 `400 unknown_parameter`。

### 列表查询参数

[列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) 与列出 Credential 共用相同的分页规则：

- `limit`：默认 20，范围 1–100；空字符串、0、负数、非数字或超范围返回 `400`。
- `order`：`asc` / `desc`，默认 `desc`。
- `after`：上一页返回的 `last_id`，从该项之后开始（不含该项）。**不支持 `before` 参数**。
- `metadata[key]`：按元数据精确匹配，多个条件之间为 AND。
- `status`：`active` / `archived`，默认两者都包含；支持重复传入 `status[]` 合并为筛选集合。

响应为列表信封：`object: "list"`、`data`、`first_id`、`last_id`、`has_more`。空页时 `data: []`，两个 ID 为 `null`，`has_more: false`。

## Credential 关键参数

### 创建

根据 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)，请求体结构如下：

```json
{
  "name": "crm-token",
  "metadata": {"team": "support"},
  "auth": {
    "type": "environment_variable",
    "secret_name": "CRM_TOKEN",
    "secret_value": "sk-xxxxxxxx",
    "networking": {
      "type": "limited",
      "allowed_hosts": ["api.example.com"]
    }
  }
}
```

字段约束：

- `name`（必填）：显示名称，**不是环境变量名**，1–256 字节。
- `auth.type`（必填）：固定为 `environment_variable`，目前唯一支持的类型。
- `auth.secret_name`（必填）：注入的环境变量名，必须以字母开头，只能包含字母、数字和下划线，不能以保留前缀开头。
- `auth.secret_value`（必填）：1–1048576 字符，不能包含换行或 NUL。**只写不回传**，任何响应都不返回该值。
- `auth.networking.type`（必填）：`limited` 或 `unrestricted`。
- `auth.networking.allowed_hosts`（`limited` 时必填）：1–16 个精确域名或 IPv4；不支持协议、端口、路径、IPv6 和 `*.example.com` 等通配符；特殊值 `*` 表示对全部目标主机生效。域名至少两个标签，每标签 ≤63 字符，总长 ≤253 字符，转小写后不能重复。
- `auth.injection_location` 不是公开输入，传入返回 `400`。

### 更新（密钥轮换）

[更新 Credential](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault/openai-compatible-agents-api-vault/openai-compatible-agents-api-credential-update.md) 仅支持修改 `metadata` 和轮换 `auth.secret_value`：

- `metadata` 和 `auth` 至少传一项，同时省略或传 `{}` 返回 `400`。
- 轮换时 `auth.type` 和 `auth.secret_value` 条件必填，新值不能为空或纯空白。
- **不支持修改 `name`、`secret_name` 或 `networking`**，传入这些字段返回 `400 unknown_parameter`。如需变更网络配置，需删除后重建。
- 轮换保留原环境变量名和网络配置。

## 使用方式

以 curl 为例的典型流程：

```bash
# 1. 创建 Vault
curl -sS -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "production-secrets", "metadata": {"team": "support"}}'

# 2. 在 Vault 中创建 Credential（见上文请求体）
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{...}'

# 3. 分页列出活跃 Credential
curl -sS "$BASE_URL/vaults/vlt_xxx/credentials?limit=20&order=desc&status=active" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 4. 轮换密钥
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"auth": {"type": "environment_variable", "secret_value": "sk-new-value"}}'
```

Python 可使用 `requests` 库，将 API Key 放入 `Authorization` 头，JSON 体通过 `json=` 参数传入，各原始文档均附有对应示例。

## 限制和注意事项

### 安全与网络配置

- `unrestricted` 凭据不单独指定目标域名列表；挂载到 Agents API 环境时，环境必须配置 `network.access="restricted"` 并提供非空、合法的 `allowed_domains`。
- `limited` 且 `allowed_hosts` 包含 `*` 时，凭据对全部出网请求生效。出于安全考虑，建议在创建 Environment 时将 `network.access` 设为 `restricted` 并配置非空 `allowed_domains`。
- 所有 Credential 响应均不返回 `secret_value`、密钥标识或 `injection_location`。

### 归档与删除语义

- 归档 Vault 会**级联归档**其下全部 Credential；删除 Vault 会**级联删除**其下全部 Credential，且不可恢复。删除 Credential 不影响所属 Vault。
- 已归档资源仍可获取；默认列表同时包含 `active` 和 `archived`。归档响应仍是原对象结构，**不返回 `archived_at` 或 `status` 字段**，需通过列表的 `status` 筛选区分。
- 归档没有恢复接口，操作前请确认。
- 删除成功返回删除信封（`object: "vault.deleted"` / `"vault.credential.deleted"`，`deleted: true`），删除后再次获取或删除返回 `404`。

### 分页与归属校验

- Credential 列表只返回路径 Vault 下的资源，`after` 游标必须属于同一个 Vault，跨父 Vault 的游标返回 `404`。
- 所有 ID（`vlt_xxx`、`vcrd_xxx`）按不透明字符串使用，不要解析其结构。

### 错误处理

常见错误码：`400 invalid_request_error`（参数不合法/未知字段）、`401 authentication_error / invalid_api_key`、`404 not_found_error`（资源不存在、已删除或不属于当前工作空间）、`409 conflict_error`（稍后重试）、`500 server_error`（稍后重试，持续失败时提交工单并提供 `x-request-id`）。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [获取 Vault](../../raw/_short/openai-compatible-agents-api-vault-get-fc43faaeefc2eea3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-get)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)
- [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-update)
- [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-list)
- [删除 Vault](../../raw/_short/openai-compatible-agents-api-vault-delete-560cc03a325bb408.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-delete)
- [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-archive)
- [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential)
- [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-create)
- [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-list)
- [获取 Credential](../../raw/_short/openai-compatible-agents-api-credential-get-4b3b5c2d45677ac0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-get)
- [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-update)
- [删除 Credential](../../raw/_short/openai-compatible-agents-api-credential-delete-39ac383f4dba13a6.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete)
- [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-archive)



# openai compatible agents api openai compatible agents api vault

Vault 是百炼 OpenAI 兼容 Agents API 中用于管理密钥的容器资源，其下挂载 Credential（凭据），以环境变量形式注入到 Agent 运行环境。本页汇总 Vault 与 Credential 的全部接口、关键参数约束和使用注意事项，便于开发者快速集成密钥管理能力。所有接口均通过 `Authorization: Bearer $DASHSCOPE_API_KEY` 认证，路径相对 Base URL。

## 资源模型与功能概览

- **Vault**：Credential 的容器，支持创建、获取、列出、更新、删除、归档六类操作，详见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md)。
- **Credential**：Vault 内的凭据，仅支持 `environment_variable` 类型，支持创建、获取、列出、更新（轮换密钥）、删除、归档，详见 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。
- 归档接口为百炼扩展（非 OpenAI 标准），**没有恢复接口**。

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

> **注意**：更新操作使用 `POST` 而非 `PATCH`/`PUT`，与部分 REST 惯例不同，请勿按常规习惯发送 PATCH 请求。

## Vault 关键参数

### 创建与更新

参考 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) 与 [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md)：

- `name`（可选）：显示名称，去除首尾空白后 1–256 字节。创建时省略返回 `null`；显式传 `null` 在创建时返回 `400`，但在更新时表示清除名称。
- `metadata`（可选）：字符串键值对，最多 16 项，key 1–64 字符，value 最多 512 字符。**整体替换不合并**，未出现在新对象中的旧 key 会被删除；`{}` 清空；更新时传 `null` 返回 `400`。
- 创建空对象 `{}` 生成匿名 Vault（`name` 为 `null`，不会自动生成名称）。
- 未知字段一律返回 `400 unknown_parameter`（如更新时传 `status`）。

### 列表查询参数

参考 [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md)：

- `limit`：默认 20，范围 1–100；空字符串、0、负数、非数字或超范围返回 `400`。
- `order`：`asc` / `desc`，默认 `desc`。
- `after`：游标分页，取上一页响应的 `last_id`，不包含该项。**不支持 `before` 参数**。
- `metadata[key]`：精确匹配过滤，多条件之间为 AND。
- `status`：`active` / `archived`，默认两者都包含；支持重复传入 `status[]` 合并为筛选集合。

列表响应为信封结构：`object: "list"`、`data`、`first_id`、`last_id`、`has_more`。空页时 `data: []`，两个 ID 为 `null`，`has_more: false`。

### Vault 对象字段

`id`（`vlt_` 前缀）、`object: "vault"`、`created_at`（Unix 秒）、`name`（string/null）、`metadata`（未设置时为 `{}`）。

## Credential 关键参数

### 创建

参考 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)：

- `name`（必填）：显示名称，**不是环境变量名**，1–256 字节。
- `auth`（必填）：
  - `type`：固定 `environment_variable`。
  - `secret_name`：注入的环境变量名，必须以字母开头，只含字母、数字、下划线，不能以保留前缀开头。
  - `secret_value`：1–1048576 字符，不能含换行或 NUL，**只写不回传**。
  - `networking.type`：`limited` 或 `unrestricted`。
  - `networking.allowed_hosts`（`limited` 时必填）：1–16 个精确域名或 IPv4；不支持协议、端口、路径、IPv6 和 `*.example.com` 通配符；特殊值 `*` 表示对全部目标主机生效；域名至少两个标签，每标签 ≤63 字符，总长 ≤253 字符，转小写后不能重复。
- `auth.injection_location` 不是公开输入，传入返回 `400`。

安全建议：使用 `unrestricted` 或 `allowed_hosts` 含 `*` 的凭据时，挂载的 Environment 应配置 `network.access="restricted"` 并提供非空合法的 `allowed_domains`。

### 更新（密钥轮换）

参考 [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md)：

- 仅支持修改 `metadata` 和轮换 `auth.secret_value`，两者至少传一项；同时省略或传 `{}` 返回 `400`。
- **不支持修改 `name`、`secret_name`、`networking`**，传入返回 `400 unknown_parameter`。如需变更这些字段，只能删除后重建。
- 轮换保留原环境变量名和网络配置；`metadata` 同样整体替换。

### Credential 对象字段

`id`（`vcrd_` 前缀）、`object: "vault.credential"`、`vault_id`、`name`、`created_at`、`updated_at`、`metadata`、`auth`（含 `type`、`secret_name`、`networking`；`allowed_hosts` 仅 `limited` 时返回）。所有读取接口均**不返回 `secret_value`、密钥标识或 `injection_location`**。

Credential 列表参数与 Vault 列表一致，但 `after` 游标必须属于路径中的同一个 Vault，跨 Vault 游标返回 `404`。

## 使用示例

```bash
# 1. 创建 Vault
curl -sS -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "production-secrets", "metadata": {"team": "support"}}'

# 2. 在 Vault 中创建 Credential
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "crm-token",
    "auth": {
      "type": "environment_variable",
      "secret_name": "CRM_TOKEN",
      "secret_value": "sk-xxxx",
      "networking": {"type": "limited", "allowed_hosts": ["api.example.com"]}
    }
  }'

# 3. 轮换密钥
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"auth": {"type": "environment_variable", "secret_value": "sk-new"}}'
```

Python 侧可直接用 `requests` 携带同样的 Header 与 JSON 体调用，各原始文档均附完整示例。

## 生命周期：归档与删除

- **归档 Vault**（[归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md)）会**级联归档其下全部 Credential**；归档 Credential 也可单独执行（[归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md)）。归档接口无请求体。
- 归档后资源仍可 GET，默认列表同时包含 `active` 和 `archived`；**没有恢复接口**。
- **删除 Vault** 会删除其下全部 Credential；删除 Credential 不影响所属 Vault。删除均不可恢复，之后再次获取或删除返回 `404`。
- 删除响应为信封：`{"id": "...", "object": "vault.deleted" | "vault.credential.deleted", "deleted": true}`。

> **注意**：归档接口的响应仍是普通 Vault/Credential 结构，**不返回 `archived_at` 或 `status` 字段**，无法从单个对象响应直接判断归档状态；需通过列表接口的 `status` 筛选来区分。

## 限制与注意事项

1. **密钥只写**：`secret_value` 仅在创建/轮换时写入，任何读取接口都不回传，请自行妥善保存。
2. **元数据整体替换**：Vault 和 Credential 的 `metadata` 更新均为覆盖语义，追加 key 需先读旧值再合并提交。
3. **不可变字段**：Credential 的 `name`、`secret_name`、`networking` 创建后不可改。
4. **工作空间隔离**：所有 ID 按不透明字符串使用，资源不存在、已删除或不属于当前工作空间统一返回 `404 not_found_error`。
5. **错误处理**：常见错误码为 `400`（参数问题）、`401`（API Key 无效）、`404`（资源不存在）、`409`（冲突，稍后重试）、`500`（服务端错误，稍后重试）。持续失败时提交工单并附响应头 `x-request-id`。
6. **网络白名单格式严格**：`allowed_hosts` 不接受带协议/端口/路径的 URL、IPv6 和子域通配符，集成时需在客户端做预校验以减少 `400`。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)
- [获取 Vault](../../raw/_short/openai-compatible-agents-api-vault-get-fc43faaeefc2eea3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-get)
- [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-list)
- [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-update)
- [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-archive)
- [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-create)
- [获取 Credential](../../raw/_short/openai-compatible-agents-api-credential-get-4b3b5c2d45677ac0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-get)
- [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-list)
- [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-update)
- [删除 Credential](../../raw/_short/openai-compatible-agents-api-credential-delete-39ac383f4dba13a6.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete)
- [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-archive)
- [删除 Vault](../../raw/_short/openai-compatible-agents-api-vault-delete-560cc03a325bb408.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-delete)
- [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential)



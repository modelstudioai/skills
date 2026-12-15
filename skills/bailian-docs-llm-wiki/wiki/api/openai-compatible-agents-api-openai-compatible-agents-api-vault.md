# openai compatible agents api openai compatible agents api vault

Vault 是百炼平台 OpenAI Compatible Agents API 中用于安全存储和管理 Credential（凭证）的容器。通过 Vault，开发者可以创建、更新、归档或删除包含环境变量密钥的配置，并严格控制这些凭证在网络访问时的作用域。该模块支持完整的 CRUD 操作及分页查询，确保敏感信息在 Agent 运行环境中的安全注入与隔离。

## 核心概念与对象结构

### Vault 对象
Vault 作为顶层容器，主要包含以下字段：
- `id`: Vault 的唯一标识符（如 `vlt_xxx`）。
- `name`: 显示名称，可选，去除首尾空白后长度为 1–256 字节。若省略或传入空对象 `{}`，则生成匿名 Vault，响应中 `name` 为 `null`。
- `metadata`: 字符串键值对元数据，最多 16 项。Key 长度 1–64 字符，Value 最大 512 字符。
- `created_at`: Unix 秒时间戳。
- `object`: 固定值为 `vault`。

### Credential 对象
Credential 存储在 Vault 内部，目前仅支持 `environment_variable` 类型。其核心配置包括：
- `auth.secret_name`: 注入到 Agent 运行环境的环境变量名。必须以字母开头，仅包含字母、数字和下划线，且不能以保留前缀开头。
- `auth.secret_value`: 密钥值。**注意**：此字段仅在创建时写入，任何读取接口（获取、列出、更新响应）均不会返回该值，以确保安全性。
- `networking`: 控制凭证生效的目标域名范围。
    - `type`: `limited`（受限）或 `unrestricted`（无限制）。
    - `allowed_hosts`: 当类型为 `limited` 时必填。支持精确域名或 IPv4，不支持通配符（如 `*.example.com`）、协议、端口或路径。特殊值 `*` 表示允许所有主机。

> **注意**：根据 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) 文档说明，`auth.injection_location` 不是公开输入字段，如果在请求体中包含该字段将导致 `400 unknown_parameter` 错误。此外，对于 `unrestricted` 类型的凭证，虽然不指定具体域名列表，但在挂载到 Agents API 环境时，环境本身必须配置 `network.access="restricted"` 并提供非空的 `allowed_domains`，以实现双重安全校验。

## API 使用方式

所有接口均基于 Base URL，并需在 Header 中携带认证信息：`Authorization: Bearer $DASHSCOPE_API_KEY`。

### 1. Vault 管理

#### 创建 Vault
- **Endpoint**: `POST /vaults`
- **请求体**: 可选传入 `name` 和 `metadata`。
- **示例**:
```bash
curl -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -d '{"name": "production-secrets", "metadata": {"team": "support"}}'
```
参考 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) 了解详细参数约束。

#### 获取与列出 Vault
- **获取**: `GET /vaults/{vault_id}`。已归档的 Vault 仍可获取。
- **列出**: `GET /vaults`。支持分页参数 `limit` (默认 20, 最大 100), `order` (`asc`/`desc`), `after` (游标)。支持按 `status` (`active`/`archived`) 和 `metadata[key]` 进行过滤。

#### 更新 Vault
- **Endpoint**: `POST /vaults/{vault_id}`
- **逻辑**: 使用 POST 方法而非 PUT/PATCH。`metadata` 采用**整体替换**策略，未出现在新对象中的旧 Key 会被删除。传入 `null` 清除名称，传入 `{}` 清空元数据。
- **限制**: 不支持修改 `status` 等未知字段。

#### 删除与归档 Vault
- **删除**: `DELETE /vaults/{vault_id}`。**不可恢复**，且会级联删除其下所有 Credential。
- **归档**: `POST /vaults/{vault_id}/archive`。这是百炼扩展功能，**没有恢复接口**。归档后资源仍可通过 ID 获取，但默认列表中同时包含 active 和 archived 状态，需显式筛选。

### 2. Credential 管理

#### 创建 Credential
- **Endpoint**: `POST /vaults/{vault_id}/credentials`
- **关键要求**:
    - `name`: 必填，显示名称。
    - `auth.type`: 固定为 `environment_variable`。
    - `auth.secret_name`: 必填，环境变量名。
    - `auth.secret_value`: 必填，密钥值（1–1048576 字符，不含换行/NUL）。
    - `networking`: 必填，定义访问权限。
- **示例**:
```json
{
  "name": "crm-token",
  "auth": {
    "type": "environment_variable",
    "secret_name": "CRM_TOKEN",
    "secret_value": "sk-xxxx...",
    "networking": {
      "type": "limited",
      "allowed_hosts": ["api.example.com"]
    }
  }
}
```
详见 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)。

#### 更新 Credential
- **Endpoint**: `POST /vaults/{vault_id}/credentials/{credential_id}`
- **能力**: 仅支持轮换 `secret_value` 和更新 `metadata`。
- **限制**: **不支持**修改 `name`、`secret_name` 或 `networking` 配置。尝试修改这些字段将返回 `400 unknown_parameter`。
- **行为**: 轮换密钥时保留原有的环境变量名和网络配置。

#### 获取、列出、删除与归档 Credential
- **获取/列出**: 类似 Vault，支持分页和元数据过滤。响应中绝不包含 `secret_value`。
- **删除**: `DELETE .../credentials/{credential_id}`。不可恢复，但不影响所属 Vault。
- **归档**: `POST .../credentials/{credential_id}/archive`。百炼扩展，无恢复接口。归档 Vault 会级联归档其下所有 Credential。

## 限制与注意事项

1.  **安全性设计**:
    *   `secret_value` 遵循“只写不回传”原则。任何 GET 或 LIST 操作都不会返回密钥明文。
    *   网络访问控制 (`networking`) 是防止凭证泄露的关键。建议在生产环境中始终使用 `limited` 类型并明确指定 `allowed_hosts`，避免使用 `*` 或 `unrestricted`，除非有严格的网络层隔离措施。

2.  **不可逆操作**:
    *   **删除** Vault 或 Credential 是永久性的，无法恢复。
    *   **归档** 操作也是单向的，目前没有提供“取消归档”或“恢复”的 API 接口。如果需要重新启用，通常建议创建新的资源。

3.  **参数校验严格性**:
    *   `metadata` 在更新操作中是**全量替换**而非合并。如果只想添加一个 Key，必须在请求体中包含所有现有的 Key-Value 对，否则其他 Key 将被删除。
    *   `allowed_hosts` 不支持通配符子域名（如 `*.example.com`），仅支持精确匹配或全局通配符 `*`。

4.  **兼容性提示**:
    *   部分接口（如归档）是百炼平台的扩展功能，可能不完全符合标准 OpenAI API 规范，迁移时需特别注意。
    *   更新操作统一使用 `POST` 方法，而非 RESTful 标准的 `PUT` 或 `PATCH`。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)
- [获取 Vault](../../raw/_short/openai-compatible-agents-api-vault-get-fc43faaeefc2eea3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-get)
- [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-list)
- [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-update)
- [删除 Vault](../../raw/_short/openai-compatible-agents-api-vault-delete-560cc03a325bb408.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-delete)
- [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential)
- [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-create)
- [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-list)
- [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-update)
- [删除 Credential](../../raw/_short/openai-compatible-agents-api-credential-delete-39ac383f4dba13a6.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete)
- [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-archive)
- [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-archive)
- [获取 Credential](../../raw/_short/openai-compatible-agents-api-credential-get-4b3b5c2d45677ac0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-get)



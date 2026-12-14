# openai compatible agents api openai compatible agents api vault

Vault 是百炼平台 OpenAI Compatible Agents API 中用于安全存储和管理 Credential（凭证）的容器。通过 Vault，开发者可以创建、更新、归档或删除包含敏感信息（如环境变量密钥）的凭证，并控制其网络访问权限。该模块支持标准的 CRUD 操作以及百炼特有的归档功能，确保密钥在生命周期内的安全性与可管理性。

## 核心概念与资源结构

### Vault
Vault 作为顶层容器，本身不直接存储密钥值，而是关联多个 Credential。每个 Vault 拥有唯一的 `id`、可选的显示名称 `name` 和元数据 `metadata`。
- **匿名 Vault**：创建时传入空对象 `{}` 可生成匿名 Vault，此时 `name` 为 `null`。
- **状态**：Vault 具有 `active` 和 `archived` 两种状态。归档后的 Vault 仍可获取，但默认列表查询会同时包含这两种状态的资源。

### Credential
Credential 是存储在 Vault 中的具体凭证，目前仅支持 `environment_variable` 类型。它包含环境变量名 (`secret_name`)、密钥值 (`secret_value`) 以及网络访问策略 (`networking`)。
- **安全性**：`secret_value` 仅在创建或更新时写入，任何读取接口（Get/List）均不会返回该字段，也不会返回密钥标识或注入位置。
- **级联操作**：删除或归档 Vault 会级联删除或归档其下所有的 Credential。

## API 端点概览

所有请求均需携带认证头 `Authorization: Bearer $DASHSCOPE_API_KEY`。路径相对于 Base URL。

| 操作 | HTTP 方法 | 路径 | 说明 |
| :--- | :--- | :--- | :--- |
| **Vault 管理** | | | |
| 创建 Vault | POST | `/vaults` | 创建新容器 |
| 获取 Vault | GET | `/vaults/{vault_id}` | 获取单个 Vault 详情 |
| 列出 Vault | GET | `/vaults` | 分页列出工作空间下的 Vault |
| 更新 Vault | POST | `/vaults/{vault_id}` | 更新名称或元数据 |
| 删除 Vault | DELETE | `/vaults/{vault_id}` | 永久删除 Vault 及其下所有 Credential |
| 归档 Vault | POST | `/vaults/{vault_id}/archive` | 标记为归档状态（百炼扩展） |
| **Credential 管理** | | | |
| 创建 Credential | POST | `/vaults/{vault_id}/credentials` | 在指定 Vault 中创建凭证 |
| 获取 Credential | GET | `/vaults/{vault_id}/credentials/{credential_id}` | 获取凭证配置（不含密钥值） |
| 列出 Credential | GET | `/vaults/{vault_id}/credentials` | 分页列出 Vault 下的凭证 |
| 更新 Credential | POST | `/vaults/{vault_id}/credentials/{credential_id}` | 轮换密钥或更新元数据 |
| 删除 Credential | DELETE | `/vaults/{vault_id}/credentials/{credential_id}` | 永久删除单个凭证 |
| 归档 Credential | POST | `/vaults/{vault_id}/credentials/{credential_id}/archive` | 标记凭证为归档状态 |

详细接口定义请参考 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) 和 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。

## 关键参数详解

### Vault 参数
- **name**: 字符串，可选。去除首尾空白后长度需在 1–256 字节之间。显式传入 `null` 会导致 `400` 错误，省略则响应中 `name` 为 `null`。
- **metadata**: 对象，可选。键值对形式，最多 16 项。Key 长度 1–64 字符，Value 最大 512 字符。更新时采用**整体替换**策略，未在新对象中出现的旧 Key 将被删除。

### Credential 参数
创建 Credential 时，`auth` 对象必须包含以下字段：
- **type**: 固定为 `environment_variable`。
- **secret_name**: 注入到环境的环境变量名。必须以字母开头，仅包含字母、数字和下划线，且不能以保留前缀开头。
- **secret_value**: 密钥值。长度 1–1,048,576 字符，不能包含换行符或 NUL 字符。**注意**：此字段只写不回读。
- **networking**: 目标域名配置。
    - **type**: `limited` 或 `unrestricted`。
    - **allowed_hosts**: 当 `type` 为 `limited` 时必填。数组包含 1–16 个精确域名或 IPv4 地址。不支持协议、端口、路径、IPv6 或通配符（如 `*.example.com`）。特殊值 `*` 表示允许所有主机。

> **注意**：关于 `unrestricted` 类型的 Credential，文档指出挂载到 Agents API 环境时，环境必须配置 `network.access="restricted"` 并提供非空的 `allowed_domains`。建议在创建 Environment 时将 `network.access` 设为 `restricted` 以确保安全。

## 使用方式示例

### 1. 创建 Vault 并添加 Credential

首先创建一个名为 `production-secrets` 的 Vault：

```bash
curl -sS -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "production-secrets",
    "metadata": {"team": "support"}
  }'
```

假设返回的 Vault ID 为 `vlt_xxx`，接着在该 Vault 中创建一个受限访问的 Credential：

```bash
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "crm-token",
    "auth": {
      "type": "environment_variable",
      "secret_name": "CRM_TOKEN",
      "secret_value": "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
      "networking": {
        "type": "limited",
        "allowed_hosts": ["api.example.com"]
      }
    }
  }'
```

更多代码示例可参考 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)。

### 2. 轮换密钥 (Update Credential)

更新 Credential 时，**不支持**修改 `name`、`secret_name` 或 `networking` 配置。只能更新 `metadata` 或轮换 `secret_value`。如果传入未知字段（如 `name`），将返回 `400 unknown_parameter` 错误。

```bash
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "metadata": {"rotation": "2026-11"},
    "auth": {
      "type": "environment_variable",
      "secret_value": "sk-new-secret-value-here"
    }
  }'
```

### 3. 列出与筛选

列出 Vault 或 Credential 时，支持通过 `status` 参数筛选 `active` 或 `archived` 状态，默认两者都包含。支持基于 `metadata` 的精确匹配过滤。

```bash
# 列出处于 active 状态的 Vault
curl -sS "$BASE_URL/vaults?limit=20&order=desc&status=active" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

## 限制与注意事项

1.  **不可逆操作**：
    *   **删除**：删除 Vault 或 Credential 后无法恢复，再次获取将返回 `404`。
    *   **归档**：归档操作没有对应的“恢复”接口。虽然归档后的资源仍可通过 Get 接口获取，但在业务逻辑上应视为已停用。

2.  **Metadata 更新行为**：
    *   无论是更新 Vault 还是 Credential，`metadata` 字段的更新均为**整体替换**。如果需要保留部分原有元数据，必须在请求体中完整重新提交这些键值对。

3.  **网络配置约束**：
    *   `allowed_hosts` 不支持通配符子域名（如 `*.example.com`），仅支持精确域名或 IP。若需允许所有主机，请使用特殊值 `*`。
    *   `secret_name` 必须符合环境变量命名规范（字母开头，仅限字母数字下划线）。

4.  **错误处理**：
    *   常见错误包括 `400 invalid_request_error`（参数格式错误）、`401 authentication_error`（API Key 无效）、`404 not_found_error`（资源不存在或跨工作空间访问）以及 `409 conflict_error`（并发冲突，建议重试）。

5.  **百炼扩展特性**：
    *   `POST /vaults/{vault_id}/archive` 和 `POST /vaults/{vault_id}/credentials/{credential_id}/archive` 是百炼平台特有的扩展接口，标准 OpenAI API 可能不包含此功能。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)
- [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-update)
- [删除 Vault](../../raw/_short/openai-compatible-agents-api-vault-delete-560cc03a325bb408.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-delete)
- [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-archive)
- [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential)
- [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-create)
- [获取 Credential](../../raw/_short/openai-compatible-agents-api-credential-get-4b3b5c2d45677ac0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-get)
- [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-list)
- [获取 Vault](../../raw/_short/openai-compatible-agents-api-vault-get-fc43faaeefc2eea3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-get)
- [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-update)
- [删除 Credential](../../raw/_short/openai-compatible-agents-api-credential-delete-39ac383f4dba13a6.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete)
- [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-archive)
- [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-list)



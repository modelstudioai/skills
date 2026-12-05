# openai compatible agents api openai compatible agents api vault

Vault 是百炼 OpenAI Compatible Agents API 中用于管理凭据（Credential）的容器资源，支持创建、获取、列出、更新、删除和归档操作。每个 Vault 可包含多个 Credential，Credential 以环境变量形式注入到 Agent 运行环境中，密钥值只写不回传。本文档汇总 Vault 与 Credential 的完整 CRUD 接口规范、关键参数约束及使用注意事项。

---

## 资源模型

### Vault

Vault 是 Credential 的逻辑容器，核心字段如下：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | Vault ID，前缀 `vlt_` |
| `object` | string | 固定为 `vault` |
| `created_at` | integer | 创建时间，Unix 秒 |
| `name` | string / null | 显示名称，1–256 字节；匿名 Vault 为 `null` |
| `metadata` | object | 字符串键值对，最多 16 项；key 1–64 字符，value ≤512 字符 |

详见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md)。

### Credential

Credential 存储于 Vault 内，当前仅支持 `environment_variable` 认证类型。核心字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | Credential ID，前缀 `vcrd_` |
| `object` | string | 固定为 `vault.credential` |
| `vault_id` | string | 所属 Vault ID |
| `name` | string | 显示名称（非环境变量名） |
| `auth.type` | string | 固定为 `environment_variable` |
| `auth.secret_name` | string | 注入的环境变量名 |
| `auth.networking.type` | string | `limited` 或 `unrestricted` |
| `auth.networking.allowed_hosts` | array | 允许的域名/IPv4，仅 `limited` 时返回 |

> **注意**：所有读取接口（GET/LIST）均不返回 `secret_value`、密钥标识或 `injection_location`。密钥值仅在创建和轮换时接受写入。

详见 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。

---

## Vault 接口一览

所有请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，路径相对 Base URL。

| 操作 | 方法 | 路径 | 成功状态码 |
|------|------|------|-----------|
| 创建 | POST | `/vaults` | 201 |
| 获取 | GET | `/vaults/{vault_id}` | 200 |
| 列出 | GET | `/vaults` | 200 |
| 更新 | POST | `/vaults/{vault_id}` | 200 |
| 删除 | DELETE | `/vaults/{vault_id}` | 200 |
| 归档 | POST | `/vaults/{vault_id}/archive` | 200 |

### 创建 Vault

```bash
curl -sS -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "production-secrets", "metadata": {"team": "support"}}'
```

- `name`（可选）：省略时响应返回 `null`（匿名 Vault），显式传 `null` 返回 `400`。
- `metadata`（可选）：省略或传 `null` 时响应为 `{}`。
- 创建空对象 `{}` 生成匿名 Vault。

详见 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md)。

### 列出 Vault

分页查询参数：

| 参数 | 说明 |
|------|------|
| `limit` | 每页数量，默认 20，范围 1–100 |
| `order` | `asc` / `desc`，默认 `desc` |
| `after` | 上一页 `last_id`，游标分页 |
| `metadata[key]` | 精确匹配过滤，多条件 AND |
| `status` | `active` / `archived`，默认两者都包含 |

> **注意**：`before` 不是支持参数。列表响应使用 `has_more` + `last_id` 实现向后翻页。

### 更新 Vault

- 使用 **POST**（非 PATCH/PUT）。
- `metadata` 整体替换，不合并；未出现在新对象中的旧 key 会被删除。
- `name` 传 `null` 可清除名称；`metadata` 传 `null` 返回 `400`，传 `{}` 清空。
- 未知字段（如 `status`）返回 `400 unknown_parameter`。

### 归档与删除

- **归档**（百炼扩展）：级联归档其下全部 Credential。归档后仍可 GET，默认列表包含已归档资源。**没有恢复接口**。
- **删除**：级联删除全部 Credential，不可恢复。删除后再访问返回 `404`。响应信封 `object` 为 `vault.deleted`。

---

## Credential 接口一览

| 操作 | 方法 | 路径 | 成功状态码 |
|------|------|------|-----------|
| 创建 | POST | `/vaults/{vault_id}/credentials` | 201 |
| 获取 | GET | `/vaults/{vault_id}/credentials/{credential_id}` | 200 |
| 列出 | GET | `/vaults/{vault_id}/credentials` | 200 |
| 更新 | POST | `/vaults/{vault_id}/credentials/{credential_id}` | 200 |
| 删除 | DELETE | `/vaults/{vault_id}/credentials/{credential_id}` | 200 |
| 归档 | POST | `/vaults/{vault_id}/credentials/{credential_id}/archive` | 200 |

### 创建 Credential

```bash
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "crm-token",
    "auth": {
      "type": "environment_variable",
      "secret_name": "CRM_TOKEN",
      "secret_value": "sk-xxxxxxxx",
      "networking": {
        "type": "limited",
        "allowed_hosts": ["api.example.com"]
      }
    }
  }'
```

关键约束：

- `secret_name`：必须以字母开头，仅含字母、数字、下划线，不能使用保留前缀。
- `secret_value`：1–1,048,576 字符，不能包含换行或 NUL。
- `allowed_hosts`：1–16 个精确域名或 IPv4，不支持通配符（`*.example.com`）、协议、端口、路径和 IPv6。特殊值 `*` 表示对全部目标主机生效。
- `auth.injection_location` 不是公开输入，传入返回 `400`。

详见 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)。

### 更新 Credential（密钥轮换）

- 仅支持修改 `metadata` 和轮换 `secret_value`。
- **不支持**修改 `name`、`secret_name` 或 `networking`，传入返回 `400 unknown_parameter`。
- `metadata` 和 `auth` 至少传一项，同时省略或传 `{}` 返回 `400`。
- 轮换保留原环境变量名和网络配置。

### 归档与删除

- **归档**（百炼扩展）：归档后仍可获取，无恢复接口。归档 Vault 会级联归档其下 Credential。
- **删除**：不可恢复，不影响所属 Vault。响应 `object` 为 `vault.credential.deleted`。

---

## 网络访问控制与安全建议

Credential 的 `networking` 配置决定密钥可发往哪些目标主机：

| networking.type | 行为 |
|-----------------|------|
| `limited` | 仅对 `allowed_hosts` 中列出的域名/IPv4 生效 |
| `unrestricted` | 不单独指定目标域名列表 |

> **注意**：使用 `unrestricted` 凭据或 `allowed_hosts` 包含 `*` 时，挂载到 Agents API 环境必须将 `network.access` 设为 `restricted` 并配置非空合法的 `allowed_domains`，否则存在密钥泄露风险。建议在创建 Environment 时始终配置受限网络策略。

---

## 通用错误处理

所有接口共享以下错误模式：

| HTTP 状态码 | 含义 | 处理建议 |
|-------------|------|----------|
| `400` | 参数校验失败 | 检查字段类型、取值范围、未知字段 |
| `401` | API Key 无效 | 确认 `Authorization: Bearer` 头正确 |
| `404` | 资源不存在或父归属不符 | 确认 ID 属于当前工作空间且未删除 |
| `409` | 冲突 | 稍后重试 |
| `500` | 服务端错误 | 重试；持续失败提交工单附 `x-request-id` |

---

## 限制与注意事项汇总

1. **metadata 整体替换**：更新 Vault 或 Credential 时，`metadata` 不做合并，旧 key 会被覆盖删除。
2. **归档不可逆**：Vault 和 Credential 的归档操作均无恢复接口，请谨慎使用。
3. **删除级联**：删除 Vault 会同时删除其下全部 Credential。
4. **密钥只写**：`secret_value` 在任何读取响应中均不返回，创建后无法通过 API 读回。
5. **Credential 更新受限**：创建后不可修改 `name`、`secret_name`、`networking`，如需变更须删除重建。
6. **分页游标作用域**：Credential 列表的 `after` 游标必须属于同一路径 Vault，跨 Vault 使用返回 `404`。
7. **匿名 Vault**：创建时传空对象 `{}` 即可，`name` 为 `null`，不会自动生成名称。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)
- [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-list)
- [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-update)
- [获取 Vault](../../raw/_short/openai-compatible-agents-api-vault-get-fc43faaeefc2eea3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-get)
- [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-archive)
- [删除 Vault](../../raw/_short/openai-compatible-agents-api-vault-delete-560cc03a325bb408.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-delete)
- [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential)
- [获取 Credential](../../raw/_short/openai-compatible-agents-api-credential-get-4b3b5c2d45677ac0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-get)
- [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-list)
- [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-create)
- [删除 Credential](../../raw/_short/openai-compatible-agents-api-credential-delete-39ac383f4dba13a6.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete)
- [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-update)
- [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-archive)



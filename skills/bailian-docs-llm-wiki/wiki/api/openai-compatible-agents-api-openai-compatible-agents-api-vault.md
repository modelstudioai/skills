# openai compatible agents api openai compatible agents api vault

Vault 是百炼 OpenAI Compatible Agents API 中用于管理凭据（Credential）的容器资源，支持创建、获取、列出、更新、删除和归档等完整生命周期操作。每个 Vault 可包含多个 Credential，Credential 以环境变量形式注入到 Agent 运行环境中，并通过网络访问策略控制凭据的使用范围。本文档汇总 Vault 与 Credential 的全部接口规范、关键参数和使用注意事项。

---

## 资源模型概览

Vault 和 Credential 构成两层父子关系：

- **Vault**：凭据容器，拥有 `name`（可选）和 `metadata`（键值对）。ID 前缀为 `vlt_`，对象类型为 `vault`。
- **Credential**：挂载在 Vault 下的具体凭据，包含认证配置（`auth`）和网络访问策略（`networking`）。ID 前缀为 `vcrd_`，对象类型为 `vault.credential`。

所有接口路径相对于 Base URL，请求头须携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。详见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) 总览页。

---

## Vault 接口

### 创建 Vault

`POST /vaults`

创建一个 Vault 作为 Credential 的容器。传入空对象 `{}` 可生成匿名 Vault（`name` 为 `null`）。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | 否 | 显示名称，去除首尾空白后 1–256 字节。省略时返回 `null`；显式传 `null` 返回 `400` |
| `metadata` | object / null | 否 | 字符串键值对，最多 16 项；key 1–64 字符，value ≤512 字符。省略或 `null` 时响应为 `{}` |

成功返回 `201`，响应包含 `id`、`object`、`created_at`、`name`、`metadata`。

```bash
curl -sS -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "production-secrets", "metadata": {"team": "support"}}'
```

完整参数与错误码见 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md)。

### 获取 Vault

`GET /vaults/{vault_id}`

根据 ID 获取 Vault 详情。已归档的 Vault 仍可获取。返回 `200`。

### 列出 Vault

`GET /vaults`

分页列出工作空间中的 Vault，支持按元数据和归档状态筛选。

| 查询参数 | 说明 |
|----------|------|
| `limit` | 每页数量，默认 20，范围 1–100 |
| `order` | `asc` 或 `desc`，默认 `desc` |
| `after` | 上一页的 `last_id`，游标分页 |
| `metadata[key]` | 精确匹配元数据，多条件 AND |
| `status` | `active` / `archived`，默认两者都包含；支持 `status[]` 重复传入 |

> **注意**：`before` 不是支持的参数。列表默认同时包含 active 和 archived 状态的 Vault。

响应为列表信封，包含 `data`、`first_id`、`last_id`、`has_more`。空页时 `data: []`，`first_id` 和 `last_id` 为 `null`。

### 更新 Vault

`POST /vaults/{vault_id}`

更新名称或元数据。**使用 POST 而非 PATCH**。

| 参数 | 说明 |
|------|------|
| `name` | 省略保持原值；`null` 清除名称；提供时 1–256 字节 |
| `metadata` | 省略保持原值；`null` 返回 `400`；`{}` 清空；**整体替换，不合并** |

> **注意**：`metadata` 是整体替换语义——未出现在新对象中的旧 key 会被删除。未知字段（如 `status`）返回 `400 unknown_parameter`。

详见 [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md)。

### 删除 Vault

`DELETE /vaults/{vault_id}`

删除 Vault **及其下全部 Credential**，不可恢复。返回删除信封：

```json
{"id": "vlt_xxx", "object": "vault.deleted", "deleted": true}
```

### 归档 Vault

`POST /vaults/{vault_id}/archive`

归档 Vault 并**级联归档其下所有 Credential**。该接口是百炼扩展，无请求体。

关键行为：
- 归档后资源仍可通过 GET 获取
- 默认列表同时包含 active 和 archived
- 响应不返回 `archived_at` 或 `status` 字段
- **没有恢复（unarchive）接口**

---

## Credential 接口

Credential 嵌套在 Vault 路径下，完整接口列表见 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。

### 创建 Credential

`POST /vaults/{vault_id}/credentials`

仅支持 `environment_variable` 类型。核心请求体结构：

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

**关键参数约束：**

| 字段 | 约束 |
|------|------|
| `name` | 必填，1–256 字节（显示名称，非环境变量名） |
| `auth.secret_name` | 必须以字母开头，仅含字母/数字/下划线，不能以保留前缀开头 |
| `auth.secret_value` | 1–1,048,576 字符，不含换行或 NUL。**只写不回传** |
| `networking.type` | `limited` 或 `unrestricted` |
| `networking.allowed_hosts` | `limited` 时必填，1–16 个精确域名或 IPv4；不支持通配符（`*.example.com`）、协议、端口、路径、IPv6；特殊值 `*` 表示全部主机 |

> **注意**：`auth.injection_location` 不是公开输入字段，传入会返回 `400`。`unrestricted` 类型的凭据挂载到 Agents API 环境时，环境必须配置 `network.access="restricted"` 并提供非空的 `allowed_domains`。出于安全考虑，即使 `allowed_hosts` 包含 `*`，也建议在创建 Environment 时将 `network.access` 设为 `restricted`。

完整规范见 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)。

### 获取 Credential

`GET /vaults/{vault_id}/credentials/{credential_id}`

返回认证配置和元数据，**不返回 `secret_value`**。已归档的 Credential 仍可获取。

### 列出 Credential

`GET /vaults/{vault_id}/credentials`

分页参数与 Vault 列表一致（`limit`、`order`、`after`、`metadata[key]`、`status`）。`after` 游标必须属于同一个 Vault，跨 Vault 游标返回 `404`。

### 更新 Credential

`POST /vaults/{vault_id}/credentials/{credential_id}`

仅支持修改 `metadata` 和轮换 `secret_value`。**不支持修改 `name`、`secret_name` 或 `networking`**，传入这些字段返回 `400 unknown_parameter`。

- `metadata` 和 `auth` 至少传一项，同时省略或传 `{}` 返回 `400`
- `metadata` 整体替换，不合并
- 轮换密钥时保留原环境变量名和网络配置

### 删除 Credential

`DELETE /vaults/{vault_id}/credentials/{credential_id}`

删除指定 Credential，不可恢复。删除 Credential 不会删除所属 Vault。返回 `vault.credential.deleted` 信封。

### 归档 Credential

`POST /vaults/{vault_id}/credentials/{credential_id}/archive`

百炼扩展接口，无请求体，无恢复接口。归档 Vault 会级联归档其下 Credential。

---

## 通用错误码

所有接口共享以下错误模式：

| HTTP 状态码 | 错误类型 | 常见原因 |
|-------------|----------|----------|
| `400` | `invalid_request_error` | 未知字段、类型错误、参数校验失败 |
| `401` | `authentication_error` | API Key 无效或缺失 |
| `404` | `not_found_error` | 资源不存在、已删除、父归属不符或跨工作空间 |
| `409` | `conflict_error` | 并发冲突，稍后重试 |
| `500` | `server_error` | 服务端异常，重试或提交工单附 `x-request-id` |

---

## 开发者注意事项

1. **更新使用 POST**：Vault 和 Credential 的更新接口均为 `POST`，不是 `PATCH` 或 `PUT`。
2. **metadata 整体替换**：更新时传入的 metadata 会完全覆盖旧值，不做合并。需要保留旧 key 时，先 GET 再合并后 POST。
3. **secret_value 只写**：创建和更新时传入，所有读取接口（GET / LIST）均不回传。
4. **归档 ≠ 删除**：归档后资源仍可获取和列出；删除后不可恢复且级联删除子资源。归档没有恢复接口。
5. **网络策略限制**：`allowed_hosts` 仅支持精确域名和 IPv4，不支持通配符子域名、IPv6、端口或路径。域名转小写后不能重复。
6. **分页游标**：使用 `after` + `last_id` 实现向前翻页，不支持 `before` 参数。Credential 列表的游标不能跨 Vault 使用。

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



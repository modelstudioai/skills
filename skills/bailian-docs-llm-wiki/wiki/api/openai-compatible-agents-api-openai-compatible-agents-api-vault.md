# openai compatible agents api openai compatible agents api vault

Vault 是百炼 Agents API（OpenAI 兼容）中用于集中托管密钥的容器资源，其下挂载 Credential，以环境变量形式注入到 Agent 运行环境。本文汇总 Vault 与 Credential 的全部管理接口、关键参数约束、调用方式及易踩坑点，便于开发者快速集成密钥管理与轮换流程。所有接口路径相对 Base URL，请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

## 资源模型与功能概览

- **Vault**：Credential 的容器，具备 `id`（形如 `vlt_xxx`）、`name`、`metadata`、`created_at` 字段。支持创建、获取、列出、更新、删除、归档六类操作，详见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md)。
- **Credential**：Vault 内的凭据对象，`id` 形如 `vcrd_xxx`，`object` 固定为 `vault.credential`。当前仅支持 `environment_variable` 一种认证类型，即把密钥值注入为指定名称的环境变量。子接口索引见 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。
- **层级关系**：删除 Vault 会级联删除其下全部 Credential；归档 Vault 会级联归档其下 Credential；删除单个 Credential 不影响所属 Vault。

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

> **注意**：更新操作使用 `POST` 而非 `PATCH`/`PUT`；归档接口（`/archive`）是百炼扩展，不属于 OpenAI 标准接口，且**没有恢复接口**，归档前请确认业务影响。

## 关键参数

### Vault 创建与更新

参考 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) 与 [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md)：

- `name`：可选，去除首尾空白后 1–256 字节。创建时省略则响应为 `null`（空对象 `{}` 生成匿名 Vault，不会自动生成名称）；显式传 `null` 在创建时返回 `400`，但在更新时 `null` 表示清除名称。
- `metadata`：字符串键值对，最多 16 项，key 1–64 字符，value 最多 512 字符。**整体替换、不合并**——新对象中未出现的旧 key 会被删除；`{}` 清空。创建时可传 `null`（等价于 `{}`），更新时传 `null` 返回 `400`。
- 未知字段一律返回 `400 unknown_parameter`（例如更新时传 `status`）。

### Credential 创建

参考 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)，请求体核心结构：

```json
{
  "name": "crm-token",
  "metadata": {"team": "support"},
  "auth": {
    "type": "environment_variable",
    "secret_name": "CRM_TOKEN",
    "secret_value": "sk-xxxx",
    "networking": {
      "type": "limited",
      "allowed_hosts": ["api.example.com"]
    }
  }
}
```

约束要点：

- `name`：必填，是显示名称而**不是环境变量名**，1–256 字节。
- `auth.type`：固定 `environment_variable`。
- `auth.secret_name`：注入的环境变量名，必须以字母开头，仅含字母、数字、下划线，不能使用保留前缀。
- `auth.secret_value`：1–1,048,576 字符，不能包含换行或 NUL。**只写不回传**，任何响应都不返回该值。
- `auth.networking.type`：`limited` 或 `unrestricted`。
- `auth.networking.allowed_hosts`：`limited` 时必填，1–16 个精确域名或 IPv4；不支持协议、端口、路径、IPv6 和 `*.example.com` 通配符；特殊值 `*` 表示对全部目标主机生效。域名至少两个标签，每标签 ≤63 字符，总长 ≤253 字符，转小写后不可重复。
- `auth.injection_location` 不是公开输入，传入返回 `400`。

### Credential 更新（密钥轮换）

参考 [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md)：

- 仅支持修改 `metadata` 和轮换 `auth.secret_value`，两者至少传一项；同时省略或传 `{}` 返回 `400`。
- **不支持修改** `name`、`secret_name`、`networking`，传入返回 `400 unknown_parameter`。如需变更这些配置，只能删除后重建。
- 轮换保留原环境变量名和网络配置，`updated_at` 随之刷新。

### 列表分页参数（Vault 与 Credential 通用）

- `limit`：默认 20，范围 1–100；空字符串、0、负数、非数字或越界返回 `400`。
- `order`：`asc` / `desc`，默认 `desc`。
- `after`：上一页响应的 `last_id`，游标分页，不含该项。**不支持 `before`**。
- `metadata[key]`：按元数据精确匹配，多条件之间为 AND。
- `status`：`active` / `archived`，默认两者都包含；支持重复传 `status[]` 合并筛选集合。
- Credential 列表的 `after` 游标必须属于路径中的同一个 Vault，跨 Vault 返回 `404`。

响应为统一列表信封：`object: "list"`、`data`、`first_id`、`last_id`、`has_more`。空页时 `data: []`，两个 ID 为 `null`，`has_more: false`。

## 使用方式

### 典型流程：创建 Vault → 写入凭据 → 轮换密钥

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
      "secret_value": "sk-old-value",
      "networking": {"type": "limited", "allowed_hosts": ["api.example.com"]}
    }
  }'

# 3. 轮换密钥（保留环境变量名与网络配置）
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "metadata": {"rotation": "2026-11"},
    "auth": {"type": "environment_variable", "secret_value": "sk-new-value"}
  }'
```

Python 侧可直接用 `requests` 调用同一组端点，各原始文档均附 curl / Python 双示例。

### 分页遍历示例

```python
import os, requests

headers = {"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"}
after = None
while True:
    params = {"limit": 100, "status": "active"}
    if after:
        params["after"] = after
    page = requests.get(f"{os.environ['BASE_URL']}/vaults", headers=headers, params=params).json()
    for vault in page["data"]:
        ...  # 处理 vault
    if not page["has_more"]:
        break
    after = page["last_id"]
```

### 删除与归档语义

- 删除返回删除信封：`{"id": "...", "object": "vault.deleted" | "vault.credential.deleted", "deleted": true}`。删除后再次获取或删除返回 `404`，**不可恢复**。
- 归档无请求体，响应仍是普通 Vault / Credential 结构。归档后资源仍可获取，默认列表同时包含 `active` 与 `archived`。

## 限制和注意事项

1. **密钥只写不回传**：所有 Credential 响应均不包含 `secret_value`、密钥标识或 `injection_location`，请在写入侧自行保管明文。
2. **归档不可逆且无状态字段**：归档接口是百炼扩展，没有恢复接口。

   > **注意**：[归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) 明确说明响应不返回 `archived_at` 或 `status` 字段，因此无法从单个对象直接判断归档状态，只能通过列表接口的 `status=archived` 筛选区分。不要依赖对象上的状态字段做业务判断。

3. **`null` 语义在不同接口间不一致**：

   > **注意**：`metadata` 传 `null` 在创建 Vault 时被接受（响应为 `{}`），但在更新 Vault、创建/更新 Credential 时返回 `400`；`name` 传 `null` 在创建 Vault 时返回 `400`，在更新 Vault 时却表示清除名称。跨接口复用请求构造逻辑时需分别处理。

4. **metadata 整体替换**：更新时不做合并，务必先读取现有 metadata 再补全提交，否则会丢失旧 key。
5. **网络访问安全建议**：`unrestricted` 凭据或 `allowed_hosts` 含 `*` 的 `limited` 凭据会对全部出网目标生效。挂载到 Agents API 环境时，建议将 Environment 的 `network.access` 设为 `restricted` 并配置非空合法的 `allowed_domains`（`unrestricted` 凭据此为强制要求）。
6. **ID 按不透明字符串使用**：`vlt_` / `vcrd_` 前缀仅为示例形态，不要解析或构造 ID。
7. **错误处理**：常见错误码为 `400 invalid_request_error`（含 `unknown_parameter`、`invalid_type`）、`401 authentication_error`、`404 not_found_error`、`409 conflict_error`（可重试）、`500 server_error`。持续失败时提交工单并附响应头 `x-request-id`。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [获取 Vault](../../raw/_short/openai-compatible-agents-api-vault-get-fc43faaeefc2eea3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-get)
- [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-list)
- [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-update)
- [删除 Vault](../../raw/_short/openai-compatible-agents-api-vault-delete-560cc03a325bb408.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-delete)
- [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-archive)
- [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential)
- [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-create)
- [获取 Credential](../../raw/_short/openai-compatible-agents-api-credential-get-4b3b5c2d45677ac0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-get)
- [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-list)
- [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-update)
- [删除 Credential](../../raw/_short/openai-compatible-agents-api-credential-delete-39ac383f4dba13a6.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete)
- [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-archive)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)



# openai compatible agents api openai compatible agents api vault

Vault 是百炼 Agents API（OpenAI 兼容层）中用于存放 Credential 的容器资源，Credential 则以环境变量形式向 Agent 运行环境注入密钥，并限定其可访问的目标主机。本文汇总 Vault 与 Credential 的全部管理接口、关键参数约束、调用方式与生命周期语义，便于开发者快速集成密钥托管能力。所有接口路径相对 Base URL，请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

## 资源模型与功能概览

- **Vault**（`object: vault`，ID 前缀 `vlt_`）：Credential 的容器，含 `name`、`metadata`、`created_at`。支持创建、获取、列出、更新、删除、归档，详见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md)。
- **Credential**（`object: vault.credential`，ID 前缀 `vcrd_`）：挂在某个 Vault 下，认证类型**仅支持 `environment_variable`**。支持创建、获取、列出、更新（轮换密钥）、删除、归档，详见 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。
- 归档（archive）是**百炼扩展**接口，非 OpenAI 标准语义，且**没有恢复接口**。

## 接口一览

| 操作 | 方法与路径 | 成功状态码 |
| --- | --- | --- |
| 创建 Vault | `POST /vaults` | 201 |
| 获取 Vault | `GET /vaults/{vault_id}` | 200 |
| 列出 Vault | `GET /vaults` | 200 |
| 更新 Vault | `POST /vaults/{vault_id}` | 200 |
| 归档 Vault | `POST /vaults/{vault_id}/archive` | 200 |
| 删除 Vault | `DELETE /vaults/{vault_id}` | 200 |
| 创建 Credential | `POST /vaults/{vault_id}/credentials` | 201 |
| 获取 Credential | `GET /vaults/{vault_id}/credentials/{credential_id}` | 200 |
| 列出 Credential | `GET /vaults/{vault_id}/credentials` | 200 |
| 更新 Credential | `POST /vaults/{vault_id}/credentials/{credential_id}` | 200 |
| 归档 Credential | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 200 |
| 删除 Credential | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 200 |

注意：更新使用 **POST**（非 PATCH/PUT）；归档接口**无请求体**；所有 ID 按不透明字符串使用，不要解析其结构。

## 关键参数

### Vault 请求体（创建 / 更新）

| 字段 | 类型 | 创建 | 更新 |
| --- | --- | --- | --- |
| `name` | string / null | 可选；去首尾空白后 1–256 字节；省略时响应为 `null`，显式 `null` 返回 400 | 可选；省略保持原值，`null` 清除名称 |
| `metadata` | object | 可选；省略或 `null` 时响应为 `{}` | 可选；省略保持原值，`{}` 清空，`null` 返回 400 |

`metadata` 约束：字符串键值对，最多 16 项，key 1–64 字符，value 最多 512 字符；**整体替换不合并**，未出现在新对象中的旧 key 会被删除。创建空对象 `{}` 生成匿名 Vault（`name` 为 `null`，不会自动命名），参见 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) 与 [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md)。

> **注意**：`name` 与 `metadata` 对 `null` 的处理在创建与更新之间不一致——创建 Vault 时 `metadata: null` 合法（等价于 `{}`），而更新 Vault / 更新 Credential 时 `metadata: null` 返回 400；`name: null` 在创建时返回 400，在更新时表示清除。跨接口复用同一份 payload 时需区分处理。

### Credential 请求体（创建）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `name` | 是 | 显示名称，**不是环境变量名**；去空白后 1–256 字节 |
| `metadata` | 否 | 同 Vault 约束；传 `null` 返回 400 |
| `auth.type` | 是 | 固定 `environment_variable` |
| `auth.secret_name` | 是 | 注入的环境变量名；字母开头，仅字母/数字/下划线，不得使用保留前缀 |
| `auth.secret_value` | 是 | 1–1048576 字符，不含换行与 NUL；**只写不回传** |
| `auth.networking.type` | 是 | `limited` 或 `unrestricted` |
| `auth.networking.allowed_hosts` | 条件必填 | `limited` 时必填，1–16 项 |

`allowed_hosts` 规则：每项为精确域名或 IPv4，或特殊值 `*`（对全部目标主机生效）；不支持协议、端口、路径、IPv6 及 `*.example.com` 之类通配符；域名至少两个标签，每标签 ≤63 字符，总长 ≤253 字符，转小写后不可重复。`auth.injection_location` 不是公开输入，传入返回 `400 unknown_parameter`。完整字段说明见 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)。

### Credential 更新（轮换）

仅支持 `metadata` 与 `auth.secret_value`（配合 `auth.type`）。两者至少传一项；同时省略或传 `{}` 返回 400。传入 `name`、`secret_name`、`networking` 会返回 `400 unknown_parameter`——需要变更这些字段时只能删除后重建。轮换保留原环境变量名与网络配置，详见 [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md)。

> **注意**：更新 Vault 时传空对象 `{}` 是合法的（不修改可空字段），但更新 Credential 时传 `{}` 返回 400。两者的"空更新"语义不同。

### 列表查询参数（Vault / Credential 通用）

| 参数 | 说明 |
| --- | --- |
| `limit` | 默认 20，范围 1–100；空串、0、负数、非数字或越界返回 400 |
| `order` | `asc` / `desc`，默认 `desc` |
| `after` | 上一页的 `last_id`，从该项之后开始（不含该项） |
| `metadata[key]` | 精确匹配，多个条件之间为 AND |
| `status` | `active` / `archived`，默认两者都包含；可重复传 `status[]`，值合并为筛选集合 |

`before` **不是**支持参数。列表响应为信封结构：`object: "list"`、`data`、`first_id`、`last_id`、`has_more`；空页时 `data: []`、两个 ID 为 `null`、`has_more: false`。Credential 列表只返回路径 Vault 下的资源，`after` 游标必须属于同一个 Vault，否则 404。参见 [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md)。

## 使用方式

### 1. 创建 Vault 并写入凭据

```bash
# 创建 Vault
curl -sS -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "production-secrets", "metadata": {"team": "support"}}'

# 在该 Vault 下创建 Credential
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "crm-token",
    "auth": {
      "type": "environment_variable",
      "secret_name": "CRM_TOKEN",
      "secret_value": "sk-xxxxxxxx",
      "networking": {"type": "limited", "allowed_hosts": ["api.example.com"]}
    }
  }'
```

### 2. 分页遍历活跃 Vault

```python
import os, requests

headers = {"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"}
base = os.environ["BASE_URL"]
after = None
while True:
    params = {"limit": 100, "order": "desc", "status": "active"}
    if after:
        params["after"] = after
    page = requests.get(f"{base}/vaults", headers=headers, params=params).json()
    for v in page["data"]:
        print(v["id"], v["name"], v["metadata"])
    if not page["has_more"]:
        break
    after = page["last_id"]
```

### 3. 定期轮换密钥

```bash
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "metadata": {"rotation": "2026-11"},
    "auth": {"type": "environment_variable", "secret_value": "sk-new-value"}
  }'
```

### 4. 下线资源

- 临时下线：`POST /vaults/{vault_id}/archive`（级联归档其下 Credential），或单独归档某个 Credential。
- 彻底清理：`DELETE /vaults/{vault_id}`（级联删除全部 Credential），返回 `{"id": "...", "object": "vault.deleted", "deleted": true}`；删除单个 Credential 返回 `vault.credential.deleted`，不影响所属 Vault。

## 限制和注意事项

**生命周期**

- 归档后资源**仍可 GET**，默认列表同时包含 `active` 与 `archived`；**没有恢复接口**，归档不可逆。
- 归档 Vault 会**级联归档**其下 Credential；删除 Vault 会**级联删除**其下全部 Credential，删除后不可恢复，再次 GET/DELETE 返回 404。
- 归档接口响应仍是原对象结构，**不返回 `archived_at` 或 `status`**。

> **注意**：由于对象本身不含 `status`/`archived_at`，无法从 GET 或 archive 的响应判断资源是否已归档，只能通过列表接口的 `status=active` / `status=archived` 筛选来区分。若业务需要归档状态，请在 `metadata` 中自行打标。

**安全**

- `secret_value` 只写不回传；所有响应（创建/获取/列出/更新/归档）均不返回 `secret_value`、密钥标识或 `injection_location`。密钥丢失只能轮换，无法读回。
- `unrestricted` 凭据不单独指定目标域名列表；挂载到 Agents API 环境时，环境必须配置 `network.access="restricted"` 并提供非空、合法的 `allowed_domains`。
- `limited` 且 `allowed_hosts` 含 `*` 时，凭据对**全部**出网目标生效，等同于放开主机限制；建议同样在创建 Environment 时将 `network.access` 设为 `restricted` 并配置非空 `allowed_domains`。

**参数与兼容性**

- 未知字段一律返回 `400 unknown_parameter`（例如更新 Vault 时传 `status`、更新 Credential 时传 `name`）。不要按 OpenAI 其他资源的字段习惯扩展请求体。
- `metadata` 为整体替换语义，做增量打标时需先读取再合并回写。
- 所有资源按工作空间隔离；跨工作空间或父归属不符的 ID 返回 404。

**错误处理**

| 状态码 | 类型 / 错误码 | 处理建议 |
| --- | --- | --- |
| 400 | `invalid_request_error` / `unknown_parameter`、`invalid_type`、`invalid_request_error` | 按字段约束修正请求，勿重试 |
| 401 | `authentication_error` / `invalid_api_key` | 检查 `Authorization: Bearer $DASHSCOPE_API_KEY` |
| 404 | `not_found_error` | 确认 ID 存在、未删除、归属正确；列表场景检查 `after` 游标是否同属该集合/父 Vault |
| 409 | `conflict_error` | 并发写冲突，稍后重试；持续失败提交工单并附 `x-request-id` |
| 500 | `server_error` | 稍后重试；持续失败提交工单并附 `x-request-id` |

创建与更新类接口可能返回 409，只读与归档/删除接口通常只有 401/404/500，重试逻辑可据此区分。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)
- [获取 Vault](../../raw/_short/openai-compatible-agents-api-vault-get-fc43faaeefc2eea3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-get)
- [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-update)
- [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-list)
- [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-archive)
- [删除 Vault](../../raw/_short/openai-compatible-agents-api-vault-delete-560cc03a325bb408.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-delete)
- [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-create)
- [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential)
- [获取 Credential](../../raw/_short/openai-compatible-agents-api-credential-get-4b3b5c2d45677ac0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-get)
- [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-list)
- [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-update)
- [删除 Credential](../../raw/_short/openai-compatible-agents-api-credential-delete-39ac383f4dba13a6.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete)
- [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-archive)



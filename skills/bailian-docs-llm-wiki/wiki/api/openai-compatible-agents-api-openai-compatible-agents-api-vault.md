# openai compatible agents api openai compatible agents api vault

Vault 是百炼 Agents API（OpenAI 兼容层）中用于存放 Credential（凭据）的容器资源，Credential 目前仅支持 `environment_variable` 类型，即以环境变量形式注入到 Agent 运行环境中的密钥。本文汇总 Vault 与 Credential 的全部接口、请求/响应字段、分页与筛选规则，以及归档、删除等生命周期行为的限制。所有接口均为工作空间级资源管理接口，与具体模型选择无关。

## 资源模型与接口总览

层级关系：`Vault` → `Credential`（一个 Vault 可包含多个 Credential）。ID 前缀分别为 `vlt_` 和 `vcrd_`，均应作为不透明字符串使用。

接口索引见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) 与 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。

| 操作 | 方法与路径 | 成功状态码 | 返回对象 |
| --- | --- | --- | --- |
| 创建 Vault | `POST /vaults` | 201 | `vault` |
| 获取 Vault | `GET /vaults/{vault_id}` | 200 | `vault` |
| 列出 Vault | `GET /vaults` | 200 | `list` |
| 更新 Vault | `POST /vaults/{vault_id}` | 200 | `vault` |
| 删除 Vault | `DELETE /vaults/{vault_id}` | 200 | `vault.deleted` |
| 归档 Vault | `POST /vaults/{vault_id}/archive` | 200 | `vault` |
| 创建 Credential | `POST /vaults/{vault_id}/credentials` | 201 | `vault.credential` |
| 获取 Credential | `GET /vaults/{vault_id}/credentials/{credential_id}` | 200 | `vault.credential` |
| 列出 Credential | `GET /vaults/{vault_id}/credentials` | 200 | `list` |
| 更新 Credential | `POST /vaults/{vault_id}/credentials/{credential_id}` | 200 | `vault.credential` |
| 删除 Credential | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 200 | `vault.credential.deleted` |
| 归档 Credential | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 200 | `vault.credential` |

要点：

- 路径相对 Base URL；**更新操作使用 POST，而非 PATCH/PUT**。
- 每个请求必须携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。
- 归档接口（`/archive`）是百炼扩展，非 OpenAI 标准接口，且**没有恢复接口**。
- 归档接口无请求体。

## 关键参数

### Vault 字段

| 字段 | 类型 | 创建（POST /vaults） | 更新（POST /vaults/{id}） |
| --- | --- | --- | --- |
| `name` | string / null | 可选；trim 后 1–256 字节；省略响应为 `null`，显式 `null` 返回 400 | 可选；省略保持原值；`null` 清除名称 |
| `metadata` | object | 可选；省略或 `null` 时响应为 `{}` | 可选；省略保持原值；`null` 返回 400；`{}` 清空 |

只读字段：`id`、`object`（固定 `vault`）、`created_at`（Unix 秒）。

创建时传空对象 `{}` 会生成**匿名 Vault**，`name` 为 `null`，系统不会自动命名。详见 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md)。

> **注意**：`metadata: null` 在创建 Vault 时被接受（等价于 `{}`），但在[更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md)以及 Credential 的创建/更新中均返回 `400`。清空元数据请统一使用 `{}`，不要传 `null`。

### metadata 通用约束

- 字符串键值对，最多 16 项；key 1–64 字符，value 最多 512 字符。
- **整体替换语义，不做合并**：更新时未出现在新对象中的旧 key 会被删除。

### Credential 字段（创建）

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| `name` | 是 | 显示名称，**不是环境变量名**；trim 后 1–256 字节 |
| `metadata` | 否 | 同通用约束；`null` 返回 400 |
| `auth.type` | 是 | 固定 `environment_variable` |
| `auth.secret_name` | 是 | 注入的环境变量名；字母开头，仅字母/数字/下划线，不得使用保留前缀 |
| `auth.secret_value` | 是 | 1–1048576 字符，不含换行与 NUL；**只写不回传** |
| `auth.networking.type` | 是 | `limited` 或 `unrestricted` |
| `auth.networking.allowed_hosts` | 条件必填 | `limited` 时 1–16 项 |

`allowed_hosts` 规则（见 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)）：

- 每项为精确域名或 IPv4；不支持协议、端口、路径、IPv6，也不支持 `*.example.com` 之类通配符。
- 特殊值 `*` 表示对全部目标主机生效。
- 域名至少两个标签，每标签 ≤63 字符，总长 ≤253 字符；转小写后不得重复。

只读字段：`id`、`object`（`vault.credential`）、`vault_id`、`created_at`、`updated_at`。响应**永不返回** `secret_value`、密钥标识、`injection_location`。

### Credential 更新的可变范围

仅支持 `metadata` 与轮换 `auth.secret_value`（配合 `auth.type`）。`metadata` 与 `auth` 至少传一项，两者同时省略或传 `{}` 返回 400。传入 `name`、`secret_name`、`networking` 会返回 `400 unknown_parameter`；轮换保留原环境变量名与网络配置。参见 [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md)。

### 列表查询参数（Vault 与 Credential 一致）

| 参数 | 说明 |
| --- | --- |
| `limit` | 默认 20，范围 1–100；空串、0、负数、非数字、越界均返回 400 |
| `order` | `asc` / `desc`，默认 `desc` |
| `after` | 上一页的 `last_id`，从该项之后开始（不含该项） |
| `metadata[key]` | 精确匹配，多个条件之间为 AND |
| `status` | `active` / `archived`，默认两者都包含；可重复传 `status[]`，值合并为筛选集合 |

`before` **不是**支持参数。列表信封字段：`object`（`list`）、`data`、`first_id`、`last_id`、`has_more`；空页时 `data: []`、两个 id 为 `null`、`has_more: false`。

## 使用方式

### 创建 Vault 并写入凭据

```bash
# 1. 创建 Vault
curl -sS -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "production-secrets", "metadata": {"team": "support"}}'

# 2. 在 Vault 中创建环境变量型凭据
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

### 分页遍历（Python）

```python
import os, requests

H = {"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"}
base = os.environ["BASE_URL"]
after = None
while True:
    params = {"limit": 100, "order": "desc", "status": "active"}
    if after:
        params["after"] = after
    page = requests.get(f"{base}/vaults/vlt_xxx/credentials", headers=H, params=params).json()
    for c in page["data"]:
        print(c["id"], c["auth"]["secret_name"])
    if not page["has_more"]:
        break
    after = page["last_id"]
```

### 轮换密钥

```bash
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"auth": {"type": "environment_variable", "secret_value": "sk-new-value"}}'
```

### 归档与删除

```bash
curl -sS -X POST "$BASE_URL/vaults/vlt_xxx/archive" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
curl -sS -X DELETE "$BASE_URL/vaults/vlt_xxx"       -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除返回 `{"id": "...", "object": "vault.deleted", "deleted": true}`（Credential 对应 `vault.credential.deleted`）。

## 限制和注意事项

**生命周期**

- 删除 Vault 会**级联删除其下全部 Credential**，不可恢复；删除后再次获取或删除返回 404。删除单个 Credential 不影响所属 Vault。
- 归档 Vault 会**级联归档其下 Credential**；归档后资源仍可 GET，默认列表同时包含 `active` 与 `archived`。**没有恢复接口**，需要"停用但保留"时用归档，需要彻底清理时用删除。
- 归档接口响应仍是原始 Vault / Credential 结构，**不返回 `archived_at` 或 `status`**，无法从响应体判断归档结果，只能通过列表的 `status` 筛选间接确认。

> **注意**：[归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) 与 [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) 均说明响应不含状态字段，而列表接口提供 `status=active|archived` 筛选。若业务需要状态标记，建议在 `metadata` 中自行记录（如 `{"lifecycle":"archived"}`），不要依赖响应字段。

**网络与安全**

- `unrestricted` 凭据不单独指定目标域名列表；挂载到 Agents API 环境时，环境必须配置 `network.access="restricted"` 且提供非空、合法的 `allowed_domains`。
- `limited` 且 `allowed_hosts` 含 `*` 时，凭据对**全部出网目标主机**生效，等同于放开域名限制；建议同样在创建 Environment 时使用 `restricted` + 非空 `allowed_domains` 收敛出网范围。
- `auth.injection_location` 不是公开输入，传入返回 400。
- `secret_value` 只写不回传，创建后无法读取，务必在业务侧自行保管；遗失只能通过更新接口轮换。

**分页与归属校验**

- Credential 列表只返回路径 Vault 下的资源，`after` 游标必须属于同一个 Vault，跨父 Vault 或已删除的游标返回 404。
- Vault 列表的 `after` 需使用当前集合上一页返回的 `last_id`，否则返回 404。
- Credential 的 GET/更新/删除/归档在"父归属不符"（`vault_id` 与 `credential_id` 不匹配）时统一返回 404，而非 400。

**错误处理**

| 状态码 | 错误类型 / 错误码 | 常见原因与处理 |
| --- | --- | --- |
| 400 | `invalid_request_error` / `unknown_parameter` | 未知字段，如 `auth.injection_location`、更新时的 `name`/`secret_name`/`networking`、更新 Vault 时的 `status` |
| 400 | `invalid_request_error` / `invalid_type` | 字段类型不符 |
| 400 | `invalid_request_error` / `invalid_request_error` | `name`/`metadata`/`auth`/主机配置/查询参数不合法，或更新 Credential 时请求体为空 |
| 401 | `authentication_error` / `invalid_api_key` | 请求头缺失或 API Key 无效 |
| 404 | `not_found_error` / `not_found_error` | 资源不存在、已删除、跨工作空间或父归属不符 |
| 409 | `conflict_error` / `conflict_error` | 写冲突，稍后重试；持续失败提交工单并附 `x-request-id` |
| 500 | `server_error` / `server_error` | 稍后重试；持续失败提交工单并附 `x-request-id` |

只有写接口（创建/更新）会返回 409；读取、删除、归档接口的错误集合中不含 409 与 400（列表接口除外）。建议对 409/500 实现指数退避重试，对 4xx 参数类错误直接失败并记录 `x-request-id`。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)
- [获取 Vault](../../raw/_short/openai-compatible-agents-api-vault-get-fc43faaeefc2eea3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-get)
- [列出 Vault](../../raw/_short/openai-compatible-agents-api-vault-list-cfffeea2484c7ebf.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-list)
- [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-update-3d816e1a100d568b.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-update)
- [删除 Vault](../../raw/_short/openai-compatible-agents-api-vault-delete-560cc03a325bb408.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-delete)
- [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential)
- [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-create)
- [获取 Credential](../../raw/_short/openai-compatible-agents-api-credential-get-4b3b5c2d45677ac0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-get)
- [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-list)
- [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-update)
- [删除 Credential](../../raw/_short/openai-compatible-agents-api-credential-delete-39ac383f4dba13a6.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete)
- [归档 Credential](../../raw/_short/openai-compatible-agents-api-credential-archive-698696d0e71cc2b0.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-archive)
- [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-archive)



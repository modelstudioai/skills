# openai compatible agents api openai compatible agents api vault

Vault 是百炼 Agents API（OpenAI 兼容层）中用于存放 Credential 的容器资源，Credential 则以环境变量形式向 Agent 运行环境注入密钥，并限定其可使用的目标域名。本页汇总 Vault 与 Credential 的全部 CRUD 及归档接口、参数约束、分页规则和常见错误处理。所有接口路径相对 Base URL，请求需携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

## 资源模型与接口总览

层级关系为 `Vault → Credential`，ID 均为不透明字符串（`vlt_xxx` / `vcrd_xxx`），不要解析其结构。总览见 [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) 与 [Credentials](../../raw/_short/openai-compatible-agents-api-credential-a7e806bbef5417b5.md)。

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

更新使用 `POST`（非 PATCH/PUT）；归档接口为百炼扩展，非 OpenAI 标准接口。

## Vault

### 对象字段

`id`、`object`（固定 `vault`）、`created_at`（Unix 秒）、`name`（string / null）、`metadata`（object，未设置为 `{}`）。Vault 对象**不含** `status` / `archived_at` 字段。

### 创建

请求体两个字段均可选（详见 [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md)）：

- `name`：去除首尾空白后 1–256 字节；省略时响应为 `null`，显式传 `null` 返回 `400`。
- `metadata`：最多 16 项，key 1–64 字符，value ≤ 512 字符；省略或传 `null` 均返回 `{}`。

传入空对象 `{}` 会创建匿名 Vault（`name` 为 `null`，不会自动生成名称）。

```bash
curl -sS -X POST "$BASE_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name": "production-secrets", "metadata": {"team": "support"}}'
```

### 更新

`POST /vaults/{vault_id}`，语义为“省略即保持原值”：

- `name`：`null` 表示清除名称；提供时同样受 1–256 字节约束。
- `metadata`：**整体替换，不合并**，未出现在新对象中的旧 key 会被删除；`{}` 清空；`null` 返回 `400`。
- 未知字段（如 `status`）返回 `400 unknown_parameter`；空对象 `{}` 不修改任何字段。

> **注意**：`metadata: null` 的行为在创建与更新之间不一致——[创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) 接受 `null` 并返回 `{}`，而 [更新 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) 与 Credential 的创建/更新对 `null` 一律返回 `400`。清空元数据请统一使用 `{}`，避免依赖 `null`。

### 删除与归档

- 删除：级联删除该 Vault 下**全部 Credential**，不可恢复；删除后再获取或删除返回 `404`。
- 归档：`POST /vaults/{vault_id}/archive`，无请求体，级联归档其下 Credential；归档后仍可 `GET`，默认列表同时包含 `active` 与 `archived`，**没有恢复接口**。响应仍是普通 Vault 结构，不返回 `archived_at` / `status`（见 [归档 Vault](../../raw/_short/openai-compatible-agents-api-vault-archive-e9a13f200b70fa9f.md)）。

> **注意**：归档状态无法从对象字段读取，只能通过列表接口的 `status` 筛选参数区分。若业务需要判断归档状态，请在 `metadata` 中自行打标，或按 `status=active` / `status=archived` 分别查询比对。

## Credential

### 创建参数

`POST /vaults/{vault_id}/credentials`，仅支持 `environment_variable` 一种认证类型（见 [创建 Credential](../../raw/_short/openai-compatible-agents-api-credential-create-26cd8f6afe93ed38.md)）：

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| `name` | 是 | 显示名称，**不是环境变量名**；trim 后 1–256 字节 |
| `metadata` | 否 | ≤16 项，key 1–64 字符，value ≤512 字符；`null` 返回 `400` |
| `auth` | 是 | 缺失或 `null` 返回 `400` |
| `auth.type` | 是 | 固定 `environment_variable` |
| `auth.secret_name` | 是 | 注入的环境变量名；字母开头，仅字母/数字/下划线，不得使用保留前缀 |
| `auth.secret_value` | 是 | 1–1048576 字符，不含换行或 NUL；**只写不回传** |
| `auth.networking` | 是 | 缺失或 `null` 返回 `400` |
| `auth.networking.type` | 是 | `limited` 或 `unrestricted` |
| `auth.networking.allowed_hosts` | 条件必填 | `limited` 时 1–16 项 |

`allowed_hosts` 规则：

- 每项为精确域名或 IPv4，不支持协议、端口、路径、IPv6，也不支持 `*.example.com` 之类通配符。
- 特殊值 `*` 表示对全部目标主机生效。
- 域名至少两个标签，每标签 ≤63 字符，总长 ≤253 字符；转小写后不得重复。

`auth.injection_location` 不是公开输入，传入返回 `400 unknown_parameter`。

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
      "networking": {"type": "limited", "allowed_hosts": ["api.example.com"]}
    }
  }'
```

### 响应字段

`id`、`object`（`vault.credential`）、`vault_id`、`name`、`created_at`、`updated_at`、`metadata`、`auth.type`、`auth.secret_name`、`auth.networking.type`，以及仅 `limited` 时返回的 `auth.networking.allowed_hosts`。所有读接口（创建/获取/列出/更新/归档）**均不返回** `secret_value`、密钥标识和 `injection_location`。

### 更新（密钥轮换）

`POST /vaults/{vault_id}/credentials/{credential_id}`，只支持两件事：改 `metadata`、轮换 `auth.secret_value`。

- `metadata` 与 `auth` 至少传一项；同时省略或传空对象 `{}` 返回 `400`。
- `auth` 提供时 `type` 与 `secret_value` 均为条件必填；`secret_value` 不能为空或纯空白，长度与控制字符限制同创建。
- 不支持修改 `name`、`secret_name`、`networking`，传入返回 `400 unknown_parameter`；轮换保留原环境变量名与网络配置。
- `metadata` 整体替换，不合并；`null` 返回 `400`。

详见 [更新 Credential](../../raw/_short/openai-compatible-agents-api-credential-update-b281bcf1edb2e098.md)。

> **注意**：空请求体 `{}` 的语义在两类资源上不同：更新 Vault 时 `{}` 是合法的空操作，更新 Credential 时 `{}` 返回 `400`。此外 Vault 更新可清空 `name`，Credential 的 `name` 创建后不可变更——需要改名只能删除重建。

### 删除与归档

- 删除 Credential 不影响所属 Vault；删除后再获取或删除返回 `404`。
- 归档 Credential：`POST .../archive`，无请求体，百炼扩展，无恢复接口；归档后仍可获取，默认列表包含 `active` 与 `archived`。归档 Vault 会级联归档其下 Credential。

## 分页与筛选

Vault 列表与 Credential 列表使用相同的游标分页协议：

| 参数 | 说明 |
| --- | --- |
| `limit` | 默认 20，范围 1–100；空串、0、负数、非数字、超范围均返回 `400` |
| `order` | `asc` / `desc`，默认 `desc` |
| `after` | 上一页的 `last_id`，从该项之后开始（不含该项） |
| `metadata[key]` | 按 metadata 精确匹配，多个条件之间为 AND |
| `status` | `active` / `archived`，默认两者都包含；可重复传 `status[]`，值合并为筛选集合 |

`before` **不是**支持的参数。列表信封为 `object: "list"`、`data`、`first_id`、`last_id`、`has_more`；空页时 `data: []`、`first_id` / `last_id` 为 `null`、`has_more: false`。

Credential 列表只返回路径 Vault 下的资源，`after` 游标必须属于同一个 Vault，跨父 Vault 的游标返回 `404`（见 [列出 Credential](../../raw/_short/openai-compatible-agents-api-credential-list-f7ca794c3f98957e.md)）。

翻页示例：

```python
import os, requests

headers = {"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"}
base = f"{os.environ['BASE_URL']}/vaults/vlt_xxx/credentials"
after, items = None, []
while True:
    params = {"limit": 100, "order": "asc", "status": "active"}
    if after:
        params["after"] = after
    page = requests.get(base, headers=headers, params=params).json()
    items += page["data"]
    if not page["has_more"]:
        break
    after = page["last_id"]
```

## 限制与注意事项

- **密钥只写**：`secret_value` 写入后无法通过任何接口读回，请在业务侧自行保管；丢失只能轮换。
- **不可恢复**：删除 Vault / Credential 不可恢复；归档同样没有恢复接口，归档前请确认。
- **级联行为**：删除 Vault → 删除全部 Credential；归档 Vault → 归档全部 Credential。
- **工作空间隔离**：所有 ID 必须在当前工作空间内且未删除，父归属不符（Credential 的 `vault_id` 与路径不一致）返回 `404`。
- **出网安全**：`unrestricted` 凭据不单独指定目标域名列表，挂载到 Agents API 环境时，环境必须配置 `network.access="restricted"` 并提供非空、合法的 `allowed_domains`；`limited` 且 `allowed_hosts` 含 `*` 时凭据对全部出网请求生效，同样建议在创建 Environment 时设置 `network.access="restricted"` 与非空 `allowed_domains`。
- **严格字段校验**：所有接口对未知字段返回 `400 unknown_parameter`，不做静默忽略；集成时不要透传额外字段。

## 错误码速查

错误响应结构统一参见错误码文档，排查时请保留响应头 `x-request-id`。

| 状态码 | 错误类型 / 错误码 | 常见原因与处理 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `unknown_parameter` | 含未知字段，如 `status`、`name`（Credential 更新）、`auth.injection_location` |
| `400` | `invalid_request_error` / `invalid_type` | 字段类型错误 |
| `400` | `invalid_request_error` / `invalid_request_error` | `name`/`metadata`/`auth`/主机配置不合规、`limit` 越界、请求体为空等 |
| `401` | `authentication_error` / `invalid_api_key` | 请求头未携带有效 API Key |
| `404` | `not_found_error` / `not_found_error` | 资源不存在/已删除/跨工作空间或跨父 Vault；列表中游标失效 |
| `409` | `conflict_error` / `conflict_error` | 写冲突，稍后重试；持续失败提交工单并附 `x-request-id` |
| `500` | `server_error` / `server_error` | 服务端错误，稍后重试；持续失败提交工单并附 `x-request-id` |

写操作（创建、更新）建议对 `409` / `500` 做指数退避重试；`400` / `404` 属确定性错误，重试无意义。

## 来源文档

- [Vaults](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-vault.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault)
- [创建 Vault](../../raw/_short/openai-compatible-agents-api-vault-create-da210d6eec3119b9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-vault-create)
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



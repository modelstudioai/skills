# managed agents api credential api

Credential API 用于管理 Vault（保险箱）内的具体密钥条目，提供创建、查询、列出、更新、归档与删除六类操作。Credential 通过 `auth` 描述认证信息，敏感值（如 `secret_value`、`access_token`）仅在写入时传入，所有响应中均不返回明文。归档为软操作（可恢复），删除为硬删除（不可恢复）。

## 支持的认证类型

> **注意**：[Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) 概述页称 auth "当前仅支持 environment_variable 一种类型"，但 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) 已明确支持 `environment_variable` 与 `env_oauth` 两种类型。以创建接口文档为准，概述页信息可能滞后。

| 类型 | 说明 |
| --- | --- |
| `environment_variable` | 以环境变量形式注入会话，Agent 出网请求时由平台将占位符替换为真实密钥。需传入 `secret_value`。 |
| `env_oauth` | OAuth 授权凭证，Access Token 失效时自动刷新。`provider` 取 `dingtalk`（钉钉）或 `standard`（自定义 OAuth）；`mode` 取 `INIT_BY_ACCESS_TOKEN`（直接填写已有 Token）或 `INIT_BY_CLIENT_ID_SECRET_ID`（用 Client ID/Secret 换取 Token）。 |

## 接口一览

所有接口需先完成 Endpoint 与鉴权配置（Bearer `$DASHSCOPE_API_KEY`），Base URL 为 `$AGENTSTUDIO_URL`。

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults/{vault_id}/credentials` | 在指定 Vault 中创建密钥 |
| 获取 | `GET /vaults/{vault_id}/credentials/{credential_id}` | 获取详情，敏感值脱敏 |
| 列出 | `GET /vaults/{vault_id}/credentials` | 分页列出，游标翻页 |
| 更新 | `POST /vaults/{vault_id}/credentials/{credential_id}` | 更新属性，`type`/`secret_name` 不可改 |
| 归档 | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 软归档，不再注入会话，可查询和恢复 |
| 删除 | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 硬删除，不可恢复 |

路径参数：`vault_id` 格式 `vlt_xxx`，`credential_id` 格式 `cred_xxx`，均为必填。

## 关键参数

### 创建请求体（auth 对象）

- `type`（必填）：`environment_variable` 或 `env_oauth`
- `secret_name`（必填）：环境变量名，须匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`，**创建后不可修改**；同一 Vault 内不可重复。钉钉授权默认使用 `DINGTALK_USER_ACCESS_TOKEN`
- `secret_value`（可选）：仅 `environment_variable` 类型传入，响应不返回
- `mode` / `provider`（仅 `env_oauth` 必填）：见上文认证类型表
- `access_token`（可选）：`mode=INIT_BY_ACCESS_TOKEN` 时传入
- `refresh`（可选）：`mode=INIT_BY_CLIENT_ID_SECRET_ID` 时传入，含 `client_id`、`client_secret`、`token_endpoint`、`token_endpoint_auth`（`client_secret_basic` 或 `client_secret_post`）、可选 `refresh_token`
- `networking.allowed_hosts`（必填）：允许替换真实密钥的域名列表，支持 `*.example.com` 通配子域，最多 10 个；填 `*` 对全部域名生效
- `injection_location.header`（可选）：是否启用请求头替换，固定传 `true`

顶层还可选传 `display_name`（最大 255 字符）与 `metadata`（自定义键值对）。

### 列出接口查询参数

- `include_archived`：是否包含已归档条目，默认 `false`
- `limit`：每页数量，默认 20，最大 100
- `page`：分页游标，取上一次响应的 `next_page`；`next_page` 为 `null` 表示无更多数据

### 响应对象通用字段

`id`、`type`（固定 `credential`）、`vault_id`、`display_name`、`auth`（脱敏）、`metadata`、`archived_at`（未归档为 `null`）、`created_at` / `updated_at`（ISO 8601）、`request_id`。`env_oauth` 类型的响应额外返回 `provider`、脱敏的 `access_token` 占位，以及 `refresh` 中的 `client_id`、`token_endpoint`、`token_endpoint_auth`（不含 secret）。

删除接口响应特殊：`type` 为 `credential_deleted`，仅含 `id` 与 `request_id`，详见 [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md)。

## 使用示例

创建环境变量类型密钥：

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "第三方 API 密钥",
    "auth": {
      "type": "environment_variable",
      "secret_name": "API_KEY",
      "secret_value": "sk-xxxx",
      "networking": { "allowed_hosts": ["api.example.com", "*.example.com"] },
      "injection_location": { "header": true }
    }
  }'
```

创建自定义 OAuth 凭证（Client ID/Secret 换取 Token）：

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "自定义 OAuth 凭证",
    "auth": {
      "type": "env_oauth",
      "mode": "INIT_BY_CLIENT_ID_SECRET_ID",
      "provider": "standard",
      "secret_name": "THIRD_PARTY_ACCESS_TOKEN",
      "refresh": {
        "client_id": "client_xxx",
        "client_secret": "secret_xxx",
        "token_endpoint": "https://auth.example.com/oauth/token",
        "token_endpoint_auth": { "type": "client_secret_basic" }
      },
      "networking": { "allowed_hosts": ["openapi.example.com"] },
      "injection_location": { "header": true }
    }
  }'
```

分页列出（含已归档）：

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

更多请求/响应示例参见 [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) 与 [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md)。

## 限制与注意事项

- **注入位置仅限请求头**：请求体与查询参数中的占位符不会被替换，`injection_location.header` 固定传 `true`。
- **敏感值只写不读**：`secret_value`、`access_token`、`refresh.client_secret`、`refresh.refresh_token` 仅写入时传入，任何查询响应均不返回真实值。
- **不可变字段**：更新时 `auth.type` 与 `auth.secret_name` 不可修改；敏感字段留空表示不修改，参见 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)。
- **命名唯一性**：同一 Vault 内 `secret_name` 重复时创建返回 `409 CREDENTIAL_SECRET_NAME_DUPLICATE`。
- **归档 vs 删除**：归档后不再注入会话但可查询、可恢复（`archived_at` 记录归档时间）；删除永久生效，操作前请确认，参见 [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md)。
- **域名白名单**：`allowed_hosts` 最多 10 项；使用 `*` 会对全部出网域名生效，生产环境建议收敛到具体域名。

### 通用错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 必填参数缺失或非法 |
| 401 | `InvalidApiKey` | API Key 无效 |
| 409 | `CREDENTIAL_SECRET_NAME_DUPLICATE` | 仅创建接口：Vault 内 `secret_name` 已存在 |

## 来源文档

- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)
- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)



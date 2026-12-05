# managed agents api credential api

Credential API 用于管理 Vault（保险箱）内的具体密钥条目，提供创建、查询、列出、更新、归档与删除六类操作。Credential 通过 `auth` 描述认证信息，敏感值仅在写入时传入，任何响应中都不返回明文；出网请求命中允许域名时，由平台将占位符替换为真实密钥并注入请求头。使用前需完成 Endpoint 与鉴权配置（参见 Managed Agents API 总览与认证）。

## 功能概览

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults/{vault_id}/credentials` | 在指定 Vault 中创建 Credential |
| 获取 | `GET /vaults/{vault_id}/credentials/{credential_id}` | 获取详情，敏感值已脱敏 |
| 列出 | `GET /vaults/{vault_id}/credentials` | 分页列出 Vault 下的 Credential |
| 更新 | `POST /vaults/{vault_id}/credentials/{credential_id}` | 更新 `display_name`、`auth`、`metadata` |
| 归档 | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 软归档，不再注入会话，仍可查询和恢复 |
| 删除 | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 硬删除，不可恢复 |

完整操作清单见 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。

> **注意**：[Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) 概述称 auth "当前仅支持 environment_variable"，但 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) 与 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) 均已支持 `env_oauth` 类型。以子接口文档为准，概述页描述已过时。

## 支持的认证类型

- **`environment_variable`**：以环境变量形式注入会话，Agent 直接读取该环境变量；`secret_value` 仅创建/更新时传入。
- **`env_oauth`**：通过 OAuth 授权获取 Access Token，出网请求时自动注入凭证，Token 失效时自动刷新。适用于无需在代码中持有 Token 的第三方系统调用场景。
  - `mode`：`INIT_BY_ACCESS_TOKEN`（直接填写已有 Token）或 `INIT_BY_CLIENT_ID_SECRET_ID`（用 Client ID/Secret 换取 Token）。
  - `provider`：`dingtalk`（钉钉，默认变量名 `DINGTALK_USER_ACCESS_TOKEN`）或 `standard`（自定义 OAuth）。
  - `refresh`：包含 `client_id`、`client_secret`、`token_endpoint`、`token_endpoint_auth`（`client_secret_basic` / `client_secret_post`）、可选 `refresh_token`。响应仅回显 `client_id`、`token_endpoint` 与 `token_endpoint_auth`。

## 关键参数

### 路径与查询参数

- `vault_id`（必填）：格式 `vlt_xxx`；`credential_id`（必填）：格式 `cred_xxx`。
- 列出接口查询参数：`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（游标，取自上次响应的 `next_page`）。详见 [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md)。

### auth 字段

| 字段 | 约束 |
| --- | --- |
| `type` | `environment_variable` 或 `env_oauth`，创建后不可修改 |
| `secret_name` | 必填，匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`，创建后不可修改；同一 Vault 内不可重复 |
| `secret_value` | 仅 `environment_variable` 需要；只写不读 |
| `networking.allowed_hosts` | 必填，最多 10 个，支持 `*.example.com` 通配子域，`*` 对全部域名生效 |
| `injection_location.header` | 固定传 `true`；仅替换请求头，请求体与查询参数中的占位符不会被替换 |

### 通用响应字段

`id`、`type`（固定 `credential`）、`vault_id`、`display_name`（最大 255 字符）、`auth`（脱敏）、`metadata`、`archived_at`（未归档为 `null`）、`created_at` / `updated_at`（ISO 8601）、`request_id`。删除接口例外：仅返回 `id`、`type: credential_deleted`、`request_id`。

## 使用方式

所有请求携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，基址为 `$AGENTSTUDIO_URL`。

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

更多示例（含钉钉 OAuth 直填 Token）见 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)。

查询与生命周期管理：

```bash
# 获取详情（敏感值脱敏）
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/cred_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 分页列出（含已归档）
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 归档（软操作，可恢复）
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/cred_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 删除（硬删除，不可恢复）
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/cred_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

更新时敏感字段（`secret_value`、`access_token`、`refresh.client_secret`）留空表示不修改，参考 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)。

## 限制和注意事项

- **敏感值只写不读**：`secret_value`、`access_token`、`refresh.client_secret`、`refresh.refresh_token` 仅写入时传入，获取/列出等响应一律脱敏，参见 [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md)。
- **不可变字段**：`auth.type` 与 `auth.secret_name` 创建后不可修改；如需更换变量名，须新建 Credential。
- **唯一性约束**：同一 Vault 内 `secret_name` 重复时返回 `409 CREDENTIAL_SECRET_NAME_DUPLICATE`。
- **注入范围**：仅替换请求头中的占位符，且仅对 `allowed_hosts` 命中的域名生效；请求体与查询参数不替换。生产环境建议避免使用 `*` 通配全部域名。
- **归档 vs 删除**：归档后不再注入会话但可查询、恢复（`archived_at` 记录归档时间）；删除为硬删除，不可恢复。临时停用请优先归档，参见 [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) 与 [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md)。
- **分页**：`limit` 上限 100；`next_page` 为 `null` 表示无更多数据。默认列表不含已归档条目。
- **常见错误码**：`400 InvalidParameter`（参数缺失或非法）、`401 InvalidApiKey`（API Key 无效）、`409 CREDENTIAL_SECRET_NAME_DUPLICATE`（仅创建接口）。

## 来源文档

- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)
- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)



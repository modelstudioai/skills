# managed agents api credential api

Credential API 用于管理 Vault（保险箱，`vlt_xxx`）内的具体密钥对象（`vcrd_xxx`），提供创建、获取、列出、更新、归档与删除六个操作。密钥支持 `environment_variable`（静态环境变量密钥）和 `env_oauth`（OAuth Access Token 托管）两种认证类型，均以环境变量形式注入 Agent 会话，并在出网请求命中允许域名时替换为真实值。所有敏感值（`secret_value`、`access_token`、`refresh_token`、`client_secret`）仅写入时传入，任何响应中都不返回。

## 接口一览

调用前需完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`）。完整操作清单见 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults/{vault_id}/credentials` | 在指定 Vault 内新建密钥 |
| 获取 | `GET /vaults/{vault_id}/credentials/{credential_id}` | 返回脱敏后的 Credential 对象 |
| 列出 | `GET /vaults/{vault_id}/credentials` | 游标分页列出 Vault 下密钥 |
| 更新 | `POST /vaults/{vault_id}/credentials/{credential_id}` | 更新属性/密钥值，非 PATCH 语义 |
| 归档 | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 停止注入但保留可查询 |
| 删除 | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 逻辑删除，不可恢复 |

## 关键参数

### 公共字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `auth.type` | string | 必填，`environment_variable` 或 `env_oauth`；创建后不可修改 |
| `auth.secret_name` | string | 必填，环境变量名，须匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`；创建后不可修改，同一 Vault 内不可重名 |
| `auth.networking.allowed_hosts` | array | 必填，允许替换真实密钥的域名，最多 10 个，支持 `*.example.com`，`*` 表示全部域名 |
| `auth.injection_location.header` | boolean | 固定传 `true`，仅请求头位置会被替换 |
| `display_name` | string | 可选，最长 255 字符 |
| `metadata` | object | 可选，业务自定义键值对 |

### environment_variable

`auth.secret_value` 必填，仅写入。适用于第三方 API Key 等静态密钥。

### env_oauth

| 字段 | 说明 |
| --- | --- |
| `auth.mode` | `INIT_BY_ACCESS_TOKEN`（默认，托管已有 Token）或 `INIT_BY_CLIENT_ID_SECRET_ID`（浏览器授权获取 Token） |
| `auth.provider` | `standard`（通用 OAuth）或 `dingtalk`（钉钉 DWS）；省略时按 Token endpoint 推断，未匹配则用 `standard` |
| `auth.access_token` / `auth.expires_at` | `INIT_BY_ACCESS_TOKEN` 时必填；`expires_at` 为 RFC 3339 |
| `auth.refresh` | Token endpoint、客户端认证与刷新材料；首次浏览器授权必填，托管已有 Token 时按需配置 |
| `auth.refresh.client_id` | 必填 |
| `auth.refresh.token_endpoint` | HTTPS；服务端 provider 配置可补齐，无可用配置时必传 |
| `auth.refresh.token_endpoint_auth.type` | `none` / `client_secret_basic` / `client_secret_post`；basic、post 需 `client_secret` |
| `auth.refresh.refresh_token` / `expires_at` | 需要自动刷新时传入；提交 `refresh` 对象时 `expires_at` 必填（RFC 3339） |
| `auth.refresh.scope` / `resource` | 可选，刷新请求使用的权限范围与目标资源 |
| `auth.authorization` | 仅 `INIT_BY_CLIENT_ID_SECRET_ID` 使用：`authorization_endpoint`（HTTPS，不得带已有 query）、`redirect_uri`（须与平台配置一致）、`scope`、`resource`、`pkce_enabled` |

字段定义与校验细节见 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)。

**钉钉 DWS 特例**（`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID`）：

- `refresh.token_endpoint_auth.type` 必须为 `client_secret_post`；
- `authorization.pkce_enabled` 省略或传 `false`，传 `true` 被拒绝；
- `authorization.scope` 省略时默认 `openid corpid`，空字符串不等同于省略；
- 不支持 `refresh.scope`、`refresh.resource`、`authorization.resource`。

通用 OAuth（`standard`）首次授权必须提供有效 `authorization.scope`，`pkce_enabled` 省略时默认 `true`。

## 使用方式

### 创建静态密钥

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

### 托管已有 OAuth Token（含自动刷新）

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "auth": {
      "type": "env_oauth",
      "mode": "INIT_BY_ACCESS_TOKEN",
      "provider": "standard",
      "secret_name": "SERVICE_ACCESS_TOKEN",
      "access_token": "ya29.example-access-token",
      "expires_at": "2026-12-31T12:00:00+08:00",
      "networking": { "allowed_hosts": ["api.example.com"] },
      "injection_location": { "header": true },
      "refresh": {
        "client_id": "example-client-id",
        "refresh_token": "example-refresh-token",
        "expires_at": "2027-01-31T00:00:00+08:00",
        "token_endpoint": "https://auth.example.com/oauth/token",
        "token_endpoint_auth": { "type": "client_secret_post", "client_secret": "example-client-secret" }
      }
    }
  }'
```

首次浏览器授权改为 `mode=INIT_BY_CLIENT_ID_SECRET_ID`，不传 `access_token`/`expires_at`/`refresh_token`，同时提供 `refresh` 与 `authorization`；创建响应返回 `status=waiting_auth`、`flow_id`、`authorization_url`、`authorization_expires_at`，需引导用户在授权窗口截止前完成授权。

### 分页列出

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

查询参数：`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（取上一次响应的 `next_page`）。响应为 `data` 数组 + `next_page`（无更多数据时为 `null`），详见 [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md)。

### 更新

更新走 `POST /vaults/{vault_id}/credentials/{credential_id}`，可改 `display_name`、`metadata`、密钥值与网络策略；`auth.type` 与 `auth.secret_name` 不可修改。`refresh` 对象**不是增量 PATCH**，关键规则（完整表见 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)）：

| 请求方式 | 行为 |
| --- | --- |
| 省略整个 `auth` / `auth.access_token` / `auth.expires_at` | 保留原值 |
| 显式传空字符串 `access_token` | 拒绝更新（空串不表示保留） |
| 省略整个 `auth.refresh` | 保留原刷新配置与材料 |
| 传 `"refresh": null` | 移除刷新配置，停止自动刷新 |
| 提交 `refresh` 对象 | 必须带齐 `client_id`、`token_endpoint`、`token_endpoint_auth.type`；已有配置时 `client_id`、`token_endpoint` 必须与原值一致 |
| 提交 `refresh` 但省略 `expires_at` / `scope` / `resource` | **不保留原值**，需要保留的必须一并传入 |
| 已有刷新配置，省略 `refresh_token` / `client_secret` | 一般保留原值（认证方式变更时仍需满足材料校验） |

钉钉 DWS 是唯一支持在更新中使用 `INIT_BY_CLIENT_ID_SECRET_ID` 的场景，用于生成可选的重新扫码入口：该模式忽略请求中的 Token 与过期时间，沿用已托管值，只有扫码回调成功才替换同一 `credential_id` 的 Token。通用 OAuth 更新不接受该模式与 `authorization`。

### 归档与删除

- 归档：`POST .../archive`，`status` 变为 `archived`、`archived_at` 被赋值，不再注入会话但仍可查询，见 [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md)。
- 删除：`DELETE .../{credential_id}`，逻辑删除且不可恢复，响应仅含 `id`、`type=vault_credential_deleted`、`request_id`，见 [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md)。

## 状态与授权流程

`status` 取值：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。调用方应据此判断是否需要处理授权：`active` 可用，`REAUTH_REQUIRED` 需重新授权。

- `authorization_url` 为条件返回字段：仅创建响应或满足条件的钉钉 DWS 更新响应返回，获取接口不返回；判断本次是否有扫码入口应以响应是否含 `authorization_url` 为准，而非 `flow_id`。
- `authorization_expires_at` 是授权窗口截止时间，与 `auth.expires_at`（Access Token）、`auth.refresh.expires_at`（Refresh Token）含义不同。
- 更新不会仅因生成授权链接就把状态改为 `waiting_auth`；`REAUTH_REQUIRED` 也不会仅因更新恢复 `active`，必须扫码成功。

## 限制和注意事项

- `secret_name` 创建后不可修改，同一 Vault 内重名返回 409；更新时试图修改 `type`/`secret_name` 返回 409。
- `allowed_hosts` 最多 10 个；填 `*` 会对全部域名生效，生产环境建议收敛到具体域名。
- 密钥替换只发生在**请求头**；请求体与查询参数中的占位符不会被替换。
- 所有 `expires_at` 必须为 RFC 3339，格式不符返回校验错误。
- 省略整个 `refresh` 表示不启用自动刷新；首次浏览器授权必须同时提供 `refresh` 与 `authorization`。
- 显式指定的 `provider` 必须与 endpoint 协议匹配，`provider=standard` 搭配钉钉 Token endpoint 可能在授权或刷新时被拒绝。
- 常见状态码：400 参数/分页校验失败、401 API Key 无效、404 Credential 不存在、409 重名或并发冲突。

> **注意**：`injection_location` 在请求参数中只定义了 `header`（固定 `true`），但[创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)与[获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md)的响应示例中出现了未文档化的 `"body": false`。请以“仅请求头替换”为准，不要依赖 `body` 字段。

> **注意**：`flow_id` 的语义在各文档中不一致：创建文档描述为“浏览器授权流程 ID”，而获取/更新/列出文档明确其“可能来自已有授权记录，不保证代表本次新生成的流程”。集成时按后者处理。

> **注意**：`refresh.expires_at` 在创建时“提交 `refresh` 对象即必填”，但更新时“提交 `refresh` 对象但省略 `expires_at` 不会保留原值”。两处校验口径不同，更新场景建议始终显式传入 `expires_at`、`scope`、`resource`。

> **注意**：错误码表口径不统一：获取/更新/列出/创建文档只列 HTTP 状态与场景并声明“具体 `code`/`message` 以网关返回为准”，而归档、删除文档给出了 `InvalidParameter`、`InvalidApiKey` 且未列 404。实际实现中归档/删除同样可能返回 404，错误处理不要按文档表格穷举分支。

> **注意**：`status` 枚举大小写混用（`REAUTH_REQUIRED` 为大写，其余为小写），且历史 Credential 可能不返回 `status`；客户端比较时应做大小写归一化并处理字段缺失。

## 来源文档

- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)



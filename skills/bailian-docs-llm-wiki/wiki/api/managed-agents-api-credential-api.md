# managed agents api credential api

Credential（密钥）API 用于在指定 Vault（保险箱）内管理具体密钥，提供创建、获取、列出、更新、归档与删除六个操作。密钥支持 `environment_variable`（静态环境变量密钥）和 `env_oauth`（OAuth Access Token 托管）两种认证类型，均以环境变量形式注入 Agent 会话，敏感值仅写入、响应中一律脱敏。所有接口均挂在 `/vaults/{vault_id}/credentials` 路径下，调用前需完成 Endpoint 与鉴权配置（参见 API 总览与认证）。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults/{vault_id}/credentials` | 在 Vault 内新建密钥 |
| 获取 | `GET /vaults/{vault_id}/credentials/{credential_id}` | 返回单个 Credential 对象（脱敏） |
| 列出 | `GET /vaults/{vault_id}/credentials` | 游标分页列出 Vault 下密钥 |
| 更新 | `POST /vaults/{vault_id}/credentials/{credential_id}` | 更新属性，`type`/`secret_name` 不可改 |
| 归档 | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 停止注入会话，仍可查询 |
| 删除 | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 逻辑删除，不可恢复 |

路径参数：`vault_id` 格式 `vlt_xxx`，`credential_id` 格式 `vcrd_xxx`。操作清单与语义见 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。

## 认证类型与关键参数

### 公共字段（`auth`）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `auth.type` | 是 | `environment_variable` 或 `env_oauth`，创建后不可修改 |
| `auth.secret_name` | 是 | 环境变量名，须匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`；创建后不可修改；同一 Vault 内唯一 |
| `auth.secret_value` | 条件 | `type=environment_variable` 时必填；仅写入，不返回 |
| `auth.networking.allowed_hosts` | 是 | 允许替换真实密钥的域名列表，支持 `*.example.com` 通配子域，最多 10 个；`*` 表示全部域名 |
| `auth.injection_location.header` | 可选 | 是否启用请求头替换，固定传 `true` |

顶层可选字段：`display_name`（最大 255 字符）、`metadata`（业务自定义键值对）。

> **注意**：注入位置仅支持请求头，请求体与查询参数中的占位符不会被替换。但 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) 与 [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) 的响应示例中仍出现 `injection_location.body: false`，该字段未在字段表中定义，请勿依赖。

### OAuth 字段（`auth.type=env_oauth`）

| 字段 | 说明 |
| --- | --- |
| `mode` | `INIT_BY_ACCESS_TOKEN`（默认，托管已有 Token）/ `INIT_BY_CLIENT_ID_SECRET_ID`（浏览器授权获取 Token） |
| `provider` | `standard`（通用 OAuth）/ `dingtalk`（钉钉 DWS）。省略时按 Token endpoint 推断，未匹配则用 `standard`；显式值必须与 endpoint 协议匹配 |
| `access_token` | `INIT_BY_ACCESS_TOKEN` 时必填；仅写入 |
| `expires_at` | Access Token 到期时间，RFC 3339；`INIT_BY_ACCESS_TOKEN` 时必填 |
| `refresh.client_id` | OAuth 客户端 ID |
| `refresh.token_endpoint` | HTTPS Token endpoint，服务端 provider 配置可补齐 |
| `refresh.token_endpoint_auth.type` | `none` / `client_secret_basic` / `client_secret_post` |
| `refresh.token_endpoint_auth.client_secret` | basic/post 方式必填；仅写入 |
| `refresh.refresh_token` | 需要自动刷新时传入；首次浏览器授权不传；仅写入 |
| `refresh.expires_at` | Refresh Token 到期时间，RFC 3339 |
| `refresh.scope` / `refresh.resource` | 后续刷新使用的权限范围与目标资源 |
| `authorization.authorization_endpoint` | HTTPS 授权页地址，不允许附带已有 query 参数 |
| `authorization.redirect_uri` | 平台回调 URL，可省略由服务端补齐；显式传入必须与平台配置一致 |
| `authorization.scope` | 初次授权权限；`standard` 必须提供有效值 |
| `authorization.pkce_enabled` | `standard` 默认 `true`；`dingtalk` 固定关闭 |

省略整个 `refresh` 表示不启用自动刷新；首次浏览器授权必须同时提供 `refresh` 与 `authorization`。

**钉钉 DWS 首次授权约束**（`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID`）：

- `refresh.token_endpoint_auth.type` 必须为 `client_secret_post`；
- `authorization.pkce_enabled` 省略或传 `false`，传 `true` 会被拒绝；
- `authorization.scope` 省略时默认 `openid corpid`，**空字符串不等同于省略**；
- 不支持传入 `refresh.scope`、`refresh.resource`、`authorization.resource`。

> **注意**：创建文档将 `refresh.expires_at` 标为"提交 `refresh` 对象时必填"，但同页"首次浏览器授权"示例的 `refresh` 中并未包含该字段，且字段说明又写"首次浏览器授权不传"。首次授权场景建议按示例不传，其余场景务必传入 RFC 3339 时间。

## 使用方式

### 创建环境变量密钥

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

### 创建 OAuth 密钥（托管已有 Token）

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

首次浏览器授权改为 `mode=INIT_BY_CLIENT_ID_SECRET_ID`，不传 `access_token`/`expires_at`/`refresh_token`，补充 `authorization` 对象。此时响应 `status=waiting_auth`，并返回 `authorization_url` 与 `authorization_expires_at`，需引导用户在窗口期内完成授权。完整参数与三种请求示例见 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)。

### 查询与分页

```bash
# 单个
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 列表
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

列表查询参数：`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（游标，取上一次响应的 `next_page`）。响应为 `data` 数组 + `next_page`（无更多数据时为 `null`），数组元素字段与获取接口一致，详见 [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md)。

### 更新

`auth.type` 与 `auth.secret_name` 不可修改；省略敏感字段表示保留原值。OAuth 更新的核心规则（适用于 `INIT_BY_ACCESS_TOKEN`）：

| 请求方式 | 实际行为 |
| --- | --- |
| 省略整个 `auth` | 保留已有认证数据 |
| 省略 `auth.access_token` | 保留原 Access Token |
| 显式传空字符串 `access_token` | 拒绝更新（空串不表示保留） |
| 省略 `auth.expires_at` | 保留原到期时间 |
| 省略整个 `auth.refresh` | 保留原刷新配置与材料 |
| 显式传 `"refresh": null` | 移除刷新配置，停止自动刷新 |
| 提交 `auth.refresh` 对象 | 必须带齐 `client_id`、`token_endpoint`、`token_endpoint_auth.type`；**不做递归增量合并** |
| 已有刷新配置，对象中省略 `refresh_token` / `client_secret` | 通常保留原值（认证方式变更时仍需满足材料校验） |
| 首次添加刷新配置 | 必须提供 Refresh Token 及认证方式要求的 Client Secret |
| 对象中省略 `expires_at` / `scope` / `resource` | **不会**自动保留原值 |

已有刷新配置的凭据继续提交刷新配置时，`refresh.client_id` 与 `refresh.token_endpoint` 必须与原值一致，否则拒绝更新。提交新 `refresh` 对象时，需要保留的 `expires_at`、`scope`、`resource` 必须一并传入。

**钉钉 DWS 重新扫码**是唯一允许在更新中使用 `INIT_BY_CLIENT_ID_SECRET_ID` 的场景：

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "auth": {
      "type": "env_oauth",
      "mode": "INIT_BY_CLIENT_ID_SECRET_ID",
      "provider": "dingtalk",
      "authorization": {
        "authorization_endpoint": "https://login.dingtalk.com/oauth2/auth",
        "scope": "openid corpid",
        "pkce_enabled": false
      }
    }
  }'
```

该模式忽略请求中的 `access_token`、`refresh.refresh_token` 及两者过期时间，沿用已托管的 Token；只有扫码并回调成功后才替换同一 `credential_id` 的 Token。通用 OAuth 更新不接受 `INIT_BY_CLIENT_ID_SECRET_ID` 或 `authorization`。规则全文见 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)。

### 归档与删除

```bash
# 归档：停止注入会话，仍可查询，status=archived，archived_at 被赋值
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/vcrd_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 删除：逻辑删除，不可恢复
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

归档返回完整 Credential 对象（`status=archived`），见 [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md)；删除仅返回 `id`、`type=vault_credential_deleted`、`request_id`，见 [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md)。

## 状态与授权流程

`status` 取值：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。

- `active` 表示可用；`REAUTH_REQUIRED` 表示需要重新授权，客户端应据此触发处理。
- 历史 Credential 可能没有 `status`，无值时字段不返回，需做空值兼容。
- `authorization_url` 为条件返回字段：仅在创建响应、或满足条件的钉钉 DWS 更新响应中出现；**获取接口不返回**。判断本次是否有扫码入口，以响应是否包含 `authorization_url` 为准，而不是 `flow_id`（`flow_id` 可能来自已有授权记录）。
- `authorization_expires_at` 是浏览器授权窗口截止时间，与 `auth.expires_at`（Access Token 到期）、`auth.refresh.expires_at`（Refresh Token 到期）含义不同，不要混用。
- 更新不会仅因生成授权链接就把状态改为 `waiting_auth`；`REAUTH_REQUIRED` 也不会仅因调用更新而恢复 `active`，必须扫码成功。

> **注意**：更新接口在 `INIT_BY_ACCESS_TOKEN` 模式下按请求直接保存 Token，无需等待扫码；而钉钉 DWS 扫码模式在未完成回调前不会替换原 Token。两种模式的生效时机不同，集成时不要统一按"更新即生效"处理。

## 限制与注意事项

- **敏感值单向写入**：`secret_value`、`access_token`、`refresh_token`、`client_secret` 只在请求中传入，任何响应都不返回。
- **不可变字段**：`auth.type`、`auth.secret_name` 创建后不可修改；更新时尝试修改会返回 409。
- **命名唯一性**：同一 Vault 内 `secret_name` 重复，创建返回 409（"该Vault下已存在相同变量名称的凭证"）。
- **域名白名单**：`allowed_hosts` 最多 10 项，只有命中白名单的请求才会被替换为真实密钥；`*` 放开全部域名，生产环境慎用。
- **注入位置**：仅请求头生效，body/query 占位符不替换。
- **时间格式**：`auth.expires_at`、`auth.refresh.expires_at` 必须为 RFC 3339，格式不符返回校验错误；`created_at`/`updated_at`/`archived_at` 为 ISO 8601。
- **provider 匹配**：`provider=standard` 搭配钉钉 Token endpoint 可能在授权或刷新阶段被拒绝。
- **删除不可恢复**，仅需临时停用时使用归档。
- **分页游标**：`page` 必须取自上一次响应的 `next_page`，不要自行构造。

## 错误码

| 状态码 | 场景 | 涉及接口 |
| --- | --- | --- |
| 400 | 参数校验失败（OAuth 参数非法、模式不支持、分页参数非法、必填缺失） | 创建 / 列出 / 更新 / 归档 / 删除 |
| 401 | API Key 无效 | 全部 |
| 404 | Credential 不存在 | 获取 / 更新 |
| 409 | `secret_name` 重复或不可修改、并发操作冲突 | 创建 / 更新 |

> **注意**：各文档错误码表粒度不一致——归档与删除文档给出了具体 `code`（`InvalidParameter`、`InvalidApiKey`），其余文档仅列 HTTP 状态与场景，并声明"具体 `code` 和 `message` 以实际网关返回为准"。错误处理请以 HTTP 状态码为主判据，`code` 仅作辅助日志。

## 来源文档

- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)
- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)



# managed agents api credential api

Credential API 用于管理 Vault（保险箱）内的具体密钥，提供创建、获取、列出、更新、归档与删除六个操作。密钥以环境变量形式注入 Agent 会话，支持 `environment_variable`（静态密钥）和 `env_oauth`（OAuth Access Token 托管）两种认证类型。所有敏感值（`secret_value`、`access_token`、`refresh_token`、`client_secret`）仅写入时传入，任何响应中都不返回。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults/{vault_id}/credentials` | 在指定 Vault 内新建密钥 |
| 获取 | `GET /vaults/{vault_id}/credentials/{credential_id}` | 查询单个密钥详情 |
| 列出 | `GET /vaults/{vault_id}/credentials` | 分页列出 Vault 下全部密钥 |
| 更新 | `POST /vaults/{vault_id}/credentials/{credential_id}` | 更新属性或替换 Token |
| 归档 | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 停止注入但保留可查询 |
| 删除 | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 逻辑删除，不可恢复 |

完整目录见 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。调用前需完成 Endpoint 与鉴权配置（API 总览与认证），请求头统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`，Base URL 为 `$AGENTSTUDIO_URL`。

ID 格式约定：Vault 为 `vlt_xxx`，Credential 为 `vcrd_xxx`，授权流程为 `voaf_xxx`。

## 支持的认证类型

### environment_variable

静态环境变量密钥，适用于第三方 API Key 等固定凭证。核心字段：

- `auth.type`：`environment_variable`
- `auth.secret_name`：环境变量名，须匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`，**创建后不可修改**，同一 Vault 内不可重复
- `auth.secret_value`：密钥值，必填，仅写入

### env_oauth

OAuth Access Token 托管，支持自动刷新与浏览器授权。通过 `mode` 区分初始化方式：

| mode | 用途 | 必填材料 |
| --- | --- | --- |
| `INIT_BY_ACCESS_TOKEN`（默认） | 托管已有 Token | `access_token` + `expires_at`；按需配置 `refresh` 启用自动刷新 |
| `INIT_BY_CLIENT_ID_SECRET_ID` | 首次浏览器授权获取 Token | `refresh` + `authorization`，不传 `access_token` / `expires_at` |

`provider` 表示协议适配类型：通用 OAuth 填 `standard`，钉钉 DWS 显式填 `dingtalk`。省略时服务端根据已配置的 Token endpoint 推断，未匹配则用 `standard`。显式指定的 `provider` 必须与 endpoint 所属协议匹配，否则授权或刷新可能被拒绝。

## 关键参数

### 网络策略与注入位置（两种类型均必填）

```json
"networking": { "allowed_hosts": ["api.example.com", "*.example.com"] },
"injection_location": { "header": true }
```

- `allowed_hosts`：只有发往列表内域名的请求才会被替换为真实密钥。支持 `*.example.com` 通配子域，最多 10 个；填 `*` 对全部域名生效。
- `injection_location.header`：固定传 `true`。**替换位置仅为请求头**，请求体与查询参数中的占位符不会被替换。

### OAuth refresh 对象

| 字段 | 必填性 | 说明 |
| --- | --- | --- |
| `client_id` | 必填 | OAuth 客户端 ID |
| `token_endpoint` | 条件必填 | HTTPS 地址；服务端 provider 配置可补齐 |
| `token_endpoint_auth.type` | 必填 | `none` / `client_secret_basic` / `client_secret_post` |
| `token_endpoint_auth.client_secret` | 条件必填 | basic 或 post 时必填，仅写入 |
| `refresh_token` | 条件必填 | 首次浏览器授权不传；需要自动刷新时传入 |
| `expires_at` | 必填 | Refresh Token 到期时间，RFC 3339；提交 `refresh` 对象时必填 |
| `scope` / `resource` | 可选 | 后续刷新使用的权限范围与目标资源 |

省略整个 `refresh` 表示不启用自动刷新。

### OAuth authorization 对象（首次浏览器授权）

- `authorization_endpoint`：HTTPS 授权页地址，不允许附带已有 query 参数
- `redirect_uri`：可省略由服务端补齐；显式传入必须与平台配置一致
- `scope`：`standard` 需提供有效值；`dingtalk` 省略时默认 `openid corpid`（空字符串不等同于省略）
- `pkce_enabled`：`standard` 默认 `true`；`dingtalk` 固定关闭，传 `true` 会被拒绝

### 钉钉 DWS 特殊约束

`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID` 时：

- `refresh.token_endpoint_auth.type` 必须为 `client_secret_post`
- `authorization.pkce_enabled` 只能省略或传 `false`
- 不支持传入 `refresh.scope`、`refresh.resource`、`authorization.resource`

详细字段定义与三种创建场景的完整示例见 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)。

### 其他通用字段

- `display_name`：可读名称，最大 255 字符
- `metadata`：业务自定义键值对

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
      "networking": { "allowed_hosts": ["api.example.com"] },
      "injection_location": { "header": true }
    }
  }'
```

### 托管已有 OAuth Token 并启用自动刷新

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
        "token_endpoint_auth": {
          "type": "client_secret_post",
          "client_secret": "example-client-secret"
        }
      }
    }
  }'
```

首次浏览器授权成功后，创建响应返回 `status=waiting_auth`、`flow_id`、`authorization_url` 与 `authorization_expires_at`，需引导用户在授权窗口截止前打开链接完成授权。

### 分页列出

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

查询参数：`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（游标，取上一次响应的 `next_page`）。响应为 `data` 数组 + `next_page`，`next_page` 为 `null` 表示无更多数据，详见 [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md)。

### 更新语义（非递归 PATCH）

更新接口不得改变 `auth.type` 与 `auth.secret_name`。已有刷新配置时继续提交 `refresh`，`client_id` 与 `token_endpoint` 必须与原值一致，否则拒绝更新。

| 请求方式 | 实际行为 |
| --- | --- |
| 省略整个 `auth` | 保留已有认证数据 |
| 省略 `auth.access_token` | 保留原 Access Token |
| 显式传空字符串 `access_token` | 拒绝更新，不能用空串表示保留 |
| 省略整个 `auth.refresh` | 保留原刷新配置与材料 |
| 显式传 `"refresh": null` | 移除刷新配置，停止自动刷新 |
| 提交 `refresh` 对象 | 必须带齐 `client_id`、`token_endpoint`、`token_endpoint_auth.type`；不做递归增量合并 |
| `refresh` 对象中省略 `refresh_token` / `client_secret` | 通常保留原值（认证方式变化时需满足新材料校验） |
| `refresh` 对象中省略 `expires_at` / `scope` / `resource` | **不会**自动保留原值 |

> **注意**：`refresh` 不是任意子字段都可独立 PATCH 的对象。提交新的 `refresh` 对象时，需要保留的 `expires_at`、`scope`、`resource` 必须一起传入，否则会被清空。完整规则表见 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)。

### 钉钉 DWS 重新扫码

仅钉钉 DWS 支持在更新时使用 `INIT_BY_CLIENT_ID_SECRET_ID`，用于生成可选的重新扫码入口：

- 该模式忽略请求中的 `access_token`、`refresh.refresh_token` 及两者过期时间，沿用已托管的 Token；只有扫码回调成功后才替换同一 `credential_id` 的 Token
- 通用 OAuth 更新不接受 `INIT_BY_CLIENT_ID_SECRET_ID` 或 `authorization`
- 需要直接更新 Token 或期限时，改用 `INIT_BY_ACCESS_TOKEN`，提交的 Token 按更新请求立即保存

### 归档与删除

- 归档：`POST .../archive`，无请求体。归档后不再注入会话但仍可查询，`status` 变为 `archived`，`archived_at` 记录归档时间。
- 删除：`DELETE .../{credential_id}`，逻辑删除且**不可恢复**。响应仅含 `id`、`type=vault_credential_deleted`、`request_id`。

## 状态机与授权字段

`status` 取值：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。

- `active` 表示可用；`REAUTH_REQUIRED` 表示需要重新授权，客户端应据此触发处理流程
- 历史 Credential 可能没有 `status`，无值时不返回，代码需容忍字段缺失
- `authorization_url` 是**条件返回字段**：仅在创建响应或钉钉 DWS 更新响应中可能出现，[获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) 接口不返回。判断本次是否有扫码入口，以响应是否包含 `authorization_url` 为准，不要依赖 `flow_id`（它可能来自已有授权记录）
- `authorization_expires_at` 是浏览器授权窗口截止时间，**不是** Access Token 或 Refresh Token 的到期时间，三者不要混用

> **注意**：更新不会仅因生成授权链接就把状态改为 `waiting_auth`；原状态为 `REAUTH_REQUIRED` 时也不会仅因调用更新就恢复 `active`，必须重新扫码成功。未扫码、取消授权或链接过期都不会替换原 Token。

## 限制和注意事项

- `secret_name` 创建后不可修改，同一 Vault 内重复会返回 409（"该Vault下已存在相同变量名称的凭证"）
- `allowed_hosts` 最多 10 项；密钥只替换请求头，请求体与查询参数中的占位符不生效
- 所有 `expires_at` 必须为 RFC 3339 格式，格式不符返回校验错误；`auth.expires_at` 在 `INIT_BY_ACCESS_TOKEN` 时必填，`auth.refresh.expires_at` 在提交 `refresh` 对象时必填
- `provider=standard` 搭配钉钉 Token endpoint 可能在授权或刷新时被拒绝，务必显式声明正确的 `provider`
- 敏感字段一律不回显，无法通过读取接口找回已写入的密钥值，请在业务侧自行保管备份
- 删除不可恢复；若只是临时停用，优先使用归档

> **注意**：部分响应示例的 `injection_location` 中出现 `"body": false`，但请求体参数定义中仅有 `header` 一个字段，且文档明确说明请求体占位符不会被替换。请以参数定义为准，不要依赖 `body` 字段进行注入配置。

> **注意**：各接口错误码表的粒度不一致——创建/获取/列出/更新仅列出 HTTP 状态与场景，归档/删除给出了具体 `code`（如 `InvalidParameter`、`InvalidApiKey`）。实际 `code` 与 `message` 以网关返回为准，建议按 HTTP 状态码做兜底处理。

### 常见错误码

| 状态码 | 场景 | 涉及接口 |
| --- | --- | --- |
| 400 | 参数校验失败（OAuth 参数非法、模式不支持、分页参数非法） | 创建、更新、列出、归档、删除 |
| 401 | API Key 无效 | 全部 |
| 404 | Credential 不存在 | 获取、更新 |
| 409 | `secret_name` 重复或不可修改、并发操作冲突 | 创建、更新 |

## 来源文档

- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)
- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)



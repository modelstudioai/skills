# managed agents api credential api

Credential API 用于管理 Vault（保险箱）内的具体密钥，提供创建、获取、列出、更新、归档与删除六个操作。密钥以环境变量形式注入 Agent 会话，支持 `environment_variable`（静态密钥）和 `env_oauth`（OAuth Access Token 托管）两种认证类型，并通过域名白名单限制真实密钥的替换范围。所有敏感值（`secret_value`、`access_token`、`refresh_token`、`client_secret`）仅写入时传入，响应中一律脱敏。

## 接口一览

调用前需完成 Endpoint 与鉴权配置（Bearer `$DASHSCOPE_API_KEY`），基础地址为 `$AGENTSTUDIO_URL`。完整能力说明见 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults/{vault_id}/credentials` | 在指定 Vault 内新建密钥 |
| 获取 | `GET /vaults/{vault_id}/credentials/{credential_id}` | 查询单个密钥详情 |
| 列出 | `GET /vaults/{vault_id}/credentials` | 游标分页列出 Vault 下密钥 |
| 更新 | `POST /vaults/{vault_id}/credentials/{credential_id}` | 更新属性或轮换 Token |
| 归档 | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 停止注入但保留可查询 |
| 删除 | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 逻辑删除，不可恢复 |

ID 格式：Vault 为 `vlt_xxx`，Credential 为 `vcrd_xxx`，授权流程为 `voaf_xxx`。注意更新使用 `POST` 而非 `PUT`/`PATCH`。

## 认证类型与关键参数

### environment_variable

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `auth.type` | 是 | 固定 `environment_variable` |
| `auth.secret_name` | 是 | 环境变量名，须匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`，创建后不可修改 |
| `auth.secret_value` | 是 | 密钥值，仅写入 |
| `auth.networking.allowed_hosts` | 是 | 允许替换真实密钥的域名，最多 10 个，支持 `*.example.com`；填 `*` 对全部域名生效 |
| `auth.injection_location.header` | 否 | 请求头替换开关，固定传 `true` |
| `display_name` | 否 | 可读名称，最长 255 字符 |
| `metadata` | 否 | 业务自定义键值对 |

同一 Vault 内 `secret_name` 不可重复，重复返回 409。

### env_oauth

在通用字段基础上增加 OAuth 相关配置，详见 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)。

- `mode`：`INIT_BY_ACCESS_TOKEN`（默认，托管已有 Token）或 `INIT_BY_CLIENT_ID_SECRET_ID`（浏览器授权获取）。
- `provider`：`standard`（通用 OAuth）或 `dingtalk`（钉钉 DWS）。省略时服务端按 Token endpoint 推断，未匹配则用 `standard`；显式值必须与 endpoint 协议匹配。
- `access_token` + `expires_at`：`INIT_BY_ACCESS_TOKEN` 时均必填，时间为 RFC 3339。
- `refresh`：自动刷新配置。`client_id`、`token_endpoint_auth.type` 必填；`token_endpoint` 可由服务端 provider 配置补齐；提交 `refresh` 对象时 `refresh.expires_at` 必填。省略整个 `refresh` 表示不启用自动刷新。
- `token_endpoint_auth.type`：`none` / `client_secret_basic` / `client_secret_post`，后两者需 `client_secret`。
- `authorization`：首次浏览器授权配置，含 `authorization_endpoint`（HTTPS，不允许附带 query 参数）、`scope`、可选 `redirect_uri`、`pkce_enabled`。

首次浏览器授权必须同时提供 `refresh` 与 `authorization`，且不传 `access_token`、`refresh_token` 及对应过期时间。

**钉钉 DWS 差异**（`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID`）：

- `token_endpoint_auth.type` 必须为 `client_secret_post`；
- `pkce_enabled` 固定关闭，传 `true` 被拒绝；
- `authorization.scope` 省略时默认 `openid corpid`，空字符串不等同于省略；
- 不支持 `refresh.scope`、`refresh.resource`、`authorization.resource`。

`standard` 的 `pkce_enabled` 省略时默认 `true`，且首次授权必须提供有效 `authorization.scope`。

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

### 托管已有 OAuth Token 并开启自动刷新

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

首次浏览器授权改为 `mode=INIT_BY_CLIENT_ID_SECRET_ID`，去掉 `access_token`/`expires_at`，补上 `authorization`。此时响应 `status=waiting_auth`，并返回 `flow_id`、`authorization_url`、`authorization_expires_at`，需引导用户在窗口期内完成授权。

### 分页列出

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

查询参数：`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（取上次响应的 `next_page`）。响应为 `data` 数组 + `next_page`，无更多数据时 `next_page` 为 `null`。字段语义参见 [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md)。

### 更新与轮换

`auth.type` 与 `auth.secret_name` 不可修改；省略敏感字段表示保留原值，显式传空字符串会被拒绝。OAuth 更新的关键规则（完整表格见 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)）：

- 已有刷新配置时，`refresh.client_id` 与 `refresh.token_endpoint` 必须与原值一致，否则拒绝更新；`client_secret` 可按规则更新。
- 提交 `refresh` 对象是**整体覆盖**而非递归增量合并：必须带齐 `client_id`、`token_endpoint`、`token_endpoint_auth.type`；需要保留的 `expires_at`、`scope`、`resource` 也要一并传入。
- 省略整个 `auth.refresh` 保留原配置；显式传 `"refresh": null` 移除刷新配置并停止自动刷新。
- 首次添加刷新配置需提供 Refresh Token 及认证方式要求的 Client Secret。
- 仅钉钉 DWS 支持更新时使用 `INIT_BY_CLIENT_ID_SECRET_ID` 生成重新扫码入口；该模式忽略请求中的 Token 与期限，沿用已托管值，只有扫码回调成功才替换同一 `credential_id` 的 Token。通用 OAuth 更新不接受该模式或 `authorization`。

### 归档与删除

归档后 `status=archived`、`archived_at` 被赋值，密钥不再注入会话但仍可查询（列表需 `include_archived=true`）。删除为逻辑删除且不可恢复，响应仅返回 `id`、`type=vault_credential_deleted`、`request_id`，参见 [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md)。

## 状态机与响应约定

`status` 取值：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。客户端据此判断是否需要处理授权：`active` 可用，`REAUTH_REQUIRED` 需重新授权。历史 Credential 可能没有 `status`，无值时字段不返回。

- `authorization_url` 仅在创建响应或钉钉 DWS 更新响应中条件返回，[获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) 接口不返回该字段。
- `flow_id` 可能来自已有授权记录，不代表本次新生成的流程；是否有本次扫码入口以响应是否含 `authorization_url` 为准。
- `authorization_expires_at` 是授权窗口截止时间，与 `auth.expires_at`（Access Token）、`auth.refresh.expires_at`（Refresh Token）含义不同，勿混用。
- 更新不会仅因生成授权链接就把状态改为 `waiting_auth`；`REAUTH_REQUIRED` 也不会仅因更新恢复 `active`，需扫码成功。

> **注意**：`injection_location` 文档明确只支持请求头替换（`header` 固定传 `true`），请求体与查询参数中的占位符不会被替换；但部分响应示例仍出现 `"body": false` 字段。请以文档描述为准，不要依赖 body 注入能力。

> **注意**：错误码表述在各接口间不一致——创建/获取/列出/更新只给出 HTTP 状态与场景，并声明"具体 `code` 和 `message` 以实际网关返回为准"；而归档与删除给出了固定 `InvalidParameter`、`InvalidApiKey`。集成时建议按 HTTP 状态码分支处理，不要硬编码错误码字符串。

## 限制与注意事项

- `secret_name` 创建后不可修改，同 Vault 内唯一（冲突返回 409）；`auth.type` 同样不可变更，需要切换类型请新建密钥。
- `allowed_hosts` 最多 10 项；使用 `*` 会让密钥对任意域名生效，生产环境应显式收敛域名。
- 所有 `expires_at` 必须为 RFC 3339，格式不符直接返回校验错误。
- `provider=standard` 搭配钉钉 Token endpoint 可能在授权或刷新阶段被拒绝，务必保持 provider 与 endpoint 协议一致。
- 敏感值不可读回，轮换时需由调用方自行持有明文；更新时不要用空字符串表达"保留原值"，应直接省略字段。
- 常见状态码：400 参数/分页校验失败，401 API Key 无效，404 Credential 不存在，409 `secret_name` 冲突或并发操作冲突。

## 来源文档

- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)



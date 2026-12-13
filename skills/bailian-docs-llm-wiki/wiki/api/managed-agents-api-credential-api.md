# managed agents api credential api

Credential（密钥）API 用于管理 Vault 保险箱内的具体密钥，提供创建、获取、列出、更新、归档与删除六个操作。认证类型支持 `environment_variable`（静态环境变量密钥）和 `env_oauth`（OAuth Access Token 托管），两者均以环境变量形式注入 Agent 会话，敏感值只写不读。本文汇总各接口的路径、关键参数、OAuth 授权模式与更新语义，便于集成时快速查阅。

## 前提与通用约定

- 已完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`），参见 API 总览与认证。
- 所有接口均挂在 Vault 之下：`vault_id` 格式 `vlt_xxx`，`credential_id` 格式 `vcrd_xxx`。
- 对象 `type` 固定为 `vault_credential`；删除响应例外，为 `vault_credential_deleted`。
- `secret_value`、`access_token`、`refresh_token`、`client_secret` 仅在写入时传入，任何响应中都不返回。

接口清单见 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /vaults/{vault_id}/credentials` | 新建密钥，可返回浏览器授权链接 |
| 获取 | `GET /vaults/{vault_id}/credentials/{credential_id}` | 单个详情，敏感值脱敏 |
| 列出 | `GET /vaults/{vault_id}/credentials` | 游标分页 |
| 更新 | `POST /vaults/{vault_id}/credentials/{credential_id}` | 更新属性与认证材料 |
| 归档 | `POST /vaults/{vault_id}/credentials/{credential_id}/archive` | 停止注入，仍可查询 |
| 删除 | `DELETE /vaults/{vault_id}/credentials/{credential_id}` | 逻辑删除，不可恢复 |

> **注意**：更新使用 `POST` 而非 `PATCH`/`PUT`，且 `auth.refresh` 不做递归增量合并，语义上不是标准 PATCH，详见下文更新规则。

## 关键参数

### 公共 auth 字段

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| `auth.type` | 是 | `environment_variable` 或 `env_oauth`，创建后不可修改 |
| `auth.secret_name` | 是 | 匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`；同一 Vault 内唯一；创建后不可修改 |
| `auth.secret_value` | 条件 | `type=environment_variable` 时必填，仅写入 |
| `auth.networking.allowed_hosts` | 是 | 最多 10 个；支持 `*.example.com` 通配子域；`*` 表示全部域名 |
| `auth.injection_location.header` | 可选 | 固定传 `true`，仅请求头会被替换 |
| `display_name` | 可选 | 最长 255 字符 |
| `metadata` | 可选 | 业务自定义键值对 |

只有发往 `allowed_hosts` 的请求才会把占位符替换为真实密钥；请求体与查询参数中的占位符不会被替换。完整字段定义见 [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md)。

> **注意**：`injection_location` 的请求体定义只有 `header`，但获取/列出/更新的响应示例中出现了 `"body": false`。该字段应视为只读的兼容性输出，写入时不要依赖它。

### OAuth 字段（`auth.type=env_oauth`）

- `mode`：`INIT_BY_ACCESS_TOKEN`（默认，托管已有 Token）或 `INIT_BY_CLIENT_ID_SECRET_ID`（浏览器授权获取 Token）。
- `provider`：`standard`（通用 OAuth）或 `dingtalk`（钉钉 DWS）。省略时服务端按 Token endpoint 推断，未匹配则用 `standard`；显式值必须与 endpoint 协议匹配。
- `access_token` + `expires_at`：`INIT_BY_ACCESS_TOKEN` 时必填，RFC 3339 格式。
- `refresh`：`client_id`（必填）、`token_endpoint`（HTTPS，可由服务端 provider 配置补齐）、`token_endpoint_auth.type`（`none` / `client_secret_basic` / `client_secret_post`）、`client_secret`、`refresh_token`、`expires_at`、`scope`、`resource`。省略整个 `refresh` 表示不启用自动刷新。
- `authorization`：仅 `INIT_BY_CLIENT_ID_SECRET_ID` 使用，含 `authorization_endpoint`（HTTPS，不允许附带已有 query）、`redirect_uri`、`scope`、`resource`、`pkce_enabled`。

首次浏览器授权必须同时提供 `refresh` 与 `authorization`。

**钉钉 DWS 专属约束**（`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID`）：

- `refresh.token_endpoint_auth.type` 必须为 `client_secret_post`；
- `authorization.pkce_enabled` 省略或 `false`，传 `true` 被拒绝；
- `authorization.scope` 省略时默认 `openid corpid`，空字符串不等同于省略；
- 不支持 `refresh.scope`、`refresh.resource`、`authorization.resource`。

通用 OAuth（`standard`）首次授权必须提供有效的 `authorization.scope`，`pkce_enabled` 省略时默认 `true`。

> **注意**：创建文档声明"提交 `refresh` 对象时 `refresh.expires_at` 必填"，但同文档的"OAuth：首次浏览器授权"请求示例并未携带该字段。首次授权场景下 Token 尚未获取，建议以示例为准并在托管已有 Token 时始终显式传入 `expires_at`。

### 状态与授权字段

`status` 取值：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。`active` 表示可用，`REAUTH_REQUIRED` 表示需要重新授权。

- `flow_id`：关联的授权流程标识，可能来自历史记录，不代表本次新生成的流程。
- `authorization_url`：**仅在创建响应或钉钉 DWS 更新响应中条件返回**，获取接口不返回。
- `authorization_expires_at`：授权窗口截止时间，**不是** Access Token / Refresh Token 的到期时间。

> **注意**：`status` 枚举中 `REAUTH_REQUIRED` 为大写，其余为小写，做状态判断时不要统一转小写后比较。历史 Credential 可能没有 `status`，无值时字段不返回，客户端需容忍缺失。

## 使用方式

### 创建静态环境变量密钥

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

关键字段：`mode=INIT_BY_ACCESS_TOKEN`、`access_token`、`expires_at`，以及完整的 `refresh`（`client_id`、`refresh_token`、`expires_at`、`token_endpoint`、`token_endpoint_auth`）。省略 `refresh` 即不自动刷新。

### 首次浏览器授权

提交 `mode=INIT_BY_CLIENT_ID_SECRET_ID` + `refresh` + `authorization`，响应 `status=waiting_auth`，并返回 `flow_id`、`authorization_url`、`authorization_expires_at`。引导用户在窗口期内打开链接完成授权，随后轮询获取接口直到 `status=active`。

### 分页列出

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

| 查询参数 | 默认 | 说明 |
| --- | --- | --- |
| `include_archived` | `false` | 是否包含已归档项 |
| `limit` | 20 | 每页数量，最大 100 |
| `page` | — | 游标，取上次响应的 `next_page` |

响应为 `data` 数组 + `next_page`（无更多数据时为 `null`）。字段语义与获取接口一致，见 [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md)。

### 更新语义（重点）

`auth.type` 与 `auth.secret_name` 不可修改。`INIT_BY_ACCESS_TOKEN` 模式下的行为：

| 请求方式 | 实际行为 |
| --- | --- |
| 省略整个 `auth` | 保留已有认证数据 |
| 省略 `auth.access_token` | 保留原 Access Token |
| 显式传空字符串 `access_token` | 拒绝更新 |
| 省略 `auth.expires_at` | 保留原到期时间 |
| 省略整个 `auth.refresh` | 保留原刷新配置与材料 |
| 显式 `"refresh": null` | 移除刷新配置，停止自动刷新 |
| 提交 `refresh` 对象 | 必须带齐 `client_id`、`token_endpoint`、`token_endpoint_auth.type`；不做递归增量合并 |
| 已有刷新配置，对象内省略 `refresh_token` / `client_secret` | 通常保留原值（认证方式变更时仍需满足材料校验） |
| 首次添加刷新配置 | 必须提供 Refresh Token 及认证方式要求的 Client Secret |
| 提交 `refresh` 对象但省略 `expires_at` / `scope` / `resource` | **不会**保留原值 |

已有刷新配置时，`refresh.client_id` 与 `refresh.token_endpoint` 必须与原值一致，否则拒绝更新。因此提交新的 `refresh` 对象时，需要保留的 `expires_at`、`scope`、`resource` 必须一并回传，详见 [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md)。

**钉钉 DWS 重新扫码**：仅钉钉 DWS 支持在更新时使用 `INIT_BY_CLIENT_ID_SECRET_ID`，用于生成可选的重新扫码入口。该模式忽略请求中的 `access_token`、`refresh.refresh_token` 及其过期时间，沿用已托管材料；只有扫码并回调成功后才替换同一 `credential_id` 的 Token。通用 OAuth 更新不接受该模式或 `authorization` 字段。

> **注意**：更新不会仅因生成授权链接就把状态改为 `waiting_auth`；原状态为 `REAUTH_REQUIRED` 时也不会仅因调用更新而恢复 `active`，必须重新扫码成功。是否提供本次扫码入口以响应是否包含 `authorization_url` 为准，不要依赖 `flow_id` 判断。

### 归档与删除

- 归档：`POST .../archive`，归档后不再注入会话但仍可查询，`status=archived` 且 `archived_at` 被置值。
- 删除：`DELETE .../{credential_id}`，逻辑删除且不可恢复，响应仅含 `id`、`type=vault_credential_deleted`、`request_id`。

## 错误码

| 状态码 | 典型场景 | 涉及接口 |
| --- | --- | --- |
| 400 | 参数校验失败、OAuth 参数非法、模式不支持、分页参数非法 | 创建 / 更新 / 列出 / 归档 / 删除 |
| 401 | API Key 无效 | 全部 |
| 404 | Credential 不存在 | 获取 / 更新 |
| 409 | 同一 Vault 内 `secret_name` 重复；`secret_name` 不可修改；并发冲突 | 创建 / 更新 |

创建时 `secret_name` 冲突返回 409，message 为"该Vault下已存在相同变量名称的凭证"。

> **注意**：各接口错误码文档粒度不一致——归档与删除给出了具体 `code`（`InvalidParameter`、`InvalidApiKey`），其余接口明确说明"具体 `code` 和 `message` 以实际网关返回为准"。集成时请以 HTTP 状态码为主判据，不要硬编码 `code` 字符串。此外列出接口未列举 404，Vault 不存在时的行为需实测确认。

## 限制与注意事项

1. `secret_name` 创建后不可修改，且在 Vault 内唯一；命名需以字母开头，仅含字母、数字、下划线。
2. `allowed_hosts` 最多 10 项；使用 `*` 会对全部域名生效，生产环境应显式收敛域名列表。
3. 密钥只注入请求头，请求体与查询参数中的占位符不会被替换。
4. 所有敏感值只写不读，更新时"省略即保留"，但 `refresh` 对象内的 `expires_at`、`scope`、`resource` 例外，必须显式回传。
5. `authorization_url` 只在创建响应和钉钉 DWS 更新响应中条件返回，需在收到时立即持久化或引导用户，后续无法通过获取接口补取。
6. 区分三类时间：`auth.expires_at`（Access Token）、`auth.refresh.expires_at`（Refresh Token）、`authorization_expires_at`（授权窗口）。
7. 归档是可逆的停用手段（不再注入但可查询），删除不可恢复；下线密钥优先归档。
8. 时间字段写入要求 RFC 3339，响应中的 `created_at` / `updated_at` 为 ISO 8601，示例中同时存在 `Z` 与 `+08:00` 两种偏移写法，解析时需兼容时区偏移。

## 来源文档

- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)



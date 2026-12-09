# managed agents api credential api

Credential API 用于管理 Vault（保险箱）内的具体密钥条目，提供创建、查询、列出、更新、归档与删除六类操作。每个 Credential 通过 `auth` 描述认证信息，支持 `environment_variable`（静态环境变量密钥）和 `env_oauth`（OAuth Access Token 托管）两种类型，均以环境变量形式注入 Agent 会话，并在请求发出时按网络策略替换为真实密钥。所有敏感值（`secret_value`、`access_token`、`refresh_token`、`client_secret`）仅写入时传入，响应中一律脱敏。

## 前提与鉴权

调用前需完成 Endpoint 与鉴权配置（参见 Managed Agents API 总览与认证）。请求统一使用 Bearer Token：

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- `vault_id`：格式 `vlt_xxx`
- `credential_id`：格式 `vcrd_xxx`

## 接口一览

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) | `POST /vaults/{vault_id}/credentials` | 在指定 Vault 中创建密钥 |
| [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) | `GET /vaults/{vault_id}/credentials/{credential_id}` | 获取详情，敏感值脱敏 |
| [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) | `GET /vaults/{vault_id}/credentials` | 分页列出 |
| [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) | `POST /vaults/{vault_id}/credentials/{credential_id}` | 更新名称、auth、metadata |
| [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) | `POST .../{credential_id}/archive` | 软归档，不再注入会话 |
| [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) | `DELETE .../{credential_id}` | 逻辑删除，不可恢复 |

完整索引见 [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md)。

## 支持的认证类型

### environment_variable（静态密钥）

将固定字符串以环境变量形式注入会话，适用于第三方 API Key。核心字段：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `auth.type` | 是 | `environment_variable` |
| `auth.secret_name` | 是 | 环境变量名，须匹配 `^[a-zA-Z][a-zA-Z0-9_]*$`，**创建后不可修改** |
| `auth.secret_value` | 是 | 密钥明文，仅写入，不返回 |
| `auth.networking.allowed_hosts` | 是 | 允许替换真实密钥的域名列表，最多 10 个，支持 `*.example.com` 通配子域；填 `*` 对全部域名生效 |
| `auth.injection_location.header` | 可选 | 固定传 `true` |
| `display_name` | 否 | 可读名称，最大 255 字符 |
| `metadata` | 否 | 业务自定义键值对 |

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

> **注意**：`injection_location` 目前仅支持请求头替换。部分响应示例中出现 `"body": false`，但请求体与查询参数中的占位符不会被替换，不要依赖该字段实现 body 注入。

### env_oauth（OAuth Token 托管）

由 `mode` 决定初始化方式，由 `provider` 决定协议适配：

| 字段 | 取值 | 说明 |
| --- | --- | --- |
| `auth.mode` | `INIT_BY_ACCESS_TOKEN`（默认） | 托管已有 Access Token |
| | `INIT_BY_CLIENT_ID_SECRET_ID` | 通过浏览器授权获取 Token |
| `auth.provider` | `standard` / `dingtalk` | 省略时服务端按 Token endpoint 推断，未匹配则用 `standard` |

**托管已有 Token**：必须提供 `access_token` 与 `expires_at`（RFC 3339）；`refresh` 按需配置以启用自动刷新。

**首次浏览器授权**：不传 `access_token` / `expires_at` / `refresh_token`，必须同时提供 `refresh` 与 `authorization`。创建响应返回 `authorization_url`、`flow_id`、`authorization_expires_at`，`status` 为 `waiting_auth`，引导用户在窗口期内完成授权。

`refresh` 关键子字段：`client_id`（必填）、`token_endpoint`（HTTPS，可由服务端 provider 配置补齐）、`token_endpoint_auth.type`（`none` / `client_secret_basic` / `client_secret_post`）、`client_secret`（basic/post 时必填）、`refresh_token`、`expires_at`（提交 `refresh` 对象时必填）、可选 `scope` / `resource`。

`authorization` 关键子字段：`authorization_endpoint`（HTTPS，不允许附带已有 query 参数）、`redirect_uri`（可省略由服务端补齐，显式传入须与平台配置一致）、`scope`、`pkce_enabled`、可选 `resource`。

#### 钉钉 DWS 的特殊约束

`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID` 时：

- `refresh.token_endpoint_auth.type` 必须为 `client_secret_post`
- `authorization.pkce_enabled` 省略或传 `false`，传 `true` 会被拒绝
- `authorization.scope` 省略时默认 `openid corpid`，**空字符串不等同于省略**
- 不支持传入 `refresh.scope`、`refresh.resource`、`authorization.resource`

通用 OAuth（`standard`）首次授权仍必须提供有效的 `authorization.scope`，`pkce_enabled` 省略时默认 `true`。显式指定的 `provider` 必须与 endpoint 所属协议匹配，`standard` 搭配钉钉 Token endpoint 可能在授权或刷新时被拒绝。

## 状态机

`status` 取值：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。

- `active`：可用
- `waiting_auth` / `authorizing`：等待或正在浏览器授权
- `REAUTH_REQUIRED`：需要重新授权
- `archived`：已归档，不再注入会话但仍可查询

> **注意**：历史 Credential 可能没有 `status` 字段，无值时不返回。客户端需容忍该字段缺失，不要将其作为必然存在的判据。另注意 `REAUTH_REQUIRED` 为大写，与其余小写枚举值风格不一致，比较时应按字面精确匹配。

## 更新语义

更新接口的 `auth.type` 与 `auth.secret_name` **不可修改**。省略敏感字段表示保留原值，但 `refresh` 对象不是逐字段 PATCH：

| 请求方式 | 实际行为 |
| --- | --- |
| 省略整个 `auth` | 保留已有认证数据 |
| 省略 `auth.access_token` | 保留原 Access Token |
| 显式传空的 `auth.access_token` | 拒绝更新，空字符串不代表保留 |
| 省略整个 `auth.refresh` | 保留原刷新配置与材料 |
| 显式传 `"refresh": null` | 移除刷新配置，停止自动刷新 |
| 提交 `auth.refresh` 对象 | 必须带齐 `client_id`、`token_endpoint`、`token_endpoint_auth.type` |
| 提交 `refresh` 但省略 `refresh_token` / `client_secret` | 通常保留原值（认证方式变化时仍需满足材料校验） |
| 提交 `refresh` 但省略 `expires_at` / `scope` / `resource` | **不会**自动保留原值 |

已有刷新配置时，`refresh.client_id` 与 `refresh.token_endpoint` 必须与原值一致，否则拒绝更新。**提交新的 `refresh` 对象时，需要保留的 `expires_at`、`scope`、`resource` 必须一并传入。**

### 钉钉 DWS 重新扫码

仅钉钉 DWS 支持在更新时使用 `INIT_BY_CLIENT_ID_SECRET_ID`，用于生成可选的重新扫码入口：

- 该模式忽略请求中的 `access_token`、`refresh.refresh_token` 及两者过期时间，沿用已托管值；只有扫码回调成功后才替换同一 `credential_id` 的 Token
- 生成授权链接本身不会把状态改为 `waiting_auth`；`REAUTH_REQUIRED` 也不会仅因更新恢复为 `active`
- `authorization_url` 为条件返回字段，需具备可用的刷新配置、授权配置及适用状态，不保证每次更新都返回
- 通用 OAuth 更新不接受 `INIT_BY_CLIENT_ID_SECRET_ID` 或 `authorization`

需要直接更新 Token 或期限时，使用 `INIT_BY_ACCESS_TOKEN`。

## 分页与生命周期

列出接口查询参数：`include_archived`（默认 `false`）、`limit`（默认 20，最大 100）、`page`（游标，取自上次响应的 `next_page`）。响应为 `{ data: [...], next_page, request_id }`，`next_page` 为 `null` 表示无更多数据。

- **归档**：软操作，`status` 变为 `archived` 并设置 `archived_at`，不再注入会话，仍可查询；默认列表不含归档项，需显式 `include_archived=true`
- **删除**：逻辑删除且不可恢复，普通获取不再返回；响应体精简为 `{ id, type: "vault_credential_deleted", request_id }`

## 限制与注意事项

- 同一 Vault 内 `secret_name` 不可重复，重复创建返回 409「该Vault下已存在相同变量名称的凭证」
- `allowed_hosts` 最多 10 个；使用 `*` 会对全部域名生效，生产环境建议收敛到具体域名
- 所有时间字段填写时必须为 RFC 3339，格式不符返回校验错误
- `authorization_expires_at` 是浏览器授权窗口截止时间，**不是** Access Token 到期时间，二者不要混用
- `flow_id` 是凭据关联的授权流程标识，可能来自已有授权记录，不保证代表本次新生成的流程；判断是否有本次扫码入口应以响应是否包含 `authorization_url` 为准
- `authorization_url` 仅在创建响应或钉钉 DWS 更新响应中返回，[获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) 接口不返回，需在创建/更新时及时保存并分发

> **注意**：[删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) 与 [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) 的错误码表只列出 400 / 401，未列出资源不存在的 404；而获取、更新接口明确定义了 404。实际调用中应对 404 做防御性处理，具体 `code` 与 `message` 以网关返回为准。

## 常见错误码

| 状态码 | 场景 |
| --- | --- |
| 400 | 参数校验失败（OAuth 参数非法、模式不支持、分页参数非法、时间格式错误） |
| 401 | API Key 无效（`InvalidApiKey`） |
| 404 | Credential 不存在 |
| 409 | `secret_name` 在该 Vault 内已存在；更新时试图修改 `secret_name`；并发操作冲突 |

## 来源文档

- [Credential](../../raw/application-api-reference/managed-agents-api/credential-api.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-api)
- [获取 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-get.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-get)
- [创建 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-create.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-create)
- [更新 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-update.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-update)
- [删除 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-delete)
- [列出 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-list.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-list)
- [归档 Credential](../../raw/application-api-reference/managed-agents-api/credential-api/credential-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/credential-archive)



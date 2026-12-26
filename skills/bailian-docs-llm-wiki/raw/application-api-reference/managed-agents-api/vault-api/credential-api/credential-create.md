---
source_url: https://help.aliyun.com/zh/model-studio/credential-create
---

# 创建 Credential

在指定 Vault 中创建一个 Credential。auth 支持 environment\_variable 和 env\_oauth 两种类型。secret\_value、access\_token 等敏感值仅写入时传入，响应中不返回。

<a id="前提"></a>

<a id="h-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-create-endpoint"></a>

## 接口

POST`/vaults/{vault_id}/credentials`

<a id="路径参数"></a>

<a id="h-create-path"></a>

## 路径参数

`vault_id`string必填

Vault ID，格式 `vlt_xxx`

<a id="请求体"></a>

<a id="h-create-req"></a>

## 请求体

`auth`object必填

认证信息，支持 environment\_variable（静态环境变量密钥）和 env\_oauth（OAuth Access Token 托管）两种类型，均以环境变量形式注入会话。

`type`string必填

认证类型，取值 `environment_variable` 或 `env_oauth`

`secret_name`string必填

环境变量名称，需满足 `^[a-zA-Z][a-zA-Z0-9_]*$`：以字母开头，仅支持字母、数字和下划线。创建后不可修改

`secret_value`string条件必填

环境变量值，`type=environment_variable` 时必填；`env_oauth` 不传。仅写入时传入，响应中不返回

`networking`object必填

网络策略，限制只有发往指定域名的请求才会被替换为真实密钥

`allowed_hosts`array必填

允许替换真实密钥的域名列表，支持 `*.example.com` 通配子域，最多 10 个。填 `*` 对全部域名生效

`injection_location`object必填

替换位置，标识密钥写入请求的位置。替换位置为请求头；请求体与查询参数中的占位符不会被替换

`header`boolean可选

是否启用请求头替换，固定传 true

<a id="oauth-字段"></a>

<a id="h-create-oauth-fields"></a>

### OAuth 字段

`auth.type=env_oauth` 时使用以下字段。

`mode`string可选

OAuth 初始化方式。`INIT_BY_ACCESS_TOKEN`（默认）托管已有 Access Token；`INIT_BY_CLIENT_ID_SECRET_ID` 通过浏览器授权获取 Token。

`provider`string可选

`provider` 表示 OAuth 协议适配类型。钉钉 DWS 显式填写 `dingtalk`，通用 OAuth 填写 `standard`。省略时，服务端根据已配置的 Token endpoint 推断；未匹配到时使用 `standard`。显式指定的 `provider` 必须与 endpoint 所属协议匹配；`provider=standard` 搭配钉钉 Token endpoint 可能在授权或刷新时被拒绝。

`access_token`string条件必填

Access Token。`mode=INIT_BY_ACCESS_TOKEN` 时必填；首次浏览器授权不传。仅写入，不返回。

`expires_at`string条件必填

Access Token 到期时间，RFC 3339 格式。`mode=INIT_BY_ACCESS_TOKEN` 时必填；首次浏览器授权不传。格式不符会返回校验错误。

`refresh`object条件必填

Token endpoint、客户端认证和刷新材料。首次浏览器授权必填；托管已有 Token 时按需配置自动刷新。

`client_id`string必填

OAuth 客户端 ID。

`token_endpoint`string条件必填

HTTPS Token endpoint。服务端 provider 配置可补齐；没有可用配置时需传入。

`token_endpoint_auth`object必填

客户端认证配置。

`type`string必填

客户端认证方式：`none`、`client_secret_basic` 或 `client_secret_post`。`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID` 时必须为 `client_secret_post`。

`client_secret`string条件必填

客户端密钥。使用 basic 或 post 时必填；仅写入，不返回。

`refresh_token`string条件必填

Refresh Token。首次浏览器授权不传；需要自动刷新时传入。仅写入，不返回。

`expires_at`string必填

Refresh Token 到期时间，RFC 3339 格式。提交 `refresh` 对象时必填；首次浏览器授权不传。格式不符会返回校验错误。

`scope`string可选

后续刷新请求使用的权限范围，多个权限用空格分隔。`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID` 时不支持传入。

`resource`string可选

目标资源。使用时与 `authorization.resource` 保持一致。`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID` 时不支持传入。

`authorization`object条件必填

首次浏览器授权配置，`mode=INIT_BY_CLIENT_ID_SECRET_ID` 时使用。

`authorization_endpoint`string条件必填

HTTPS 浏览器授权页面地址，不允许附带已有 query 参数。服务端 provider 配置可补齐；没有可用配置时需传入。

`redirect_uri`string可选

平台回调 URL。可省略由服务端配置补齐；显式传入时必须与平台配置一致。

`scope`string条件必填

初次授权申请的权限，多个权限用空格分隔。`standard` 需要提供有效值；`dingtalk` 省略时默认为 `openid corpid`，空字符串不等同于省略。

`resource`string可选

可选授权目标资源。`provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID` 时不支持传入。

`pkce_enabled`boolean可选

是否启用 PKCE。`standard` 省略时默认 true；`dingtalk` 固定关闭，传 `true` 会被拒绝。

`access_token`、`refresh_token`、`client_secret` 仅写入时传入，响应中不返回。省略整个 `refresh` 表示不启用自动刷新；首次浏览器授权必须提供 `refresh` 和 `authorization`。`auth.expires_at` 在 `mode=INIT_BY_ACCESS_TOKEN` 时必填；`auth.refresh.expires_at` 提交 `refresh` 对象时必填。填写时必须为 RFC 3339。

> **说明**
>
> `provider=dingtalk` 且 `mode=INIT_BY_CLIENT_ID_SECRET_ID` 时，`refresh.token_endpoint_auth.type` 必须为 `client_secret_post`；`authorization.pkce_enabled` 省略或传 `false`，传 `true` 会被拒绝；`authorization.scope` 省略时默认为 `openid corpid`，空字符串不等同于省略；不支持传入 `refresh.scope`、`refresh.resource`、`authorization.resource`。通用 OAuth 首次授权仍需提供 `authorization.scope`。

> **说明**
>
> 同一 Vault 内 `secret_name` 不能重复，否则返回 409 冲突“该Vault下已存在相同变量名称的凭证”。

`display_name`string可选

Credential 可读名称，最大 255 字符

`metadata`object可选

业务自定义键值对元数据

<a id="请求示例"></a>

<a id="h-create-eg"></a>

## 请求示例

<a id="环境变量"></a>

### 环境变量

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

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
      "networking": {
        "allowed_hosts": [
          "api.example.com",
          "*.example.com"
        ]
      },
      "injection_location": {
        "header": true
      }
    }
  }'
```

<a id="oauth-托管已有-token"></a>

### OAuth：托管已有 Token

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "OAuth Token",
    "auth": {
      "type": "env_oauth",
      "mode": "INIT_BY_ACCESS_TOKEN",
      "provider": "standard",
      "secret_name": "SERVICE_ACCESS_TOKEN",
      "access_token": "ya29.example-access-token",
      "expires_at": "2026-12-31T12:00:00+08:00",
      "networking": {
        "allowed_hosts": [
          "api.example.com"
        ]
      },
      "injection_location": {
        "header": true
      },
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

<a id="oauth-首次浏览器授权"></a>

### OAuth：首次浏览器授权

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-curl-tab"></a>

curl

<a id="code-code-group-3-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "OAuth 首次授权",
    "auth": {
      "type": "env_oauth",
      "mode": "INIT_BY_CLIENT_ID_SECRET_ID",
      "provider": "standard",
      "secret_name": "SERVICE_ACCESS_TOKEN",
      "networking": {
        "allowed_hosts": [
          "api.example.com"
        ]
      },
      "injection_location": {
        "header": true
      },
      "refresh": {
        "client_id": "example-client-id",
        "token_endpoint": "https://auth.example.com/oauth/token",
        "token_endpoint_auth": {
          "type": "client_secret_post",
          "client_secret": "example-client-secret"
        }
      },
      "authorization": {
        "authorization_endpoint": "https://auth.example.com/oauth/authorize",
        "scope": "openid profile",
        "pkce_enabled": true
      }
    }
  }'
```

<a id="响应字段"></a>

<a id="h-create-dto"></a>

## 响应字段

`id`string

Credential ID，格式 vcrd\_xxx

`type`string

固定为 vault\_credential

`vault_id`string

所属 Vault ID

`display_name`string

Credential 可读名称

`auth`object

认证信息，敏感值已脱敏（如 secret\_value 不返回）

`type`string

认证类型：`environment_variable` 或 `env_oauth`

`secret_name`string

环境变量名称

`networking`object

网络策略

`allowed_hosts`array

允许替换真实密钥的域名列表

`injection_location`object

替换位置。替换位置为请求头；请求体与查询参数中的占位符不会被替换

`header`boolean

是否启用请求头替换

`provider`string

OAuth 服务方：`standard` 或 `dingtalk`。`auth.type=env_oauth` 时返回。

`expires_at`string

Access Token 到期时间。`auth.type=env_oauth` 时返回；无值时不返回。

`refresh`object

OAuth 刷新配置。有刷新配置时返回，不返回 `refresh_token` 和 `client_secret`。

`client_id`string

OAuth 客户端 ID。

`token_endpoint`string

Token endpoint。

`token_endpoint_auth`object

客户端认证配置。

`type`string

客户端认证方式：`none`、`client_secret_basic` 或 `client_secret_post`。

`expires_at`string

Refresh Token 到期时间；无值时不返回。

`status`string

Credential 状态：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。历史 Credential 可能没有 `status`；无值时不返回。

`flow_id`string

浏览器授权流程 ID；无值时不返回。

`authorization_url`string

浏览器授权链接。仅在创建响应或钉钉 DWS 更新响应返回，获取接口不返回；无值时不返回。

`authorization_expires_at`string

浏览器授权窗口截止时间，不是 Access Token 到期时间；无值时不返回。

`metadata`object

业务自定义键值对

`archived_at`string | null

归档时间，未归档时为 null

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string | null

请求唯一标识

<a id="响应示例"></a>

<a id="h-create-resp"></a>

## 响应示例

环境变量密钥：

<a id="code-block"></a>

```json
{
  "id": "vcrd_xxx",
  "type": "vault_credential",
  "vault_id": "vlt_xxx",
  "display_name": "第三方 API 密钥",
  "auth": {
    "type": "environment_variable",
    "secret_name": "API_KEY",
    "networking": {
      "allowed_hosts": [
        "api.example.com",
        "*.example.com"
      ]
    },
    "injection_location": {
      "header": true,
      "body": false
    }
  },
  "metadata": {},
  "status": "active",
  "archived_at": null,
  "created_at": "2026-07-10T08:00:00Z",
  "updated_at": "2026-07-10T08:00:00Z",
  "request_id": "req_xxx"
}
```

OAuth 首次浏览器授权：

<a id="code-block-2"></a>

```json
{
  "id": "vcrd_xxx",
  "type": "vault_credential",
  "vault_id": "vlt_xxx",
  "display_name": "OAuth 首次授权",
  "auth": {
    "type": "env_oauth",
    "secret_name": "SERVICE_ACCESS_TOKEN",
    "provider": "standard",
    "networking": {
      "allowed_hosts": [
        "api.example.com"
      ]
    },
    "injection_location": {
      "header": true
    },
    "refresh": {
      "client_id": "example-client-id",
      "token_endpoint": "https://auth.example.com/oauth/token",
      "token_endpoint_auth": {
        "type": "client_secret_post"
      }
    }
  },
  "metadata": {},
  "status": "waiting_auth",
  "flow_id": "voaf_xxx",
  "authorization_url": "https://auth.example.com/oauth/authorize?response_type=code&client_id=example-client-id&redirect_uri=...&state=...",
  "authorization_expires_at": "2026-12-01T02:10:00.000Z",
  "archived_at": null,
  "created_at": "2026-12-01T02:00:00.000Z",
  "updated_at": "2026-12-01T02:00:00.000Z",
  "request_id": "req_xxx"
}
```

<a id="错误码"></a>

<a id="h-create-err"></a>

## 错误码

| 状态码 | 场景 |
| --- | --- |
| 400 | 参数校验失败，例如 OAuth 参数非法、模式不支持 |
| 401 | API Key 无效 |
| 409 | `secret_name` 在该 Vault 内已存在 |

错误响应中的具体 `code` 和 `message` 以实际网关返回为准，上表只列出 HTTP 状态和场景。

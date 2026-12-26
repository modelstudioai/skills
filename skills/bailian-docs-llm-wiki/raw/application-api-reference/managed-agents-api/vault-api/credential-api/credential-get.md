---
source_url: https://help.aliyun.com/zh/model-studio/credential-get
---

# 获取 Credential

获取指定 Credential 的详情。响应为 Credential 对象，auth 中的敏感值已脱敏。

<a id="前提"></a>

<a id="h-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-get-endpoint"></a>

## 接口

GET`/vaults/{vault_id}/credentials/{credential_id}`

<a id="路径参数"></a>

<a id="h-get-path"></a>

## 路径参数

`vault_id`string必填

Vault ID，格式 vlt\_xxx

`credential_id`string必填

Credential ID，格式 vcrd\_xxx

<a id="请求示例"></a>

<a id="h-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-get-dto"></a>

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

`auth.type`string

认证类型：`environment_variable` 或 `env_oauth`

`auth.secret_name`string

环境变量名称

`auth.networking`object

网络策略

`auth.networking.allowed_hosts`array

允许替换真实密钥的域名列表

`auth.injection_location`object

替换位置。替换位置为请求头；请求体与查询参数中的占位符不会被替换

`auth.injection_location.header`boolean

是否启用请求头替换

`status`string

Credential 状态：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。客户根据 `status` 判断是否需要处理授权；`active` 表示可用，`REAUTH_REQUIRED` 表示需要重新授权。历史 Credential 可能没有 `status`；无值时不返回。

`auth.provider`string

OAuth 服务方：`standard` 或 `dingtalk`。`auth.type=env_oauth` 时返回。

`auth.expires_at`string | null

Access Token 到期时间。`auth.type=env_oauth` 时返回，未知时为空或缺失。

`auth.refresh`object

OAuth 刷新配置。有刷新配置时返回，不返回 `refresh_token` 和 `client_secret`。

`auth.refresh.client_id`string

OAuth 客户端 ID。

`auth.refresh.token_endpoint`string

Token endpoint。

`auth.refresh.token_endpoint_auth.type`string

客户端认证方式：`none`、`client_secret_basic` 或 `client_secret_post`。

`auth.refresh.expires_at`string | null

Refresh Token 到期时间，未知时为空或缺失。

`flow_id`string

凭据关联的授权流程标识，可能来自已有授权记录，不保证代表本次新生成的流程；无值时不返回。

`authorization_expires_at`string

浏览器授权窗口截止时间，不是 Access Token 到期时间。获取接口不返回 `authorization_url`；无值时不返回。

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

<a id="h-get-resp"></a>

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

OAuth 密钥：

<a id="code-block-2"></a>

```json
{
  "id": "vcrd_xxx",
  "type": "vault_credential",
  "vault_id": "vlt_xxx",
  "display_name": "OAuth Token",
  "auth": {
    "type": "env_oauth",
    "secret_name": "SERVICE_ACCESS_TOKEN",
    "provider": "standard",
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
      "expires_at": "2027-01-31T00:00:00+08:00",
      "token_endpoint": "https://auth.example.com/oauth/token",
      "token_endpoint_auth": {
        "type": "client_secret_post"
      }
    }
  },
  "metadata": {},
  "status": "active",
  "archived_at": null,
  "created_at": "2026-12-01T02:00:00.000Z",
  "updated_at": "2026-12-01T02:00:00.000Z",
  "request_id": "req_xxx"
}
```

<a id="错误码"></a>

<a id="h-get-err"></a>

## 错误码

| 状态码 | 场景 |
| --- | --- |
| 401 | API Key 无效 |
| 404 | Credential 不存在 |

错误响应中的具体 `code` 和 `message` 以实际网关返回为准，上表只列出 HTTP 状态和场景。

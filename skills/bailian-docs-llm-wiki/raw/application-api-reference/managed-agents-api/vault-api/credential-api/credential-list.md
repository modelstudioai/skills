---
source_url: https://help.aliyun.com/zh/model-studio/credential-list
---

# 列出 Credential

分页列出指定 Vault 下的全部 Credential。

<a id="前提"></a>

<a id="h-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-list-endpoint"></a>

## 接口

GET`/vaults/{vault_id}/credentials`

<a id="路径参数"></a>

<a id="h-list-path"></a>

## 路径参数

`vault_id`string必填

Vault ID，格式 vlt\_xxx

<a id="查询参数"></a>

<a id="h-list-query"></a>

## 查询参数

`include_archived`boolean可选

是否包含已归档的 Credential，默认 false

`limit`integer可选

每页返回数量，默认 20，最大 100

`page`string可选

分页游标，从上一次响应的 next\_page 获取

<a id="请求示例"></a>

<a id="h-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-list-dto"></a>

## 响应字段

`data`array<object>

Credential 对象数组

`data[].id`string

Credential ID，格式 vcrd\_xxx

`data[].type`string

固定为 vault\_credential

`data[].vault_id`string

所属 Vault ID

`data[].display_name`string

Credential 可读名称

`data[].auth`object

认证信息，敏感值已脱敏。字段与获取 Credential 的响应一致；OAuth 类型包含 `provider`、`expires_at`、`refresh` 等字段。

`data[].status`string

Credential 状态：`active`、`waiting_auth`、`authorizing`、`auth_cancelled`、`auth_failed`、`auth_expired`、`REAUTH_REQUIRED`、`archived`、`deleted`。客户根据 `status` 判断是否需要处理授权；`active` 表示可用，`REAUTH_REQUIRED` 表示需要重新授权。历史 Credential 可能没有 `status`；无值时不返回。

`data[].flow_id`string

凭据关联的授权流程标识；无值时不返回。

`data[].authorization_expires_at`string

授权窗口截止时间，不是 Access Token 或 Refresh Token 到期时间；无值时不返回。

`data[].metadata`object

业务自定义键值对

`data[].archived_at`string | null

归档时间，未归档时为 null

`data[].created_at`string

创建时间，ISO 8601

`data[].updated_at`string

最近更新时间，ISO 8601

`data[].request_id`string | null

请求唯一标识

`next_page`string | null

下一页游标，无更多数据时为 null

`request_id`string | null

请求唯一标识

<a id="响应示例"></a>

<a id="h-list-resp"></a>

## 响应示例

响应包含 `data`（密钥对象数组）与 `next_page`（下一页游标，无更多数据时为 `null`）。

<a id="code-block"></a>

```json
{
  "data": [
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
      "request_id": null
    },
    {
      "id": "vcrd_yyy",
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
      "request_id": null
    }
  ],
  "next_page": null,
  "request_id": "req_xxx"
}
```

<a id="错误码"></a>

<a id="h-list-err"></a>

## 错误码

| 状态码 | 场景 |
| --- | --- |
| 400 | 分页参数非法 |
| 401 | API Key 无效 |

错误响应中的具体 `code` 和 `message` 以实际网关返回为准，上表只列出 HTTP 状态和场景。

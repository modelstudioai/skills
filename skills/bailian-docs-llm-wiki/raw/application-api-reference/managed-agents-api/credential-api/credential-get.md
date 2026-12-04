---
source_url: https://help.aliyun.com/zh/model-studio/credential-get
---

# 获取 Credential

获取指定 Credential 的详情。响应为 Credential 对象，auth 中的敏感值已脱敏。

<a id="前提"></a>

<a id="h-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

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

Credential ID，格式 cred\_xxx

<a id="请求示例"></a>

<a id="h-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/cred_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-get-dto"></a>

## 响应字段

`id`string

Credential ID，格式 cred\_xxx

`type`string

固定为 credential

`vault_id`string

所属 Vault ID

`display_name`string

Credential 可读名称

`auth`object

认证信息，敏感值已脱敏（如 secret\_value 不返回）

`auth.type`string

认证类型，当前仅支持 environment\_variable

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

`metadata`object

业务自定义键值对

`archived_at`string | null

归档时间，未归档时为 null

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

请求唯一标识

<a id="响应示例"></a>

<a id="h-get-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "cred_xxx",
  "type": "credential",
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
      "header": true
    }
  },
  "metadata": {},
  "archived_at": null,
  "created_at": "2026-07-10T08:00:00Z",
  "updated_at": "2026-07-10T08:00:00Z",
  "request_id": "req_xxx"
}
```

<a id="错误码"></a>

<a id="h-get-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

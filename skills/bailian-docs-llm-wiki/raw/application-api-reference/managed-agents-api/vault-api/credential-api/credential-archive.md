---
source_url: https://help.aliyun.com/zh/model-studio/credential-archive
---

# 归档 Credential

归档指定 Credential，归档后 Credential 不再注入会话，但仍可查询。响应中 archived\_at 字段已设置归档时间。

<a id="前提"></a>

<a id="h-archive-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-archive-endpoint"></a>

## 接口

POST`/vaults/{vault_id}/credentials/{credential_id}/archive`

<a id="路径参数"></a>

<a id="h-archive-path"></a>

## 路径参数

`vault_id`string必填

Vault ID，格式 vlt\_xxx

`credential_id`string必填

Credential ID，格式 vcrd\_xxx

<a id="请求示例"></a>

<a id="h-archive-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/vcrd_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-archive-dto"></a>

## 响应字段

`id`string

Credential ID，格式 vcrd\_xxx

`type`string

固定为 vault\_credential

`status`string

归档后为 `archived`

`vault_id`string

所属 Vault ID

`display_name`string

Credential 可读名称

`auth`object

认证信息，敏感值已脱敏

`metadata`object

业务自定义键值对

`archived_at`string

归档时间，ISO 8601

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string | null

请求唯一标识

<a id="响应示例"></a>

<a id="h-archive-resp"></a>

## 响应示例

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
      "header": true
    }
  },
  "metadata": {},
  "status": "archived",
  "archived_at": "2026-07-15T06:00:00Z",
  "created_at": "2026-07-10T08:00:00Z",
  "updated_at": "2026-07-15T06:00:00Z",
  "request_id": "req_xxx"
}
```

<a id="错误码"></a>

<a id="h-archive-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

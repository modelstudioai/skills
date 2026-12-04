---
source_url: https://help.aliyun.com/zh/model-studio/credential-update
---

# 更新 Credential

更新指定 Credential 的属性。auth 中的 type 和 secret\_name 不可修改。

<a id="前提"></a>

<a id="h-update-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-update-endpoint"></a>

## 接口

POST`/vaults/{vault_id}/credentials/{credential_id}`

<a id="路径参数"></a>

<a id="h-update-path"></a>

## 路径参数

`vault_id`string必填

Vault ID，格式 vlt\_xxx

`credential_id`string必填

Credential ID，格式 cred\_xxx

<a id="请求体"></a>

<a id="h-update-req"></a>

## 请求体

`auth`object可选

认证信息，类型为 environment\_variable 或 env\_oauth。更新时 type 与 secret\_name 不可修改，secret\_value、access\_token、refresh.client\_secret 等敏感字段留空表示不修改。

`display_name`string可选

Credential 可读名称，最大 255 字符

`metadata`object可选

业务自定义键值对元数据

> **说明**
>
> `auth.secret_name` 需满足 `^[a-zA-Z][a-zA-Z0-9_]*$`：以字母开头，仅支持字母、数字和下划线。更新时不可修改。

<a id="请求示例"></a>

<a id="h-update-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/credentials/cred_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境 API 密钥",
    "auth": {
      "type": "environment_variable",
      "secret_name": "API_KEY",
      "secret_value": "sk-new-value",
      "networking": {
        "allowed_hosts": [
          "api.example.com"
        ]
      },
      "injection_location": {
        "header": true
      }
    }
  }'
```

<a id="响应字段"></a>

<a id="h-update-dto"></a>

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

认证信息，敏感值已脱敏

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

<a id="h-update-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "cred_xxx",
  "type": "credential",
  "vault_id": "vlt_xxx",
  "display_name": "生产环境 API 密钥",
  "auth": {
    "type": "environment_variable",
    "secret_name": "API_KEY",
    "networking": {
      "allowed_hosts": [
        "api.example.com"
      ]
    },
    "injection_location": {
      "header": true
    }
  },
  "metadata": {},
  "archived_at": null,
  "created_at": "2026-07-10T08:00:00Z",
  "updated_at": "2026-07-15T03:00:00Z",
  "request_id": "req_xxx"
}
```

<a id="错误码"></a>

<a id="h-update-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

---
source_url: https://help.aliyun.com/zh/model-studio/credential-list
---

# 列出 Credential

分页列出指定 Vault 下的所有 Credential。

<a id="前提"></a>

<a id="h-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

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

Credential ID，格式 cred\_xxx

`data[].type`string

固定为 credential

`data[].vault_id`string

所属 Vault ID

`data[].display_name`string

Credential 可读名称

`data[].auth`object

认证信息，敏感值已脱敏

`data[].metadata`object

业务自定义键值对

`data[].archived_at`string | null

归档时间，未归档时为 null

`data[].created_at`string

创建时间，ISO 8601

`data[].updated_at`string

最近更新时间，ISO 8601

`data[].request_id`string

请求唯一标识

`next_page`string | null

下一页游标，无更多数据时为 null

<a id="响应示例"></a>

<a id="h-list-resp"></a>

## 响应示例

响应包含 `data`（密钥对象数组）与 `next_page`（下一页游标，无更多数据时为 `null`）。

<a id="code-block"></a>

```json
{
  "data": [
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
  ],
  "next_page": null
}
```

<a id="错误码"></a>

<a id="h-list-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

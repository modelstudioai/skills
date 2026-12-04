---
source_url: https://help.aliyun.com/zh/model-studio/vault-create
---

# 创建 Vault

创建一个 Vault，用于集中存储和管理 Credential。

<a id="前提"></a>

<a id="h-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-create-endpoint"></a>

## 接口

POST`/vaults`

<a id="请求体"></a>

<a id="h-create-req"></a>

## 请求体

`display_name`string必填

Vault 的可读名称，1-255 字符

`metadata`object可选

业务自定义键值对元数据

<a id="请求示例"></a>

<a id="h-create-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱",
    "metadata": {
      "environment": "production"
    }
  }'
```

<a id="响应字段"></a>

<a id="h-create-dto"></a>

## 响应字段

`id`string

Vault ID，格式 vlt\_xxx

`type`string

固定为 vault

`display_name`string

Vault 可读名称

`metadata`object

业务自定义键值对

`archived_at`string | null

归档时间，未归档时为 null

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

<a id="响应示例"></a>

<a id="h-create-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "vlt_xxx",
  "type": "vault",
  "display_name": "生产环境密钥箱",
  "metadata": {
    "environment": "production"
  },
  "archived_at": null,
  "created_at": "2026-06-20T10:00:00Z",
  "updated_at": "2026-06-20T10:00:00Z"
}
```

<a id="错误码"></a>

<a id="h-create-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

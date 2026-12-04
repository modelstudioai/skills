---
source_url: https://help.aliyun.com/zh/model-studio/vault-archive
---

# 归档 Vault

软归档指定 Vault。归档后默认不出现在列表中，已绑定会话仍可使用其 Credential。

<a id="前提"></a>

<a id="h-archive-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-archive-endpoint"></a>

## 接口

POST`/vaults/{vault_id}/archive`

<a id="路径参数"></a>

<a id="h-archive-path"></a>

## 路径参数

`vault_id`string必填

Vault ID，格式 vlt\_xxx

<a id="请求示例"></a>

<a id="h-archive-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-archive-dto"></a>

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

归档时间，已填入归档时间，ISO 8601

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

<a id="响应示例"></a>

<a id="h-archive-resp"></a>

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
  "archived_at": "2026-07-10T08:00:00Z",
  "created_at": "2026-06-20T10:00:00Z",
  "updated_at": "2026-07-10T08:00:00Z"
}
```

<a id="错误码"></a>

<a id="h-archive-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

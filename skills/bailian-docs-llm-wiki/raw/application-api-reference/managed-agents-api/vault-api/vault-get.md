---
source_url: https://help.aliyun.com/zh/model-studio/vault-get
---

# 获取 Vault

根据 ID 获取单个 Vault 的详细信息。

<a id="前提"></a>

<a id="h-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-get-endpoint"></a>

## 接口

GET`/vaults/{vault_id}`

<a id="路径参数"></a>

<a id="h-get-path"></a>

## 路径参数

`vault_id`string必填

Vault ID，格式 vlt\_xxx

<a id="请求示例"></a>

<a id="h-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-get-dto"></a>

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

<a id="h-get-resp"></a>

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

<a id="h-get-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

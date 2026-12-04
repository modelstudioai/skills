---
source_url: https://help.aliyun.com/zh/model-studio/vault-delete
---

# 删除 Vault

软删除指定 Vault，操作不可恢复。

<a id="前提"></a>

<a id="h-delete-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-delete-endpoint"></a>

## 接口

DELETE`/vaults/{vault_id}`

<a id="路径参数"></a>

<a id="h-delete-path"></a>

## 路径参数

`vault_id`string必填

Vault ID，格式 vlt\_xxx

<a id="请求示例"></a>

<a id="h-delete-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-delete-dto"></a>

## 响应字段

`id`string

已删除的 Vault ID

`type`string

固定为 vault\_deleted

<a id="响应示例"></a>

<a id="h-delete-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "vlt_xxx",
  "type": "vault_deleted"
}
```

<a id="错误码"></a>

<a id="h-delete-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | Required parameter missing or invalid. |
| 401 | `InvalidApiKey` | Invalid API-key provided. |

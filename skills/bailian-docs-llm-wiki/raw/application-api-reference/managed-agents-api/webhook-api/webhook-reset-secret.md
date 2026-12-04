---
source_url: https://help.aliyun.com/zh/model-studio/webhook-reset-secret
---

# 重置 Signing Secret

重置 Webhook 的 Signing Secret。请求体为空。新的 Signing Secret 只在本次响应返回，后续投递使用重置后的 Secret 重新计算签名。

<a id="前提"></a>

<a id="h-reset-secret-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-reset-secret-endpoint"></a>

## 接口

POST`/webhook_endpoints/{id}/reset_secret`

<a id="路径参数"></a>

<a id="h-reset-secret-path"></a>

## 路径参数

`id`string必填

Webhook ID，格式 wep\_<ULID>

<a id="请求示例"></a>

<a id="h-reset-secret-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/webhook_endpoints/wep_01JXX7YQGPRPV1BZXA35QE7WDP/reset_secret" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-reset-secret-dto"></a>

## 响应字段

`id`string

资源 ID

`signing_secret`string

新的验签密钥，格式 whsec\_ 加标准 Base64 文本。仅在本次响应返回

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识，排查问题时附带

<a id="响应示例"></a>

<a id="h-reset-secret-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "wep_01JXX7YQGPRPV1BZXA35QE7WDP",
  "signing_secret": "whsec_new_xxx",
  "updated_at": "2026-08-06T10:35:00Z",
  "request_id": "8e1d16e4"
}
```

<a id="错误码"></a>

<a id="h-reset-secret-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 404 | `11800005` | failed to reset webhook signing secret |

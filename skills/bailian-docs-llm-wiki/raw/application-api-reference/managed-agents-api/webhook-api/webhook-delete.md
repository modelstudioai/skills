---
source_url: https://help.aliyun.com/zh/model-studio/webhook-delete
---

# 删除 Webhook

删除 Webhook。删除后不再投递新的事件，已产生但尚未投递的事件会被取消。已有投递事件在 7 天保留期内仍可查询。

<a id="前提"></a>

<a id="h-delete-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-delete-endpoint"></a>

## 接口

DELETE`/webhook_endpoints/{id}`

<a id="路径参数"></a>

<a id="h-delete-path"></a>

## 路径参数

`id`string必填

Webhook ID，格式 wep\_<ULID>

<a id="请求示例"></a>

<a id="h-delete-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$AGENTSTUDIO_URL/webhook_endpoints/wep_01JXX7YQGPRPV1BZXA35QE7WDP" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-delete-dto"></a>

## 响应字段

`request_id`string

请求唯一标识

<a id="响应示例"></a>

<a id="h-delete-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "request_id": "8e1d16e4"
}
```

<a id="错误码"></a>

<a id="h-delete-err"></a>

## 错误码

| 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 404 | `11800001` | webhook not found |

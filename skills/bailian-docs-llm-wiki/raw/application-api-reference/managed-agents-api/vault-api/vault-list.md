---
source_url: https://help.aliyun.com/zh/model-studio/vault-list
---

# 列出 Vault

分页列出工作空间下的 Vault，默认不包含已归档项。

<a id="前提"></a>

<a id="h-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-list-endpoint"></a>

## 接口

GET`/vaults`

<a id="查询参数"></a>

<a id="h-list-query"></a>

## 查询参数

`include_archived`boolean可选

是否包含已归档 Vault，默认 false

`limit`integer可选

每页返回数量，默认 20，最大 100

`page`string可选

分页游标，取自上一页响应的 next\_page 值

<a id="请求示例"></a>

<a id="h-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/vaults?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-list-dto"></a>

## 响应字段

`data`array<object>

Vault 对象数组

`data[].id`string

Vault ID，格式 `vlt_xxx`

`data[].type`string

固定为 `vault`

`data[].display_name`string

Vault 可读名称

`data[].metadata`object

业务自定义键值对

`data[].archived_at`string | null

归档时间，未归档时为 null

`data[].created_at`string

创建时间，ISO 8601

`data[].updated_at`string

最近更新时间，ISO 8601

`next_page`string | null

下一页游标；无更多数据时为 null

<a id="响应示例"></a>

<a id="h-list-resp"></a>

## 响应示例

响应包含 `data`（密钥库对象数组）与 `next_page`（下一页游标，无更多数据时为 `null`）。

<a id="code-block"></a>

```json
{
  "data": [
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

---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-credential-delete
---

# 删除 Credential

删除指定 Credential。删除后无法恢复。

<a id="接口"></a>

<a id="h-oa-cd-endpoint"></a>

## 接口

路径相对 Base URL。每个请求携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，认证方式见[认证](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-authentication.md)。

DELETE`/vaults/{vault_id}/credentials/{credential_id}`

<a id="路径参数"></a>

<a id="h-oa-cd-req"></a>

## 路径参数

`vault_id`string必填

父 Vault ID，按不透明 ID 使用

`credential_id`string必填

Credential ID，按不透明 ID 使用

<a id="请求示例"></a>

<a id="h-oa-credential-delete-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X DELETE "$BASE_URL/vaults/vlt_xxx/credentials/vcrd_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
import requests

resp = requests.delete(
    f"{os.environ['BASE_URL']}/vaults/vlt_xxx/credentials/vcrd_xxx",
    headers={"Authorization": f"Bearer {os.environ['DASHSCOPE_API_KEY']}"},
)
print(resp.json())
```

<a id="响应字段"></a>

<a id="h-oa-cd-resp"></a>

## 响应字段

`200`，返回删除信封：

`id`string

被删除的 Credential ID

`object`string

Credential 删除结果对象类型，固定为 `vault.credential.deleted`

`deleted`boolean

是否删除成功，成功时为 `true`

删除后再次获取或删除返回 `404`。删除 Credential 不会删除所属 Vault。

<a id="响应示例"></a>

<a id="h-oa-credential-delete-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "vcrd_xxx",
  "object": "vault.credential.deleted",
  "deleted": true
}
```

<a id="错误码"></a>

<a id="h-oa-cd-errors"></a>

## 错误码

错误响应结构见[错误码](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-errors.md)。

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `401` | `authentication_error` / `invalid_api_key` | 在请求头携带有效的 `Authorization: Bearer $DASHSCOPE_API_KEY` |
| `404` | `not_found_error` / `not_found_error` | Credential 不存在、已删除、父归属不符或不属于当前工作空间 |
| `500` | `server_error` / `server_error` | 稍后重试；持续失败时提交工单并提供 `x-request-id` |

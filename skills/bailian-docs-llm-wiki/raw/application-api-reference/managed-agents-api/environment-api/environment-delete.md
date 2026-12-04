---
source_url: https://help.aliyun.com/zh/model-studio/environment-delete
---

# 删除 Environment

硬删除：环境配置一并清除，不可恢复。若需保留配置请改用归档接口。

<a id="前提"></a>

<a id="h-ed-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-ed-endpoint"></a>

## 接口

DELETE`/environments/{environment_id}`

<a id="路径参数"></a>

<a id="h-ed-path"></a>

## 路径参数

`environment_id`string必填

环境 ID，格式 `env_<ULID>`

<a id="响应字段"></a>

## 响应字段

`id`string

被删除的环境 ID

`type`string

固定为 `environment_deleted`

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-ed-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$AGENTSTUDIO_URL/environments/env_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
client.environments.delete("env_xxx")
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
client.environments().delete("env_xxx");
```

<a id="响应示例"></a>

<a id="h-ed-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "env_xxx",
  "type": "environment_deleted",
  "request_id": "xxx"
}
```

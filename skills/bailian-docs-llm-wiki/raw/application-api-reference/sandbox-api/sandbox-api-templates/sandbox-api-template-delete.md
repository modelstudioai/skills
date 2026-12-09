---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-template-delete
---

# 删除模版

删除指定模版。若该模版仍存在运行中或暂停中的实例，接口返回 409 拒绝删除。

<a id="前提"></a>

<a id="h-sbxapi-tpl-delete-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-tpl-delete-endpoint"></a>

## 接口

DELETE`/templates/{templateCode}`

删除指定模版。存在活跃实例时禁止删除：若该模版仍存在运行中或暂停中的实例，接口返回 409 拒绝删除，需先释放这些实例后再删除模版。删除成功无响应体。

> **说明**
>
> MANAGED 模版同样遵守关联实例校验，不会因为全托管而自动删除实例。全托管沙箱最长运行 7 天；7 天内未手动暂停或恢复实例时，到期自动释放。删除模版不能替代释放实例；不再使用时，可手动调用释放沙箱接口回收实例。

<a id="路径参数"></a>

<a id="h-sbxapi-tpl-delete-path"></a>

## 路径参数

`templateCode`string必填

模版唯一 code

<a id="响应字段"></a>

<a id="h-sbxapi-tpl-delete-resp"></a>

## 响应字段

删除成功返回 204，无响应体。

模版仍存在活跃实例时返回 409，需先释放关联实例。错误响应体字段如下：

`code`integer

错误码

`message`string

错误信息，保留 `sandboxId` 与 `sandboxInstanceId`，例如 `template has running or paused sandbox instance, sandboxId=xxx, sandboxInstanceId=sbx-xxx`

`requestID`string

请求 ID

<a id="请求示例"></a>

<a id="h-sbxapi-tpl-delete-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$BASE_URL/templates/your-template-id" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
client.templates().delete("your-template-id");
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
client.templates.delete("your-template-id")
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

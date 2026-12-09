---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-template-build-status
---

# 获取构建状态

查询模版的镜像构建状态。构建状态变为 ready 后才能基于该模版创建实例。

<a id="前提"></a>

<a id="h-sbxapi-tpl-build-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-tpl-build-endpoint"></a>

## 接口

GET`/templates/{templateCode}/builds/{buildID}/status`

查询模版的镜像构建状态。兼容路由 `GET /templates/{templateCode}/builds/{buildID}`。`buildID` 来自创建/更新模版接口的响应。构建状态变为 `ready` 后才能基于该模版创建实例。

> **说明**
>
> 模版构建状态变为 `ready` 只表示镜像构建完成，不代表模型调用、API Key 鉴权或 MCP `tools/call` 已验证。模型和 MCP 的实际调用仍在创建实例后的初始化阶段校验。

<a id="路径参数"></a>

<a id="h-sbxapi-tpl-build-path"></a>

## 路径参数

`templateCode`string必填

模版唯一 code（即 `templateID`）

`buildID`string必填

构建 ID，来自创建/更新模版接口的响应

<a id="响应字段"></a>

<a id="h-sbxapi-tpl-build-dto"></a>

## 响应字段

`templateID`string

模版 ID

`buildID`string

构建 ID

`status`string

构建状态，取值为 `building`、`ready`、`error`。最终为 `ready`；失败时为 `error`

`logs`array<string>

构建日志

`logEntries`array<object>

结构化构建日志条目

`reason`object

构建失败原因；成功时省略。

`reason.code`string

失败原因码，例如 `InvalidArgument`

`reason.message`string

失败原因说明

<a id="请求示例"></a>

<a id="h-sbxapi-tpl-build-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/templates/your-template-id/builds/your-build-id/status" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
BuildStatus status = client.templates().buildStatus("your-template-id", "your-build-id");
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
status = client.templates.build_status("your-template-id", "your-build-id")
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-tpl-build-resp"></a>

## 响应示例

构建失败时返回 `reason` 对象说明失败原因。

<a id="code-block"></a>

```json
{
  "templateID": "your-template-id",
  "buildID": "your-build-id",
  "status": "ready",
  "logs": ["build started", "build finished"],
  "logEntries": []
}
```

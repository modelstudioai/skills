---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-list
---

# 列举实例

列举当前工作空间下的沙箱实例，支持按模版 ID、实例 ID 与状态过滤。兼容 E2B 列举实例协议。

<a id="前提"></a>

<a id="h-sbxapi-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-list-endpoint"></a>

## 接口

GET`/v2/sandboxes`

列举当前工作空间下的沙箱实例。兼容 E2B 列举实例协议，兼容路由 `GET /sandboxes`。

<a id="查询参数"></a>

<a id="h-sbxapi-list-query"></a>

## 查询参数

`templateID`string可选

按模版 ID 过滤。兼容 `templateId`、`template`

`sandboxID`string可选

按实例 ID 精确过滤

`state`string可选

按状态过滤，例如 `running`、`paused`

`limit`integer可选

单页条数，默认 20，最大 50

<a id="响应字段"></a>

<a id="h-sbxapi-list-dto"></a>

## 响应字段

数组元素字段如下。

`clientID`string

客户端标识

`sandboxID`string

实例唯一 ID

`bailianSandboxId`string

阿里云百炼扩展标识；开发者通常无需使用

`templateID`string

模版 ID

`alias`string

模版别名

`state`string

实例状态，例如 `running`

`cpuCount`integer

vCPU 核数

`memoryMB`integer

内存大小，单位 MB

`diskSizeMB`integer

磁盘大小，单位 MB

`envdVersion`string

envd 版本

`startedAt`string

实例启动时间，date-time 格式

`endAt`string

实例到期时间，date-time 格式

`metadata`object

自定义元数据

<a id="请求示例"></a>

<a id="h-sbxapi-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/v2/sandboxes?state=running&limit=20" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
List<SandboxInfo> sandboxes = client.sandboxes()
        .list(new SandboxesClient.Query(null, null, "running", 20));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
sandboxes = client.sandboxes.list(state="running", limit=20)
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-list-resp"></a>

## 响应示例

响应体直接返回实例数组，不封装为分页对象。

<a id="code-block"></a>

```json
[
  {
    "clientID": "your-client-id",
    "sandboxID": "sbx-xxx",
    "bailianSandboxId": "your-bailian-sandbox-id",
    "templateID": "your-template-id",
    "alias": "your-template-alias",
    "state": "running",
    "cpuCount": 1,
    "memoryMB": 2048,
    "diskSizeMB": 10240,
    "envdVersion": "your-envd-version",
    "startedAt": "2026-01-01T00:00:00Z",
    "endAt": "2026-01-01T01:00:00Z",
    "metadata": {"team": "data"}
  }
]
```

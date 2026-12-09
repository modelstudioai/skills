---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-template-list
---

# 列举模版

列举当前工作空间下的沙箱模版，支持按页码分页。

<a id="前提"></a>

<a id="h-sbxapi-tpl-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-tpl-list-endpoint"></a>

## 接口

GET`/v2/templates`

列举当前工作空间下的模版。兼容路由 `GET /templates`。

<a id="查询参数"></a>

<a id="h-sbxapi-tpl-list-query"></a>

## 查询参数

`limit`integer可选

单页条数，默认 100，最大 100

`pageNo`integer可选

页码，从 1 开始，默认 1。页码超出范围时返回空数组

<a id="响应字段"></a>

<a id="h-sbxapi-tpl-list-dto"></a>

## 响应字段

数组元素字段如下。

`templateID`string

模版 ID

`templateName`string

模版名称

`cpuCount`integer

vCPU 数量

`memoryMB`integer

内存大小，单位 MB

`imageType`string

镜像类别：`BASE` 或 `MANAGED`

`modelConfig`object

模型配置的公开视图。

`modelConfig.modelName`string

保存的模型名称

`modelConfig.baseUrl`string

模型基础地址

`modelConfig.maxTokens`integer

保存的可选参数

`modelConfig.reasoningEffort`string

保存或规范化后的推理强度

`modelConfig.apiKeyConfigured`boolean

只读，`true` 表示已配置模型调用 API Key，`false` 表示未配置

BASE 模版为 `null`

`agentInfraConfig`object

扩展能力配置的公开视图。

`agentInfraConfig.mcpServers`array<object>

MCP 服务与工具配置，元素包含 `serverLabel` 和 `allowedTools`

`agentInfraConfig.mcpServers[].serverLabel`string

`agentInfraConfig.mcpServers[].allowedTools`array<string>

`agentInfraConfig.vault`array<string>

Vault ID 列表

BASE 模版为 `null`

`public`boolean

是否公开

`aliases`array<string>

别名列表

`names`array<string>

模版名称列表

`createdAt`string

创建时间，date-time 格式

`updatedAt`string

更新时间，date-time 格式

`spawnCount`integer

当前模版实例数量

`buildCount`integer

模版版本数量

`envdVersion`string

envd 版本

> **说明**
>
> 响应不返回 `harnessType`、API Key 明文或内部凭据引用，只通过 `modelConfig.apiKeyConfigured` 表示是否已配置模型调用 API Key；该字段不验证 Key 有效性。MANAGED 模版不返回 `maxRunningTimeout` 等内部托管生命周期字段。列举不逐项查询构建状态，不承诺每项都包含实时构建信息。

<a id="请求示例"></a>

<a id="h-sbxapi-tpl-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/v2/templates?limit=100&pageNo=1" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
List<TemplateInfo> templates = client.templates().list(100, 1);
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
templates = client.templates.list(limit=100, page_no=1)
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-tpl-list-resp"></a>

## 响应示例

响应体直接返回当前页的模版数组，不封装为分页对象。以下示例包含一个 BASE 模版和一个 MANAGED 模版。

<a id="code-block"></a>

```json
[
  {
    "templateID": "base-template-id",
    "templateName": "my-base-template",
    "cpuCount": 1,
    "memoryMB": 2048,
    "imageType": "BASE",
    "modelConfig": null,
    "agentInfraConfig": null,
    "public": false,
    "aliases": [],
    "names": ["my-base-template"],
    "createdAt": "2026-01-01T00:00:00Z",
    "updatedAt": "2026-01-01T00:00:00Z",
    "spawnCount": 2,
    "buildCount": 1,
    "envdVersion": "your-envd-version"
  },
  {
    "templateID": "managed-template-id",
    "templateName": "dsh-model-mcp",
    "cpuCount": 1,
    "memoryMB": 2048,
    "imageType": "MANAGED",
    "modelConfig": {
      "modelName": "qwen3.7-plus",
      "baseUrl": "https://dashscope.aliyuncs.com/compatible-mode/v1",
      "maxTokens": 4096,
      "apiKeyConfigured": true
    },
    "agentInfraConfig": {
      "mcpServers": [
        {
          "serverLabel": "EnhancedSearch",
          "allowedTools": ["search_pro"]
        }
      ]
    },
    "public": false,
    "aliases": [],
    "names": ["dsh-model-mcp"],
    "createdAt": "2026-01-01T00:00:00Z",
    "updatedAt": "2026-01-01T00:00:00Z",
    "spawnCount": 1,
    "buildCount": 1,
    "envdVersion": "your-envd-version"
  }
]
```

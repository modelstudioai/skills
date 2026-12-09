---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-template-get
---

# 获取模版

获取指定模版的详细配置，包含资源规格、实例数量、版本数量与当前版本构建信息。

<a id="前提"></a>

<a id="h-sbxapi-tpl-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-tpl-get-endpoint"></a>

## 接口

GET`/templates/{templateCode}`

获取指定模版的详细配置。模版不存在时返回 404，错误文案为“沙箱模版不存在”。

<a id="路径参数"></a>

<a id="h-sbxapi-tpl-get-path"></a>

## 路径参数

`templateCode`string必填

模版唯一 code

<a id="响应字段"></a>

<a id="h-sbxapi-tpl-get-dto"></a>

## 响应字段

`templateID`string

模版 ID

`templateName`string

模版名称

`cpuCount`integer

vCPU 数量

`memoryMB`integer

内存大小，单位 MB

`public`boolean

是否公开

`imageName`string

镜像展示名称

`imageType`string

镜像类别：`BASE` 或 `MANAGED`。与 `templateType` 的 `CUSTOM`、`OFFICIAL` 不是同一概念

`modelConfig`object

模型配置的公开视图，不是请求对象原样回显。

`modelConfig.modelName`string

保存的模型名称

`modelConfig.baseUrl`string

模型基础地址；未显式保存时按平台配置补全，历史模型映射已删除等场景可能无法补全

`modelConfig.maxTokens`integer

保存的可选参数；是否生效按平台对该 Harness 和模型的开放范围

`modelConfig.reasoningEffort`string

保存或规范化后的推理强度，可选值按平台配置

`modelConfig.apiKeyConfigured`boolean

只读，`true` 表示已配置模型调用 API Key，`false` 表示未配置；不返回 Key 内容，也不代表鉴权通过

`maxTokens` 和 `reasoningEffort` 存储或回显某值，不等于该值参与实际推理。BASE 模版为 `null`

`agentInfraConfig`object

扩展能力配置的公开视图。

`agentInfraConfig.mcpServers`array<object>

MCP 服务选择与工具配置，元素包含 `serverLabel` 和 `allowedTools`。

`agentInfraConfig.mcpServers[].serverLabel`string

`agentInfraConfig.mcpServers[].allowedTools`array<string>

省略或空数组的 `allowedTools` 表示该服务的全部可用工具，读取时会尝试补全具体工具名

MCP 元数据查询失败时保留原配置返回，不影响整个模版查询

`agentInfraConfig.vault`array<string>

Vault ID 列表

BASE 模版为 `null`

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

`builds`array<object>

当前版本构建信息。

`builds[].buildID`string

构建 ID

`builds[].status`string

构建状态，例如 `building`、`ready`、`error`

`builds[].createdAt`string

构建创建时间

`builds[].updatedAt`string

构建更新时间

`builds[].finishedAt`string

构建完成时间；无法提供准确值时省略

`builds[].cpuCount`integer

vCPU 数量

`builds[].memoryMB`integer

内存大小，单位 MB

`builds[].diskSizeMB`integer

磁盘大小，单位 MB

`builds[].envdVersion`string

envd 版本

该字段表示构建信息，不是实例初始化结果；构建成功不代表模型调用或 MCP `tools/call` 已验证

> **说明**
>
> 响应不返回 `harnessType`、API Key 明文或内部凭据引用；MANAGED 模版不返回内部托管最大运行时间。`modelConfig.apiKeyConfigured` 仅表示是否保存了模型调用 API Key，不验证 Key 有效性。

<a id="请求示例"></a>

<a id="h-sbxapi-tpl-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/templates/your-template-id" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
TemplateInfo template = client.templates().get("your-template-id");
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
template = client.templates.get("your-template-id")
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-tpl-get-resp"></a>

## 响应示例

以下为 MANAGED 模版的响应示例。BASE 模版的 `modelConfig` 和 `agentInfraConfig` 为 `null`。

<a id="code-block"></a>

```json
{
  "templateID": "your-template-id",
  "templateName": "dsh-model-mcp",
  "cpuCount": 1,
  "memoryMB": 2048,
  "public": false,
  "imageName": "your-image-name",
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
  "createdAt": "2026-01-01T00:00:00Z",
  "updatedAt": "2026-01-01T00:00:00Z",
  "spawnCount": 2,
  "buildCount": 1,
  "envdVersion": "your-envd-version",
  "builds": [
    {
      "buildID": "your-build-id",
      "status": "ready",
      "createdAt": "2026-01-01T00:00:00Z",
      "updatedAt": "2026-01-01T00:00:00Z",
      "finishedAt": "2026-01-01T00:00:00Z",
      "cpuCount": 1,
      "memoryMB": 2048,
      "diskSizeMB": 10240,
      "envdVersion": "your-envd-version"
    }
  ]
}
```

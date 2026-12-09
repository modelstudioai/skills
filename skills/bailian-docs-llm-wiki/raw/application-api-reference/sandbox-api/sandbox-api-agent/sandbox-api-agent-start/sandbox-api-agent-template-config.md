---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-template-config
---

# 查询可用镜像与规格

查询当前环境可用的 Harness 镜像、CPU 与内存组合以及默认规格。

<a id="前提"></a>

<a id="h-sbxapi-agent-config-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-config-endpoint"></a>

## 接口

GET`/template-config`

读取当前环境允许的 Harness 镜像、可选的 CPU / 内存组合和默认规格。启动 Agent 时 SDK 会自动读取该目录；需要自行展示可选规格或校验组合时可直接调用。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-config-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID。

`data.images`array

当前环境允许的 Harness 镜像列表。

`data.images[].name`string

目录中的镜像名称。

`data.images[].image_url`string

镜像的完整 URL。

`data.images[].harness_type`string

`deepseek-harness` 或 `openclaw`。

`data.resource_configs`array

可选的 CPU / 内存组合。

`data.resource_configs[].cpu`integer

CPU 核数。

`data.resource_configs[].memory_mib`integer

内存，单位 MiB。

`data.default_compute`object

默认规格，包含 `cpu` 和 `memory_mib`。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-config-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/template-config" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
AgentTemplateConfig config = client.agents().templateConfigInfo();
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
config = client.agents.template_config()
```

客户端初始化见 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-config-resp-eg"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "images": [
      {
        "name": "DeepSeek Harness",
        "image_url": "registry.example.com/runtime/deepseek-harness:<catalog-version>",
        "harness_type": "deepseek-harness"
      },
      {
        "name": "OpenClaw",
        "image_url": "registry.example.com/runtime/openclaw:<catalog-version>",
        "harness_type": "openclaw"
      }
    ],
    "resource_configs": [
      {"cpu": 1, "memory_mib": 2048},
      {"cpu": 2, "memory_mib": 4096},
      {"cpu": 4, "memory_mib": 8192}
    ],
    "default_compute": {"cpu": 1, "memory_mib": 2048}
  }
}
```

> **说明**
>
> 镜像 URL、版本和可选规格由目标环境决定。启动 Agent 时不需要先调用本接口；SDK 会在创建或复用模板时自动读取目录。需要指定精确镜像时，把 `images[].image_url` 传给启动接口的 `image_url`。

错误码见 [Harness Sandbox API 错误码](../../sandbox-api-errors.md)。

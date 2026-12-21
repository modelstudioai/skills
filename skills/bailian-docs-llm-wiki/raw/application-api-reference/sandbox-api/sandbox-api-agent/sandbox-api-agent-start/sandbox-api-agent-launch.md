---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-launch
---

# 一键启动 Agent

在 Sandbox 中一键启动 DeepSeek Harness 或 OpenClaw，返回 Agent 实例和启动 Operation。

<a id="前提"></a>

<a id="h-sbxapi-agent-launch-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-launch-endpoint"></a>

## 接口

POST`/instances`

创建或复用个人模板以启动独立 Sandbox，或复用已有沙箱实例，创建默认会话，返回 Agent 实例 ID 与启动 Operation ID。

<a id="请求体"></a>

<a id="h-sbxapi-agent-launch-req"></a>

## 请求体

`harness_type`string未指定 sandbox\_id 时必填

Harness 类型，取值 `deepseek-harness` 或 `openclaw`。与 `sandbox_id` 互斥。

`sandbox_id`string可选

复用由兼容的 Harness 模板创建的沙箱实例启动 Agent。沙箱实例须未关联其他 Agent 实例。与 `harness_type`、`template_id`、`image_name`、`image_url`、`template_name`、`compute` 互斥。

`template_id`string可选

复用已就绪的兼容模板。与 `image_name`、`image_url`、`template_name`、`compute` 互斥。

`template_name`string可选

新建个人模板的显示名，1-128 个字符。

`image_name`string可选

官方目录中的镜像名称。省略时按 `harness_type` 选择默认镜像。

`image_url`string可选

官方目录中的精确镜像 URL。同一名称存在多个 URL 时需显式指定。

`compute`object可选

实例规格，包含 `cpu` 和 `memory_mib`。省略时使用当前目录的默认规格。复用模板时不可填写。

`runtime_budget_seconds`integer可选

远端 Sandbox 的总运行预算，单位秒，取值范围 \[300,604800\]，默认 1800。不是 SDK 的本地等待时长。

`model_config`object可选

模型配置，包含 `base_url`、`model_id` 和 `api_key`。省略时沿用镜像设置；模型 Key 独立于平台 API Key。

`model_config.base_url`string可选

完整 HTTP(S) 模型 API 根地址。提供模型 ID 或 Key 时必填。

`model_config.model_id`string可选

模型 ID，最多 128 个字符。提供 `base_url` 时默认 `qwen3.7-plus`。

`model_config.api_key`string可选

模型调用 Key，仅用于本次模板或实例配置，不在普通响应中返回。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-launch-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID。

`data.operation_id`string

启动 Operation ID，用于查询创建进度。

`data.instance_id`string

托管 Agent 实例 ID。

`data.status`string

创建回执状态，初始为 `PENDING`；就绪状态通过[查询操作](sandbox-api-agent-operation.md)和实例详情读取。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-launch-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/instances" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "harness_type": "deepseek-harness",
    "template_id": "your-template-id",
    "runtime_budget_seconds": 1800
  }'
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
AgentsClient.LaunchOperation operation = client.agents().launchAsync(
        LaunchRequest.deepSeek()
                .templateId("your-template-id")
                .runtimeBudget(Duration.ofMinutes(30))
                .build());
AgentHandle agent = operation.await(Duration.ofMinutes(10));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import LaunchRequest

operation = client.agents.launch_async(
    LaunchRequest(
        harness_type="deepseek-harness",
        template_id="your-template-id",
        runtime_budget_seconds=1800,
    )
)
agent = operation.wait(timeout=600)
```

客户端初始化见 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-launch-resp-eg"></a>

## 响应示例

HTTP 202 返回启动回执：

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "operation_id": "op_example",
    "instance_id": "ai_example",
    "status": "PENDING"
  }
}
```

查询 Operation 后返回创建结果：

<a id="code-block-2"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "operation_id": "op_example",
    "instance_id": "ai_example",
    "status": "SUCCEEDED",
    "result": {
      "instance_id": "ai_example",
      "default_session_id": "as_example",
      "template_id": "your-template-id",
      "template_source": "REUSED",
      "image_name": "DeepSeek Harness",
      "image_url": "fc-e2b-registry.cn-beijing.cr.aliyuncs.com/runtime/deepseek-harness:v0.0.55"
    }
  }
}
```

> **说明**
>
> 启动是异步操作。`launchAsync()` / `launch_async()` 返回回执后，用[查询创建或释放操作](sandbox-api-agent-operation.md)等待完成；`launch()` / `wait()` 会按本地等待时长阻塞到 READY。`runtime_budget_seconds` 只控制远端实例运行预算。

错误码见 [Harness Sandbox API 错误码](../../sandbox-api-errors.md)。

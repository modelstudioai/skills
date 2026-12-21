---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-get
---

# 查询或重新取得 Agent Handle

查询 Agent 实例状态、默认会话、底层 Sandbox ID 和能力，对 READY 实例重新取得 Handle。

<a id="前提"></a>

<a id="h-sbxapi-agent-instance-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../sandbox-api-overview.md)。SDK 使用客户端 `apiKey(...)` 自动设置 `Authorization`。

<a id="接口"></a>

<a id="h-sbxapi-agent-instance-get-endpoint"></a>

## 接口

GET`/instances/{instanceId}`

查询 Agent 状态、默认会话、底层 Sandbox ID 和能力；`connect` 对 `READY` 实例取得 Handle。

SDK 的 `getInstance(instanceId)`、`getInfo()` 返回 `AgentInstanceInfo`；`connect(instanceId)` 查询同一路径，只有 `READY` 才返回 `AgentHandle`，不会创建新实例；`agent.get()`、`agent.getInfo()` 重新读取实例。Python 对应 `client.agents.get_instance()`、`client.agents.connect()` 和 `agent.get()`、`agent.get_info()`。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-instance-get-path"></a>

## 路径参数

`instanceId`string必填

托管 Agent 实例 ID，来自 `AgentHandle.id()` 或启动回执的 `instance_id`；不是普通 Sandbox ID。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-instance-get-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID，响应头同时返回 `X-Request-Id`。

`data`object

实例业务对象。

`data.instance_id`string

托管 Agent 实例 ID。

`data.state`string

生命周期状态：`PROVISIONING`、`INITIALIZING`、`READY`、`PAUSED`、`STOPPING`、`STOPPED`、`FAILED`、`EXPIRED`。

`data.harness_type`string

Harness 类型：`deepseek-harness` 或 `openclaw`。

`data.image_name`string

镜像名称。按 `sandbox_id` 启动的实例返回 Harness 类型值（`deepseek-harness` 或 `openclaw`），其他方式返回官方目录显示名称。

`data.image_url`string

实际选择的完整镜像 URL，不是目录内部主键。

`data.template_source`string

`CREATED` 表示本次创建模板，`REUSED` 表示按 `template_id` 复用，`ADOPTED` 表示按 `sandbox_id` 复用沙箱实例关联的模板。

`data.template_id`string

模板已关联后出现；新模板创建完成前可能省略。

`data.template_version`integer

模板解析完成后出现，标识实际使用的模板版本。

`data.build_id`string

模板构建解析完成后出现。

`data.sandbox_id`string

底层 Sandbox 记录可用时出现，为普通 Harness Sandbox API 使用的公开 Sandbox ID。

`data.default_session_id`string

启动成功进入 `READY` 后出现。

`data.credential_source`string

`EXPLICIT` 表示提供了非空模型 Key，否则为 `NONE`；不包含 Key 内容。

`data.model_config`object

仅模型 Base URL 非空时出现，不返回 `api_key`；省略全部模型配置时本对象省略。

`data.model_config.base_url`string

规范化后的模型 API 地址。

`data.model_config.model_id`string

实际模型 ID。

`data.compute`object

启动选择的资源规格。

`data.compute.cpu`integer

正整数，CPU 核数。

`data.compute.memory_mib`integer

正整数，内存 MiB。

`data.expires_at`string

Sandbox 分配完成后出现，ISO 8601 到期时间。

`data.max_upload_bytes`long

附件上传上限，单位字节；默认 16777216，服从平台实际配置。

`data.capabilities`object

启动成功后出现，包含以下能力字段。

`data.capabilities.multi_turn`string

当前两种 Harness 均返回 `supported`。

`data.capabilities.text_events`string

当前两种 Harness 均返回 `supported`。

`data.capabilities.token_stream`string

当前两种 Harness 均返回 `supported`。

`data.capabilities.event_replay`string

当前两种 Harness 均返回 `received_events`。

`data.capabilities.cancel`string

当前两种 Harness 均返回 `supported`。

`data.capabilities.session_resume`string

当前两种 Harness 均返回 `same_process`。

`data.capabilities.process_restart_resume`string

当前两种 Harness 均返回 `unsupported`。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-instance-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$BASE_URL/instances/ai_example" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentInstanceInfo;

AgentInstanceInfo instance = client.agents().getInstance("ai_example");
AgentHandle agent = client.agents().connect("ai_example");
AgentInstanceInfo current = agent.getInfo();
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
instance = client.agents.get_instance("ai_example")
agent = client.agents.connect("ai_example")
current = agent.get_info()
```

客户端初始化见 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-instance-get-resp-eg"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "instance_id": "ai_example",
    "state": "READY",
    "harness_type": "deepseek-harness",
    "image_name": "DeepSeek Harness",
    "image_url": "registry.example/team/deepseek-harness:tag",
    "template_source": "CREATED",
    "template_id": "template_example",
    "template_version": 1,
    "build_id": "build_example",
    "sandbox_id": "sbx_example",
    "default_session_id": "as_example",
    "credential_source": "EXPLICIT",
    "model_config": {
      "base_url": "https://model.example/v1",
      "model_id": "qwen3.7-plus"
    },
    "compute": {
      "cpu": 2,
      "memory_mib": 4096
    },
    "expires_at": "2026-11-19T12:30:00Z",
    "max_upload_bytes": 16777216,
    "capabilities": {
      "multi_turn": "supported",
      "text_events": "supported",
      "token_stream": "supported",
      "event_replay": "received_events",
      "cancel": "supported",
      "session_resume": "same_process",
      "process_restart_resume": "unsupported"
    }
  }
}
```

单实例详情不额外补 `created_at`，也不回传 `runtime_budget_seconds`、模型 `api_key` 或原生连接凭据。未完成初始化时 `template_id`、`build_id`、`sandbox_id`、`default_session_id`、`capabilities` 等字段按阶段省略，不能用已就绪示例推断它们始终存在。

> **说明**
>
> `connect()` 只对 `READY` 实例返回 Handle，不会创建新实例。通过普通 Harness Sandbox API 暂停底层实例后，查询显示 `PAUSED`，恢复后显示 `READY`，到期前释放后显示 `STOPPED`；`EXPIRED` 表示生命周期到期。调用 Agent API 释放时返回 Operation，等待 `SUCCEEDED` 确认完成；重复释放复用进行中或已成功的 Operation，个人模板继续保留。`sandbox_id` 供普通 Harness Sandbox API 使用，本接口仍使用托管 Agent 的 `instance_id`。

错误码见 [Harness Sandbox API 错误码](../../sandbox-api-errors.md)。

---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-instance-list
---

# 列举 Agent 实例

分页查询当前调用身份可访问的 Agent 实例，返回实例列表和下一页游标。

<a id="前提"></a>

<a id="h-sbxapi-agent-instance-list-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../sandbox-api-overview.md)。SDK 使用客户端 `apiKey(...)` 自动设置 `Authorization`。

<a id="接口"></a>

<a id="h-sbxapi-agent-instance-list-endpoint"></a>

## 接口

GET`/instances`

分页查回当前调用身份可访问的 Agent 实例，按资源登记顺序倒序返回；一次只返回一页。

SDK 使用 `agents().listInstances()` 或 `listInstances(limit, cursor)`，返回 `AgentPage<AgentInstanceInfo>`：`items()` 为本页实例，`nextCursor()` 为下一页游标，没有下一页时为 `null`。Python 使用 `client.agents.list_instances(limit=..., cursor=...)`，读取 `items` 和 `next_cursor`。

<a id="查询参数"></a>

<a id="h-sbxapi-agent-instance-list-query"></a>

## 查询参数

`limit`integer可选

每页数量，默认 50，范围 1–100。

`cursor`string可选

省略表示首页。传入同一身份、同一资源集合及同一父资源返回的 `next_cursor`，最多 256 字符。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-instance-list-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID，响应头同时返回 `X-Request-Id`。

`data`object

列表业务对象。

`data.items`array

本页实例，空集合返回 `[]`。

`data.next_cursor`string

仅存在下一页时出现；最后一页省略，SDK 的 `nextCursor()` 返回 `null`。

<a id="实例字段"></a>

<a id="h-sbxapi-agent-instance-list-item"></a>

## 实例字段

`data.items[].instance_id`string

托管 Agent 实例 ID。

`data.items[].state`string

生命周期状态：`PROVISIONING`、`INITIALIZING`、`READY`、`PAUSED`、`STOPPING`、`STOPPED`、`FAILED`、`EXPIRED`。

`data.items[].harness_type`string

Harness 类型：`deepseek-harness` 或 `openclaw`。

`data.items[].image_name`string

镜像名称。按 `sandbox_id` 启动的实例返回 Harness 类型值（`deepseek-harness` 或 `openclaw`），其他方式返回官方目录显示名称。

`data.items[].image_url`string

实际选择的完整镜像 URL，不是目录内部主键。

`data.items[].template_source`string

`CREATED` 表示本次创建模板，`REUSED` 表示按 `template_id` 复用，`ADOPTED` 表示按 `sandbox_id` 复用沙箱实例关联的模板。

`data.items[].template_id`string

模板已关联后出现；新模板创建完成前可能省略。

`data.items[].template_version`integer

模板解析完成后出现，标识实际使用的模板版本。

`data.items[].build_id`string

模板构建解析完成后出现。

`data.items[].sandbox_id`string

底层 Sandbox 记录可用时出现，为普通 Harness Sandbox API 使用的公开 Sandbox ID。

`data.items[].default_session_id`string

启动成功进入 `READY` 后出现。

`data.items[].credential_source`string

`EXPLICIT` 表示提供了非空模型 Key，否则为 `NONE`；不包含 Key 内容。

`data.items[].model_config`object

仅模型 Base URL 非空时出现，不返回 `api_key`；省略全部模型配置时本对象省略。

`data.items[].model_config.base_url`string

规范化后的模型 API 地址。

`data.items[].model_config.model_id`string

实际模型 ID。

`data.items[].compute`object

启动选择的资源规格。

`data.items[].compute.cpu`integer

正整数，CPU 核数。

`data.items[].compute.memory_mib`integer

正整数，内存 MiB。

`data.items[].expires_at`string

Sandbox 分配完成后出现，ISO 8601 到期时间。

`data.items[].max_upload_bytes`long

附件上传上限，单位字节；默认 16777216，服从平台实际配置。

`data.items[].capabilities`object

启动成功后出现，包含以下能力字段。

`data.items[].capabilities.multi_turn`string

当前两种 Harness 均返回 `supported`。

`data.items[].capabilities.text_events`string

当前两种 Harness 均返回 `supported`。

`data.items[].capabilities.token_stream`string

当前两种 Harness 均返回 `supported`。

`data.items[].capabilities.event_replay`string

当前两种 Harness 均返回 `received_events`。

`data.items[].capabilities.cancel`string

当前两种 Harness 均返回 `supported`。

`data.items[].capabilities.session_resume`string

当前两种 Harness 均返回 `same_process`。

`data.items[].capabilities.process_restart_resume`string

当前两种 Harness 均返回 `unsupported`。

`data.items[].created_at`string

列表项始终有，ISO 8601 资源登记时间；单实例详情不额外补此字段。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-instance-list-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$BASE_URL/instances?limit=20" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentInstanceInfo;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentPage;

AgentPage<AgentInstanceInfo> page = client.agents().listInstances();
for (AgentInstanceInfo instance : page.items()) {
    System.out.println(instance.instanceId() + " " + instance.state());
}
String nextCursor = page.nextCursor();
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
page = client.agents.list_instances(limit=20)
for instance in page.items:
    print(instance.instance_id, instance.state)
next_cursor = page.next_cursor
```

客户端初始化见 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-instance-list-resp-eg"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "items": [
      {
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
        },
        "created_at": "2026-11-19T12:00:00Z"
      }
    ],
    "next_cursor": "cursor_example"
  }
}
```

示例展示一个已就绪实例的常用字段；`compute` 数值和镜像 URL 是示意，实际值由当前环境目录和所选模板决定。继续翻页时原样传入 `next_cursor`，直到响应省略该字段。

> **说明**
>
> 列表一次只返回一页，`limit` 必须在 1–100 之间。实例字段按实际初始化阶段出现，可选字段不会统一填成 `null`；`next_cursor` 只在存在下一页时出现。SDK 返回的页对象不是 `AgentHandle`，需要 Handle 时使用查询实例或 `connect()`。

错误码见 [Harness Sandbox API 错误码](../../sandbox-api-errors.md)。

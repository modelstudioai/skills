---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-release
---

# 释放 Agent

异步停止并释放托管 Agent 的底层 Sandbox，返回释放 Operation，并保留个人模板。

<a id="前提"></a>

<a id="h-sbxapi-agent-release-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../application-api-reference/sandbox-api/sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-release-endpoint"></a>

## 接口

DELETE`/instances/{instanceId}`

异步停止 Harness 并释放底层 Sandbox，返回释放 Operation。个人模板保留。无业务请求体。

SDK：`agent.release()` 或 `agents().release(instanceId)`，返回 `OperationHandle`；`awaitInfo(wait)` 返回 `AgentOperationInfo`，等待操作完成。Python 对应 `release.wait(timeout=...)`，单位为秒。

<a id="请求头"></a>

<a id="h-sbxapi-agent-release-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用当前工作空间的平台鉴权凭据。SDK 通过客户端 `apiKey(...)` 自动设置。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-release-path"></a>

## 路径参数

`instanceId`string必填

目标托管 Agent ID。不能填写普通 Sandbox ID。

<a id="sdk-参数"></a>

<a id="h-sbxapi-agent-release-sdk"></a>

## SDK 参数

`wait`Duration调用等待方法时必填

`OperationHandle.await` / `awaitInfo` 的本地总等待预算，须大于 0。不是 DELETE 的 Query 或 Body 字段。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-release-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID，响应头同时有 `X-Request-Id`。

`data.operation_id`string

本次或复用的释放 Operation ID。

`data.instance_id`string

被释放的托管 Agent ID。

`data.status`string

新释放回执初始为 `PENDING`；重复释放可直接返回同一操作的当前 `PENDING`、`SUCCEEDED` 等状态。

`data.result`object

已成功的重复释放回执可出现；新接收的操作通常尚无。

`data.result.instance_id`string

释放成功时的结果字段。释放结果不包含默认 Session、模板或 Sandbox 详情。

`data.error`object

操作失败时可出现。

`data.error.code`string

`error` 出现时的业务错误码，例如 `SANDBOX_RELEASE_FAILED`。

`data.error.message`string

`error` 出现时的错误说明。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-release-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X DELETE "$BASE_URL/instances/ai_example" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentOperationInfo;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.OperationHandle;

OperationHandle release = client.agents().release("ai_example");
AgentOperationInfo done = release.awaitInfo(Duration.ofMinutes(3));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import SandboxClient

with SandboxClient(base_url=BASE_URL, api_key=API_KEY) as client:
    release = client.agents.release("ai_example")
    done = release.wait(timeout=180)
    print(done.status)
```

客户端初始化见 [SDK](../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

已有 `AgentHandle` 时，可直接调用 `agent.release()`；使用实例 ID 时调用 `agents().release(instanceId)`。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-release-resp-eg"></a>

## 响应示例

HTTP 202 返回释放回执：

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "operation_id": "op_release",
    "instance_id": "ai_example",
    "status": "PENDING"
  }
}
```

响应头 `Location` 指向 `/api/v1/agentstudio/agent-runtime/operations/{operation_id}`。

调用[查询创建或释放操作](../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md)后返回完成结果：

<a id="code-block-2"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "operation_id": "op_release",
    "instance_id": "ai_example",
    "status": "SUCCEEDED",
    "result": {
      "instance_id": "ai_example"
    }
  }
}
```

> **说明**
>
> 释放是异步操作。HTTP 202 只表示操作已接受，需调用[查询创建或释放操作](../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-start/sandbox-api-agent-operation.md)读取 `status` 判断是否成功；Operation 查询成功不等于释放成功。重复释放仍返回 202，可能返回同一 Operation 的进行中或已完成状态。成功后实例状态为 `STOPPED`，个人模板保留；失败后的重试须显式发起。

错误码见 [Harness Sandbox API 错误码](../application-api-reference/sandbox-api/sandbox-api-errors.md)。

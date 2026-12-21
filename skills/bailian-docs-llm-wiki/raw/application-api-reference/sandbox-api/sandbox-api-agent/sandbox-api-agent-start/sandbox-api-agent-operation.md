---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-operation
---

# 查询创建或释放操作

查询异步创建或释放 Operation 的进度、结果和错误，确认资源可用后再继续调用。

<a id="前提"></a>

<a id="h-sbxapi-agent-operation-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../../sandbox-api-overview.md)。SDK 使用客户端 `apiKey(...)` 自动设置 `Authorization`。

<a id="接口"></a>

<a id="h-sbxapi-agent-operation-endpoint"></a>

## 接口

GET`/operations/{operationId}`

读取异步创建或释放 Operation 的当前快照，返回进度、结果和错误。

SDK 使用 `agents().operation(id)` 构造操作句柄。`get()`、`getInfo()` 查询一次；`await()`、`awaitInfo()` 在本地等待到终态。`wait` 是 SDK 的本地总等待预算，不是 HTTP 参数。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-operation-path"></a>

## 路径参数

`operationId`string必填

创建或释放回执中的 Operation ID。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-operation-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID，响应头同时返回 `X-Request-Id`。

`data`object

Operation 业务对象。

`data.operation_id`string

异步创建或释放的 Operation ID。

`data.instance_id`string

所属托管 Agent 实例 ID。

`data.status`string

操作状态：`PENDING`、`RUNNING`、`SUCCEEDED`、`FAILED`、`UNKNOWN`。不是 Turn 状态。

`data.result`object

操作成功后出现。创建与释放的结果结构不同。

`data.result.instance_id`string

创建成功和释放成功均返回。

`data.result.default_session_id`string

仅创建成功：已建立的默认会话 ID。

`data.result.template_id`string

仅创建成功：使用的个人模板 ID。

`data.result.template_source`string

仅创建成功：`CREATED` 表示本次创建模板，`REUSED` 表示按 `template_id` 复用，`ADOPTED` 表示按 `sandbox_id` 复用沙箱实例关联的模板。

`data.result.image_name`string

仅创建成功：镜像名称。按 `sandbox_id` 启动时返回 Harness 类型值（`deepseek-harness` 或 `openclaw`），其他方式返回官方目录显示名称。

`data.result.image_url`string

仅创建成功：实际选择的完整镜像 URL。

`data.error`object

失败或结果未确认时出现。

`data.error.code`string

业务错误码。

`data.error.message`string

错误说明。

`data.error.phase`string

启动失败时可出现：`create_template`、`allocate_sandbox` 或 `start_harness`；释放错误不带此字段。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-operation-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$BASE_URL/operations/op_example" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentOperationInfo;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.OperationHandle;
import java.time.Duration;

OperationHandle operation = client.agents().operation("op_example");
AgentOperationInfo current = operation.getInfo();
AgentOperationInfo done = operation.awaitInfo(Duration.ofSeconds(60));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
operation = client.agents.operation("op_example")
current = operation.get()
done = operation.wait(timeout=60)
```

客户端初始化见 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-operation-resp-eg"></a>

## 响应示例

创建成功返回完整的 `result`：

<a id="code-block"></a>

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
      "template_id": "template_example",
      "template_source": "CREATED",
      "image_name": "DeepSeek Harness",
      "image_url": "registry.example/team/deepseek-harness:tag"
    }
  }
}
```

释放成功的 `result` 只有 `instance_id`：

<a id="code-block-2"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "operation_id": "op_example",
    "instance_id": "ai_example",
    "status": "SUCCEEDED",
    "result": {
      "instance_id": "ai_example"
    }
  }
}
```

失败时 HTTP 仍可返回 `200`，业务错误位于 `data.error`：

<a id="code-block-3"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "operation_id": "op_example",
    "instance_id": "ai_example",
    "status": "FAILED",
    "error": {
      "code": "SANDBOX_RELEASE_FAILED",
      "message": "Unable to confirm Sandbox release"
    }
  }
}
```

> **说明**
>
> 查询返回 Operation 的当前快照，HTTP `200` 不代表业务成功，需按 `data.status` 和 `data.error` 判断。`operation(id)` 只构造句柄：Java 的 `get()`、`await()` 返回解包后的 `JsonNode`，`getInfo()`、`awaitInfo()` 返回 `AgentOperationInfo`；Python 的 `get()`、`wait()` 返回 `AgentOperationInfo`。等待遇到 `FAILED` 或 `UNKNOWN` 会抛出异常；超时或写结果未确认时用同一 `operationId` 重新查询，不要自动重发创建或释放请求。

错误码见 [Harness Sandbox API 错误码](../../sandbox-api-errors.md)。

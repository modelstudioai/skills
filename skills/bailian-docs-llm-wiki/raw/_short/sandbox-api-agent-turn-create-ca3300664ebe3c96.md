---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-turn-create
---

# 提交一次对话 Turn

向指定托管会话提交文本和可选附件，创建一个对话轮次并返回 Turn ID。

<a id="前提"></a>

<a id="h-sbxapi-agent-turn-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../application-api-reference/sandbox-api/sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-agent-turn-create-endpoint"></a>

## 接口

POST`/sessions/{sessionId}/turns`

提交文本及可选附件引用，创建一个对话轮次，返回 `turn_id`。SDK 方法：`session.submit(text[, deadline])`、`submitWithFiles(text, files[, deadline])`。

<a id="路径参数"></a>

<a id="h-sbxapi-agent-turn-create-path"></a>

## 路径参数

`sessionId`string必填

目标托管会话 ID，来自默认会话、新建会话或会话列表。所属实例须为 `READY`。

<a id="请求体"></a>

<a id="h-sbxapi-agent-turn-create-req"></a>

## 请求体

`input`array<object>必填

文本块数组。每项严格为 `{"type":"text","text":"…"}`，无额外键。连同附件提示在内共 1-128 项，总文本长度为 1-1048576 个 UTF-8 字节。

`input[].type`string必填

固定为 `text`，不接受图片、文件内容块或其他类型。

`input[].text`string必填

文本内容，总字节数须非零。SDK `submit(text)` 额外要求 text 非空白。

`attachment_ids`array<string>可选

最多 16 个非空且互不重复的附件 ID，须属于同一身份、同一实例。不是本地路径或文件二进制。传 `[]` 表示不引用附件；显式传入 `null` 无效。

`deadline_seconds`integer可选

本轮远端执行期限，单位秒，范围 1-3600，默认 120。显式传入 `null` 无效。

<a id="sdk-参数"></a>

<a id="h-sbxapi-agent-turn-create-sdk"></a>

## SDK 参数

`text`string必填

SDK 自动构造一个文本块。

`files`listsubmitWithFiles 时必填

使用 `upload(...)` 返回的附件。空列表表示不引用附件，列表不能为 `null`。

`deadline`Duration / integer可选

Java 为 `Duration`，Python 为整数秒。须为正的整秒；省略时由平台使用 120 秒。这是远端轮次执行期限，不是 `awaitResult(wait)` 的本地等待时长。

<a id="响应字段"></a>

<a id="h-sbxapi-agent-turn-create-resp"></a>

## 响应字段

`request_id`string

本次请求的追踪 ID。

`data.turn_id`string

轮次 ID，始终返回。

`data.instance_id`string

轮次所属托管 Agent ID，始终返回。

`data.session_id`string

轮次所属会话 ID，始终返回。

`data.status`string

轮次状态：`ACCEPTED`、`RUNNING`、`CANCEL_REQUESTED`、`SUCCEEDED`、`CANCELLED`、`FAILED`、`UNKNOWN`。

`data.schema_version`integer

正常结果快照中为 `1`；仅返回元数据或合成 `UNKNOWN` 结果时可能省略。

`data.sandbox_id`string

轮次结果关联的 Sandbox 标识，仅作为结果元数据返回，不是普通 Harness Sandbox API 使用的 sandboxID。仅返回元数据或合成 `UNKNOWN` 结果时可能省略。Java `TurnResult` 不提供 sandboxId getter，完整结果保留在 `data()`；调用普通 Harness Sandbox API 时使用实例详情中的公开 Sandbox ID。

`data.output`array<object>

已接收的正文。初始为一个空文本块；历史尚未建立且仅返回元数据时可能省略。

`data.output[].type`string

当前为 `text`。

`data.output[].text`string

已接收文本或终态完整文本，可以为空。SDK `text()` 拼接 `type=text` 的文本块。

`data.output_status`string

正常结果快照且非终态时为 `partial`；仅 `ACCEPTED` 元数据回退时可能省略。终态按结果为 `complete`、`truncated`、`refused`、`partial` 或 `unknown`。提交后的初始 `ACCEPTED` 快照通常没有此字段。

`data.stop_reason`string

确认终态时出现，可能为 `end_turn`、`cancelled`、`max_tokens`、`max_turn_requests`、`refusal`、`native_error`、`not_dispatched`；非终态和 `UNKNOWN` 不保证出现。

`data.events_end_seq`long

终态且事件边界已确定时出现，表示该 Turn 事件的结束序号；非终态省略。

`data.error`object

发生错误或结果未确认时可能出现；正常成功结果省略。

`data.error.code`string

`error` 出现时的业务错误码。

`data.error.message`string

`error` 出现时的错误说明。

<a id="请求示例"></a>

<a id="h-sbxapi-agent-turn-create-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/sessions/as_example/turns" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [
      {
        "type": "text",
        "text": "你好"
      }
    ],
    "attachment_ids": [],
    "deadline_seconds": 120
  }'
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.SessionHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.TurnHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.TurnResult;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.UploadedFile;
import java.nio.file.Paths;
import java.time.Duration;
import java.util.Arrays;

AgentHandle agent = client.agents().connect("ai_example");
SessionHandle session = agent.defaultSession();

TurnHandle turn = session.submit("你好", Duration.ofSeconds(120));
UploadedFile file = agent.upload(Paths.get("report.pdf"));
TurnHandle fileTurn = session.submitWithFiles(
        "请总结附件内容", Arrays.asList(file), Duration.ofSeconds(300));
TurnResult result = turn.awaitResult(Duration.ofMinutes(3));
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
agent = client.agents.connect("ai_example")
session = agent.default_session

turn = session.submit("你好", deadline_seconds=120)
file = agent.upload("report.pdf")
file_turn = session.submit_with_files(
    "请总结附件内容", [file], deadline_seconds=300)
result = turn.wait(timeout=180)
```

客户端初始化见 [SDK](../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agent-runtime`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-agent-turn-create-resp-eg"></a>

## 响应示例

HTTP 201 返回本轮当前结果快照：

<a id="code-block"></a>

```json
{
  "request_id": "req_example",
  "data": {
    "schema_version": 1,
    "instance_id": "ai_example",
    "sandbox_id": "sandbox_example",
    "session_id": "as_example",
    "turn_id": "ar_example",
    "status": "ACCEPTED",
    "output": [
      {
        "type": "text",
        "text": ""
      }
    ]
  }
}
```

SDK `submit()`、`submitWithFiles()` 从 `data.turn_id` 创建 `TurnHandle`，不直接返回完整 `TurnResult`；随后用 `get()`、`awaitResult()` 读取结果（Python 用 `get()`、`wait()`）。

> **说明**
>
> `ACCEPTED` 表示轮次已登记、初始结果已保存并已安排后台执行。响应是当前快照，`output_status`、`stop_reason`、`events_end_seq`、`error` 按实际状态出现。提交请求不接受 `stream` 字段，流式读取使用独立的 SSE 请求。同实例已有进行中或未确认的 Turn 时返回 409 `INSTANCE_BUSY`。`deadline_seconds` 只控制远端轮次执行期限，不影响本地等待时长。

错误码见 [Harness Sandbox API 错误码](../application-api-reference/sandbox-api/sandbox-api-errors.md)。

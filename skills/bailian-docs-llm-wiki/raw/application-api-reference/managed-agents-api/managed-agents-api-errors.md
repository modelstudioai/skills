---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-api-errors
---

# Managed Agent API 错误码

Managed Agents API 的错误响应结构与处理建议。

调用出错时，服务返回如下结构的错误响应，`request_id` 与响应头 `x-request-id` 一致：

<a id="code-block"></a>

```json
{
  "type": "error",
  "error": {
    "code": "AGENT_001",
    "message": "智能体不存在"
  },
  "request_id": "35feaacc-7914-948f-a38e-010bf8095bc1"
}
```

<a id="常见错误码"></a>

<a id="h-ma-api-errors-codes"></a>

## 常见错误码

| code | HTTP 状态码 | 说明 |
| --- | --- | --- |
| AGENT\_001 | 404 | 智能体不存在 |
| 400 | 400 | 参数校验失败，`message` 给出具体原因（如 `limit must be between 1 and 100`） |
| InvalidApiKey | 401 | 未携带或 API Key 无效（网关层） |
| Endpoint.AccessDenied | 403 | 工作空间不存在或无权限（网关层） |
| BadRequest.IllegalEndpoint | 400 | 工作空间路由无效（网关层） |

> **说明**
>
> 鉴权与工作空间路由类错误由网关直接返回，响应结构为扁平的 `{"request_id", "code", "message"}`；业务错误由服务返回，`error.code` 为业务错误码。

<a id="请求校验与运行期错误"></a>

<a id="h-ma-api-errors-runtime"></a>

## 请求校验与运行期错误

请求在校验阶段失败时，接口返回 HTTP 4xx 和上述错误响应。例如，创建或更新 Agent 的函数定义错误返回 HTTP 400（`code` 为 `AGENT_010`），回填 `function_call_output` 的参数错误返回 HTTP 400（`code` 为 `invalid_parameter`）。`error.message` 给出字段路径或原因，按提示修正后重新提交。

请求受理后产生的错误通过 SSE 事件流或 `GET /events?types=error` 中的 `type=error` 事件返回，错误详情位于 Message 顶层的 `error.code` 与 `error.message`。两类错误的常见场景如下：

| 表现 | 原因 | 处理方式 |
| --- | --- | --- |
| 创建或更新 Agent 返回 HTTP 400（`AGENT_010`） | 函数名冲突、缺少必填字段或 `parameters` 的根类型错误 | 检查错误信息中的字段路径，按[在 Agent 中声明函数](../../application-user-guide/agent-development/managed-agents/managed-agents-agent/managed-agents-builtin-tools.md#h-bt-custom-declare)修改 |
| 回填返回 HTTP 400，`invalid_parameter` | `output` 不是字符串、`call_id` 为空、`content` 结构错误，或指定了非主线程 | 更正请求后重交 |
| 回填返回 HTTP 503 | 服务暂时无法接收事件 | 稍后核对待办，使用原 `call_id` 和已保存的结果重试 |
| 错误事件 `invalid_tool_output` | 仅提交函数结果且没有一项匹配当前待办，例如误用事件 ID、审批 ID，或重复提交已结束的调用 | 查询当前待回填的 ID。格式正确的同批结果中若只有部分 ID 命中，匹配项仍可生效，按 ID 核对 |
| 错误事件 `pending_tool_approval_unresolved` | 处理普通消息时仍在等待函数结果或工具审批；仅等待函数结果时也可能出现此错误 | 同批的回填和审批均未生效。先单独提交待处理项，或先中断本轮，再发送新消息 |

<a id="常见-http-状态码"></a>

<a id="h-ma-api-errors-http"></a>

## 常见 HTTP 状态码

| HTTP 状态码 | 说明 |
| --- | --- |
| 400 | 参数缺失、格式错误、超出取值范围 |
| 401 | API Key 无效 |
| 403 | 工作空间无权限 |
| 404 | 资源不存在 |
| 409 | 当前资源状态不允许执行该操作 |
| 429 | 请求过于频繁 |
| 500 | 服务内部异常 |
| 503 | 服务暂时无法接收事件，可稍后重试 |

> **重要**
>
> 排查问题时，可使用 `request_id` 定位具体请求；继续调用请参考[概览](managed-agents-api-overview.md)中的 Endpoint 与请求约定。

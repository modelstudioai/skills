# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是 AiMiaoBi `2023-08-01` 版本 API 中的一组异步任务接口，用于围绕指定主题自动完成资料收集、数据分析与报告撰写。开发者通过提交任务获取 `TaskId`，再轮询状态或订阅 SSE 事件流跟踪进度，任务完成后下载产出物压缩包。完整接口清单见 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md)。

## 接口总览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitDeepWriteTask | 提交深度写作任务 | `aimiaobi:SubmitDeepWriteTask` | create |
| GetDeepWriteTask | 查询任务运行状态 | `aimiaobi:GetDeepWriteTask` | get |
| GetDeepWriteTaskResult | 获取任务产出物下载地址 | `aimiaobi:GetDeepWriteTaskResult` | get |
| CancelDeepWriteTask | 取消任务 | `aimiaobi:CancelDeepWriteTask` | update |
| RunDeepWriting | 以 SSE 事件流查询执行过程 | `aimiaobi:RunDeepWriting` | create |

所有接口的资源类型均为「全部资源」，不支持资源级授权，无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 智能体编排能力

深度写作由多个内置智能体协作完成，提交任务时可通过 `AgentOrchestration` 选配：

- **DataCollectorAgent**（数据收集智能体）：`Name` 指定名称，`EnableSearch` 控制是否开启联网检索。
- **DataAnalystAgent**（数据分析智能体）：`Name` 指定名称。
- **ReporterAgent**（报告智能体）：`Name` 指定名称，`EnableCitation` 控制是否在报告中开启引用标注。

SSE 事件的 `Item.Agent` 字段会标明当前输出所属的智能体（示例中出现过 `ProjectManager`），可用于在前端区分各阶段进度。

## 关键参数

### 提交任务（SubmitDeepWriteTask）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 否 | 业务空间 ID，如 `llm-1setzb9xb8m11vrc` |
| Input | string | **是** | 用户的问题/研究主题 |
| Instructions | string | 否 | 补充指令，用于约束分析维度 |
| Files | array\<object\> | 否 | 附件列表，元素含 `FileKey`（OSS 地址）、`FileName`、`FileDescription` |
| AgentOrchestration | object | 否 | 智能体选配，见上节 |

返回 `Data.TaskId` 与 `Data.Status`，提交成功后通常为 `queued`。

### 查询与取消

`GetDeepWriteTask`、`GetDeepWriteTaskResult`、`CancelDeepWriteTask` 的入参一致：`WorkspaceId` + `TaskId`。

- `GetDeepWriteTask` 返回 `TaskId`、`Input`、`Status`，仅用于查状态。
- `GetDeepWriteTaskResult` 在任务未完成（排队、执行中、失败、取消）时返回当前执行状态；已完成时返回 `Data.ArtifactUrl`，即产出物 zip 包的带签名 OSS 下载链接（含 `Expire` 参数）。详见 [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md)。
- `CancelDeepWriteTask` 成功后 `Status` 变为 `cancelled`。

### 任务状态枚举

`queued`（排队中）、`in_progress`（运行中）、`completed`（已完成）、`failed`（失败）、`cancelled`（已取消）。

### 事件流（RunDeepWriting）

请求语法：`POST /pop/deepWrite/runDeepWriting HTTP/1.1`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | **是** | 业务空间 ID |
| TaskId | string | 否 | 任务 ID |
| Cursor | integer | 否 | 游标，流式事件序号，用于断点续读 |

响应分为 `Header` 与 `Payload` 两部分：

- `Header.Event` 事件类型：`response.created`（任务已创建）、`response.sub_task.created`（子任务已创建）、`response.output_item.done`（中间结果输出完成）、`response.completed`（任务完成）。另含 `SessionId`、`TaskId`、`TraceId`、`StatusCode`。
- `Payload.Output`：`SequenceNumber`（事件序号）、`OutputIndex`（新增 item 序号）、`Response`（本次任务 Id 与 Status）、`Item`。
- `Item.Type` 为 `function_call` 时，读取 `Name`（函数名）、`Arguments`（入参）、`Result`（输出）；为 `message` 时，读取 `Content[].Text`（`Type` 为 `output_text`）。`Item.Agent` 标识产出该 item 的智能体。

完整字段定义见 [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md)。

## 典型使用流程

1. 调用 `SubmitDeepWriteTask`，传入 `Input`（必填）、可选 `Instructions`、`Files` 与 `AgentOrchestration`，记录返回的 `TaskId`。
2. 跟踪进度，二选一：
   - **轮询**：定期调用 `GetDeepWriteTask` 检查 `Status`。
   - **流式**：调用 `RunDeepWriting` 消费 SSE 事件，按 `Cursor` / `SequenceNumber` 递增推进，直到收到 `response.completed`。
3. `Status` 为 `completed` 后调用 `GetDeepWriteTaskResult`，取 `ArtifactUrl` 下载 zip 产出物。
4. 如需中止，调用 `CancelDeepWriteTask`。

提交示例（JSON 返回）：

```json
{
  "RequestId": "xxxxx",
  "Success": true,
  "Data": {
    "TaskId": "xbabac91-fdad-44d6-95ce-******",
    "Status": "queued"
  }
}
```

## 限制与注意事项

- **附件必须走 OSS**：`Files[].FileKey` 需为 `oss://` 形式地址（如 `oss://default/aimiaobi-poc/aimiaobi/deep-write-upload/1_1/xxx.txt`），接口本身不接受文件二进制上传。
- **下载链接有时效**：`ArtifactUrl` 带 `Expire` 参数，属临时签名 URL，应在获取后尽快下载，不要长期缓存或对外分发。
- **权限校验**：`RunDeepWriting` 明确返回 `403 / NoPermission`（`You are not authorized to perform this action.`），提示检查 `WorkspaceId` 赋值；其余接口错误码统一查阅[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **异步语义**：提交成功仅代表任务已入队（`queued`），不代表写作完成；不要在提交后立即请求结果。
- **状态判断优先于 Success 字段**：`Success=true` 只表示 API 调用成功，业务结果需看 `Data.Status`。

> **注意**：`WorkspaceId` 在 `SubmitDeepWriteTask`、`GetDeepWriteTask`、`GetDeepWriteTaskResult`、`CancelDeepWriteTask` 中标注为「否」（非必填），但在 `RunDeepWriting` 中标注为「是」。实际调用建议一律显式传入正确的 `WorkspaceId`，否则可能触发 `NoPermission`。同理，查询类接口的 `TaskId` 虽标注非必填，缺失时无法定位任务，应始终传入。

> **注意**：`RunDeepWriting` 的接口名为「Run」且 RAM 访问级别为 `create`，但文档描述其功能为「查询深度写作事件」，即以 SSE 下发已有任务的执行详情，并非另起一个写作任务。提交任务请使用 `SubmitDeepWriteTask`，参见 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md)。

> **注意**：`RunDeepWriting` 中 `Payload.Output.Response.Status` 与 `Item.Status` 仅有 `in_progress` / `completed` 两个枚举，与其他接口的五态任务状态不同；判断任务整体是否失败或取消，应以 `GetDeepWriteTask` 的 `Status` 为准。此外该接口返回示例中 `Header.ErrorCode` 为数字 `403`、`SequenceNumber` 为数字 `1`，而参数表声明为 string，解析时建议做兼容处理。

## 来源文档

- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)



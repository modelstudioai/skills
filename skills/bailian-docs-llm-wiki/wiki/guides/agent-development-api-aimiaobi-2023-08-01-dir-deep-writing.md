# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是 AiMiaoBi `2023-08-01` API 版本下的一组异步任务接口，用于围绕指定主题进行资料收集、数据分析与报告生成。开发者通过提交任务获取 `TaskId`，随后轮询状态或订阅 SSE 事件流跟踪执行过程，任务完成后下载产出物压缩包。完整接口清单见 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md)。

## 接口总览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitDeepWriteTask | 提交深度写作任务 | `aimiaobi:SubmitDeepWriteTask` | create |
| GetDeepWriteTask | 查询任务运行状态 | `aimiaobi:GetDeepWriteTask` | get |
| GetDeepWriteTaskResult | 获取任务产出物下载地址 | `aimiaobi:GetDeepWriteTaskResult` | get |
| CancelDeepWriteTask | 取消任务 | `aimiaobi:CancelDeepWriteTask` | update |
| RunDeepWriting | 以 SSE 流式下发执行事件 | `aimiaobi:RunDeepWriting` | create |

所有接口的资源类型均为「全部资源」，不支持资源级授权，无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 智能体编排能力

深度写作在后台由多个智能体协同完成，[SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) 的 `AgentOrchestration` 参数允许对各环节做选配：

- **DataCollectorAgent**（数据收集智能体）：`Name` 指定名称，`EnableSearch` 控制是否开启联网检索。
- **DataAnalystAgent**（数据分析智能体）：`Name` 指定名称。
- **ReporterAgent**（报告智能体）：`Name` 指定名称，`EnableCitation` 控制是否在报告中开启引用标注。

SSE 事件的 `Item.Agent` 字段会回传实际输出该条目的智能体名称（示例中出现 `ProjectManager`），可用于定位执行阶段。

> **注意**：原始文档未列出各 Agent `Name` 字段的可选枚举值，也未说明底层使用的模型。上述示例值仅为字段名本身，实际可用取值需向服务方确认，不要直接照抄示例。

## 关键参数

### 提交任务（SubmitDeepWriteTask）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 否 | 业务空间 ID，如 `llm-1setzb9xb8m11vrc` |
| `Input` | string | **是** | 用户问题 / 研究主题 |
| `Instructions` | string | 否 | 补充指令，用于约束分析维度 |
| `Files` | array\<object\> | 否 | 附件列表 |
| `Files[].FileKey` | string | 否 | 附件 OSS 地址，形如 `oss://default/aimiaobi-poc/aimiaobi/deep-write-upload/...` |
| `Files[].FileName` / `FileDescription` | string | 否 | 附件名称与备注 |
| `AgentOrchestration` | object | 否 | 智能体选配，见上节 |

返回 `Data.TaskId` 与 `Data.Status`，后续所有接口均以该 `TaskId` 为句柄。

### 查询与取消

`GetDeepWriteTask`、`GetDeepWriteTaskResult`、`CancelDeepWriteTask` 的请求参数一致：`WorkspaceId` + `TaskId`。

- `GetDeepWriteTask` 返回 `TaskId`、`Input`、`Status`，仅用于状态探测。
- `GetDeepWriteTaskResult` 返回 `ArtifactUrl`——一个带 `Expire` 参数的 OSS 预签名 zip 下载地址。任务未完成时只返回当前执行状态，不返回 URL。详见 [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md)。
- `CancelDeepWriteTask` 成功后 `Status` 变为 `cancelled`。

### 任务状态枚举

`queued`（排队中）、`in_progress`（运行中）、`completed`（已完成）、`failed`（失败）、`cancelled`（已取消）。四个任务类接口共用同一套枚举。

### 流式事件（RunDeepWriting）

请求语法：`POST /pop/deepWrite/runDeepWriting HTTP/1.1`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | **是** | 业务空间 ID |
| `TaskId` | string | 否 | 任务 ID |
| `Cursor` | integer | 否 | 游标，指定从第几个流式事件开始接收 |

响应分为 `Header` 与 `Payload` 两部分：

- `Header.Event` 事件类型：`response.created`（任务已创建）、`response.sub_task.created`（子任务已创建）、`response.output_item.done`（中间结果输出完成）、`response.completed`（任务完成）。另含 `SessionId`、`TaskId`、`TraceId`、`StatusCode`。
- `Payload.Output.SequenceNumber` 为事件序号，可与 `Cursor` 配合实现断点续读；`OutputIndex` 为本次新增 item 的序号。
- `Payload.Output.Item.Type` 取 `function_call` 或 `message`：
  - `function_call`：读取 `Name`（函数名）、`Arguments`（入参）、`Result`（函数输出）。
  - `message`：读取 `Content[]`，其中 `Type` 为 `output_text`，`Text` 为文本内容（任务结束标记示例为 `<TASK_DONE>`）。
- `Item.Agent` 标识产出该 item 的智能体。

字段细节参见 [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md)。

## 典型调用流程

1. 调用 `SubmitDeepWriteTask`，传入 `Input`（必要时附 `Instructions`、`Files`、`AgentOrchestration`），保存返回的 `TaskId`。
2. 二选一跟踪进度：
   - **轮询**：定期调用 `GetDeepWriteTask` 检查 `Status`，直到 `completed` / `failed` / `cancelled`。
   - **流式**：调用 `RunDeepWriting` 接收 SSE 事件，实时展示子任务与中间产物；连接中断后用最后收到的 `SequenceNumber` 作为 `Cursor` 重连。
3. 状态为 `completed` 后调用 `GetDeepWriteTaskResult` 取 `ArtifactUrl`，下载 zip 产出物。
4. 需要提前终止时调用 `CancelDeepWriteTask`。

## 限制与注意事项

- **WorkspaceId 必填性不一致**：`RunDeepWriting` 明确标注 `WorkspaceId` 为必填，其余四个接口标注为「否」。建议所有调用都显式传入正确的 `WorkspaceId`，避免落到默认空间导致 `NoPermission`。
- **TaskId 必填性标注宽松**：查询、取消、结果三个接口均把 `TaskId` 标为非必填，但语义上缺失即无法定位任务，实际应视为必填。
- **产出物链接有时效**：`ArtifactUrl` 携带 `Expire` 参数，属于临时预签名地址，应在获取后尽快下载，不要长期缓存或对外分发。
- **权限错误**：`RunDeepWriting` 返回 HTTP 403 / `NoPermission`（`You are not authorized to perform this action.`）时，优先检查 `WorkspaceId` 赋值及 RAM 策略中对应的 `aimiaobi:*` Action。
- **示例响应中的字段并非真实成功样例**：多篇文档的「正常返回示例」同时包含 `Success: true` 与 `Code: DataNotExists`、`HttpStatusCode: 400`，属占位内容。

> **注意**：判断请求成败请以 `Success` 与实际 HTTP 状态码为准，不要照搬示例中的 `Code`/`HttpStatusCode` 组合；`RunDeepWriting` 的 `Header.ErrorCode` 在文档表格中定义为 string，而 JSON 示例给出的是数字 `403`，解析时需做兼容处理。

- 更多错误码统一查阅 AiMiaoBi `2023-08-01` 的错误中心。

## 来源文档

- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)



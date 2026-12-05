# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是百炼 AiMiaoBi `2023-08-01` 版本下的一组异步任务 API，用于围绕某个研究/分析主题自动完成资料收集、数据分析与报告撰写。开发者提交任务后由系统后台调度执行，通过轮询或 SSE 事件流跟踪进度，任务完成后下载产出物压缩包。本文汇总该目录下 5 个接口的参数、调用顺序与注意事项。

## 接口总览

完整清单见 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md)。

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitDeepWriteTask | 提交深度写作任务 | `aimiaobi:SubmitDeepWriteTask` | create |
| GetDeepWriteTask | 查询任务运行状态 | `aimiaobi:GetDeepWriteTask` | get |
| GetDeepWriteTaskResult | 获取任务产出物下载地址 | `aimiaobi:GetDeepWriteTaskResult` | get |
| CancelDeepWriteTask | 取消任务 | `aimiaobi:CancelDeepWriteTask` | update |
| RunDeepWriting | 以 SSE 下发执行过程事件 | `aimiaobi:RunDeepWriting` | create |

所有接口均为「全部资源」级授权，不支持资源级授权，无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 智能体编排能力

深度写作不是单模型调用，而是多智能体协作流水线。提交任务时可通过 `AgentOrchestration` 选配三类智能体：

- **DataCollectorAgent**（数据收集）：`Name` 指定智能体名称，`EnableSearch`（boolean）控制是否开启联网检索。
- **DataAnalystAgent**（数据分析）：`Name` 指定智能体名称。
- **ReporterAgent**（报告撰写）：`Name` 指定智能体名称，`EnableCitation`（boolean）控制是否在报告中开启引用标注。

执行过程中还可见 `ProjectManager` 等调度型 Agent 输出的 item（见下文事件流）。原始文档未列出各 Agent 的可选名称枚举与底层模型，需按业务空间实际配置填写。

## 关键参数

### 提交任务：SubmitDeepWriteTask

详见 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 否 | 业务空间 ID，如 `llm-1setzb9xb8m11vrc` |
| Input | string | **是** | 研究主题/问题，如「北京2025年新能源汽车发展趋势」 |
| Instructions | string | 否 | 补充指令，限定分析维度 |
| Files | array\<object\> | 否 | 附件列表 |
| Files[].FileKey | string | 否 | 附件 OSS 地址，形如 `oss://default/aimiaobi-poc/aimiaobi/deep-write-upload/1_1/xxx.txt` |
| Files[].FileName / FileDescription | string | 否 | 附件名称与备注 |
| AgentOrchestration | object | 否 | 智能体选配，见上节 |

返回 `Data.TaskId` 与 `Data.Status`，后续所有接口均以 `TaskId` 为句柄。

### 任务状态枚举

`queued`（排队中）、`in_progress`（运行中）、`completed`（已完成）、`cancelled`（已取消）、`failed`（失败）。五个状态在 Submit / Get / Cancel 三个接口中定义一致。

### 查询与取消

[GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) 与 CancelDeepWriteTask 入参相同：`WorkspaceId` + `TaskId`；返回 `TaskId`、`Input`、`Status`。Cancel 成功后 `Status` 变为 `cancelled`。

### 获取结果：GetDeepWriteTaskResult

- 任务未完成（排队/执行中/失败/取消）时，仅返回当前执行状态。
- 任务 `completed` 时返回 `Data.ArtifactUrl`——产出物 **zip 压缩包**的带签名 OSS 下载地址（URL 含 `Expire` 参数）。

> **注意**：`ArtifactUrl` 是限时签名链接，不要持久化存储或缓存该 URL；应在需要下载时重新调用接口获取。同时，未完成场景下文档描述会「返回当前执行状态」，但返回参数表中并未列出 `Status` 字段，实际字段以线上返回为准。

### 事件流：RunDeepWriting

请求语法：`POST /pop/deepWrite/runDeepWriting HTTP/1.1`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | **是** | 业务空间 ID |
| TaskId | string | 否 | 任务 ID |
| Cursor | integer | 否 | 游标，流式事件序号，用于断点续读 |

响应分为 `Header` 与 `Payload`：

- `Header.Event` 枚举：`response.created`（任务已创建）、`response.sub_task.created`（子任务已创建）、`response.output_item.done`（中间结果输出完成）、`response.completed`（任务完成）。另含 `SessionId`、`TaskId`、`TraceId`、`StatusCode`。
- `Payload.Output`：`Type`（同 Event）、`SequenceNumber`（事件序号）、`OutputIndex`（新增 item 序号）、`Response{Id, Status}`。
- `Payload.Output.Item`：`Type` 为 `function_call` 时读取 `Name` / `Arguments` / `Result`；为 `message` 时读取 `Content[]`（`Type=output_text`，`Text` 为文本，任务结束标记为 `<TASK_DONE>`）。`Agent` 字段标识产出该 item 的智能体名。

> **注意**：`SequenceNumber` 在参数表中标注为 string，示例 JSON 中却是数字 `1`；`Header.ErrorCode` 同样存在 string/number 不一致。解析时建议做宽松类型处理。此外该接口名为「查询深度写作事件」，但 RAM 访问级别为 `create`，且 `TaskId` 为非必填，语义上更接近「发起并订阅一次执行」，接入前请以实际行为验证。

## 典型调用流程

1. 调用 `SubmitDeepWriteTask`，传入 `Input`（必要时附 `Instructions`、`Files`、`AgentOrchestration`），拿到 `TaskId`。
2. 跟踪进度，二选一：
   - **轮询**：定时调用 `GetDeepWriteTask` 直到 `Status` 为终态；
   - **流式**：调用 `RunDeepWriting` 消费 SSE，记录 `SequenceNumber`，断线后用 `Cursor` 续读，收到 `response.completed` 或 `<TASK_DONE>` 结束。
3. `Status == completed` 后调用 `GetDeepWriteTaskResult`，取 `ArtifactUrl` 下载 zip。
4. 需要提前终止时调用 `CancelDeepWriteTask`。

## 限制与注意事项

- **WorkspaceId 必填性不统一**：仅 `RunDeepWriting` 明确标注必填，其余四个接口标注为「否」。实践中建议全部显式传入，否则可能触发 `403 NoPermission`（错误信息提示「请检查 workspaceId 的赋值」）。
- **附件需先落到 OSS**：`FileKey` 只接受 `oss://` 形式地址，本目录未提供上传接口，需自行准备上传链路。
- **异步语义**：Submit 返回成功仅代表任务受理（常见初始状态 `queued`），不代表写作完成；不要在提交后立即取结果。
- **示例 JSON 不可作为成功判据**：多篇文档的「正常返回示例」中同时出现 `Success: true` 与 `Code: DataNotExists`、`HttpStatusCode: 400`，属模板占位值。判断成败请以 `Success` 与实际 HTTP 状态码为准。
- **错误码**：除 `RunDeepWriting` 列出的 `403 NoPermission` 外，其余接口统一指向 AiMiaoBi 2023-08-01 错误中心。

## 来源文档

- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)



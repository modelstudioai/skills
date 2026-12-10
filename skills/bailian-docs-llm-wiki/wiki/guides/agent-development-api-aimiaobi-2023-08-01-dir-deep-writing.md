# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是百炼「AI 全妙」解决方案在 `AiMiaoBi` 2023-08-01 版本 OpenAPI 下提供的一组异步长文写作接口。开发者提交研究/分析主题后，系统在后台调度数据收集、数据分析、报告撰写等智能体完成任务，最终以压缩包形式产出报告。本页汇总该目录下 5 个接口的能力、参数、调用流程与注意事项。

## 接口清单与能力

参见目录页 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md)，共包含 5 个接口：

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitDeepWriteTask | 提交深度写作任务，返回 TaskId | `aimiaobi:SubmitDeepWriteTask` | create |
| GetDeepWriteTask | 查询任务运行状态 | `aimiaobi:GetDeepWriteTask` | get |
| GetDeepWriteTaskResult | 查询任务产出物下载地址 | `aimiaobi:GetDeepWriteTaskResult` | get |
| CancelDeepWriteTask | 取消任务 | `aimiaobi:CancelDeepWriteTask` | update |
| RunDeepWriting | 以 SSE 流式下发任务执行过程事件 | `aimiaobi:RunDeepWriting` | create |

所有接口均为「全部资源」级授权，不支持资源级授权，也无条件关键字与关联操作。

### 可编排的智能体

深度写作不直接暴露底层模型名称，而是通过 `AgentOrchestration` 选配智能体角色（详见 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md)）：

- `DataCollectorAgent`：数据收集智能体，可通过 `EnableSearch` 开启检索。
- `DataAnalystAgent`：数据分析智能体。
- `ReporterAgent`：报告智能体，可通过 `EnableCitation` 开启引用。

SSE 事件的 `Item.Agent` 字段还会出现 `ProjectManager` 等编排角色。

## 关键参数

### SubmitDeepWriteTask 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 否 | 业务空间 ID，如 `llm-1setzb9xb8m11vrc` |
| Input | string | 是 | 用户问题/研究主题，如「北京2025年新能源汽车发展趋势」 |
| Instructions | string | 否 | 补充指令，用于约束分析维度 |
| Files | array\<object\> | 否 | 附件列表 |
| Files[].FileKey | string | 否 | 附件 OSS 地址，如 `oss://default/aimiaobi-poc/aimiaobi/deep-write-upload/1_1/xxx.txt` |
| Files[].FileName / FileDescription | string | 否 | 附件名称与备注 |
| AgentOrchestration | object | 否 | 智能体选配，见上文 |

返回 `Data.TaskId` 与 `Data.Status`（提交后通常为 `queued`）。

### 任务状态枚举

`queued`（排队中）、`in_progress`（运行中）、`completed`（已完成）、`cancelled`（已取消）、`failed`（失败）。Submit / Get / Cancel 三个接口共用该枚举。

### 结果获取

[GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) 入参为 `WorkspaceId` + `TaskId`：

- 任务未完成（排队/执行中/失败/取消）时，仅返回当前执行状态。
- 任务已完成时，返回 `Data.ArtifactUrl`——一个带 `Expire` 参数的 OSS 预签名 URL，指向 `*-result.zip` 产出物压缩包。

### RunDeepWriting（SSE）

请求语法：`POST /pop/deepWrite/runDeepWriting HTTP/1.1`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 否 | 任务 ID |
| Cursor | integer | 否 | 游标，流式事件序号，用于断点续读 |

响应分为 `Header` 与 `Payload` 两部分：

- `Header.Event` 事件类型：`response.created`（任务已创建）、`response.sub_task.created`（子任务已创建）、`response.output_item.done`（中间结果输出完成）、`response.completed`（任务完成）。另含 `SessionId`、`TaskId`、`TraceId`、`StatusCode`。
- `Payload.Output`：`Type`（同 Event）、`SequenceNumber`（事件序号）、`OutputIndex`（新增 item 序号）、`Response.Id/Status`。
- `Payload.Output.Item`：`Type` 取 `function_call` 或 `message`。
  - `function_call`：读取 `Name`（函数名）、`Arguments`（入参）、`Result`（函数输出）。
  - `message`：读取 `Content[]`，元素 `Type` 为 `output_text`，文本在 `Text` 中（例如结束标记 `<TASK_DONE>`）。
  - `Agent` 标识产出该 item 的智能体名称。

完整字段定义见 [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md)。

## 使用方式

### 方式一：异步提交 + 轮询

1. 调用 `SubmitDeepWriteTask`，传入 `Input`（必要时附 `Instructions`、`Files`、`AgentOrchestration`），保存返回的 `TaskId`。
2. 周期性调用 [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) 检查 `Data.Status`。
3. 状态为 `completed` 后调用 `GetDeepWriteTaskResult` 获取 `ArtifactUrl` 并下载 zip；状态为 `failed` 时按错误码处理。
4. 不再需要结果时调用 [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md)，成功后 `Status` 变为 `cancelled`。

### 方式二：SSE 过程观测

调用 `RunDeepWriting` 建立 SSE 连接，按 `SequenceNumber` 顺序消费事件；连接中断后用最后收到的序号作为 `Cursor` 续读。适合需要展示「收集 → 分析 → 撰写」中间过程的前端场景。最终产出物仍需通过 `GetDeepWriteTaskResult` 下载。

### 调试与 SDK

各接口均可在 OpenAPI Explorer 直接调试（免签名计算），并自动生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitDeepWriteTask`。错误码统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制与注意事项

- **WorkspaceId 建议始终显式传入**。`RunDeepWriting` 明确标为必填，且其唯一列出的错误码为 `403 NoPermission`（提示「请检查 workspaceId 的赋值」）。

> **注意**：`WorkspaceId` 在 Submit / Get / GetResult / Cancel 四个接口的参数表中标注为「否」（非必填），但在 `RunDeepWriting` 中标注为「是」。同样，`TaskId` 在查询与取消类接口中也标为「否」，而语义上它是定位任务的唯一依据。建议按必填处理，避免依赖默认业务空间导致 `NoPermission` 或 `DataNotExists`。

> **注意**：各接口「正常返回示例」中同时出现 `Success: true` 与 `Code: "DataNotExists"`、`HttpStatusCode: 400`，这是文档占位示例而非真实成功响应。实际判断请以 `Success` 与 HTTP 状态码为准，不要照抄示例中的错误码字段。

> **注意**：`RunDeepWriting` 名为「查询深度写作事件」，但 RAM 访问级别为 `create`、请求方式为 `POST`，与其他 `get` 类查询接口不同；配置 RAM 策略时不要按只读权限归类。

> **注意**：`RunDeepWriting` 返回参数表中 `SequenceNumber`、`HttpStatusCode`、`Header.ErrorCode` 声明为 string，而 JSON 示例中为数字（如 `1`、`200`、`403`）；`Content` 数组元素在参数表中写作小写 `content`，示例中则为 `Type`/`Text`。解析时建议做宽松类型兼容。

- 附件需先上传至 OSS 并以 `oss://...` 形式传入 `FileKey`，接口本身不接受文件二进制流。
- `ArtifactUrl` 是带过期时间的预签名地址，应在获取后尽快下载，不要长期缓存或落库。
- 任务为后台异步调度，深度写作耗时较长，轮询间隔不宜过密；原始文档未给出并发上限、超时时长与计费口径，接入前请向产品侧确认。
- `EnableCitation`（开启引用）在原文中未提供示例值，默认行为未说明，建议显式设置。

## 来源文档

- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)



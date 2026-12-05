# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是百炼 AiMiaoBi `2023-08-01` 版本下的一组异步任务 API，用于围绕某个研究/分析主题自动完成资料收集、数据分析与报告撰写。开发者提交任务后由系统后台调度执行，通过轮询状态或订阅 SSE 事件获取过程信息，任务完成后下载产出物压缩包。本页面汇总该目录下 5 个接口的参数、调用顺序与注意事项。

## 接口总览

完整目录见 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md)。

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitDeepWriteTask | 提交任务，返回 TaskId | `aimiaobi:SubmitDeepWriteTask` | create |
| GetDeepWriteTask | 查询任务运行状态 | `aimiaobi:GetDeepWriteTask` | get |
| GetDeepWriteTaskResult | 获取结果下载地址 | `aimiaobi:GetDeepWriteTaskResult` | get |
| CancelDeepWriteTask | 取消任务 | `aimiaobi:CancelDeepWriteTask` | update |
| RunDeepWriting | 以 SSE 流式下发执行事件 | `aimiaobi:RunDeepWriting` | create |

所有接口的资源类型均为「全部资源」，不支持资源级授权，无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 智能体编排能力

深度写作不是单模型调用，而是多智能体协作流水线。提交任务时可通过 `AgentOrchestration` 选配三类智能体：

- **DataCollectorAgent**（数据收集）：`Name` 指定智能体名称，`EnableSearch` 控制是否开启联网检索。
- **DataAnalystAgent**（数据分析）：`Name` 指定智能体名称。
- **ReporterAgent**（报告撰写）：`Name` 指定智能体名称，`EnableCitation` 控制是否在报告中开启引用标注。

在 [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) 的事件流中，每个输出 item 都带有 `Agent` 字段（示例值 `ProjectManager`），可用于区分当前是哪个智能体在产出内容。

> **注意**：原始文档未列出各 Agent `Name` 的可选枚举值，也未说明底层使用的具体大模型。示例中的 `DataCollectorAgent` / `DataAnalystAgent` / `ReporterAgent` 仅为占位示例，实际可用名称需以控制台配置或业务方提供的清单为准。

## 关键参数

### 提交任务（SubmitDeepWriteTask）

详见 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 否 | 业务空间 ID，如 `llm-1setzb9xb8m11vrc` |
| Input | string | **是** | 研究主题/问题，如「北京2025年新能源汽车发展趋势」 |
| Instructions | string | 否 | 补充指令，约束分析维度与写作要求 |
| Files | array\<object\> | 否 | 附件列表，元素含 `FileKey`（OSS 地址）、`FileName`、`FileDescription` |
| AgentOrchestration | object | 否 | 智能体选配，见上一节 |

`FileKey` 使用 `oss://` 协议路径，示例形如 `oss://default/aimiaobi-poc/aimiaobi/deep-write-upload/1_1/xxx.txt`，即附件需先上传至约定 OSS 位置再引用。

返回 `Data.TaskId` 与 `Data.Status`，后续所有接口均以该 TaskId 为句柄。

### 任务状态枚举

`queued`（排队中）、`in_progress`（运行中）、`completed`（已完成）、`failed`（失败）、`cancelled`（已取消）。该枚举在 Submit / Get / Cancel 三个接口中一致。

### 结果获取（GetDeepWriteTaskResult）

请求参数为 `WorkspaceId` + `TaskId`。任务未完成时返回当前执行状态；已完成时在 `Data.ArtifactUrl` 返回产出物 zip 的带签名 OSS 下载链接（URL 携带 `Expire` 参数）。参见 [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md)。

### 事件流（RunDeepWriting）

请求语法：`POST /pop/deepWrite/runDeepWriting HTTP/1.1`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | **是** | 业务空间 ID |
| TaskId | string | 否 | 任务 ID |
| Cursor | integer | 否 | 游标，流式事件序号，用于断点续读 |

响应分为 `Header` 与 `Payload` 两部分：

- `Header.Event` 事件类型：`response.created`（任务已创建）、`response.sub_task.created`（子任务已创建）、`response.output_item.done`（中间结果输出完成）、`response.completed`（任务完成）。另含 `SessionId`、`TaskId`、`TraceId`、`StatusCode`。
- `Payload.Output` 含 `SequenceNumber`（事件序号，与 `Cursor` 对应）、`OutputIndex`（新增 item 序号）、`Response.Status`（`in_progress` / `completed`）。
- `Payload.Output.Item.Type` 分两类：
  - `function_call`：读取 `Name`（函数名）、`Arguments`（入参）、`Result`（函数输出）。
  - `message`：读取 `Content[]`，元素 `Type` 为 `output_text`，文本在 `Text` 中（任务结束标记示例为 `<TASK_DONE>`）。

## 典型调用流程

1. 调用 SubmitDeepWriteTask 提交 `Input` / `Instructions` / `Files`，拿到 `TaskId`（初始状态通常为 `queued`）。
2. 二选一获取进展：
   - **轮询**：周期性调用 GetDeepWriteTask 检查 `Status`，适合后端批处理。
   - **流式**：调用 RunDeepWriting 订阅 SSE，按 `SequenceNumber` 递增记录游标，断线后用 `Cursor` 续读，适合前端实时展示写作过程。
3. `Status` 变为 `completed` 后调用 GetDeepWriteTaskResult，取 `ArtifactUrl` 下载 zip。
4. 需要中止时调用 CancelDeepWriteTask，成功后状态变为 `cancelled`。

## 限制与注意事项

- **WorkspaceId 必填性不一致**：Submit / Get / GetResult / Cancel 四个接口标注为「否」，而 RunDeepWriting 标注为「是」。建议所有调用统一显式传入 WorkspaceId，避免落到非预期业务空间。RunDeepWriting 的 403 `NoPermission` 错误明确提示「请检查 workspaceId 的赋值」。
- **TaskId 必填性标注宽松**：Get / GetResult / Cancel / RunDeepWriting 的 `TaskId` 均标注为「否」，但语义上缺失将无法定位任务，实际应视为必填。
- **下载链接有时效**：`ArtifactUrl` 带 `Expire` 签名参数，属临时链接，不要持久化存储或缓存该 URL；过期后重新调用 GetDeepWriteTaskResult 获取。
- **结果非结构化返回**：正文内容不通过 API 字段直接返回，只能下载 zip 解析；若需在页面内渲染报告，需自行解压处理。
- **附件依赖 OSS**：文档未提供附件上传接口，`FileKey` 需为已存在的 OSS 对象路径，上传方式与容量/格式限制未在原始文档中说明。
- **无配额与超时说明**：原始文档未给出并发任务数、单任务时长上限、附件大小限制等约束，生产接入前建议向服务方确认。
- **错误码**：除 RunDeepWriting 明确列出的 403 `NoPermission` 外，其余接口仅给出 `DataNotExists` 等示例值，完整列表见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：各接口「正常返回示例」中同时出现 `Success: true` 与 `HttpStatusCode: 400`、`Code: "DataNotExists"`，这是文档模板占位值而非真实成功响应。判断成败请以 `Success` 字段和实际 HTTP 状态码为准，不要照抄示例中的 Code/HttpStatusCode 组合。

## 来源文档

- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)



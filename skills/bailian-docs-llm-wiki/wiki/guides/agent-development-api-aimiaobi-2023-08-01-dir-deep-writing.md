# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是 AiMiaoBi `2023-08-01` 版本 OpenAPI 中的一组异步任务接口，用于提交研究/分析类长文写作任务，由后台多智能体（数据收集、数据分析、报告撰写）调度执行，最终产出可下载的压缩包。整组接口遵循"提交任务 → 轮询状态或订阅 SSE 事件 → 获取产物"的异步模式，共 5 个 API，详见目录页 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md)。

## 接口清单

| API | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitDeepWriteTask | 提交深度写作任务，返回 `TaskId` | `aimiaobi:SubmitDeepWriteTask` | create |
| GetDeepWriteTask | 查询任务运行状态 | `aimiaobi:GetDeepWriteTask` | get |
| GetDeepWriteTaskResult | 获取任务产物下载地址 | `aimiaobi:GetDeepWriteTaskResult` | get |
| CancelDeepWriteTask | 取消任务 | `aimiaobi:CancelDeepWriteTask` | update |
| RunDeepWriting | 以 SSE 流式下发任务执行过程事件 | `aimiaobi:RunDeepWriting` | create |

所有接口的资源类型均为"全部资源"（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：`RunDeepWriting` 虽然以 `Run` 开头且访问级别为 `create`，但其语义是**查询/订阅已提交任务的执行事件**，并不创建写作任务。创建任务只能使用 `SubmitDeepWriteTask`。

## 智能体编排与功能开关

深度写作不暴露底层模型选择参数，可调的是智能体选配（`AgentOrchestration`）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `AgentOrchestration.DataCollectorAgent.Name` | string | 数据收集智能体名称，如 `DataCollectorAgent` |
| `AgentOrchestration.DataAnalystAgent.Name` | string | 数据分析智能体名称，如 `DataAnalystAgent` |
| `AgentOrchestration.DataAnalystAgent.EnableSearch` | boolean | 是否开启检索 |
| `AgentOrchestration.ReporterAgent.Name` | string | 报告智能体名称，如 `ReporterAgent` |
| `AgentOrchestration.ReporterAgent.EnableCitation` | boolean | 是否开启引用标注 |

SSE 事件的 `Item.Agent` 字段还会出现 `ProjectManager` 等编排侧 agent 名称，可用于区分事件来源。

## 关键参数

### SubmitDeepWriteTask 请求

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 否（见下方注意） | 百炼业务空间 ID，如 `llm-1setzb9xb8m11vrc` |
| `Input` | string | **是** | 研究/写作主题，如"北京2025年新能源汽车发展趋势" |
| `Instructions` | string | 否 | 补充指令，用于约束分析维度、范围、风格 |
| `Files` | array\<object\> | 否 | 附件列表 |
| `Files[].FileKey` | string | 否 | 附件 OSS 地址，如 `oss://default/aimiaobi-poc/aimiaobi/deep-write-upload/1_1/xxx.txt` |
| `Files[].FileName` / `FileDescription` | string | 否 | 附件名称与备注 |
| `AgentOrchestration` | object | 否 | 智能体选配，见上节 |

返回 `Data.TaskId` 与 `Data.Status`（提交后通常为 `queued`）。完整字段见 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md)。

### 任务状态枚举

`SubmitDeepWriteTask` / `GetDeepWriteTask` / `CancelDeepWriteTask` 的 `Data.Status` 共用同一套枚举：

- `queued`：排队中
- `in_progress`：运行中
- `completed`：已完成
- `failed`：失败
- `cancelled`：已取消

### 查询类接口请求

`GetDeepWriteTask`、`GetDeepWriteTaskResult`、`CancelDeepWriteTask` 请求参数一致：`WorkspaceId` + `TaskId`（文档均标注为"否"）。

- `GetDeepWriteTask` 返回 `Data.TaskId` / `Input` / `Status`，是轮询的标准手段，参见 [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md)。
- `GetDeepWriteTaskResult` 返回 `Data.TaskId` / `ArtifactUrl`，`ArtifactUrl` 为产物 zip 的带签名 OSS 链接（含 `Expire` 参数）。

### RunDeepWriting（SSE）

请求语法：

```text
POST /pop/deepWrite/runDeepWriting HTTP/1.1
```

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | **是** | 业务空间 ID |
| `TaskId` | string | 否 | 要订阅的任务 ID |
| `Cursor` | integer | 否 | 游标，流式事件序号，用于断点续读 |

响应分为 `Header` 与 `Payload`：

- `Header.Event` 枚举：`response.created`（任务已创建）、`response.sub_task.created`（子任务已创建）、`response.output_item.done`（中间结果输出完成）、`response.completed`（任务完成）；另含 `SessionId`、`TaskId`、`TraceId`、`StatusCode`、`ErrorCode`、`ErrorMessage`。
- `Payload.Output`：`Type`（同 `Header.Event`）、`SequenceNumber`（事件序号，与 `Cursor` 对应）、`OutputIndex`（新增 item 序号）。
- `Payload.Output.Response`：`Id`、`Status`（仅 `in_progress` / `completed`）。
- `Payload.Output.Item`：
  - `Type = function_call` 时，`Name`（函数名）、`Arguments`（入参）、`Result`（函数输出）有值；
  - `Type = message` 时，`Content[]` 有值，元素 `Type` 为 `output_text`，`Text` 为文本内容（示例中出现 `<TASK_DONE>` 标记）；
  - `Agent` 标识产出该 item 的智能体。

字段与示例详见 [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md)。

## 使用方式

典型集成流程：

1. 准备 `WorkspaceId`；如需附带资料，先将文件上传至 OSS 得到 `FileKey`。
2. 调用 `SubmitDeepWriteTask`，传入 `Input`（必填）、可选 `Instructions`、`Files`、`AgentOrchestration`，记录返回的 `TaskId`。
3. 获取执行进展，二选一或组合：
   - **轮询**：定时调用 `GetDeepWriteTask`，直到 `Status` 进入 `completed` / `failed` / `cancelled`。
   - **流式**：调用 `RunDeepWriting` 消费 SSE，按 `SequenceNumber` 递增记录游标，断线后用 `Cursor` 续读，直到收到 `response.completed`。
4. 任务完成后调用 `GetDeepWriteTaskResult` 获取 `ArtifactUrl`，在链接过期前下载 zip 产物。
5. 需要中止时调用 `CancelDeepWriteTask`，成功后 `Status` 变为 `cancelled`。

所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitDeepWriteTask`。

## 限制和注意事项

- **产物链接有时效**：`ArtifactUrl` 携带 `Expire` 签名参数，应在获取后尽快下载，不要长期缓存或转发该 URL。
- **未完成时没有产物**：任务处于排队、执行中、失败、取消状态时，`GetDeepWriteTaskResult` 不会返回可用的 zip 链接。
- **权限**：需为 RAM 用户/角色授予对应 `aimiaobi:*` Action；`RunDeepWriting` 在 `WorkspaceId` 错误或缺失时返回 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`），排查方向为 workspaceId 赋值。
- **错误码**：完整列表见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：`WorkspaceId` 的必填性在各文档中不一致——`SubmitDeepWriteTask`、`GetDeepWriteTask`、`GetDeepWriteTaskResult`、`CancelDeepWriteTask` 标注为"否"，而 `RunDeepWriting` 标注为"是"，且其 403 错误明确指向 workspaceId。实践中建议**所有接口都显式传入 `WorkspaceId`**，避免落到默认空间或触发鉴权失败。

> **注意**：`GetDeepWriteTaskResult` 的描述称"任务未完成会返回当前执行状态"，但其返回参数表中 `Data` 仅包含 `TaskId` 与 `ArtifactUrl`，**没有 `Status` 字段**。判断任务状态请以 `GetDeepWriteTask` 为准，不要依赖结果接口返回状态。

> **注意**：各接口"正常返回示例"中同时出现 `Success: true` 与 `Code: "DataNotExists"`、`HttpStatusCode: 400`、`Message: "错误消息"`，这是文档占位示例而非真实成功响应。业务判断请以 `Success` 与实际 HTTP 状态码为准，勿照抄示例中的 `Code`。

> **注意**：`RunDeepWriting` 的字段类型与示例存在不一致：`Header.ErrorCode`、`Output.SequenceNumber`、顶层 `HttpStatusCode` 声明为 string，示例中却是数字（`403` / `1` / `200`）；而其他接口的 `HttpStatusCode` 为 integer。反序列化时建议对这些字段做宽松处理（字符串/数字兼容）。

> **注意**：`GetDeepWriteTaskResult` 示例中的下载地址域名为 `aimiaobi-service-pre-hangzhou...`（预发环境），仅为示意，实际域名以接口返回为准。

## 来源文档

- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)
- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)



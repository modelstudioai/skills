# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是百炼平台 AiMiaoBi API（版本 `2023-08-01`）提供的一组异步任务接口，用于围绕指定主题进行多智能体协作的研究、分析与长文报告生成。开发者通过提交任务、轮询状态或订阅 SSE 事件流来跟踪执行过程，任务完成后下载产出物压缩包。本文汇总该目录下全部 5 个接口的参数、调用流程与注意事项。

## 接口总览

根据 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) 目录文档，该模块包含以下接口：

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitDeepWriteTask | 提交深度写作任务 | `aimiaobi:SubmitDeepWriteTask` | create |
| GetDeepWriteTask | 查询任务运行状态 | `aimiaobi:GetDeepWriteTask` | get |
| GetDeepWriteTaskResult | 获取任务结果下载地址 | `aimiaobi:GetDeepWriteTaskResult` | get |
| CancelDeepWriteTask | 取消任务 | `aimiaobi:CancelDeepWriteTask` | update |
| RunDeepWriting | 以 SSE 事件流查询执行过程 | `aimiaobi:RunDeepWriting` | create |

所有接口均不支持资源级授权（资源类型为全部资源 `*`），可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 核心概念

### 任务状态机

任务状态（`Status`）枚举值在提交、查询、取消接口中保持一致：

- `queued`：排队中
- `in_progress`：运行中
- `completed`：已完成
- `cancelled`：已取消
- `failed`：失败

### 智能体编排

提交任务时可通过 `AgentOrchestration` 选配三类智能体：

- **DataCollectorAgent**（数据收集智能体）：支持 `EnableSearch` 开关控制是否开启联网检索
- **DataAnalystAgent**（数据分析智能体）
- **ReporterAgent**（报告智能体）：支持 `EnableCitation` 开关控制是否在报告中开启引用

SSE 事件中还会出现 `ProjectManager` 等内部协调 Agent 的输出。

## 关键参数

### SubmitDeepWriteTask 请求参数

详见 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 否 | 业务空间 ID，如 `llm-1setzb9xb8m11vrc` |
| Input | string | **是** | 用户的问题/研究主题，如"北京2025年新能源汽车发展趋势" |
| Instructions | string | 否 | 补充指令，用于约束分析角度和范围 |
| Files | array\<object\> | 否 | 附件列表，每项含 `FileKey`（OSS 地址，形如 `oss://default/aimiaobi-poc/aimiaobi/deep-write-upload/...`）、`FileName`、`FileDescription` |
| AgentOrchestration | object | 否 | 智能体选配，见上文 |

返回 `Data.TaskId` 与初始 `Status`（通常为 `queued`），后续所有操作均以 `TaskId` 为句柄。

### RunDeepWriting 请求参数

请求语法：`POST /pop/deepWrite/runDeepWriting HTTP/1.1`

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | **是** | 业务空间 ID |
| TaskId | string | 否 | 任务 ID |
| Cursor | integer | 否 | 游标，即流式事件序号，用于断点续读 |

> **注意**：`WorkspaceId` 在 SubmitDeepWriteTask、GetDeepWriteTask、GetDeepWriteTaskResult、CancelDeepWriteTask 中标记为非必填，但在 RunDeepWriting 中为必填。建议在所有调用中显式传入 `WorkspaceId`，避免歧义；RunDeepWriting 的 403 `NoPermission` 错误官方描述即为"请检查 workspaceId 的赋值"。

### SSE 事件结构

[RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) 以 SSE 形式下发执行细节，响应分为 `Header` 与 `Payload` 两部分：

**Header.Event 枚举：**

- `response.created`：任务已创建
- `response.sub_task.created`：子任务已创建
- `response.output_item.done`：中间结果输出完成
- `response.completed`：任务完成

**Payload.Output.Item 关键字段：**

- `Type`：`function_call`（工具调用）或 `message`（文本消息）
- `function_call` 类型：`Name`（函数名）、`Arguments`（入参）、`Result`（函数输出）有值
- `message` 类型：`Content` 数组有值，元素 `Type` 为 `output_text`，`Text` 为文本内容（任务结束标记为 `<TASK_DONE>`）
- `Agent`：产出该 item 的智能体名称
- `SequenceNumber` / `OutputIndex`：事件与输出项序号，可配合 `Cursor` 实现续传

## 典型使用流程

1. **提交任务**：调用 SubmitDeepWriteTask，传入 `Input`（必填）、可选的 `Instructions`、`Files` 和智能体配置，记录返回的 `TaskId`。
2. **跟踪执行**（二选一或组合）：
   - 轮询：调用 GetDeepWriteTask 查询 `Status`，直到变为 `completed` / `failed` / `cancelled`。
   - 流式：调用 RunDeepWriting 订阅 SSE 事件，实时获取子任务创建、工具调用与中间输出；连接中断后可用 `Cursor` 从指定序号继续读取。
3. **获取结果**：任务完成后调用 GetDeepWriteTaskResult。据 [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md)，若任务未完成（排队、执行中、失败、取消），仅返回当前状态；已完成则返回 `Data.ArtifactUrl`——一个带过期时间的 OSS 预签名 URL，指向产出物 ZIP 压缩包。
4. **按需取消**：调用 CancelDeepWriteTask，成功后 `Status` 变为 `cancelled`。

## 限制与注意事项

- **结果 URL 有时效**：`ArtifactUrl` 携带 `Expire` 参数，为限时下载链接，应在获取后尽快下载，不要持久化存储该 URL。
- **异步执行**：任务在系统后台调度执行，提交成功不代表立即开始（初始状态多为 `queued`），客户端需实现轮询或 SSE 消费逻辑。
- **附件走 OSS**：`Files.FileKey` 需为 OSS 地址，需先将文件上传至约定路径再提交任务。
- **权限配置**：五个接口对应独立的 RAM Action，最小权限集成时按实际调用的接口逐一授权；均为全部资源级授权，无法限定到单个任务。
- **错误处理**：通用响应含 `Success`、`Code`、`Message`、`HttpStatusCode` 字段；完整错误码参见各接口文档链接的[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：多篇原始文档的"正常返回示例"中同时出现 `"Success": true` 与 `"Code": "DataNotExists"`、`"HttpStatusCode": 400`，这是文档示例值拼接问题，并非真实语义。实际判断请求成败应以 `Success` 与 HTTP 状态码为准，勿照抄示例中的错误码字段。

> **注意**：RunDeepWriting 的接口名为"Run"且 RAM 访问级别为 create，但其实际功能是**查询/订阅**已有任务的执行事件流（SSE），并非发起新的写作任务；提交任务请使用 SubmitDeepWriteTask。

## 来源文档

- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)



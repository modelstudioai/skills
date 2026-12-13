# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是 AiMiaoBi 2023-08-01 版本 OpenAPI 中的一组异步任务接口，用于围绕某个研究/分析主题，由后台多智能体（数据收集、数据分析、报告撰写）协同产出一份带引用与附件材料的长文报告。整体调用模式为「提交任务 → 轮询状态或订阅 SSE 事件 → 下载产出物压缩包」，共 5 个接口，详见目录页 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md)。

## 接口总览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitDeepWriteTask | 提交深度写作任务，返回 TaskId | `aimiaobi:SubmitDeepWriteTask` | create |
| GetDeepWriteTask | 查询任务运行状态 | `aimiaobi:GetDeepWriteTask` | get |
| GetDeepWriteTaskResult | 获取产出物下载地址（zip） | `aimiaobi:GetDeepWriteTaskResult` | get |
| CancelDeepWriteTask | 取消任务 | `aimiaobi:CancelDeepWriteTask` | update |
| RunDeepWriting | 以 SSE 流式下发执行过程事件 | `aimiaobi:RunDeepWriting` | create |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 智能体编排与功能开关

提交任务时通过 `AgentOrchestration` 选配三类智能体（参见 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md)）：

| 字段 | 说明 |
| --- | --- |
| `AgentOrchestration.DataCollectorAgent.Name` | 数据收集智能体名称，示例值 `DataCollectorAgent` |
| `AgentOrchestration.DataCollectorAgent.EnableSearch` | boolean，是否开启联网检索 |
| `AgentOrchestration.DataAnalystAgent.Name` | 数据分析智能体名称，示例值 `DataAnalystAgent` |
| `AgentOrchestration.ReporterAgent.Name` | 报告智能体名称，示例值 `ReporterAgent` |
| `AgentOrchestration.ReporterAgent.EnableCitation` | boolean，是否开启引用标注 |

> **注意**：SSE 事件示例中出现的 `Agent: ProjectManager`（任务编排角色）并未出现在 `AgentOrchestration` 的可配置字段中；原始文档也未列出各 `Name` 字段的合法取值枚举与底层模型信息。编排能力应以实际接口返回/最新控制台为准，不要假设可以任意指定模型。

## 关键参数

### 提交任务（SubmitDeepWriteTask）

- `Input`（string，**必填**）：用户的问题/研究主题，如「北京2025年新能源汽车发展趋势」。
- `Instructions`（string，可选）：写作指令，用于约束分析维度，如「请根据北京新能源汽车在汽车品牌、新车发布、能源等方面进行分析」。
- `Files`（array&lt;object&gt;，可选）：附件列表，每项包含
  - `FileKey`：附件的 OSS 地址，形如 `oss://default/aimiaobi-poc/aimiaobi/deep-write-upload/1_1/xxx.txt`；
  - `FileName`：附件名称；
  - `FileDescription`：附件备注说明。
- `WorkspaceId`（string）：百炼业务空间 ID，如 `llm-1setzb9xb8m11vrc`。

返回 `Data.TaskId` 与 `Data.Status`（提交后通常为 `queued`）。

### 查询与取消

`GetDeepWriteTask`、`GetDeepWriteTaskResult`、`CancelDeepWriteTask` 的入参一致：`WorkspaceId` + `TaskId`。

- `GetDeepWriteTask` 返回 `TaskId`、`Input`、`Status`。
- `CancelDeepWriteTask` 返回 `TaskId`、`Input`、`Status`（成功取消为 `cancelled`）。
- `GetDeepWriteTaskResult` 返回 `TaskId`、`ArtifactUrl`：任务完成时为产出物 zip 的带签名 OSS 下载地址（含 `Expire` 参数）；未完成时返回当前执行状态。

### 任务状态枚举

`in_progress`（运行中）、`queued`（排队中）、`cancelled`（已取消）、`completed`（已完成）、`failed`（失败）。

> **注意**：`RunDeepWriting` 中 `Payload.Output.Response.Status` 与 `Item.Status` 只有 `in_progress` / `completed` 两个值，与任务级的 5 状态枚举不是同一层级，判断任务终态请以 `GetDeepWriteTask` 为准。

## 使用方式

### 1. 异步轮询模式

1. 调用 `SubmitDeepWriteTask` 拿到 `TaskId`；
2. 周期性调用 [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) 检查 `Status`；
3. `Status == completed` 后调用 [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) 获取 `ArtifactUrl` 并下载 zip；
4. 不再需要结果时调用 `CancelDeepWriteTask` 释放任务。

### 2. SSE 流式模式（RunDeepWriting）

请求语法：

```text
POST /pop/deepWrite/runDeepWriting HTTP/1.1
```

参数：`WorkspaceId`（**必填**）、`TaskId`（可选）、`Cursor`（integer，游标，流式事件序号，用于断点续读）。

响应分为 `Header` 与 `Payload` 两部分：

- `Header`：`Event`、`SessionId`、`TaskId`、`TraceId`、`StatusCode`、`ErrorCode`、`ErrorMessage`。
- `Payload.Output`：`Type`（同 `Event`）、`SequenceNumber`、`OutputIndex`、`Response{Id, Status}`、`Item{...}`。

`Event` 枚举：

| 事件 | 含义 |
| --- | --- |
| `response.created` | 任务已创建 |
| `response.sub_task.created` | 子任务已创建 |
| `response.output_item.done` | 中间结果输出完成 |
| `response.completed` | 任务完成 |

`Item` 按 `Type` 分两类：

- `function_call`：读取 `Name`（函数名）、`Arguments`（入参）、`Result`（函数输出）；
- `message`：读取 `Content[]`，元素 `Type` 为 `output_text`，文本在 `Text` 中（示例里以 `<TASK_DONE>` 标记结束）。

`Item.Agent` 标识产出该 item 的智能体名称，可用于在前端按角色分区展示执行轨迹。

## 限制与注意事项

- **WorkspaceId 必填性不一致**：`RunDeepWriting` 明确标注 `WorkspaceId` 必填，其余 4 个接口标注为「否」。

> **注意**：`GetDeepWriteTask` / `GetDeepWriteTaskResult` / `CancelDeepWriteTask` 的 `TaskId` 在原文中均标注为「否」（非必填），但这三个接口在语义上必须定位到具体任务；同时 `RunDeepWriting` 的 `TaskId` 也是可选（不传时可能新建会话）。建议实践中始终显式传入 `WorkspaceId` 与 `TaskId`，避免落到默认空间或产生歧义。原文的必填标注可能滞后于实际实现。

- **示例响应不可直接当作成功样例**：多个接口的「正常返回示例」中同时出现 `Success: true` 与 `Code: "DataNotExists"`、`HttpStatusCode: 400`，属于文档占位值。判断成功请以 `Success` 与实际 HTTP 状态码为准。

> **注意**：`RunDeepWriting` 返回参数表将 `Header.ErrorCode`、`HttpStatusCode` 定义为 string，但示例 JSON 中为数字（403 / 200）；`SequenceNumber` 同样存在 string 与 number 的差异。反序列化时建议做宽松类型处理。

- **产出物链接有时效**：`ArtifactUrl` 是带 `Expire` 的 OSS 预签名地址，需及时下载或转存，不要长期缓存该 URL。
- **附件需先落到 OSS**：`Files.FileKey` 只接受 `oss://` 形式地址，原始文档未描述上传接口，需自行完成附件上传后再提交任务。
- **权限错误排查**：`RunDeepWriting` 返回 HTTP 403 / `NoPermission`（`You are not authorized to perform this action.`）时，优先检查 `WorkspaceId` 取值及 RAM 授权。
- **错误码**：完整列表见 [AiMiaoBi 2023-08-01 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- 原始文档未给出并发配额、任务超时时长、附件大小/格式限制与计费口径，接入前需向产品侧确认。

## 来源文档

- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)
- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)



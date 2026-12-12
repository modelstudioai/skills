# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

本页汇总 AiMiaoBi（AI 妙笔）`2023-08-01` 版本 OpenAPI 中「通用接口 - 异步任务管理」目录下的 4 个接口：提交、取消、查询明细与列表查询。这套接口用于执行系统预定义的异步任务（如素材文档上传 `MaterialDocumentUpload`），并通过 `TaskId` 跟踪任务状态与结果。适用于需要长耗时处理、定时执行或批量任务巡检的集成场景。

## 接口清单

目录索引见 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)。

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAsyncTask | 执行系统预定义的异步任务 | `aimiaobi:SubmitAsyncTask` | create |
| CancelAsyncTask | 取消已提交、尚未执行完成的任务 | `aimiaobi:CancelAsyncTask` | update |
| QueryAsyncTask | 查询单个任务的执行明细 | `aimiaobi:QueryAsyncTask` | get |
| ListAsyncTasks | 分页查询任务列表 | `aimiaobi:ListAsyncTasks` | list |

四个接口均**不支持资源级授权**，资源类型为「全部资源」（`*`），无条件关键字、无关联操作。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，四个接口都需要传入。不同接口文档中的示例值后缀不同（`_p_efm`、`_p_beebot_public`），实际取值以控制台业务空间为准。
- `TaskId`（string）：任务唯一 ID，由 `SubmitAsyncTask` 返回，后续查询/取消均以此定位任务。

### SubmitAsyncTask 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| TaskCode | string | 是 | 任务定义编码，如 `MaterialDocumentUpload`，取值见任务定义表 |
| TaskName | string | 否 | 任务名称 |
| TaskParam | string | 否 | 任务输入参数，JSON 字符串 |
| TaskExecuteTime | string | 否 | 定时执行时间，`YYYY-MM-DD HH:mm:ss`；不填表示立即执行 |

返回 `Data.TaskId`、`Data.TaskName`、`Data.TaskIntermediateResult`。完整字段见 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md)。

`TaskParam` 示例（素材上传，注意原文档中该示例被错误地渲染成了超链接，实际应为纯 JSON 字符串）：

```json
{"fileUrl":"https://www.example.com/aaa.doc","fileName":"文件名称","shareAttr":1}
```

### 任务状态枚举（TaskStatus）

`QueryAsyncTask` 与 `ListAsyncTasks` 使用同一套状态码：

| 值 | 含义 |
| --- | --- |
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 3 | 暂停 |
| 4 | 执行失败 - 可重试 |
| 5 | 执行失败 - 不可重试 |
| 6 | 任务取消 |

终态为 2 / 5 / 6；状态 4 表示可重试，`TaskRetryCount` 记录已重试次数。状态 3（暂停）的任务可通过 `TaskIntermediateResult` 中保存的分步输出恢复续跑。

### QueryAsyncTask 返回的业务字段

`Data` 中包含 `TaskCode`、`TaskName`、`TaskParam`、`TaskStatus`、`TaskProgressMessage`（进度）、`TaskIntermediateResult`（中间结果）、`TaskResult`（最终结果）、`TaskErrorMessage`、`TaskRetryCount`、`CreateTime/UpdateTime/CreateUser/UpdateUser`。字段定义详见 [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md)。

### ListAsyncTasks 过滤与分页

- 精确过滤：`TaskName`、`TaskCode`、`TaskType`、`TaskStatus`
- 列表过滤：`TaskStatusList`（integer 数组）、`TaskTypeList`（string 数组）
- 时间区间：`CreateTimeStart` / `CreateTimeEnd`，格式 `YYYY-MM-DD HH:mm:ss`
- 分页：`Current`（页码）、`Size`（每页条数，默认 10）；响应返回 `Current`、`Size`、`Total`

列表项比明细多出 `Id`（主键）、`TaskType`（多分类以逗号分隔）、`TaskDefinition`（可覆盖系统默认任务定义配置的 JSON）、`TaskStartTime` / `TaskEndTime`（实际起止时间）、`TaskExecuteTime`（计划执行时间，为空表示立即执行）、`TaskInnerErrorMessage`（内部异常栈等敏感信息）。参数与返回详见 [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md)。

## 使用方式

典型调用链：

1. 调用 `SubmitAsyncTask`，传入 `AgentKey` + `TaskCode` + `TaskParam`（可选 `TaskExecuteTime` 做定时），拿到 `Data.TaskId`。
2. 用 `QueryAsyncTask(AgentKey, TaskId)` 轮询 `TaskStatus`，直到进入终态；执行中可读 `TaskProgressMessage` 展示进度，成功后读 `TaskResult`。
3. 需要中止时调用 `CancelAsyncTask(AgentKey, TaskId)`，返回 `Data`（boolean）表示是否取消成功；仅对未执行完成的任务有效。
4. 批量巡检/对账用 `ListAsyncTasks`，按 `TaskStatusList=[0,1]` 找未完成任务，或按创建时间区间做分页拉取。

调试与 SDK：四个接口均可在 OpenAPI Explorer 直接运行并自动生成 SDK 示例，无需手工计算签名：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CancelAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/QueryAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListAsyncTasks`

错误码统一参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

响应外层结构统一为 `Code` / `Message` / `HttpStatusCode` / `RequestId` / `Success` + `Data`（列表接口为 `PageResult`，额外带 `Current` / `Size` / `Total`）。建议以 `Success` 与 `HttpStatusCode` 判定调用成败，`RequestId` 用于排障。

## 限制和注意事项

> **注意**：`Code` 字段取值在各文档中不一致——`SubmitAsyncTask`、`CancelAsyncTask`、`ListAsyncTasks` 示例为 `successful`，而 `QueryAsyncTask` 为 `success`。不要对 `Code` 做字符串硬编码判断，请以 `Success`（boolean）为准。

> **注意**：`CancelAsyncTask` 与 `QueryAsyncTask` 的 `TaskId` 均标注为「否（非必填）」，且说明文字为「TaskId 默认无需填写，系统将自动生成……相同 TaskId 表示同一组对话」。该说明系从对话类接口沿用而来，与异步任务语义不符：这两个接口必须依赖 `SubmitAsyncTask` 返回的 `TaskId` 才能定位任务，实践中应当作必填处理。

> **注意**：`TaskParam`、`TaskIntermediateResult`、`TaskProgressMessage`、`TaskResult`、`TaskDefinition` 在参数表中声明为 `string`（JSON 字符串），但返回示例中被展开为 JSON 对象；`TaskRetryCount`、`CreateUser`、`UpdateUser` 声明为 `string` 而示例为数字。解析时请做兼容处理（先判断类型，必要时二次 `JSON.parse`）。

> **注意**：授权信息表中的访问级别使用了 `create` / `update` / `get` / `list`，与同页文字说明的「写入（Write）、读取（Read）、列出（List）」枚举不一致。编写 RAM 策略时以表中的 `Action`（如 `aimiaobi:SubmitAsyncTask`）为准，访问级别仅供分类参考。

其他要点：

- `TaskCode` 必须是系统预定义的任务编码，接口不支持自定义任务逻辑；可用编码需查阅对应的任务定义表，本目录文档未列举全集。
- `ListAsyncTasks` 的 `TaskType` 示例值标注为「暂无」，该过滤字段的可用取值需以实际业务数据为准。
- `TaskInnerErrorMessage` 含异常栈等内部敏感信息，不要直接透出给终端用户；对外展示请使用 `TaskErrorMessage`。
- 定时任务依赖 `TaskExecuteTime` 到期轮询触发，实际开始时间以 `TaskStartTime` 为准，不保证秒级精度。
- 取消操作只对未完成任务生效，对已进入 2/5/6 终态的任务调用无实际效果。
- 时间字段统一使用 `YYYY-MM-DD HH:mm:ss` 字符串格式。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)



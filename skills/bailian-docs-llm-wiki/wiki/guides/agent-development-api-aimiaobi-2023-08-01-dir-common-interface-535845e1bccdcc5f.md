# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

本页面汇总 AiMiaoBi（全妙）API `2023-08-01` 版本中**通用接口 - 异步任务管理**目录下的四个接口，用于提交、查询、列举和取消系统预定义的异步任务。这些接口适用于耗时较长的后台操作（如素材文档上传 `MaterialDocumentUpload`），调用方通过轮询任务状态获取执行结果。接口清单见 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)。

## 接口总览

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAsyncTask | 提交异步任务（支持定时执行） | `aimiaobi:SubmitAsyncTask` | create |
| QueryAsyncTask | 查询单个任务的执行明细 | `aimiaobi:QueryAsyncTask` | get |
| ListAsyncTasks | 分页查询任务列表，支持多条件过滤 | `aimiaobi:ListAsyncTasks` | list |
| CancelAsyncTask | 取消尚未执行完成的任务 | `aimiaobi:CancelAsyncTask` | update |

四个接口均不支持资源级授权（资源类型为 `*全部资源`），无条件关键字和关联操作。所有接口可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 关键参数

### 公共参数

- **AgentKey**（string，必填）：业务空间唯一标识，所有接口均需传入。获取方式参见阿里云文档「Get AccessKey, AppId and AgentKey」。

### SubmitAsyncTask 请求参数

详见 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| TaskCode | string | 是 | 任务定义编码，如 `MaterialDocumentUpload`，取值见任务定义表 |
| TaskName | string | 否 | 自定义任务名称 |
| TaskParam | string | 否 | JSON 字符串形式的任务参数，例如 `{"fileUrl":"https://...","fileName":"文件名称","shareAttr":1}` |
| TaskExecuteTime | string | 否 | 定时执行时间，格式 `YYYY-MM-DD HH:mm:ss`；不填则立即执行 |

返回 `Data.TaskId`（任务唯一 ID）、`Data.TaskIntermediateResult`（中间结果）、`Data.TaskName`。

### QueryAsyncTask / CancelAsyncTask 请求参数

两者均只需 `AgentKey` + `TaskId`。`TaskId` 在文档中标注为"否"（非必填），并注明系统自动生成；相同 `TaskId` 的后续任务表示属于同一组对话。实际使用中查询/取消特定任务时应传入提交时返回的 `TaskId`。

### ListAsyncTasks 过滤与分页参数

详见 [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md)。

- 精确过滤：`TaskName`、`TaskCode`、`TaskType`、`TaskStatus`
- 列表过滤：`TaskStatusList`（integer 数组）、`TaskTypeList`（string 数组）
- 时间范围：`CreateTimeStart` / `CreateTimeEnd`，格式 `YYYY-MM-DD HH:mm:ss`
- 分页：`Current`（页码）、`Size`（每页条数，默认 10）；返回含 `Total` 总记录数

### 任务状态枚举（TaskStatus）

| 值 | 含义 |
| --- | --- |
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 3 | 暂停 |
| 4 | 执行失败 - 可重试 |
| 5 | 执行失败 - 不可重试 |
| 6 | 任务取消 |

## 使用方式

典型调用流程：

1. **提交**：调用 `SubmitAsyncTask`，传入 `AgentKey`、`TaskCode` 及 JSON 格式的 `TaskParam`，记录返回的 `TaskId`。需要延迟执行时设置 `TaskExecuteTime`（系统只轮询到期可执行的任务）。
2. **轮询**：调用 `QueryAsyncTask` 查询 `TaskStatus`，直到状态为 2（成功）或 5（不可重试失败）。多步骤任务的阶段性输出保存在 `TaskIntermediateResult`，从暂停恢复时可读取中间结果继续执行。
3. **批量管理**：调用 `ListAsyncTasks` 按状态/时间范围筛选任务，返回字段包含 `TaskStartTime`、`TaskEndTime`、`TaskRetryCount`、`TaskErrorMessage`（面向客户端的错误信息）等。
4. **取消**：对未完成的任务调用 `CancelAsyncTask`，返回 `Data: true` 表示取消成功。

响应结构统一为 `Code` / `Message` / `HttpStatusCode` / `RequestId` / `Success` / `Data`。判断成功建议以 `Success == true` 为准。错误码参见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：各接口文档中成功状态码示例不一致——[QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) 返回 `"Code": "success"`，而 Submit/List/Cancel 返回 `"Code": "successful"`。请勿硬编码匹配 `Code` 字符串，应以 `Success` 布尔字段判断结果。

## 限制和注意事项

- **取消时机**：`CancelAsyncTask` 仅对已提交且尚未执行完成的任务有效；已完成（成功/失败）的任务无法取消。
- **TaskParam 格式**：必须为合法 JSON 字符串。不同 `TaskCode` 对应不同的参数结构（如文档上传使用 `fileUrl`/`fileKey`、`fileName`、`shareAttr`），需参照对应任务定义表。
- **敏感错误信息**：`ListAsyncTasks` 返回的 `TaskInnerErrorMessage` 包含异常栈、内部线程栈等敏感信息，仅供排查使用，不应展示给终端用户；面向用户请使用 `TaskErrorMessage`。
- **TaskDefinition 覆盖行为**：列表返回中的 `TaskDefinition` 为可选任务定义配置（JSON），传入的参数会覆盖系统配置的定义，修改前请确认影响范围。
- **字段类型不一致**：文档表格中 `TaskIntermediateResult`、`TaskParam`、`TaskResult` 等标注为 string，但 JSON 示例中呈现为对象；`CreateUser`/`UpdateUser` 表格为 string、示例为数字。解析时建议做兼容处理。

> **注意**：`QueryAsyncTask` 与 `CancelAsyncTask` 的 `TaskId` 参数说明（"默认无需填写，系统将自动生成……同一组对话"）疑似沿用了会话类接口的模板文案，与异步任务场景语义不符。查询/取消操作请以 `SubmitAsyncTask` 返回的 `TaskId` 为准。

- **RAM 授权**：四个操作均为全部资源级别授权，无法按任务粒度做权限隔离；多租户场景需在应用层通过 `AgentKey` 隔离。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)



# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

AiMiaoBi（AI 妙笔）`2023-08-01` 版本 API 中的「通用接口 - 异步任务管理」目录，提供了一组用于提交、取消、查询和列举系统预定义异步任务的接口。开发者可通过这组接口驱动如素材文档上传（`MaterialDocumentUpload`）等长耗时后台任务，并轮询其执行状态与结果。完整接口清单见 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)。

## 接口一览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAsyncTask | 提交（执行系统预定义的）异步任务 | `aimiaobi:SubmitAsyncTask` | create |
| CancelAsyncTask | 取消已提交但尚未执行完成的任务 | `aimiaobi:CancelAsyncTask` | update |
| QueryAsyncTask | 查询单个任务的执行明细 | `aimiaobi:QueryAsyncTask` | get |
| ListAsyncTasks | 分页获取任务列表（支持多条件过滤） | `aimiaobi:ListAsyncTasks` | list |

四个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。所有接口都可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码。

## 关键参数

### 公共参数

- **AgentKey**（string，必填）：业务空间唯一标识，四个接口均需传入。获取方式参见官方文档「获取 AccessKey、AppId 与 AgentKey」。
- **TaskId**（string）：任务唯一 ID。在 SubmitAsyncTask 返回的 `Data.TaskId` 中获得，随后用于 Query / Cancel。

> **注意**：[CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) 与 [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) 中 `TaskId` 被标为「非必填」，且描述沿用了对话类接口的模板文案（"默认无需填写，系统自动生成；相同 TaskId 表示同一组对话"）。对取消/查询这类以任务为目标的接口，实际调用时必须携带有效的 `TaskId`，否则无法定位任务。该描述应视为文档遗留问题。

### SubmitAsyncTask 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| TaskCode | string | 是 | 任务定义编码，如 `MaterialDocumentUpload`，取值见任务定义表 |
| TaskName | string | 否 | 自定义任务名称 |
| TaskParam | string | 否 | 任务输入参数，JSON 字符串，结构随 TaskCode 而定 |
| TaskExecuteTime | string | 否 | 计划执行时间，格式 `YYYY-MM-DD HH:mm:ss`；为空表示立即执行 |

`TaskParam` 示例（素材文档上传）：

```json
{"fileUrl": "https://www.example.com/aaa.doc", "fileName": "文件名称", "shareAttr": 1}
```

返回 `Data` 中包含 `TaskId`、`TaskName`、`TaskIntermediateResult`。详见 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md)。

### ListAsyncTasks 过滤与分页参数

- 精确过滤：`TaskName`、`TaskCode`、`TaskType`、`TaskStatus`
- 列表过滤：`TaskStatusList`（integer 数组）、`TaskTypeList`（string 数组）
- 时间区间：`CreateTimeStart` / `CreateTimeEnd`，格式 `YYYY-MM-DD HH:mm:ss`
- 分页：`Current`（页码）、`Size`（每页条数，默认 10）

返回为 PageResult 结构：`Data`（任务对象数组）、`Current`、`Size`、`Total`。列表项字段比 QueryAsyncTask 更丰富，额外包含 `Id`、`TaskDefinition`、`TaskStartTime`、`TaskEndTime`、`TaskInnerErrorMessage` 等。完整字段见 [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md)。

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

典型调用链路：

1. **提交**：调用 SubmitAsyncTask，传入 `AgentKey` + `TaskCode` + `TaskParam`（可选 `TaskExecuteTime` 做定时执行），记录返回的 `TaskId`。
2. **轮询**：用 QueryAsyncTask 按 `TaskId` 查询 `TaskStatus`；`TaskProgressMessage` 反映进度，`TaskIntermediateResult` 保存分步骤中间结果（任务从暂停恢复时可据此续跑），终态时读取 `TaskResult` 或 `TaskErrorMessage`。
3. **批量管理**：用 ListAsyncTasks 按状态/时间/类型筛选任务，例如筛 `TaskStatusList=[4]` 找出可重试的失败任务。
4. **取消**：对状态为待执行/执行中的任务调用 CancelAsyncTask，返回 `Data: true` 表示取消成功；已完成的任务无法取消。

统一响应外层字段：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`。判断调用是否成功应以 `Success` / `HttpStatusCode` 为准。

## 限制与注意事项

- **仅支持系统预定义任务**：SubmitAsyncTask 执行的是平台预置的 `TaskCode`，不能提交任意自定义逻辑；可用编码需查阅任务定义表。
- **定时精度**：`TaskExecuteTime` 由系统轮询到期任务触发，实际开始时间可能晚于设定值，不适合秒级精度场景。
- **错误信息分层**：`TaskErrorMessage` 面向客户端展示；`TaskInnerErrorMessage`（仅 ListAsyncTasks 返回）含异常栈等内部敏感信息，不要直接透出给终端用户。
- **重试语义**：状态 4 与 5 区分是否可重试，`TaskRetryCount` 记录已重试次数；重试策略由任务定义决定。
- **RAM 授权**：四个 Action 均为全资源级别，无法按 AgentKey 做资源级隔离，需在应用层自行控制业务空间边界。
- 错误码统一查阅 AiMiaoBi `2023-08-01` 的错误中心。

> **注意**：各文档示例中的成功状态码不一致——Submit / Cancel / List 返回 `"Code": "successful"`，而 QueryAsyncTask 返回 `"Code": "success"`。集成时请勿硬编码匹配 `Code` 字符串，建议以布尔字段 `Success` 作为成功判据。

> **注意**：`TaskParam`、`TaskIntermediateResult`、`TaskResult` 等字段在参数表中声明为 string（JSON 字符串），但部分返回示例中呈现为 JSON 对象（如 QueryAsyncTask 示例中的 `TaskParam`）。反序列化时应兼容两种形态，或先按字符串读取再二次解析。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)



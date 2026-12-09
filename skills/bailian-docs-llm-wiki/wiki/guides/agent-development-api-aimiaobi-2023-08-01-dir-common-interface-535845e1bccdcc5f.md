# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

AiMiaoBi（全妙）API `2023-08-01` 版本下的通用接口——异步任务管理，提供对系统预定义异步任务的提交、取消、明细查询和列表检索能力。适用于素材文档上传等需要后台长时执行的业务场景，开发者可通过 `TaskId` 跟踪任务生命周期与中间结果。完整接口目录见 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)。

## 接口一览

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAsyncTask | 提交系统预定义的异步任务 | `aimiaobi:SubmitAsyncTask` | create |
| CancelAsyncTask | 取消已提交但尚未执行完成的任务 | `aimiaobi:CancelAsyncTask` | update |
| QueryAsyncTask | 查询单个任务的执行明细 | `aimiaobi:QueryAsyncTask` | get |
| ListAsyncTasks | 分页检索任务列表 | `aimiaobi:ListAsyncTasks` | list |

四个接口均不支持资源级授权，RAM 策略中资源需写为 `*`（全部资源），无条件关键字与关联操作。

## 关键参数

### 公共参数

- **AgentKey**（string，必填）：业务空间唯一标识，所有接口均需传入。获取方式参见阿里云文档「Get AccessKey, AppId and AgentKey」。

### SubmitAsyncTask 请求参数

详见 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| TaskCode | string | 是 | 任务定义编码，如 `MaterialDocumentUpload`（素材文档上传），取值见任务定义表 |
| TaskName | string | 否 | 自定义任务名称 |
| TaskParam | string | 否 | JSON 字符串形式的任务入参，例如 `{"fileUrl":"https://...","fileName":"文件名称","shareAttr":1}` |
| TaskExecuteTime | string | 否 | 定时执行时间，格式 `YYYY-MM-DD HH:mm:ss`；不填则立即执行 |

返回 `Data.TaskId` 作为后续查询/取消的唯一凭据，同时可能携带 `TaskIntermediateResult` 中间结果。

### QueryAsyncTask / CancelAsyncTask

- **TaskId**（string）：任务唯一 ID。文档标注为"否"，并说明"默认无需填写，系统将自动生成；后续任务填写相同 TaskId 表示属于同一组对话"。

> **注意**：[QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) 与 CancelAsyncTask 中 `TaskId` 的"非必填 + 同组对话"描述疑似从对话类接口复制而来，与异步任务管理语义不符。实际使用中查询/取消特定任务必须传入 SubmitAsyncTask 返回的 `TaskId`，请以实际调用行为为准。

### ListAsyncTasks 过滤与分页

| 参数 | 说明 |
| --- | --- |
| TaskName / TaskCode / TaskType | 精确匹配过滤 |
| TaskStatus / TaskStatusList | 按状态（单值或数组）过滤 |
| TaskTypeList | 任务分类数组过滤 |
| CreateTimeStart / CreateTimeEnd | 创建时间区间，格式 `YYYY-MM-DD HH:mm:ss` |
| Current / Size | 页码与每页条数（Size 默认 10） |

返回为 PageResult 结构：`Current`、`Size`、`Total` 加 `Data` 任务数组。列表项比 QueryAsyncTask 明细多出 `Id`（主键）、`TaskDefinition`（可覆盖系统配置的 JSON 定义）、`TaskStartTime` / `TaskEndTime`（实际起止时间）、`TaskInnerErrorMessage`（内部错误栈信息）等字段。

## 任务状态机

`TaskStatus` 在 QueryAsyncTask 与 ListAsyncTasks 中定义一致：

| 值 | 状态 |
| --- | --- |
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 3 | 暂停 |
| 4 | 执行失败（可重试） |
| 5 | 执行失败（不可重试） |
| 6 | 任务取消 |

多步骤任务的各步输出保存在 `TaskIntermediateResult`，从暂停恢复时可读取中间结果继续执行；`TaskRetryCount` 记录已重试次数。

## 典型使用流程

1. 调用 **SubmitAsyncTask**，传入 `AgentKey`、`TaskCode` 及 JSON 格式的 `TaskParam`，记录返回的 `TaskId`。
2. 轮询 **QueryAsyncTask**，根据 `TaskStatus` 判断进度；`TaskProgressMessage` 提供进度信息，终态后读取 `TaskResult`，失败时查看 `TaskErrorMessage`。
3. 如需终止未完成任务，调用 **CancelAsyncTask**（返回 `Data: true` 表示取消成功），任务进入状态 6。
4. 批量运维或按时间/状态筛查时，使用 **ListAsyncTasks** 分页检索。

所有接口可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码，免去手工签名。

## 限制与注意事项

- **响应结构差异**：SubmitAsyncTask 的 `Data` 为对象，CancelAsyncTask 的 `Data` 为布尔值，ListAsyncTasks 的 `Data` 为数组，解析时需区分。
- **成功码不统一**：

> **注意**：SubmitAsyncTask、CancelAsyncTask、ListAsyncTasks 的成功 `Code` 示例为 `"successful"`，而 QueryAsyncTask 为 `"success"`。建议以 `Success` 布尔字段和 `HttpStatusCode` 判断调用结果，不要硬编码 `Code` 字符串。

- **字段类型不一致**：QueryAsyncTask 文档中 `CreateUser`、`TaskRetryCount`、`TaskIntermediateResult` 等声明为 string，但返回示例中为数字或对象。反序列化时应做宽松类型处理。
- `TaskParam`、`TaskResult`、`TaskProgressMessage` 等均为 JSON 字符串（部分示例展示为对象），使用前需确认实际序列化形式。
- `TaskExecuteTime` 为空表示立即执行；系统仅轮询到期可执行的任务，定时精度依赖调度周期。
- `TaskInnerErrorMessage` 含异常栈等敏感内部信息，仅供排障，不建议透出给终端用户。
- 错误码统一查阅 AiMiaoBi 2023-08-01 的错误中心（`api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`）。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)



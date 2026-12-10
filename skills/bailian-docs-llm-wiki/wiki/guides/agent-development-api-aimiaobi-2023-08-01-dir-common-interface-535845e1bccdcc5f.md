# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

本页汇总 AiMiaoBi（AI 妙笔）`2023-08-01` 版本 OpenAPI 中「通用接口 - 异步任务管理」目录下的四个接口：提交、取消、查询明细与列表查询。这组接口用于执行系统预定义的异步任务（如素材文档上传 `MaterialDocumentUpload`），并通过 `TaskId` 跟踪任务生命周期。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填的租户隔离参数。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAsyncTask | 执行系统预定义的异步任务 | `aimiaobi:SubmitAsyncTask` | create |
| CancelAsyncTask | 取消已提交、尚未执行完成的任务 | `aimiaobi:CancelAsyncTask` | update |
| QueryAsyncTask | 查询单个任务的执行明细 | `aimiaobi:QueryAsyncTask` | get |
| ListAsyncTasks | 分页查询任务列表 | `aimiaobi:ListAsyncTasks` | list |

四个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。目录索引见 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)。

## 关键参数

### 提交任务（SubmitAsyncTask）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识 |
| TaskCode | string | 是 | 任务定义标识，取值见任务定义表，例如 `MaterialDocumentUpload` |
| TaskName | string | 否 | 任务名称 |
| TaskParam | string | 否 | 任务入参，JSON 字符串，如 `{"fileUrl":"https://.../aaa.doc","fileName":"文件名称","shareAttr":1}` |
| TaskExecuteTime | string | 否 | 定时执行时间，格式 `YYYY-MM-DD HH:mm:ss`；不填表示立即执行 |

返回 `Data.TaskId`（任务唯一 ID）、`Data.TaskName`、`Data.TaskIntermediateResult`。`TaskId` 是后续查询与取消的唯一凭据，务必持久化。详见 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md)。

### 查询明细（QueryAsyncTask）

入参仅 `AgentKey` + `TaskId`。返回字段中最关键的是：

- `TaskStatus`：任务状态码（见下表）
- `TaskProgressMessage`：执行进度信息
- `TaskIntermediateResult`：分步任务的中间结果，任务从暂停恢复时据此续跑
- `TaskResult`：最终结果
- `TaskErrorMessage` / `TaskRetryCount`：错误信息与已重试次数
- `TaskParam`、`CreateTime` / `UpdateTime`、`CreateUser` / `UpdateUser`

### 列表查询（ListAsyncTasks）

支持精确过滤与分页：

- 过滤：`TaskName`、`TaskCode`、`TaskType`、`TaskStatus`、`TaskStatusList`（数组）、`TaskTypeList`（数组）、`CreateTimeStart` / `CreateTimeEnd`（`YYYY-MM-DD HH:mm:ss`）
- 分页：`Current`（当前页码）、`Size`（每页条数，默认 10）
- 返回：`Data`（任务对象数组）+ `Current` / `Size` / `Total`

列表返回体比明细多出 `Id`（主键）、`TaskDefinition`（可覆盖系统默认任务定义的 JSON 配置）、`TaskStartTime` / `TaskEndTime` / `TaskExecuteTime`、`TaskInnerErrorMessage`（内部异常栈等敏感信息）。字段全集见 [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md)。

### 任务状态码（TaskStatus）

| 值 | 含义 | 建议处理 |
| --- | --- | --- |
| 0 | 待执行 | 继续轮询 |
| 1 | 执行中 | 继续轮询，可读 `TaskProgressMessage` |
| 2 | 执行成功 | 读取 `TaskResult` |
| 3 | 暂停 | 可基于 `TaskIntermediateResult` 恢复 |
| 4 | 执行失败-可重试 | 关注 `TaskRetryCount` |
| 5 | 执行失败-不可重试 | 终态，读 `TaskErrorMessage` |
| 6 | 任务取消 | 终态 |

## 使用方式

典型调用链：

1. 调用 `SubmitAsyncTask`，传入 `AgentKey`、`TaskCode` 与序列化的 `TaskParam`，拿到 `TaskId`。
2. 轮询 `QueryAsyncTask(AgentKey, TaskId)`，直到 `TaskStatus` 进入 2 / 5 / 6 等终态。
3. 需要中止时调用 `CancelAsyncTask(AgentKey, TaskId)`，返回 `Data`（boolean）表示是否取消成功；仅对尚未执行完成的任务有效。
4. 批量运维/对账场景用 `ListAsyncTasks`，按 `TaskStatusList` + 创建时间区间筛选并分页拉取。

所有接口可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例，免去手工签名，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitAsyncTask`（其余接口替换末段 Action 名即可）。

统一响应外层为 `Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`，业务数据在 `Data` 中。判断成功建议以 `Success` / `HttpStatusCode` 为准，而非字符串比较 `Code`。

## 限制与注意事项

- `AgentKey` 为所有接口必填，不同业务空间的任务数据相互隔离；`TaskCode` 必须是系统预定义任务，接口不支持自定义任意任务逻辑。
- `TaskParam`、`TaskResult`、`TaskIntermediateResult`、`TaskProgressMessage`、`TaskDefinition` 在文档中定义为 string（JSON 文本），但示例里直接呈现为 JSON 对象，客户端解析需兼容两种形态。
- `CancelAsyncTask` 只能取消未完成任务；对状态 2/5/6 的任务调用无实际效果。
- `TaskExecuteTime` 依赖系统轮询到期任务，实际开始时间可能晚于设定值，不适合强实时场景。
- `TaskInnerErrorMessage` 含异常栈等内部敏感信息，不要直接透出给终端用户。
- 错误码统一查阅错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：`CancelAsyncTask` 与 `QueryAsyncTask` 的 `TaskId` 在文档中标注为「否（非必填）」，且沿用了提交接口的说明「默认无需填写，系统将自动生成」。这两个接口在语义上必须依赖已存在的 `TaskId` 才能定位任务，实际调用请始终显式传入 `SubmitAsyncTask` 返回的 `TaskId`。参见 [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) 与 [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md)。

> **注意**：成功状态码在各文档中不一致——Submit / Cancel / List 示例为 `"successful"`，Query 示例为 `"success"`。请勿硬编码字符串判定，改用 `Success` 布尔字段。

> **注意**：部分字段类型与示例不符：`CreateUser` / `UpdateUser` / `TaskRetryCount` 声明为 string，示例中却是数字；`TaskIntermediateResult` 在 Submit 中为 `any`、在 Query/List 中为 string。反序列化时应做宽松处理。

> **注意**：授权信息表的通用说明称访问级别取值为 Write/Read/List，但实际表格使用 create/update/get/list；编写 RAM 策略时以表中的 `Action` 名称为准。此外 `ListAsyncTasks` 的 `TaskType` 示例值写作「暂无」，该过滤字段的可用取值需结合业务实际任务分类确认。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)



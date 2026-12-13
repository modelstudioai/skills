# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 OpenAPI 中「通用接口 - 异步任务管理」目录下的四个接口：提交、取消、查询明细与列表分页查询。这套接口用于执行系统预定义的异步任务（如素材文档上传 `MaterialDocumentUpload`），并通过任务状态机跟踪执行进度与结果。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填的租户隔离参数。

## 接口清单与能力

目录定义见 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)。

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAsyncTask | 执行系统预定义的异步任务 | `aimiaobi:SubmitAsyncTask` | create |
| CancelAsyncTask | 取消已提交、尚未执行完成的任务 | `aimiaobi:CancelAsyncTask` | update |
| QueryAsyncTask | 查询单个任务的执行明细 | `aimiaobi:QueryAsyncTask` | get |
| ListAsyncTasks | 按条件分页查询任务列表 | `aimiaobi:ListAsyncTasks` | list |

四个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：各接口文档中「访问级别」的说明文字为「写入（Write）、读取（Read）、列出（List）」，但表格实际取值为 `create` / `get` / `update` / `list`。编写 RAM 策略时以表格中的 Action 名称为准，访问级别仅供分类参考。

## 关键参数

### SubmitAsyncTask 请求参数

详见 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识 |
| TaskCode | string | 是 | 任务定义标识，如 `MaterialDocumentUpload`，取值见任务定义表 |
| TaskName | string | 否 | 任务名称 |
| TaskParam | string | 否 | 任务输入参数，JSON 字符串，如 `{"fileUrl":"https://.../aaa.doc","fileName":"文件名称","shareAttr":1}` |
| TaskExecuteTime | string | 否 | 定时执行时间，格式 `YYYY-MM-DD HH:mm:ss`；不填表示立即执行 |

返回 `Data.TaskId`（任务唯一 ID）、`Data.TaskName`、`Data.TaskIntermediateResult`。`TaskId` 是后续查询与取消的唯一凭据，提交后务必持久化。

### 任务状态机（TaskStatus）

`QueryAsyncTask` 与 `ListAsyncTasks` 共用同一套状态枚举：

| 值 | 含义 |
| --- | --- |
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 3 | 暂停 |
| 4 | 执行失败 - 可重试 |
| 5 | 执行失败 - 不可重试 |
| 6 | 任务取消 |

终态为 2 / 5 / 6；状态 4 表示可由系统重试，`TaskRetryCount` 记录已重试次数；状态 3（暂停）可结合 `TaskIntermediateResult` 从中间步骤恢复续跑。

### 查询与过滤参数

- **QueryAsyncTask**：`AgentKey`（必填）+ `TaskId`。返回 `TaskCode`、`TaskParam`、`TaskStatus`、`TaskResult`、`TaskProgressMessage`、`TaskIntermediateResult`、`TaskErrorMessage`、`TaskRetryCount`、`CreateTime/UpdateTime` 等，见 [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md)。
- **CancelAsyncTask**：`AgentKey`（必填）+ `TaskId`，返回 `Data`（boolean）表示是否取消成功，见 [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md)。
- **ListAsyncTasks**：支持 `TaskName` / `TaskCode` / `TaskType` 精确匹配，`TaskStatus` 单值或 `TaskStatusList` 多值过滤，`TaskTypeList` 多值过滤，`CreateTimeStart` / `CreateTimeEnd` 时间区间（`YYYY-MM-DD HH:mm:ss`），分页参数 `Current`（页码）与 `Size`（每页条数，默认 10）。返回 `PageResult`：`Data`（任务数组）+ `Current` / `Size` / `Total`。列表项比明细多出 `Id`、`TaskDefinition`、`TaskType`、`TaskStartTime`、`TaskEndTime`、`TaskExecuteTime`、`TaskInnerErrorMessage` 等字段，见 [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md)。

## 使用方式

典型调用链：

1. 调用 `SubmitAsyncTask`，传入 `AgentKey` + `TaskCode` + `TaskParam`，拿到 `TaskId`。
2. 轮询 `QueryAsyncTask`，读取 `TaskStatus`；执行中可参考 `TaskProgressMessage` 展示进度。
3. `TaskStatus == 2` 时解析 `TaskResult`；`4/5` 时读取 `TaskErrorMessage` 定位失败原因。
4. 需要中止时调用 `CancelAsyncTask`，成功后任务状态变为 6。
5. 批量运维/对账场景用 `ListAsyncTasks`，按 `TaskStatusList=[0,1]` 捞未完成任务，或按创建时间区间分页导出。

调试与 SDK：四个接口均可在 OpenAPI Explorer 中直接运行（免签名），运行成功后自动生成 SDK 代码示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitAsyncTask`（其余接口替换末段 Action 名即可）。错误码统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

响应外层统一为 `Code` / `Message` / `HttpStatusCode` / `RequestId` / `Success`，建议以 `Success` 与 `HttpStatusCode` 作为调用成败判定依据，业务结果从 `Data` 中取。

## 限制与注意事项

- **TaskId 必填性标注不一致**：`QueryAsyncTask` 与 `CancelAsyncTask` 的参数表将 `TaskId` 标为「否」，且说明为「默认无需填写，系统将自动生成；相同 TaskId 表示同一组对话」——该说明疑似从对话类接口沿用。查询/取消场景下不传 `TaskId` 无法定位任务，实际应视为必填。

> **注意**：`Code` 字段示例值在不同文档中不统一——`SubmitAsyncTask` / `CancelAsyncTask` / `ListAsyncTasks` 为 `successful`，而 `QueryAsyncTask` 为 `success`。请勿对 `Code` 做字符串等值判断，改用 `Success` 布尔值。

> **注意**：字段类型与示例存在出入。`TaskIntermediateResult` 在 Submit 中为 `any`、在 Query/List 中声明为 `string`，但示例返回的是对象 `{}`；`TaskParam`、`TaskResult`、`TaskProgressMessage`、`TaskRetryCount`、`CreateUser`、`UpdateUser` 声明为 string，示例中却分别是对象或数字。反序列化时请对这些字段做兼容处理（先按原始 JSON 节点接收，再按需解析）。

- **取消的时效性**：`CancelAsyncTask` 仅对「已提交、尚未执行完成」的任务有效，对已进入终态（2/5/6）的任务调用无实际效果，需以返回的 `Data` 布尔值确认。
- **定时任务**：`TaskExecuteTime` 为空即立即执行；非空时系统只轮询到期任务，实际开始时间以列表中的 `TaskStartTime` 为准，不保证秒级精度。
- **TaskParam 结构随 TaskCode 变化**：文档仅给出 `MaterialDocumentUpload` 的示例（`fileUrl` / `fileName` / `shareAttr`，查询结果中体现为 `fileKey`（`oss://...`）+ `fileName`），其他任务需查阅对应的任务定义表，不要复用该结构。
- **TaskType 取值未公开**：请求参数示例为「暂无」，返回说明为「任务分类，多个分类以逗号分隔」，示例值 `test`。按类型过滤前需先确认实际取值。
- **敏感信息**：列表项的 `TaskInnerErrorMessage` 含异常栈、内部线程栈等敏感内容，`TaskErrorMessage` 才是面向客户端的错误描述；对外暴露时请只透出后者。
- **TaskDefinition**：列表返回的可选任务定义配置（JSON），其参数会覆盖系统默认定义，排查行为差异时需一并检查。
- **分页**：`Size` 默认 10，文档未给出上限；大批量拉取请依据 `Total` 循环翻页，避免单次设置过大页长。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)



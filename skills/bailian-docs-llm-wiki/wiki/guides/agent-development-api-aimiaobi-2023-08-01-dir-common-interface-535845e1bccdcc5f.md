# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 API 中「通用接口 - 异步任务管理」目录下的四个接口：提交、取消、查询明细与列表查询。这些接口用于执行系统预定义的异步任务（如素材文档上传 `MaterialDocumentUpload`），并通过统一的 `TaskId` 跟踪任务生命周期。所有接口均以业务空间标识 `AgentKey` 作为必填参数，返回结构遵循统一的 `Code / Data / HttpStatusCode / Message / RequestId / Success` 约定。

## 接口清单

参见 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)，该目录包含以下四个接口：

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAsyncTask | 执行系统预定义的异步任务 | `aimiaobi:SubmitAsyncTask` | create |
| CancelAsyncTask | 取消已提交、尚未执行完成的任务 | `aimiaobi:CancelAsyncTask` | update |
| QueryAsyncTask | 查询单个任务的执行明细 | `aimiaobi:QueryAsyncTask` | get |
| ListAsyncTasks | 分页获取任务列表 | `aimiaobi:ListAsyncTasks` | list |

四个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。RAM 策略中直接在 `Action` 元素填写上表中的权限点即可。

## 关键参数

### 公共参数

- **AgentKey**（string，必填）：业务空间唯一标识，四个接口均需传入。获取方式见官方文档 [Get AccessKey, AppId and AgentKey](https://help.aliyun.com/zh/model-studio/get-accesskey-appid-and-agentkey)。示例形如 `2daaa2e0c209xb26acb97009ea77bd4b_p_efm`。
- **TaskId**（string）：任务唯一 ID，由 `SubmitAsyncTask` 返回，后续取消/查询时传入。

### SubmitAsyncTask 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| TaskCode | string | 是 | 任务定义编码，取值见「任务定义表」，例如 `MaterialDocumentUpload` |
| TaskName | string | 否 | 任务名称 |
| TaskParam | string | 否 | 任务提交参数，JSON 字符串，如 `{"fileUrl":"https://www.example.com/aaa.doc","fileName":"文件名称","shareAttr":1}` |
| TaskExecuteTime | string | 否 | 计划执行时间，格式 `YYYY-MM-DD HH:mm:ss`；不填表示立即执行 |

返回 `Data` 中包含 `TaskId`、`TaskName`、`TaskIntermediateResult`。详见 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md)。

### QueryAsyncTask 返回字段

`Data` 为单任务对象，核心字段：

- `TaskStatus`（integer）：任务状态，见下方状态码表
- `TaskCode` / `TaskName` / `TaskParam`：任务定义与输入参数
- `TaskProgressMessage`：执行进度信息
- `TaskIntermediateResult`：分步任务的中间结果，可用于从暂停中恢复续跑
- `TaskResult`：最终执行结果
- `TaskErrorMessage`：错误消息
- `TaskRetryCount`：已重试次数
- `CreateTime` / `UpdateTime` / `CreateUser` / `UpdateUser`：审计字段

完整字段与示例见 [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md)。

### ListAsyncTasks 过滤与分页

支持精确匹配的过滤条件：`TaskName`、`TaskCode`、`TaskType`、`TaskStatus`、`TaskStatusList`（数组）、`TaskTypeList`（数组），以及创建时间区间 `CreateTimeStart` / `CreateTimeEnd`（格式 `YYYY-MM-DD HH:mm:ss`）。分页参数 `Current`（页码）、`Size`（每页条数，默认 10）。

返回为 `PageResult`：`Data` 为任务对象数组，附带 `Current`、`Size`、`Total`。列表项相比 `QueryAsyncTask` 额外包含 `Id`（主键）、`TaskDefinition`（可覆盖系统配置的任务定义 JSON）、`TaskStartTime` / `TaskEndTime` / `TaskExecuteTime`、`TaskInnerErrorMessage`（内部异常栈等敏感信息）、`TaskType`（多分类以逗号分隔）。详见 [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md)。

## 任务状态码

`TaskStatus` 在 `QueryAsyncTask` 与 `ListAsyncTasks` 中语义一致：

| 值 | 含义 |
| --- | --- |
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 3 | 暂停 |
| 4 | 执行失败 - 可重试 |
| 5 | 执行失败 - 不可重试 |
| 6 | 任务取消 |

轮询建议：提交后拿到 `TaskId`，周期性调用 `QueryAsyncTask`，直到 `TaskStatus` 进入 2 / 5 / 6 等终态；状态 4 表示系统会重试，可结合 `TaskRetryCount` 判断是否放弃。

## 使用方式

典型调用链：

1. `SubmitAsyncTask`（传 `AgentKey` + `TaskCode` + `TaskParam`）→ 得到 `TaskId`
2. 轮询 `QueryAsyncTask`（传 `AgentKey` + `TaskId`）→ 读取 `TaskStatus` / `TaskProgressMessage` / `TaskResult`
3. 需要中止时调用 `CancelAsyncTask`（仅对未执行完成的任务有效）
4. 批量运维/看板场景用 `ListAsyncTasks` 按状态或时间区间筛选

调试与 SDK：四个接口均可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例代码，免去手工签名：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CancelAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/QueryAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListAsyncTasks`

响应示例（SubmitAsyncTask）：

```json
{
  "Code": "successful",
  "Data": { "TaskId": "xxxx", "TaskIntermediateResult": {}, "TaskName": "任务名称" },
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "3f7045e099474ba28ceca1b4eb6d6e21",
  "Success": true
}
```

`CancelAsyncTask` 的 `Data` 为 boolean，表示是否取消成功。

## 限制与注意事项

- **TaskCode 取值受限**：只能使用系统预定义的任务编码（文档提到「详见任务定义表」，但本组文档未给出完整枚举），已知示例为 `MaterialDocumentUpload`。接入前需向平台确认当前业务空间可用的任务定义。
- **取消时机**：`CancelAsyncTask` 仅能取消「已提交、尚未执行完成」的任务，对已进入终态的任务无效。
- **定时执行**：`TaskExecuteTime` 为空即立即执行；系统只轮询到期可执行的任务，因此定时精度取决于调度周期，不适合秒级实时场景。
- **敏感信息**：`ListAsyncTasks` 返回的 `TaskInnerErrorMessage` 含异常栈、内部线程栈等信息，不要直接透出给终端用户；对外展示请使用 `TaskErrorMessage`。
- **中间结果类型**：`TaskIntermediateResult`、`TaskParam`、`TaskResult` 等在参数表中声明为 string（JSON 字符串），但示例 JSON 中被渲染为对象，实际解析时需做兼容处理。
- **错误码**：统一查阅 [AiMiaoBi 2023-08-01 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：`CancelAsyncTask` 与 `QueryAsyncTask` 的参数表把 `TaskId` 标为「否（非必填）」，且说明文字为「TaskId 默认无需填写，系统将自动生成。当后续任务填写的 TaskId 相同时，表示这些任务属于同一组对话」——这段描述明显来自对话类接口的模板，与取消/查询语义不符。实践中这两个接口必须传入 `SubmitAsyncTask` 返回的 `TaskId`，否则无法定位目标任务。

> **注意**：成功状态码在不同文档中不一致——`SubmitAsyncTask`、`CancelAsyncTask`、`ListAsyncTasks` 示例为 `"Code": "successful"`，而 `QueryAsyncTask` 为 `"Code": "success"`。建议以 `Success == true` 且 `HttpStatusCode == 200` 作为判定依据，不要硬编码 `Code` 字符串。

> **注意**：`ListAsyncTasks` 的 `TaskType` 参数示例值标注为「暂无」，而 `TaskTypeList` 与返回字段 `TaskType` 又有 `test` 示例，说明任务分类体系尚未在文档中稳定定义；使用该过滤条件前请先通过列表接口观察实际返回值。

## 来源文档

- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)



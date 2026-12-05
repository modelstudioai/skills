# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

AiMiaoBi（全妙）API `2023-08-01` 版本下的通用接口目录，提供异步任务的完整生命周期管理能力。该目录包含提交、取消、查询明细和列表四个接口，适用于素材文档上传等耗时较长的后台任务场景。所有接口均以 `AgentKey`（业务空间标识）作为必填参数进行租户隔离。

## 接口总览

根据 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)，本目录包含以下四个接口：

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SubmitAsyncTask | 提交系统预定义的异步任务 | `aimiaobi:SubmitAsyncTask` | create |
| CancelAsyncTask | 取消尚未执行完成的异步任务 | `aimiaobi:CancelAsyncTask` | update |
| QueryAsyncTask | 查询单个任务的执行明细 | `aimiaobi:QueryAsyncTask` | get |
| ListAsyncTasks | 按条件分页获取任务列表 | `aimiaobi:ListAsyncTasks` | list |

四个接口均不支持资源级授权（资源类型为 `*全部资源`），无条件关键字和关联操作要求。

## 关键参数

### 公共参数

- **AgentKey**（string，必填）：业务空间唯一标识，所有接口共用。获取方式参见阿里云文档「Get AccessKey AppId and AgentKey」。

### SubmitAsyncTask 请求参数

详见 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| TaskCode | string | 是 | 任务定义编码，如 `MaterialDocumentUpload` |
| TaskName | string | 否 | 自定义任务名称 |
| TaskParam | string | 否 | JSON 格式的任务输入参数，结构由 TaskCode 决定 |
| TaskExecuteTime | string | 否 | 定时执行时间，格式 `YYYY-MM-DD HH:mm:ss`；为空则立即执行 |

返回的 `Data.TaskId` 为后续查询、取消操作的凭据。

### ListAsyncTasks 筛选与分页参数

详见 [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md)。

支持的筛选维度：`TaskName`、`TaskCode`、`TaskType` / `TaskTypeList`、`TaskStatus` / `TaskStatusList`、`CreateTimeStart` / `CreateTimeEnd`。分页通过 `Current`（页码）和 `Size`（每页条数，默认 10）控制，返回中包含 `Total` 总记录数。

### 任务状态枚举

所有接口共用同一套状态码：

| 值 | 含义 |
| --- | --- |
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 3 | 暂停 |
| 4 | 执行失败（可重试） |
| 5 | 执行失败（不可重试） |
| 6 | 已取消 |

## 使用方式

### 典型调用流程

1. **提交任务**：调用 `SubmitAsyncTask`，传入 `TaskCode` 和 `TaskParam`，获取返回的 `TaskId`。
2. **轮询状态**：使用 `QueryAsyncTask` 传入 `TaskId`，检查 `TaskStatus` 是否为终态（2/5/6）。也可通过 `TaskProgressMessage` 和 `TaskIntermediateResult` 获取中间进度。
3. **批量管理**：使用 `ListAsyncTasks` 按状态、时间范围等条件筛选任务，适合运维监控面板。
4. **取消任务**：对处于待执行或执行中的任务调用 `CancelAsyncTask`。

### 调试入口

所有接口均可在 OpenAPI Explorer 中直接调试，免去签名计算：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/CancelAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/QueryAsyncTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListAsyncTasks`

### 返回结构约定

所有接口返回统一的外层结构：`Code`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。业务数据位于 `Data` 字段中，`ListAsyncTasks` 额外包含 `Current`、`Size`、`Total` 分页字段。

## 限制和注意事项

> **注意**：[QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) 和 [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) 中 `TaskId` 标记为"非必填"，但描述文本提到"默认无需填写，系统将自动生成"以及"相同 TaskId 表示同一组对话"——这段说明疑似从会话类接口复制而来，与异步任务管理语义不符。实际使用中，查询和取消操作应始终传入有效的 `TaskId`，否则行为未定义。

> **注意**：`QueryAsyncTask` 返回示例中 `Code` 值为 `"success"`，而其余三个接口均为 `"successful"`。集成时建议以 `Success` 布尔字段作为判断依据，而非硬编码 `Code` 字符串。

- **TaskCode 取值**：原始文档仅给出 `MaterialDocumentUpload` 一个示例，完整的任务定义表需参考产品侧文档，本目录未列出。
- **定时任务精度**：`TaskExecuteTime` 精度为秒级，系统通过轮询到期任务触发执行，实际启动时间可能存在延迟。
- **中间结果与断点续跑**：`TaskIntermediateResult` 用于多步骤任务的阶段性输出存储，状态为"暂停"（3）的任务恢复时可从此字段读取上下文继续执行。
- **错误信息分层**：`TaskErrorMessage` 面向客户端展示，`TaskInnerErrorMessage`（仅 ListAsyncTasks 返回）包含内部异常栈等敏感信息，生产环境不应透传给终端用户。
- **错误码**：各接口的详细错误码统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)



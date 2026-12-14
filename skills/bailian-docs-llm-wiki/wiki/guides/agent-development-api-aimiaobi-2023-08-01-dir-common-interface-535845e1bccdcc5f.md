# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

本文档介绍百炼平台（AiMiaoBi）通用接口中的[异步任务管理](../concepts/async-task-management.md)模块，涵盖任务的提交、查询、取消及列表获取四大核心操作。该模块旨在帮助开发者高效管理系统预定义的长耗时任务，支持定时执行、状态追踪及中间结果保存等功能。

## 核心功能与接口概览

[异步任务管理](../concepts/async-task-management.md)由四个主要 API 组成，共同构成完整的任务生命周期管理能力：

| 接口名称 | 功能描述 | RAM 权限 Action |
| :--- | :--- | :--- |
| **SubmitAsyncTask** | 提交系统预定义的异步任务 | `aimiaobi:SubmitAsyncTask` |
| **QueryAsyncTask** | 查询单个已提交任务的执行明细 | `aimiaobi:QueryAsyncTask` |
| **CancelAsyncTask** | 取消尚未执行完成的异步任务 | `aimiaobi:CancelAsyncTask` |
| **ListAsyncTasks** | 分页获取异步任务列表 | `aimiaobi:ListAsyncTasks` |

详细接口定义可参考 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md)。

## 关键参数说明

### 1. 公共必填参数
所有接口均需传入 `AgentKey`，这是业务空间的唯一标识。请确保在调用前已正确配置并获取该 Key。

### 2. SubmitAsyncTask (提交任务)
*   **TaskCode** (必填): 任务定义代码，例如 `MaterialDocumentUpload`。具体可用代码需查阅对应的任务定义表。
*   **TaskParam** (可选): JSON 格式的任务提交参数，内容取决于具体的 `TaskCode`。
*   **TaskExecuteTime** (可选): 指定任务执行时间，格式为 `YYYY-MM-DD HH:mm:ss`。若不填则默认立即执行。
*   **TaskName** (可选): 自定义任务名称，便于后续检索。

### 3. QueryAsyncTask & CancelAsyncTask (查询与取消)
*   **TaskId**: 任务唯一 ID。
    > **注意**：在部分文档描述中，`TaskId` 被标记为非必填且提示“默认无需填写，系统将自动生成”，但在实际查询或取消特定任务时，必须提供准确的 `TaskId` 以定位目标任务。建议始终显式传递 `TaskId` 以确保操作的确定性。

### 4. ListAsyncTasks (列表查询)
支持多维度筛选和分页：
*   **筛选条件**: `TaskName`, `TaskCode`, `TaskType`, `TaskStatus` (整数), `TaskStatusList` (数组), `CreateTimeStart`, `CreateTimeEnd`。
*   **分页参数**: `Current` (页码，默认 1), `Size` (每页条数，默认 10)。

## 任务状态枚举

在 `QueryAsyncTask` 和 `ListAsyncTasks` 的返回结果中，`TaskStatus` 字段表示任务当前状态，取值如下：

| 值 | 状态含义 | 说明 |
| :--- | :--- | :--- |
| 0 | 待执行 | 任务已提交，等待调度 |
| 1 | 执行中 | 任务正在处理 |
| 2 | 执行成功 | 任务正常完成 |
| 3 | 暂停 | 任务被挂起，可通过中间结果恢复 |
| 4 | 执行失败-可重试 | 发生错误，系统可能自动重试或允许手动重试 |
| 5 | 执行失败-不可重试 | 发生致命错误，无法继续执行 |
| 6 | 任务取消 | 用户主动取消或系统终止 |

## 使用方式与最佳实践

### 调试与 SDK 生成
阿里云 OpenAPI Explorer 提供了在线调试功能，可直接运行接口并自动生成 Java、Python 等语言的 SDK 代码示例，免去签名计算困扰。建议在开发初期通过 [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) 进行连通性测试。

### 轮询策略
由于异步任务执行时间不确定，客户端应采用合理的轮询机制查询状态：
1.  提交任务后获取 `TaskId`。
2.  定期调用 `QueryAsyncTask` 检查 `TaskStatus`。
3.  当状态变为 `2` (成功)、`5` (失败不可重试) 或 `6` (取消) 时停止轮询。
4.  若状态为 `3` (暂停)，可读取 `TaskIntermediateResult` 字段获取中间进度，决定是恢复还是放弃。

### 错误处理
所有接口均返回标准结构体，包含 `Success` (布尔值)、`Code` (状态码字符串)、`Message` (错误说明) 和 `RequestId`。
*   务必记录 `RequestId`，以便在遇到异常时联系技术支持排查。
*   对于 `TaskRetryCount` 较高的任务，需关注是否陷入重试循环。

## 限制与注意事项

1.  **资源授权**: 调用这些接口需要相应的 RAM 权限。若使用子账号，请确保已授予 `aimiaobi:*AsyncTask` 相关权限。
2.  **数据一致性**: `ListAsyncTasks` 返回的是快照数据，可能存在短暂延迟。如需实时精确状态，请使用 `QueryAsyncTask`。
3.  **敏感信息隔离**: `ListAsyncTasks` 返回中包含 `TaskInnerErrorMessage`，该字段可能包含内部堆栈信息，仅用于服务端调试，前端展示时应优先使用 `TaskErrorMessage`。
4.  **版本兼容性**: 本文档基于 `2023-08-01` 版本的 AiMiaoBi API。若发现不同文档间关于 `TaskId` 生成逻辑的描述存在差异，请以最新发布的 [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) 为准，并在生产环境中强制传递 `TaskId`。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)



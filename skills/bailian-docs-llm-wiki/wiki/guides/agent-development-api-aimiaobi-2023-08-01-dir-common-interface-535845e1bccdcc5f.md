# agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f

本文档介绍了百炼平台妙笔（AiMiaoBi）Agent 开发中的通用异步任务管理接口。该模块提供了一套完整的生命周期管理能力，包括任务的提交、查询、列表检索及取消操作，适用于处理耗时较长的文档上传、内容生成等后台作业场景。开发者可通过这些接口实现异步流程的监控与控制，确保业务逻辑的非阻塞执行。

## 核心功能与接口概览

异步任务管理主要包含以下四个核心 API，分别对应任务生命周期的不同阶段：

| 接口名称 | 功能描述 | RAM 权限 Action |
| :--- | :--- | :--- |
| **SubmitAsyncTask** | 提交系统预定义的异步任务 | `aimiaobi:SubmitAsyncTask` |
| **QueryAsyncTask** | 查询单个已提交任务的详细执行状态和结果 | `aimiaobi:QueryAsyncTask` |
| **ListAsyncTasks** | 获取符合筛选条件的异步任务列表 | `aimiaobi:ListAsyncTasks` |
| **CancelAsyncTask** | 取消尚未执行完成的异步任务 | `aimiaobi:CancelAsyncTask` |

> **注意**：所有接口均需传入 `AgentKey` 作为业务空间唯一标识。关于如何获取 AgentKey，请参考 [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) 中的链接指引。

## 关键参数说明

### 1. SubmitAsyncTask (提交任务)

提交任务是启动异步流程的第一步。以下是关键请求参数：

*   **AgentKey** (String, 必填): 业务空间 ID。
*   **TaskCode** (String, 必填): 任务类型定义代码，例如 `MaterialDocumentUpload`。具体支持的 TaskCode 需查阅对应的任务定义表。
*   **TaskParam** (String, 选填): JSON 格式的任务输入参数。例如文件上传时包含 `fileUrl`, `fileName` 等字段。
*   **TaskExecuteTime** (String, 选填): 指定任务执行时间，格式为 `YYYY-MM-DD HH:mm:ss`。若不填则默认立即执行。
*   **TaskName** (String, 选填): 自定义任务名称，便于后续识别。

返回数据中最重要的字段是 **TaskId**，它是后续查询或取消任务的唯一凭证。

### 2. QueryAsyncTask & ListAsyncTasks (查询任务)

这两个接口用于监控任务进度。

*   **QueryAsyncTask**: 通过 `TaskId` 精确查询单个任务。返回信息包含详细的执行状态 (`TaskStatus`)、中间结果 (`TaskIntermediateResult`)、最终结果 (`TaskResult`) 以及错误信息 (`TaskErrorMessage`)。
*   **ListAsyncTasks**: 支持多维度筛选，如按 `TaskCode`、`TaskStatus`、创建时间范围 (`CreateTimeStart`/`CreateTimeEnd`) 进行分页查询。适用于批量监控场景。

**任务状态码 (TaskStatus) 含义：**
*   `0`: 待执行
*   `1`: 执行中
*   `2`: 执行成功
*   `3`: 暂停
*   `4`: 执行失败 - 可重试
*   `5`: 执行失败 - 不可重试
*   `6`: 任务取消

### 3. CancelAsyncTask (取消任务)

用于终止正在排队或执行中的任务。

*   **AgentKey** (String, 必填): 业务空间 ID。
*   **TaskId** (String, 选填): 要取消的任务 ID。若未填写，系统将尝试取消当前上下文关联的任务（通常建议显式传入 TaskId 以确保准确性）。

> **注意**：在 [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) 文档中，`TaskId` 被标记为非必填，且描述提到“TaskId 默认无需填写，系统将自动生成”。这与常规 RESTful 设计直觉相悖，实际开发中请务必传入具体的 `TaskId` 以明确取消目标，避免误操作。

## 使用方式与最佳实践

### 典型工作流

1.  **提交任务**：调用 `SubmitAsyncTask`，传入 `TaskCode` 和必要的 `TaskParam`。保存返回的 `TaskId`。
2.  **轮询状态**：定期调用 `QueryAsyncTask` 检查 `TaskStatus`。
    *   若状态为 `1` (执行中)，继续等待。
    *   若状态为 `2` (成功)，读取 `TaskResult` 获取业务数据。
    *   若状态为 `4` (失败可重试)，可根据策略重新提交或等待系统自动重试。
    *   若状态为 `5` (失败不可重试)，记录 `TaskErrorMessage` 并通知用户。
3.  **异常处理**：若任务长时间处于 `1` 状态或不再需要，调用 `CancelAsyncTask` 释放资源。

### 调试建议

阿里云 OpenAPI Explorer 提供了在线调试功能，可直接运行上述接口并生成 SDK 代码示例。建议在集成前先在 Explorer 中验证参数格式和返回值结构。

## 限制与注意事项

1.  **权限控制**：调用这些接口需要具备相应的 RAM 权限。请确保子账号或角色已授予 `aimiaobi:SubmitAsyncTask`、`aimiaobi:QueryAsyncTask` 等 Action 的权限。
2.  **数据一致性**：`TaskIntermediateResult` 字段可用于断点续传或多步骤任务的状态保存。在从暂停状态恢复任务时，务必读取此字段以还原上下文。
3.  **错误码参考**：所有接口的详细错误码定义请参见阿里云错误中心。常见错误可能涉及参数格式非法、AgentKey 无效或任务不存在。
4.  **版本兼容性**：本文档基于 `2023-08-01` 版本的 API。若使用旧版 SDK，请确认是否支持最新的 `TaskStatus` 枚举值（如 `6-任务取消`）。

> **注意**：[ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) 文档中同时列出了 `TaskStatus` (integer) 和 `TaskStatusList` (array) 两个参数。在实际调用时，若需查询多种状态，建议使用 `TaskStatusList`；若仅查询单一状态，使用 `TaskStatus` 更为简洁。两者同时存在时，请以数组参数为准或遵循服务端的具体合并逻辑（通常数组优先或取交集，建议测试验证）。

## 来源文档

- [通用接口-异步任务管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-asy-51a582435244a145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-asynchronous-task-management)
- [SubmitAsyncTask - 提交异步任务](../../raw/_short/api-aimiaobi-2023-08-01-submitasynctask-07564d84da416279.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitasynctask)
- [CancelAsyncTask - 取消异步任务](../../raw/_short/api-aimiaobi-2023-08-01-cancelasynctask-cff6e72978ed6068.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-cancelasynctask)
- [QueryAsyncTask - 查询异步任务明细](../../raw/_short/api-aimiaobi-2023-08-01-queryasynctask-882ed78b81e346f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-queryasynctask)
- [ListAsyncTasks - 获取异步任务列表](../../raw/_short/api-aimiaobi-2023-08-01-listasynctasks-76b88ff5435ad197.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listasynctasks)



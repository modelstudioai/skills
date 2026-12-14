# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是百炼平台提供的一项异步任务能力，旨在通过多智能体协作完成复杂的研究、分析及长文本生成任务。开发者可通过 API 提交包含问题、指令及附件的任务，系统将在后台调度数据收集、分析及报告生成等子任务，并支持实时查询执行状态与获取最终结果。

## 核心功能与模型架构

深度写作并非单一模型调用，而是一个由多个专用智能体（Agent）编排而成的工作流。根据 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) 的定义，该流程主要包含以下关键组件：

*   **DataCollectorAgent**：负责数据收集，可配置是否开启检索（`EnableSearch`）。
*   **DataAnalystAgent**：负责对收集到的数据进行深度分析。
*   **ReporterAgent**：负责整合分析结果生成最终报告，可配置是否开启引用（`EnableCitation`）。

这种架构允许用户通过 `AgentOrchestration` 参数对特定环节进行微调，例如强制开启联网搜索以获取最新信息，或在报告中保留数据来源引用。

## 关键 API 接口说明

深度写作的生命周期管理涉及四个核心接口，分别对应任务的创建、监控、结果获取和取消。

### 1. 提交任务 (SubmitDeepWriteTask)
这是启动深度写作流程的入口。除了必填的 `Input`（用户问题）外，开发者可以通过 `Instructions` 字段提供具体的分析维度或格式要求。若需基于本地文档进行分析，可通过 `Files` 数组传入 OSS 地址。
> **注意**：在 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) 中，`WorkspaceId` 被标记为非必填，但在实际生产环境中，为了确保资源隔离和权限控制，建议始终显式指定业务空间 ID。

### 2. 查询任务状态 (GetDeepWriteTask)
用于轮询任务的当前进度。返回的状态枚举值包括 `queued`（排队中）、`in_progress`（运行中）、`completed`（已完成）、`failed`（失败）和 `cancelled`（已取消）。此接口轻量且快速，适合前端展示进度条使用。参考 [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md)。

### 3. 获取任务结果 (GetDeepWriteTaskResult)
当任务状态变为 `completed` 后，调用此接口获取产出物。成功时，系统将返回一个包含所有生成文件（如 Markdown 报告、中间数据等）的 ZIP 压缩包下载链接（`ArtifactUrl`）。如果任务尚未完成，该接口会返回当前的执行状态而非错误，便于开发者统一处理逻辑。详见 [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md)。

### 4. 实时事件流 (RunDeepWriting)
对于需要展示详细推理过程或中间步骤的场景，可使用 SSE（Server-Sent Events）协议实时接收事件。通过 `Cursor` 参数实现断点续传，确保不丢失任何事件。事件类型涵盖子任务创建、中间输出完成及最终任务完成等。具体结构参见 [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md)。

## 使用方式与最佳实践

1.  **异步处理模式**：由于深度写作耗时较长，严禁同步等待结果。标准流程为：`SubmitDeepWriteTask` -> 轮询 `GetDeepWriteTask` 或监听 `RunDeepWriting` -> 状态完成后调用 `GetDeepWriteTaskResult`。
2.  **附件上传规范**：`Files` 参数中的 `FileKey` 必须是有效的 OSS 地址。建议在提交前将本地文件上传至阿里云 OSS，并确保百炼服务账号具有读取权限。
3.  **权限配置**：所有接口均需在 RAM 策略中授予对应的 Action 权限（如 `aimiaobi:SubmitDeepWriteTask`）。若遇到 403 错误，请优先检查 `WorkspaceId` 是否正确以及 RAM 用户是否具备相应权限。

## 限制与注意事项

*   **超时与重试**：深度写作任务可能因网络波动或资源竞争导致 `failed`。建议在应用层实现指数退避重试机制，但需注意避免重复提交相同任务造成资源浪费。
*   **结果有效期**：`GetDeepWriteTaskResult` 返回的 `ArtifactUrl` 通常带有过期时间（Expire），请在获取链接后尽快下载，避免链接失效。
*   **内容安全**：生成的报告内容虽经过模型过滤，但仍建议开发者在展示给用户前进行二次合规审查，特别是涉及敏感话题的深度分析场景。

## 来源文档

- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)



# agent development api aimiaobi 2023 08 01 dir deep writing

深度写作（Deep Writing）是百炼平台提供的一项异步任务能力，旨在通过多智能体协作完成复杂的研究、分析及长文本生成任务。该功能支持用户提交包含问题、指令及附件的任务请求，系统将在后台调度数据收集、分析及报告生成等子任务，最终产出结构化的研究报告或分析结果。开发者可通过 API 实现任务的提交、状态查询、结果获取及实时事件流监听。

## 核心工作流与 API 概览

深度写作采用异步处理模式，主要涉及以下五个核心接口，构成了完整的任务生命周期管理：

| API 名称 | 功能描述 | 调用时机 |
| :--- | :--- | :--- |
| **SubmitDeepWriteTask** | 提交深度写作任务 | 任务发起时 |
| **GetDeepWriteTask** | 查询任务运行状态 | 轮询检查进度时 |
| **RunDeepWriting** | 获取 SSE 实时事件流 | 需要实时监控中间过程时 |
| **GetDeepWriteTaskResult** | 获取最终结果下载链接 | 任务状态为 `completed` 后 |
| **CancelDeepWriteTask** | 取消正在执行的任务 | 需要中断任务时 |

详细接口列表可参考 [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md)。

## 关键参数说明

### 1. 任务提交 (SubmitDeepWriteTask)

提交任务时，除了基础的 `Input`（用户问题）外，还需配置智能体编排策略以优化输出质量。

*   **WorkspaceId**: 业务空间 ID，用于隔离不同应用的数据。
*   **Input**: 必填，用户的核心研究主题或问题。
*   **Instructions**: 可选，对 AI 的具体指令，如“请从品牌、新车发布、能源三个维度进行分析”。
*   **Files**: 可选，附件列表。需传入 OSS 地址 (`FileKey`)、文件名及描述。
*   **AgentOrchestration**: 智能体选配对象，允许自定义参与任务的子智能体：
    *   `DataCollectorAgent`: 负责信息检索与收集。
    *   `DataAnalystAgent`: 负责数据处理与分析。
    *   `ReporterAgent`: 负责最终报告的撰写。
    *   `EnableSearch`: 是否开启联网检索。
    *   `EnableCitation`: 是否在报告中开启引用标注。

具体参数定义详见 [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md)。

### 2. 实时事件流 (RunDeepWriting)

若需在前端展示任务执行的中间过程（如子任务创建、步骤完成），应使用 `RunDeepWriting` 接口。该接口基于 SSE (Server-Sent Events) 协议返回事件流。

*   **Cursor**: 游标，用于断点续传或增量获取事件。
*   **Event 类型**:
    *   `response.created`: 任务已创建。
    *   `response.sub_task.created`: 子任务已创建。
    *   `response.output_item.done`: 中间结果输出完成。
    *   `response.completed`: 任务整体完成。
*   **Payload 内容**: 包含具体的 `Item` 信息，如函数调用参数 (`Arguments`)、消息内容 (`Content`) 以及执行该步骤的 Agent 名称。

更多细节请参考 [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md)。

## 使用方式建议

1.  **标准异步流程**：
    *   调用 `SubmitDeepWriteTask` 获取 `TaskId`。
    *   定期调用 `GetDeepWriteTask` 检查 `Status`。当状态变为 `completed` 时，停止轮询。
    *   调用 `GetDeepWriteTaskResult` 获取 `ArtifactUrl`，该 URL 指向包含最终报告压缩包（ZIP）的下载地址。

2.  **增强体验流程**：
    *   在提交任务后，立即建立 `RunDeepWriting` 的 SSE 连接。
    *   监听 `response.output_item.done` 事件，解析 `Payload` 中的 `Item` 内容，实时更新前端 UI（如显示“正在收集数据...”、“正在分析...”）。
    *   收到 `response.completed` 事件后，再调用 `GetDeepWriteTaskResult` 获取最终文件。

> **注意**：`GetDeepWriteTaskResult` 返回的 `ArtifactUrl` 通常具有时效性（OSS 签名 URL），建议在获取后立即触发下载或转存至自有存储，避免链接过期导致无法访问。

## 限制与注意事项

*   **权限控制**：所有接口均需在 RAM 策略中授予对应的 Action 权限（如 `aimiaobi:SubmitDeepWriteTask`）。若遇到 `403 NoPermission` 错误，请优先检查 `WorkspaceId` 是否正确以及当前账号是否具有该空间的访问权限。
*   **任务状态枚举**：
    *   `queued`: 排队中
    *   `in_progress`: 运行中
    *   `completed`: 已完成
    *   `failed`: 失败
    *   `cancelled`: 已取消
*   **附件格式**：目前文档示例中主要提及 `.txt` 等文本格式，实际支持的附件类型可能受限于底层解析引擎，建议上传前确认文件格式兼容性。
*   **超时处理**：深度写作任务耗时较长，客户端设置 HTTP 请求超时时，对于 `GetDeepWriteTask` 和 `GetDeepWriteTaskResult` 等非流式接口，建议设置合理的重试机制；对于 `RunDeepWriting` SSE 连接，需处理网络断开后的重连逻辑（利用 `Cursor` 恢复）。

## 来源文档

- [深度写作](../../raw/_short/api-aimiaobi-2023-08-01-dir-deep-writing-ac090339e7ed664f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-deep-writing)
- [SubmitDeepWriteTask - 提交深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdeepwritetask-eef9df189279c77b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdeepwritetask)
- [GetDeepWriteTask - 查询深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetask-2445f319d2d961c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetask)
- [GetDeepWriteTaskResult - 查询深度写作任务的结果](../../raw/_short/api-aimiaobi-2023-08-01-getdeepwritetaskresult-a48c5d1c3eb0da71.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdeepwritetaskresult)
- [CancelDeepWriteTask - 取消深度写作任务](../../raw/_short/api-aimiaobi-2023-08-01-canceldeepwritetask-6fbb6df1c9f568b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-canceldeepwritetask)
- [RunDeepWriting - 查询深度写作事件](../../raw/_short/api-aimiaobi-2023-08-01-rundeepwriting-5745e4d86a24743c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundeepwriting)



# agent development api quanmiaolightapp 2024 08 01 dir composition correction

百炼平台全妙轻应用系列提供了作文批改相关的 API，支持单篇实时批改、图片 OCR 解析以及批量异步任务处理。开发者可通过这些接口实现从题目识别、内容提取到多维度评分及评语生成的完整自动化流程，适用于教育类 Agent 开发场景。

### 核心功能与模型支持

该模块主要包含四个核心接口，分别对应不同的业务需求：

1.  **RunEssayCorrection**：用于单篇作文的同步批改。支持传入年级、学科、总分等上下文信息，返回详细的审阅结果、得分及推理过程。
2.  **RunOcrParse**：用于将作文图片转换为文本。支持通过 URL 或 FileKey 输入图片，调用 OCR 模型提取文字内容，为后续批改提供数据基础。
3.  **SubmitEssayCorrectionTask**：用于提交批量作文批改任务。适合处理大量学生作业的场景，采用异步模式，返回任务 ID。
4.  **GetEssayCorrectionTask**：用于查询批量任务的执行状态和最终结果。需配合 `SubmitEssayCorrectionTask` 使用，轮询获取批改详情。

在模型选择上，系统默认使用“作文批改模型 1”（`qwen-correction-v1`），同时也支持轻量级模型（`qwen-correction-v1-lite`）以降低延迟和成本。若需自定义评分标准，可使用“自定义批改模型”（`qwen-custom-correction-v1`）。具体模型列表及参数定义详见 [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md)。

### 关键参数说明

#### 通用路径参数
所有接口均需指定 `workspaceId`（业务空间 ID），格式通常为 `llm-xxxxxxxx`。这是鉴权和资源隔离的关键标识。

#### 批改请求参数 (RunEssayCorrection / SubmitEssayCorrectionTask)
*   **grade** (string): 年级，如“初中一年级”。在批量任务中，子任务可单独指定，优先于公共值。
*   **subject** (string): 学科，目前明确支持的可选值包括“语文”、“英语应用文”、“英语读后续写”。
*   **question** (string): 作文题目。
*   **answer** (string): 学生的作答内容。
*   **modelId** (string): 指定使用的模型 ID。
*   **dimensions** (array<object>): **仅当 `modelId` 为 `qwen-custom-correction-v1` 时生效**。允许开发者定义自定义评分维度，每个维度包含 `name`（名称）、`rubric`（细则描述）和 `maxScore`（满分）。这为个性化教学评估提供了灵活性。

#### OCR 解析参数 (RunOcrParse)
*   **url** / **fileKey**: 二选一，指定待解析的图片地址或 OSS Key。
*   **modelId**: 默认可能指向视觉理解模型，文档示例中提及 `qwen3.7-plus`，建议根据实际控制台配置确认当前可用的 OCR 模型版本。

### 使用方式与流程

#### 场景一：单篇实时批改
直接调用 `POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection`。请求体中包含题目和答案，响应将立即返回 `payload.output.text`（审阅结果）、`score`（得分）以及 `reasoningContent`（AI 思考过程）。此方式适合交互式聊天机器人中的即时反馈。

#### 场景二：图片转文字后批改
首先调用 `POST /{workspaceId}/quanmiao/lightapp/runOcrParse` 获取纯文本内容。参考 [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md)，注意检查返回的 `text` 字段是否准确。随后将提取的文本作为 `answer` 参数，调用 `RunEssayCorrection` 进行批改。

#### 场景三：批量异步处理
1.  构建任务数组，调用 `POST /{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask`。每个子任务需包含唯一的 `customId` 以便追踪。
2.  保存返回的 `taskId`。
3.  定期调用 `GET /{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask?taskId=xxx` 查询状态。
4.  当 `data.status` 变为 `SUCCESSED` 时，遍历 `data.results` 获取每篇作文的评分和评语。详细的状态枚举值和错误处理逻辑见 [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md)。

### 限制与注意事项

> **注意**：关于 `workspaceId` 的必填性存在文档不一致情况。在 `RunEssayCorrection` 和 `SubmitEssayCorrectionTask` 中，`workspaceId` 被标记为**必填**；而在 `GetEssayCorrectionTask` 的路径参数表中，`workspaceId` 被标记为**非必填**。在实际开发中，建议始终显式传递 `workspaceId` 以确保权限校验通过，避免依赖隐式上下文导致的不确定性。

*   **自定义维度限制**：`dimensions` 参数仅在选用 `qwen-custom-correction-v1` 模型时有效。若使用默认模型，传入该参数将被忽略或报错。
*   **学科范围**：虽然 `subject` 参数看似自由文本，但后端逻辑可能对特定学科（如语文、英语）有优化的提示词工程。对于其他学科，批改效果可能不如预设学科稳定。
*   **错误处理**：批量任务中，单个子任务失败（如触发限流 `RateLimit`）不会导致整个批次失败，需在 `results` 数组中逐个检查 `errorCode` 和 `errorMessage`。
*   **Token 消耗**：所有接口均返回 `usage` 对象，包含输入输出 Token 数。批量任务会汇总 `totalUsage`，开发者应据此监控成本。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)



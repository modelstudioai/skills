# agent development api quanmiaolightapp 2024 08 01 dir composition correction

百炼平台全妙轻应用系列提供了作文批改相关的 API，支持单篇实时批改、批量异步任务提交以及图片 OCR 解析。开发者可通过这些接口实现从文本输入到结构化评分结果的全流程自动化处理，适用于教育类 Agent 开发场景。

## 核心功能与模型支持

该模块主要包含三个核心能力：实时作文批改、批量任务处理和图片内容提取。

### 支持的批改模型
在调用批改接口时，可通过 `modelId` 参数指定不同的模型策略。根据 [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) 文档，目前支持以下模型：

*   **qwen-correction-v1**：默认的作文批改模型，提供标准评分维度。
*   **qwen-correction-v1-lite**：轻量级模型，适用于对延迟敏感或成本敏感的场景。
*   **qwen-custom-correction-v1**：自定义批改模型，支持用户定义评分维度和细则（需配合 `dimensions` 参数使用）。

> **注意**：[SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) 中列出的模型 ID 与 RunEssayCorrection 保持一致，但需注意不同接口的参数结构差异。

### 图片 OCR 解析
若作文以图片形式存在，需先调用 `RunOcrParse` 接口将图片转换为文本。该接口支持通过 `url` 或 `fileKey` 传入图片资源，并返回识别后的纯文本内容，供后续批改接口使用。参考 [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md)。

## 关键参数说明

### 通用路径参数
所有接口均需传入 `workspaceId`（业务空间 ID），格式通常为 `llm-xxxxxxxx`。请确保当前 RAM 用户拥有对应空间的访问权限。

### 批改请求参数 (RunEssayCorrection / SubmitEssayCorrectionTask)
| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| grade | string | 否 | 年级，如 "初中一年级"、"高中二年级"。 |
| subject | string | 否 | 学科，如 "语文"、"英语应用文"。 |
| totalScore | integer | 否 | 作文总分，用于归一化评分。 |
| question | string | 否 | 作文题目。 |
| answer | string | 否 | 学生作答内容。 |
| modelId | string | 否 | 指定使用的模型 ID，默认为 `qwen-correction-v1`。 |
| dimensions | array | 否 | 自定义评分维度列表。**仅当 `modelId` 为 `qwen-custom-correction-v1` 时生效**。每个维度包含 `name`、`rubric`（细则）和 `maxScore`。 |

### 批量任务特有参数 (SubmitEssayCorrectionTask)
*   **tasks**: 数组对象，包含多个子任务。每个子任务可独立设置 `grade`、`subject` 等字段。
*   **customId**: 用户自定义的任务标识符，用于在查询结果中匹配对应的输入数据，要求唯一。

## 使用方式

### 1. 实时单篇批改
直接调用 `POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection`。
*   **适用场景**：交互式对话、即时反馈。
*   **响应结构**：返回 `payload.output`，包含 `text`（审阅结果）、`score`（得分）、`dimensionResults`（维度详情）及 `usage`（Token 消耗）。

### 2. 批量异步批改
分为两步操作：
1.  **提交任务**：调用 `POST /{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask`，传入 `tasks` 数组。接口立即返回 `taskId`。
2.  **获取结果**：轮询调用 `GET /{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask?taskId=xxx`。
    *   检查 `data.status` 字段，状态包括 `PENDING`、`RUNNING`、`SUCCESSED`、`FAILED`。
    *   当状态为 `SUCCESSED` 时，从 `data.results` 数组中提取各子任务的评分结果。

### 3. 图片转文本预处理
调用 `POST /{workspaceId}/quanmiao/lightapp/runOcrParse`，传入图片 URL 或 OSS Key。获取返回的 `output.text` 后，将其作为 `answer` 参数传入上述批改接口。

## 限制与注意事项

1.  **权限配置**：调用前需在 RAM 控制台授予相应的 Action 权限，如 `quanmiaolightapp:RunEssayCorrection`、`quanmiaolightapp:SubmitEssayCorrectionTask` 等。若遇到 `AccessForbidden` 错误，请检查 workspaceId 赋值及权限策略。
2.  **自定义维度约束**：使用 `qwen-custom-correction-v1` 模型时，必须提供合法的 `dimensions` 数组，否则可能导致评分异常或报错。
3.  **异步任务时效性**：批量任务提交后并非立即完成，建议采用指数退避策略轮询 `GetEssayCorrectionTask`，避免高频请求触发限流。
4.  **OCR 准确性依赖**：`RunOcrParse` 的效果受图片清晰度影响较大，建议在业务层增加人工复核机制或图像预处理步骤。
5.  **参数一致性**：在批量提交时，顶层公共参数（如 `grade`）优先级低于子任务中的同名参数。若子任务未指定，则继承顶层值。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)



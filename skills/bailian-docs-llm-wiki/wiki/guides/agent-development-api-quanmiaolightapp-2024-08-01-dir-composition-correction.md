# agent development api quanmiaolightapp 2024 08 01 dir composition correction

作文批改是全妙轻应用（QuanMiaoLightApp）API 2024-08-01 版本下的一个功能目录，提供从图片 OCR 识别到作文自动评分的完整链路。该目录包含四个接口：同步批改、图片 OCR 解析、异步批量任务提交与结果查询，支持语文及英语作文的多维度评分。开发者可根据场景选择同步单篇批改或异步批量批改模式。

## 接口总览

根据 [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) 目录文档，本模块包含以下四个 API：

| 接口 | 方法 | 路径 | 用途 |
|------|------|------|------|
| RunEssayCorrection | POST | `/{workspaceId}/quanmiao/lightapp/runEssayCorrection` | 同步单篇作文批改 |
| RunOcrParse | POST | `/{workspaceId}/quanmiao/lightapp/runOcrParse` | 图片 OCR 文字提取 |
| SubmitEssayCorrectionTask | POST | `/{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask` | 提交异步批量批改任务 |
| GetEssayCorrectionTask | GET | `/{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask` | 查询异步批改结果 |

所有接口的路径参数 `workspaceId` 为百炼业务空间 ID（格式如 `llm-xxxxxxxx`）。

## 支持的模型

批改接口（RunEssayCorrection 和 SubmitEssayCorrectionTask）共用以下模型列表：

| ModelId | 名称 | 说明 |
|---------|------|------|
| `qwen-correction-v1` | 作文批改模型 1 | **默认模型**，通用作文批改 |
| `qwen-correction-v1-lite` | 作文批改轻量模型 | 轻量版，适合低延迟场景 |
| `qwen-custom-correction-v1` | 自定义批改模型 | 支持自定义评分维度（`dimensions` 参数仅此模型可用） |

OCR 接口 RunOcrParse 使用独立的 `modelId` 参数，示例值为 `qwen3.7-plus`。

## 关键参数说明

### 批改请求参数

以下参数适用于 [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) 和 [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md)：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `grade` | string | 否 | 年级。可选值：初中一/二/三年级、高中一/二/三年级 |
| `subject` | string | 否 | 科目。可选值：`语文`、`英语应用文`、`英语读后续写` |
| `totalScore` | integer | 否 | 作文满分分值，如 60 |
| `question` | string | 否 | 作文题目 |
| `answer` | string | 否 | 学生作答内容 |
| `otherReviewPoints` | string | 否 | 额外评审要点 |
| `modelId` | string | 否 | 模型 ID，默认 `qwen-correction-v1` |
| `dimensions` | array\<object\> | 否 | 自定义评分维度，仅 `qwen-custom-correction-v1` 支持 |

**自定义维度结构（`dimensions` 数组元素）：**

```json
{
  "name": "内容完整度",
  "rubric": "文章内容是否完整，是否涵盖了题目的核心要求",
  "maxScore": 30
}
```

### OCR 请求参数

[RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) 接受以下参数：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `url` | string | 否 | 图片 URL，与 `fileKey` 二选一 |
| `fileKey` | string | 否 | OSS 文件路径，与 `url` 二选一 |
| `modelId` | string | 否 | OCR 模型 ID |

返回的 `payload.output.text` 即为识别出的文本，可直接作为批改接口的 `answer` 输入。

## 使用方式

### 模式一：同步单篇批改

直接调用 `RunEssayCorrection`，请求体传入题目和作答内容，同步返回批改结果。响应结构包含：

- `payload.output.text` — 审阅文本
- `payload.output.reasoningContent` — 推理思考过程
- `payload.output.score` — 总分
- `payload.output.dimensionResults` — 各维度得分（自定义维度模式）
- `payload.output.overallComment` — 总评
- `payload.usage` — token 消耗统计

### 模式二：异步批量批改

适用于多篇作文同时批改的场景，分两步完成：

**第一步：提交任务**

调用 `SubmitEssayCorrectionTask`，通过 `tasks` 数组传入多篇作文。每个子任务可设置独立的 `grade`、`subject` 等参数，也可在请求顶层设置公共值（子任务中的同名字段优先级更高）。每个子任务可通过 `customId` 设置唯一标识，便于结果关联。

```json
{
  "grade": "高中二年级",
  "subject": "语文",
  "totalScore": 60,
  "modelId": "qwen-correction-v1",
  "tasks": [
    {
      "question": "请以我的梦想为主题写一篇作文",
      "answer": "我的梦想是成为一名科学家...",
      "customId": "task-001"
    },
    {
      "question": "请以我的梦想为主题写一篇作文",
      "answer": "每个人都有自己的梦想...",
      "customId": "task-002"
    }
  ]
}
```

返回 `data.taskId` 用于后续查询。

**第二步：轮询结果**

调用 `GetEssayCorrectionTask`，传入 `taskId` 查询任务状态。任务状态枚举：

| status | 含义 |
|--------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `FAILED` | 失败 |
| `CANCELED` | 已取消 |

任务完成后，`data.results` 数组中每个元素对应一篇作文的批改结果，通过 `customId` 与提交时的任务关联。每个结果包含 `result`（评阅文本）、`score`（得分）、`dimensionResults`（维度评分）、`overallComment`（总评）及独立的 `usage` 统计。`data.totalUsage` 汇总所有任务的 token 消耗。

### 典型流程：拍照批改

1. 调用 `RunOcrParse` 将手写作文照片转为文本
2. 将 OCR 输出文本作为 `answer`，调用 `RunEssayCorrection` 或 `SubmitEssayCorrectionTask` 进行批改
3. 若使用异步模式，轮询 `GetEssayCorrectionTask` 获取结果

## 权限配置

所有接口均需在 RAM 权限策略中授权对应的 Action：

| 接口 | Action | 访问级别 |
|------|--------|----------|
| RunEssayCorrection | `quanmiaolightapp:RunEssayCorrection` | create |
| RunOcrParse | `quanmiaolightapp:RunOcrParse` | create |
| SubmitEssayCorrectionTask | `quanmiaolightapp:SubmitEssayCorrectionTask` | create |
| GetEssayCorrectionTask | `quanmiaolightapp:GetEssayCorrectionTask` | get |

资源类型均为全部资源（`*`），不支持资源级授权。

## 限制和注意事项

- **自定义维度限制**：`dimensions` 参数仅在 `modelId` 为 `qwen-custom-correction-v1` 时生效，其他模型会忽略该参数。
- **OCR 输入互斥**：`url` 和 `fileKey` 二选一，不可同时传入。
- **批量任务 customId 唯一性**：`SubmitEssayCorrectionTask` 中每个子任务的 `customId` 不能重复，用于结果关联。
- **公共参数优先级**：批量模式下，子任务级别的 `grade`、`subject`、`totalScore`、`question`、`otherReviewPoints` 优先于顶层公共值。
- **错误处理**：异步结果中单个子任务可能独立失败（如 `errorCode: RateLimit` 表示触发模型限流），需逐条检查 `results` 中的 `errorMessage` 和 `errorCode`。
- **通用错误码**：HTTP 403 / `NoPermission` 通常由 `workspaceId` 赋值错误导致，请确认业务空间 ID 正确且已授权。

> **注意**：`GetEssayCorrectionTask` 接口文档中 `workspaceId` 标记为非必填，而其他三个接口均为必填。实际调用时建议始终传入 `workspaceId`，以避免权限校验失败。此外，该接口返回示例中 `success` 字段值为 `false` 但 `code` 为 `successful`，属于文档示例不一致，开发时应以 `data.status` 判断任务实际状态。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)



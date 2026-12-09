# agent development api quanmiaolightapp 2024 08 01 dir composition correction

作文批改是全妙轻应用（QuanMiaoLightApp）API 2024-08-01 版本下的一个功能目录，提供从图片 OCR 识别到作文自动评分的完整链路。该目录包含 4 个接口：单篇同步批改、图片 OCR 解析、批量异步任务提交与结果查询，支持语文及英语作文的多维度评分。开发者可根据场景选择同步调用或异步批量模式。

## 接口总览

| 接口 | 方法 | 路径 | 用途 |
|------|------|------|------|
| RunEssayCorrection | POST | `/{workspaceId}/quanmiao/lightapp/runEssayCorrection` | 单篇作文同步批改 |
| RunOcrParse | POST | `/{workspaceId}/quanmiao/lightapp/runOcrParse` | 作文图片 OCR 文字提取 |
| SubmitEssayCorrectionTask | POST | `/{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask` | 批量提交异步批改任务 |
| GetEssayCorrectionTask | GET | `/{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask` | 查询异步批改任务结果 |

所有接口的路径参数 `workspaceId` 为百炼业务空间 ID（格式如 `llm-xxxxxxxx`）。RAM 授权 Action 前缀统一为 `quanmiaolightapp:`。

详见 [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) 目录页。

## 支持的模型

| ModelId | 名称 | 说明 |
|---------|------|------|
| `qwen-correction-v1` | 作文批改模型 1 | 默认模型，适用于标准批改场景 |
| `qwen-correction-v1-lite` | 作文批改轻量模型 | 轻量版，适合对延迟敏感的场景 |
| `qwen-custom-correction-v1` | 自定义批改模型 | 支持自定义评分维度（`dimensions` 参数仅此模型生效） |

OCR 接口 `RunOcrParse` 使用独立的 `modelId`（示例值 `qwen3.7-plus`），与批改模型不同。

## 关键参数

### 批改请求参数（RunEssayCorrection / SubmitEssayCorrectionTask 共用）

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `grade` | string | 否 | 年级。可选值：初中一/二/三年级、高中一/二/三年级 |
| `subject` | string | 否 | 科目。可选值：`语文`、`英语应用文`、`英语读后续写` |
| `totalScore` | integer | 否 | 满分分值，如 60 |
| `question` | string | 否 | 作文题目（文档标注"不能为空"，但字段标记为非必填） |
| `answer` | string | 否 | 学生作答内容 |
| `otherReviewPoints` | string | 否 | 额外评审要点 |
| `modelId` | string | 否 | 模型 ID，默认 `qwen-correction-v1` |
| `dimensions` | array\<object\> | 否 | 自定义评分维度，仅 `qwen-custom-correction-v1` 支持 |

> **注意**：[RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) 中 `question` 字段描述为"题目不能为空"，但必填标记为"否"。实际调用时建议始终传入 `question`，否则可能返回错误。

### 自定义评分维度（dimensions）

每个维度对象包含：

```json
{
  "name": "内容完整度",
  "rubric": "文章内容是否完整，是否涵盖了题目的核心要求",
  "maxScore": 30
}
```

各维度的 `maxScore` 之和应等于 `totalScore`。返回结果中会包含 `dimensionResults` 数组，给出每个维度的得分和分析。

### OCR 请求参数（RunOcrParse）

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `url` | string | 否 | 图片 URL，与 `fileKey` 二选一 |
| `fileKey` | string | 否 | OSS 文件路径，与 `url` 二选一 |
| `modelId` | string | 否 | OCR 模型 ID |

详见 [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md)。

## 使用方式

### 模式一：单篇同步批改

适用于实时交互场景，直接调用 `RunEssayCorrection`，请求体传入作文信息，响应中立即返回批改结果。

**请求示例：**

```http
POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection HTTP/1.1

{
  "grade": "高中二年级",
  "subject": "语文",
  "totalScore": 60,
  "question": "请以我的梦想为主题写一篇作文",
  "answer": "我的梦想是成为一名科学家...",
  "modelId": "qwen-correction-v1"
}
```

**响应结构：**

```json
{
  "header": {
    "event": "task-finished",
    "sessionId": "xxxx",
    "taskId": "xxxx"
  },
  "payload": {
    "output": {
      "text": "审阅结果",
      "reasoningContent": "首先分析文章结构...",
      "score": 50,
      "overallComment": "整体表现良好..."
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  },
  "requestId": "..."
}
```

响应中 `reasoningContent` 字段包含模型的推理思考过程，可用于调试或展示批改逻辑。

### 模式二：批量异步批改

适用于批量处理场景（如整班作文批改），分两步完成：

**第一步：提交任务** — 调用 [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md)，通过 `tasks` 数组传入多篇作文。支持公共参数（顶层 `grade`/`subject`/`totalScore`/`question`）与子任务级参数，子任务级优先。每篇作文可通过 `customId` 设置唯一标识以便结果对应。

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
      "customId": "student-001"
    },
    {
      "question": "请以我的梦想为主题写一篇作文",
      "answer": "每个人都有自己的梦想...",
      "customId": "student-002"
    }
  ]
}
```

返回 `data.taskId` 用于后续查询。

**第二步：轮询结果** — 调用 [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md)，传入 `taskId` 查询进度和结果。

任务状态流转：`PENDING` → `RUNNING` → `SUCCESSED` / `FAILED` / `CANCELED`

结果中每篇作文通过 `customId` 对应，包含 `result`（评阅文本）、`score`（得分）、`dimensionResults`（维度评分）和 `overallComment`（总评）。`totalUsage` 汇总所有任务的 token 消耗。

### 典型流程：图片作文批改

1. 调用 `RunOcrParse` 将手写作文图片转为文本
2. 将 OCR 输出的 `text` 作为 `answer` 传入 `RunEssayCorrection` 或 `SubmitEssayCorrectionTask`
3. 获取批改结果

## 限制和注意事项

- **权限**：所有接口需要 RAM 授权对应的 Action（如 `quanmiaolightapp:RunEssayCorrection`）。`workspaceId` 错误会返回 HTTP 403 `NoPermission`。
- **自定义维度限制**：`dimensions` 参数仅在 `modelId` 为 `qwen-custom-correction-v1` 时生效，其他模型会忽略该参数。
- **批量任务 customId 唯一性**：`SubmitEssayCorrectionTask` 中每个子任务的 `customId` 不能重复，用于结果关联。
- **限流**：异步任务结果中可能出现 `errorCode: RateLimit`（触发模型限流），需做好重试逻辑。
- **OCR 输入**：`url` 和 `fileKey` 二选一，不可同时为空。

> **注意**：`GetEssayCorrectionTask` 文档中 `workspaceId` 标记为"非必填"，而其余三个接口均标记为"必填"。实际使用中建议始终传入有效的 `workspaceId`，以避免权限校验失败。

> **注意**：`RunEssayCorrection` 的响应结构（`header` + `payload`）与 `SubmitEssayCorrectionTask` / `GetEssayCorrectionTask` 的响应结构（`code` + `success` + `data`）不同，开发时需注意区分解析逻辑。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)



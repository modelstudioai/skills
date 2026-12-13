# agent development api quanmiaolightapp 2024 08 01 dir composition correction

本页汇总百炼全妙轻应用（QuanMiaoLightApp，API 版本 `2024-08-01`）中「作文批改」目录下的 4 个接口：`RunEssayCorrection`、`RunOcrParse`、`SubmitEssayCorrectionTask`、`GetEssayCorrectionTask`。它们共同覆盖「图片 OCR → 作文批改（单篇同步 / 批量异步）→ 结果查询」的完整链路，支持内置批改模型与自定义评分维度两种打分模式。所有接口均以业务空间 ID（`workspaceId`）作为路径前缀，通过 RAM Action 授权。

## 接口总览

| 接口 | 方法与路径 | 用途 | RAM Action |
| --- | --- | --- | --- |
| RunEssayCorrection | `POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection` | 单篇作文/作业批改，同步返回结果 | `quanmiaolightapp:RunEssayCorrection` |
| RunOcrParse | `POST /{workspaceId}/quanmiao/lightapp/runOcrParse` | 作文图片 OCR 解析，输出文本 | `quanmiaolightapp:RunOcrParse` |
| SubmitEssayCorrectionTask | `POST /{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask` | 提交批量批改任务，返回 `taskId` | `quanmiaolightapp:SubmitEssayCorrectionTask` |
| GetEssayCorrectionTask | `GET /{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask` | 按 `taskId` 轮询批量任务状态与结果 | `quanmiaolightapp:GetEssayCorrectionTask` |

接口清单见 [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md)。四个接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 支持的模型

批改类接口（`RunEssayCorrection` / `SubmitEssayCorrectionTask`）通过 `modelId` 选择模型：

| ModelId | 名称 | 说明 |
| --- | --- | --- |
| `qwen-correction-v1` | 作文批改模型 1 | `RunEssayCorrection` 的默认模型 |
| `qwen-correction-v1-lite` | 作文批改轻量模型 | 轻量版本 |
| `qwen-custom-correction-v1` | 自定义批改模型 | **唯一支持 `dimensions` 自定义评分维度**的模型 |

`RunOcrParse` 也有独立的 `modelId` 参数，与批改模型不通用。

> **注意**：[RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) 中 `modelId` 的示例值为 `qwen3.7-plus`，该名称不符合平台常规模型命名，疑为文档笔误。集成时请以控制台/OpenAPI Explorer 中的实际可用模型为准，不要直接照抄示例值。

## 关键参数

### 公共参数

- `workspaceId`（string，路径参数）：百炼业务空间 ID，形如 `llm-xxxxxxxx`。四个接口都需要。
- `modelId`（string）：模型 ID，见上表。

### 批改输入参数

`RunEssayCorrection` 为扁平结构；`SubmitEssayCorrectionTask` 将同样的字段放在 `tasks` 数组的每个子任务中，并在顶层提供同名「公共值」。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `grade` | string | 年级。批量接口给出枚举：初中一/二/三年级、高中一/二/三年级 |
| `subject` | string | 科目。批量接口给出枚举：`语文`、`英语应用文`、`英语读后续写` |
| `totalScore` | integer | 作文总分，如 `60` |
| `question` | string | 作文题目 |
| `answer` | string | 学生作答内容（仅 `RunEssayCorrection` 有此字段；批量子任务中同名字段为 `answer`） |
| `otherReviewPoints` | string | 其他评审要点，自然语言描述 |
| `customId` | string | 仅批量接口：用户自定义任务标识，**同一批次内不可重复**，用于结果回填对齐 |
| `dimensions` | array\<object\> | 自定义评分维度列表，仅 `qwen-custom-correction-v1` 支持 |

**公共值优先级**：`SubmitEssayCorrectionTask` 顶层的 `grade`、`subject`、`totalScore`、`question`、`otherReviewPoints` 为整批默认值，子任务中同名字段优先级更高。适合「同一题目、多篇作答」的场景——顶层写题目与年级，子任务只写 `answer` 与 `customId`。

### 自定义评分维度（dimensions）

每个维度对象包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `name` | string | 维度名称，如「内容完整度」 |
| `rubric` | string | 维度细则描述，如「文章内容是否完整，是否涵盖了题目的核心要求」 |
| `maxScore` | integer | 该维度满分，如 `30` |

示例：

```json
{
  "modelId": "qwen-custom-correction-v1",
  "dimensions": [
    {
      "name": "内容完整度",
      "rubric": "文章内容是否完整，是否涵盖了题目的核心要求",
      "maxScore": 30
    }
  ]
}
```

启用自定义维度后，返回中会额外带 `dimensionResults`（逐维度 `name` / `analysis` / `score` / `maxScore`）与 `overallComment` 总评。注意维度 `score` 为 `number`（可为小数，如 `25.5`），而顶层 `score` 为 `integer`。

### OCR 参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `url` | string | 图片 URL，与 `fileKey` 二选一 |
| `fileKey` | string | OSS 文件标识，形如 `oss://default/...`，与 `url` 二选一 |
| `modelId` | string | OCR 模型 ID |

> **注意**：`RunOcrParse` 文档中 `fileKey` 的描述被误写为「图片 URL」，且 `url`/`fileKey` 的示例值均指向 `.txt` 文件。按语义理解，`fileKey` 应为 OSS 对象键而非 URL，示例值不可直接复用。

## 使用方式

### 场景一：单篇同步批改

调用 [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md)，请求体直接携带题目与作答，响应即包含批改结论：

```json
{
  "header": {
    "event": "task-finished",
    "sessionId": "xxxx",
    "taskId": "xxxx",
    "traceId": "xxxxx"
  },
  "payload": {
    "output": {
      "text": "审阅结果",
      "reasoningContent": "首先分析文章结构，发现开头、正文、结尾完整...",
      "score": 50,
      "dimensionResults": [
        { "name": "内容完整度", "analysis": "...", "score": 25.5, "maxScore": 30 }
      ],
      "overallComment": "整体表现良好，建议在论述深度上进一步加强。"
    },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  },
  "requestId": "117F5ABE-CF02-5502-9A3F-E56BC9081A64"
}
```

要点：
- 响应采用 `header` + `payload` 结构，与批量接口的 `code/data` 结构**不同**，需分别解析。
- `header.event` 为 `task-finished` 表示结束；`header.errorCode` / `errorMessage` 用于判断业务错误。
- `reasoningContent` 为模型思考过程，是否展示给终端用户由业务侧决定。

### 场景二：批量异步批改

1. 调用 [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) 提交 `tasks` 列表，从 `data.taskId` 取任务 ID。
2. 用 `taskId` 轮询 [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md)，直到 `data.status` 进入终态。

提交请求示例：

```json
{
  "grade": "高中二年级",
  "subject": "语文",
  "totalScore": 60,
  "question": "请以我的梦想为主题写一篇作文",
  "modelId": "qwen-correction-v1",
  "tasks": [
    { "customId": "task-001", "answer": "我的梦想是成为一名科学家..." },
    { "customId": "task-002", "answer": "..." }
  ]
}
```

任务状态机（`data.status`）：

| 状态 | 含义 | 是否终态 |
| --- | --- | --- |
| `PENDING` | 待执行 | 否 |
| `RUNNING` | 执行中 | 否 |
| `SUCCESSED` | 成功 | 是 |
| `FAILED` | 失败 | 是 |
| `CANCELED` | 已取消 | 是 |

结果解析：
- `data.results[]` 每项对应一个子任务，通过 `customId` 与提交时的任务对齐。
- 单项失败时该项的 `errorCode` / `errorMessage` 有值（如 `RateLimit` / 「触发模型限流」），**整体任务成功不代表每个子任务都成功**，需逐项检查。
- `results[].usage` 为单任务 token 消耗，`data.totalUsage` 为整批汇总，结构均为 `ModelUsage`（`inputTokens` / `outputTokens` / `totalTokens`）。

### 场景三：手写作文图片

先调用 `RunOcrParse` 传入图片 `url` 或 `fileKey`，取 `payload.output.text` 作为 OCR 文本，再作为 `answer` 送入批改接口。OCR 响应同样是 `header` + `payload` 结构，`usage` 中 token 字段类型为 `long`。

## 限制和注意事项

- **自定义维度绑定模型**：`dimensions` 仅在 `modelId = qwen-custom-correction-v1` 时生效，传给其他模型不会得到 `dimensionResults`。
- **`customId` 唯一性**：批量提交时重复的 `customId` 会导致结果无法正确对齐，务必由业务侧保证唯一。
- **限流**：子任务可能返回 `RateLimit`。批量场景建议控制单批任务数量并实现失败重试，不要假定一次提交全部成功。
- **权限错误**：四个接口共同的错误码为 HTTP 403 / `NoPermission`，提示「Please check the assignment of the workspaceId」，通常是 `workspaceId` 填错或 RAM 用户未被授权该业务空间。更多错误码见错误中心 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
- **调试**：可在 OpenAPI Explorer 中直接运行接口并自动生成 SDK 示例，免去手工签名。

> **注意**：`RunEssayCorrection` 文档中所有请求参数的「必填」列均标为「否」，但 `question` 的描述写的是「题目不能为空」，二者矛盾。实践中应把 `question` 与 `answer` 视为必填传入，避免空题目导致的批改质量下降或报错。

> **注意**：`GetEssayCorrectionTask` 把路径参数 `workspaceId` 和请求参数 `taskId` 都标为「否」，而其他三个接口的 `workspaceId` 标为「是」。由于 `workspaceId` 是 URL 路径组成部分、`taskId` 是定位任务的唯一依据，实际调用时两者都必须提供。

> **注意**：`GetEssayCorrectionTask` 的正常返回示例中 `code`、`message` 为 `successful`、`httpStatusCode` 为 `200`，但 `success` 字段却是 `false`，示例自相矛盾。判断成功请以 `httpStatusCode` 与 `data.status` 为准，或对 `success` 做兼容处理。

> **注意**：授权信息表中「访问级别」列的取值为 `create` / `get`，与文档开头说明的「写入（Write）、读取（Read）、列出（List）」不一致。编写 RAM 策略时直接使用 Action 名称（如 `quanmiaolightapp:GetEssayCorrectionTask`）即可，无需依赖访问级别字段。

> **注意**：`RunEssayCorrection` 的接口简介写作「作业批改」，而目录与其他接口均为「作文批改」；同时 `grade` / `subject` 的可选枚举值只在 `SubmitEssayCorrectionTask` 中列出，`RunEssayCorrection` 未给出。建议单篇调用也沿用批量接口的枚举取值，以保证行为一致。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)



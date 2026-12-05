# agent development api quanmiaolightapp 2024 08 01 dir composition correction

作文批改是百炼平台全妙轻应用系列（QuanMiaoLightApp）提供的一组 API，支持对中小学语文及英语作文进行自动评分与审阅。该模块包含同步批改、异步批量批改和图片 OCR 解析三种能力，开发者可根据场景选择合适的调用方式。所有接口均基于 `2024-08-01` 版本，通过业务空间 ID（workspaceId）进行鉴权。

## 支持的模型

作文批改接口支持以下三个模型：

| 模型名称 | ModelId | 说明 |
|---|---|---|
| 作文批改模型 1 | `qwen-correction-v1` | 默认模型，适用于常规作文批改 |
| 作文批改轻量模型 | `qwen-correction-v1-lite` | 轻量版本，适合对延迟敏感的场景 |
| 自定义批改模型 | `qwen-custom-correction-v1` | 支持自定义评分维度（dimensions） |

> **注意**：自定义评分维度（`dimensions` 参数）仅在 `qwen-custom-correction-v1` 模型下生效，使用其他模型时传入该参数无效。详见 [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) 和 [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md)。

图片 OCR 解析接口（RunOcrParse）使用的模型独立于批改模型，示例值为 `qwen3.7-plus`。

## API 总览与调用方式

本模块共 4 个接口，分为两种使用模式：

### 模式一：同步单篇批改

直接调用 `RunEssayCorrection`，请求后同步返回批改结果。

```
POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection
```

适用于单篇作文的即时批改场景。返回结果包含审阅文本（`text`）、推理过程（`reasoningContent`）、总分（`score`）以及各维度评分明细。

### 模式二：异步批量批改

分两步完成：

1. **提交任务** — 调用 `SubmitEssayCorrectionTask`，传入多篇作文的任务列表，获取 `taskId`。
   ```
   POST /{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask
   ```

2. **查询结果** — 调用 `GetEssayCorrectionTask`，根据 `taskId` 轮询任务状态和批改结果。
   ```
   GET /{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask?taskId=xxx
   ```

任务状态包括：`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`FAILED`（失败）、`CANCELED`（已取消）。详见 [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md)。

### 辅助接口：图片 OCR 解析

当作文以图片形式提交时，先调用 `RunOcrParse` 将图片转为文本，再送入批改接口。

```
POST /{workspaceId}/quanmiao/lightapp/runOcrParse
```

图片来源通过 `url`（公网 URL）或 `fileKey`（OSS 路径）二选一传入。详见 [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md)。

## 关键参数说明

### 批改公共参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `grade` | string | 年级。可选值：初中一/二/三年级、高中一/二/三年级 |
| `subject` | string | 科目。可选值：`语文`、`英语应用文`、`英语读后续写` |
| `totalScore` | integer | 作文满分值，如 60 |
| `question` | string | 作文题目 |
| `answer` | string | 学生作答内容 |
| `otherReviewPoints` | string | 额外审阅要点 |
| `modelId` | string | 模型 ID，默认 `qwen-correction-v1` |

### 自定义评分维度（dimensions）

仅 `qwen-custom-correction-v1` 模型支持，数组中每个对象包含：

- `name`：维度名称，如"内容完整度"
- `rubric`：评分细则描述
- `maxScore`：该维度满分值

### 批量任务的公共值机制

`SubmitEssayCorrectionTask` 支持在请求顶层设置 `grade`、`subject`、`totalScore`、`question`、`otherReviewPoints` 作为公共默认值。子任务中若设置了同名字段，则优先使用子任务的值。每个子任务可通过 `customId` 设置唯一标识，用于在结果中对应匹配。

## 返回结构

### 同步接口（RunEssayCorrection）

返回 `header` + `payload` 结构：
- `payload.output.text`：审阅结果文本
- `payload.output.reasoningContent`：模型推理思考过程
- `payload.output.score`：总分
- `payload.output.dimensionResults[]`：各维度得分与分析（自定义维度模式）
- `payload.output.overallComment`：总评
- `payload.usage`：token 消耗统计

### 异步查询接口（GetEssayCorrectionTask）

返回 `data.results[]` 数组，每个元素对应一个子任务，包含 `customId`、`result`、`score`、`dimensionResults`、`overallComment` 等字段。`data.totalUsage` 汇总所有子任务的 token 消耗。

> **注意**：`RunEssayCorrection` 的返回结构中审阅结果字段名为 `text`，而 `GetEssayCorrectionTask` 中对应字段名为 `result`，开发时需注意区分。

## 限制与注意事项

1. **权限要求**：所有接口需要对应的 RAM 授权（如 `quanmiaolightapp:RunEssayCorrection`），资源类型为全部资源。`workspaceId` 赋值错误会返回 403 `NoPermission`。
2. **年级范围**：目前仅支持初中和高中共 6 个年级，不支持小学。
3. **科目限制**：仅支持语文、英语应用文、英语读后续写三个科目。
4. **OCR 输入互斥**：`RunOcrParse` 的 `url` 和 `fileKey` 参数二选一，不可同时传入。
5. **批量任务 customId 唯一性**：同一批次内的 `customId` 不能重复，否则无法正确匹配结果。
6. **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/) 中直接调试，自动生成 SDK 代码示例。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)



# agent development api quanmiaolightapp 2024 08 01 dir composition correction

作文批改是全妙轻应用系列（QuanMiaoLightApp，API 版本 `2024-08-01`）下的一组接口，提供从图片 OCR 识别到作文自动评阅的完整链路。开发者可通过同步接口直接获取单篇批改结果，也可通过异步任务接口批量提交并轮询结果。本页面汇总该目录下四个接口的调用方式、参数说明及注意事项。

---

## 接口总览

根据 [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) 目录文档，该模块包含以下四个 API：

| 接口 | 方法 | 路径 | 用途 |
|------|------|------|------|
| RunEssayCorrection | POST | `/{workspaceId}/quanmiao/lightapp/runEssayCorrection` | 同步批改单篇作文 |
| RunOcrParse | POST | `/{workspaceId}/quanmiao/lightapp/runOcrParse` | 图片 OCR 解析，提取手写作文文本 |
| SubmitEssayCorrectionTask | POST | `/{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask` | 异步提交批量批改任务 |
| GetEssayCorrectionTask | GET | `/{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask` | 查询异步任务状态与结果 |

所有接口的路径参数 `workspaceId` 为百炼业务空间 ID（格式如 `llm-xxxxxxxx`）。RAM 授权 Action 前缀统一为 `quanmiaolightapp:`。

---

## 支持的模型

三个批改模型可选，通过 `modelId` 参数指定：

| ModelId | 名称 | 说明 |
|---------|------|------|
| `qwen-correction-v1` | 作文批改模型 1 | **默认模型**，通用作文评阅 |
| `qwen-correction-v1-lite` | 作文批改轻量模型 | 轻量版，适合对延迟敏感的场景 |
| `qwen-custom-correction-v1` | 自定义批改模型 | 支持自定义评分维度（`dimensions`） |

> **注意**：`dimensions` 参数（自定义评分维度列表）**仅** `qwen-custom-correction-v1` 模型支持。使用其他模型时传入该参数无效。详见 [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) 中的参数说明。

OCR 接口 `RunOcrParse` 也接受 `modelId` 参数，示例值为 `qwen3.7-plus`，与批改模型体系不同。

---

## 关键参数说明

### RunEssayCorrection（同步批改）

核心请求参数：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `grade` | string | 否 | 年级，如"初中一年级"、"高中二年级" |
| `subject` | string | 否 | 学科，如"语文" |
| `totalScore` | integer | 否 | 作文总分，如 60 |
| `question` | string | 否 | 作文题目（描述中标注"不能为空"） |
| `answer` | string | 否 | 学生作答内容 |
| `otherReviewPoints` | string | 否 | 额外评审要点 |
| `modelId` | string | 否 | 模型 ID，默认 `qwen-correction-v1` |
| `dimensions` | array\<object\> | 否 | 自定义评分维度，每项含 `name`、`rubric`、`maxScore` |

返回结构采用 `header` + `payload` 模式：
- `header.event`：事件标识，完成时为 `task-finished`
- `payload.output.text`：审阅文本结果
- `payload.output.reasoningContent`：推理思考过程
- `payload.output.score`：总分（integer）
- `payload.output.dimensionResults`：各维度评分（含 `name`、`analysis`、`score`、`maxScore`）
- `payload.output.overallComment`：总评
- `payload.usage`：token 消耗（`inputTokens` / `outputTokens` / `totalTokens`）

### SubmitEssayCorrectionTask（异步批量提交）

根据 [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md)，请求体包含：

- **`tasks`**（array\<object\>）：子任务列表，每个子任务可独立设置 `grade`、`subject`、`totalScore`、`question`、`answer`、`otherReviewPoints`、`customId`。
- **公共参数**：顶层的 `grade`、`subject`、`totalScore`、`question`、`otherReviewPoints` 作为默认值，子任务中的同名字段优先级更高。
- **`modelId`** 和 **`dimensions`**：作用域为整个批次。
- **`customId`**：用户自定义标识，用于在结果中关联每篇作文，**不可重复**。

`grade` 可选值：`初中一年级`、`初中二年级`、`初中三年级`、`高中一年级`、`高中二年级`、`高中三年级`。

`subject` 可选值：`语文`、`英语应用文`、`英语读后续写`。

返回 `data.taskId` 用于后续查询。

### GetEssayCorrectionTask（查询结果）

根据 [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md)，通过 `taskId` 查询任务状态：

| 状态值 | 含义 |
|--------|------|
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `FAILED` | 失败 |
| `CANCELED` | 已取消 |

返回的 `data.results` 数组中每个元素对应一个子任务，包含 `customId`、`result`（评阅文本）、`score`、`dimensionResults`、`overallComment`、`usage`。若子任务出错，`errorCode` 和 `errorMessage` 字段会有值（如 `RateLimit` 表示触发模型限流）。`data.totalUsage` 汇总所有子任务的 token 消耗。

### RunOcrParse（图片 OCR）

[RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) 用于将手写作文图片转为文本：

| 参数 | 类型 | 说明 |
|------|------|------|
| `url` | string | 图片 URL（与 `fileKey` 二选一） |
| `fileKey` | string | OSS 文件路径（与 `url` 二选一） |
| `modelId` | string | OCR 模型 ID |

返回 `payload.output.text` 为识别出的文本，可直接作为批改接口的 `answer` 输入。

---

## 典型使用流程

### 场景一：同步单篇批改

```
1. （可选）调用 RunOcrParse，传入手写作文图片 URL → 获取 OCR 文本
2. 调用 RunEssayCorrection，传入 question + answer + grade + subject → 直接获取批改结果
```

### 场景二：异步批量批改

```
1. （可选）对多张图片分别调用 RunOcrParse → 获取各篇文本
2. 调用 SubmitEssayCorrectionTask，构造 tasks 数组 → 获取 taskId
3. 轮询 GetEssayCorrectionTask(taskId)，直到 status 为 SUCCESSED 或 FAILED
4. 从 results 中按 customId 匹配各篇批改结果
```

---

## 限制与注意事项

1. **权限要求**：所有接口均需 RAM 授权，Action 格式为 `quanmiaolightapp:<接口名>`。`workspaceId` 赋值错误会返回 HTTP 403 `NoPermission`。

2. **`question` 字段的必填性矛盾**：

   > **注意**：在 RunEssayCorrection 文档中，`question` 参数标记为"否"（非必填），但描述文本写明"题目不能为空"。实际调用时建议始终传入 `question`，否则可能返回错误。

3. **响应结构差异**：同步接口 `RunEssayCorrection` 和 `RunOcrParse` 使用 `header` + `payload` 结构；异步接口 `SubmitEssayCorrectionTask` 和 `GetEssayCorrectionTask` 使用 `code` + `success` + `data` 结构。开发时需注意区分解析逻辑。

4. **自定义维度的分数类型**：`dimensions[].maxScore` 入参为 integer，但返回的 `dimensionResults[].score` 为 number（可含小数，如 25.5），做前端展示时注意精度处理。

5. **批量任务的限流**：异步任务中单个子任务可能因模型限流失败（`errorCode: RateLimit`），但不影响其他子任务。需逐条检查 `results` 中的错误字段。

6. **调试工具**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/) 中在线调试，自动生成 SDK 代码示例。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)



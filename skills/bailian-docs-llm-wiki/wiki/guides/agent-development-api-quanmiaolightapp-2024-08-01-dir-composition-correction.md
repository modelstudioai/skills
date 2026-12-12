# agent development api quanmiaolightapp 2024 08 01 dir composition correction

本页汇总百炼全妙轻应用（QuanMiaoLightApp，API 版本 2024-08-01）「作文批改」目录下的 4 个接口：同步批改 `RunEssayCorrection`、异步批量批改 `SubmitEssayCorrectionTask` + `GetEssayCorrectionTask`，以及配套的图片 OCR 解析 `RunOcrParse`。所有接口均以业务空间 ID（`workspaceId`）作为路径前缀，返回结构统一包含批改文本、得分、维度评分与 token 消耗。目录清单见 [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md)。

## 接口一览

| 接口 | 方法与路径 | 用途 | RAM Action（访问级别） |
| --- | --- | --- | --- |
| RunEssayCorrection | `POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection` | 单篇作文/作业同步批改 | `quanmiaolightapp:RunEssayCorrection`（create） |
| SubmitEssayCorrectionTask | `POST /{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask` | 提交批量批改任务，返回 `taskId` | `quanmiaolightapp:SubmitEssayCorrectionTask`（create） |
| GetEssayCorrectionTask | `GET /{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask` | 按 `taskId` 轮询任务状态与结果 | `quanmiaolightapp:GetEssayCorrectionTask`（get） |
| RunOcrParse | `POST /{workspaceId}/quanmiao/lightapp/runOcrParse` | 作文图片 OCR 解析为文本 | `quanmiaolightapp:RunOcrParse`（create） |

四个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 支持的模型

批改类接口（`RunEssayCorrection`、`SubmitEssayCorrectionTask`）通过 `modelId` 选择模型：

| ModelId | 名称 | 说明 |
| --- | --- | --- |
| `qwen-correction-v1` | 作文批改模型 1 | `RunEssayCorrection` 的默认模型 |
| `qwen-correction-v1-lite` | 作文批改轻量模型 | 轻量版本 |
| `qwen-custom-correction-v1` | 自定义批改模型 | **唯一支持 `dimensions` 自定义评分维度**的模型 |

`RunOcrParse` 也有独立的 `modelId` 参数，与批改模型不通用，详见 [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md)。

> **注意**：`RunOcrParse` 文档中 `modelId` 的示例值为 `qwen3.7-plus`，与批改模型列表风格不一致，疑为文档示例笔误；接入前请以 OpenAPI Explorer 或最新模型列表确认。

## 关键参数

### 批改输入（RunEssayCorrection / SubmitEssayCorrectionTask 子任务共用）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `grade` | string | 年级。批量接口给出枚举：初中一/二/三年级、高中一/二/三年级 |
| `subject` | string | 科目。批量接口给出枚举：`语文`、`英语应用文`、`英语读后续写` |
| `totalScore` | integer | 作文总分，如 60 |
| `question` | string | 作文题目 |
| `answer` | string | 学生作答内容 |
| `otherReviewPoints` | string | 其他评审要点（补充评分要求） |
| `modelId` | string | 见上文模型表 |
| `dimensions` | array\<object\> | 自定义评分维度，元素含 `name`（维度名）、`rubric`（细则描述）、`maxScore`（维度满分，integer） |

`SubmitEssayCorrectionTask` 额外说明：

- `tasks`：子任务数组，每个元素即上表字段，另加 `customId`（用户自定义 ID，**任务内不可重复**，用于结果回查匹配）。
- `grade` / `subject` / `totalScore` / `question` / `otherReviewPoints` 同时支持顶层「公共值」写法，**子任务中的同名字段优先**。
- `modelId`、`dimensions` 为请求级参数，作用于整批任务。

完整字段定义见 [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md)。

### OCR 输入（RunOcrParse）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `url` | string | 图片 URL，与 `fileKey` **二选一** |
| `fileKey` | string | 内部文件标识（`oss://...` 形式），与 `url` 二选一 |
| `modelId` | string | OCR 模型 ID |

> **注意**：`RunOcrParse` 文档把 `fileKey` 的描述也写成「图片 URL」，且 `url`/`fileKey` 的示例值均为 `.txt` 文件，属文档示例错误；实际应传入图片资源。

### 返回结构

- **同步类**（`RunEssayCorrection`、`RunOcrParse`）：`header`（`event`、`errorCode`、`errorMessage`、`sessionId`、`taskId`、`traceId`）+ `payload.output` + `payload.usage` + `requestId`。
  - `RunEssayCorrection` 的 `output` 含 `text`（审阅结果）、`reasoningContent`（推理过程）、`score`（integer）、`dimensionResults[]`（`name`/`analysis`/`score`/`maxScore`，得分为 number，可为小数）、`overallComment`（总评）。
  - `RunOcrParse` 的 `output` 仅含 `text`（OCR 文本）。
- **异步类**：`SubmitEssayCorrectionTask` 返回 `data.taskId`；`GetEssayCorrectionTask` 返回 `data.status`、`data.results[]`、`data.totalUsage`。
  - `status` 取值：`PENDING`、`RUNNING`、`SUCCESSED`、`FAILED`、`CANCELED`。
  - `results[]` 每项含 `customId`、`result`（评阅文本）、`score`、`dimensionResults[]`、`overallComment`、`usage`，失败时含 `errorCode`（如 `RateLimit`）与 `errorMessage`（如「触发模型限流」）。
  - `usage` / `totalUsage` 为 `ModelUsage` 结构：`inputTokens`、`outputTokens`、`totalTokens`。

字段细节参见 [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) 与 [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md)。

## 使用方式

### 路径 A：单篇同步批改

```text
POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection
{
  "grade": "高中二年级",
  "subject": "语文",
  "totalScore": 60,
  "question": "请以我的梦想为主题写一篇作文",
  "answer": "我的梦想是成为一名科学家...",
  "modelId": "qwen-correction-v1"
}
```

响应中 `header.event` 为 `task-finished` 表示完成，直接读取 `payload.output.text` 与 `score`。

### 路径 B：批量异步批改

1. `POST /{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask`，传入 `tasks[]`（每项带唯一 `customId`）与请求级 `modelId`，拿到 `data.taskId`。
2. 轮询 `GET /{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask?taskId=...`，直到 `data.status` 为 `SUCCESSED` / `FAILED` / `CANCELED`。
3. 按 `customId` 将 `results[]` 与原始作文对齐；逐项检查 `errorCode`，单条失败（如限流）不影响其他条目。

### 路径 C：图片作文先 OCR

`RunOcrParse`（传 `url` 或 `fileKey`）→ 取 `payload.output.text` 作为 `answer` → 走路径 A 或 B。

### 自定义维度批改

```json
{
  "modelId": "qwen-custom-correction-v1",
  "question": "...",
  "answer": "...",
  "dimensions": [
    {"name": "内容完整度", "rubric": "文章内容是否完整，是否涵盖了题目的核心要求", "maxScore": 30}
  ]
}
```

结果从 `dimensionResults[]` 读取各维度 `score` / `maxScore` / `analysis`，整体点评在 `overallComment`。

### 调试与授权

- 可在 OpenAPI Explorer 直接调试并生成 SDK 示例，免去手工签名。
- RAM 策略中按上表 Action 授权；因不支持资源级授权，`Resource` 需写 `*`。

## 限制和注意事项

- **`dimensions` 仅 `qwen-custom-correction-v1` 支持**；使用 `qwen-correction-v1` / `-lite` 时该参数不生效，也不会返回 `dimensionResults`。
- **`customId` 不可重复**，否则批量结果无法可靠对齐。
- **`url` 与 `fileKey` 互斥**，OCR 请求只传其中一个。
- 常见错误：HTTP 403 `NoPermission`（`You are not authorized to perform this action, Please check the assignment of the workspaceId.`）——优先核对 `workspaceId` 与 RAM 授权；`header.errorCode` 中的 `AccessForbidden` 同样指向权限问题。批量任务内单条 `RateLimit` 需退避重试。
- 计费与容量按 `usage.totalTokens` 统计，批量场景可用 `totalUsage` 汇总。

> **注意**：`RunEssayCorrection` 中 `question` 的「必填」列标为「否」，但描述写「题目不能为空」；实际调用应始终传入 `question` 与 `answer`。

> **注意**：`GetEssayCorrectionTask` 的 `workspaceId`（路径）与 `taskId` 均标为「否」，但缺少任一参数无法定位任务，应视为必填。

> **注意**：`GetEssayCorrectionTask` 的正常返回示例中 `code`/`message` 为 `successful` 而 `success` 为 `false`，示例自相矛盾；判断成功请以 `httpStatusCode` 与 `data.status` 为准，不要仅依赖示例值。

> **注意**：目录页标题为「作文批改」，而 `RunEssayCorrection` 的接口简介写作「作业批改」，两处措辞不一致；`grade`/`subject` 的枚举值仅在 `SubmitEssayCorrectionTask` 文档中列出，同步接口未列举，建议统一按批量接口的枚举取值传参。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)



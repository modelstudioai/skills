# agent development api quanmiaolightapp 2024 08 01 dir composition correction

百炼平台全妙轻应用系列提供了一组作文批改 API（API 版本 `2024-08-01`），支持对中小学语文及英语作文进行自动评分、评语生成和自定义维度评审。该 API 组包含同步批改、异步批量批改和图片 OCR 解析三类能力，开发者可根据场景选择合适的调用方式。

## API 总览

根据 [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) 目录文档，本模块包含以下四个接口：

| 接口 | 方法 | 用途 |
|------|------|------|
| `RunEssayCorrection` | POST | 同步单篇作文批改 |
| `SubmitEssayCorrectionTask` | POST | 提交异步批量批改任务 |
| `GetEssayCorrectionTask` | GET | 查询异步批改任务结果 |
| `RunOcrParse` | POST | 图片 OCR 解析（手写作文识别） |

所有接口的路径前缀为 `/{workspaceId}/quanmiao/lightapp/`，其中 `workspaceId` 为百炼业务空间 ID。

## 支持的模型

批改类接口（`RunEssayCorrection` 和 `SubmitEssayCorrectionTask`）通过 `modelId` 参数选择模型：

| ModelId | 名称 | 说明 |
|---------|------|------|
| `qwen-correction-v1` | 作文批改模型 1 | **默认模型**，适用于标准批改场景 |
| `qwen-correction-v1-lite` | 作文批改轻量模型 | 轻量版，适合对延迟敏感的场景 |
| `qwen-custom-correction-v1` | 自定义批改模型 | 支持自定义评分维度（`dimensions` 参数仅此模型可用） |

OCR 解析接口 `RunOcrParse` 的 `modelId` 示例值为 `qwen3.7-plus`，与批改模型体系不同。

> **注意**：[RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) 中 `fileKey` 参数的描述写的是"图片 URL"，但实际应为 OSS 文件路径（如 `oss://...`），与 `url` 参数含义不同。使用时请注意区分：`url` 传公网可访问的图片链接，`fileKey` 传 OSS 内部路径，二者二选一。

## 关键参数说明

### 批改公共参数

以下参数在 `RunEssayCorrection`（顶层）和 `SubmitEssayCorrectionTask`（子任务或公共值）中均可使用：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `grade` | string | 否 | 年级。可选值：初中一/二/三年级、高中一/二/三年级 |
| `subject` | string | 否 | 科目。可选值：`语文`、`英语应用文`、`英语读后续写` |
| `totalScore` | integer | 否 | 作文总分（如 60） |
| `question` | string | 否 | 作文题目 |
| `answer` | string | 否 | 学生作答内容 |
| `otherReviewPoints` | string | 否 | 其他审阅要点 |
| `modelId` | string | 否 | 模型 ID，默认 `qwen-correction-v1` |
| `dimensions` | array\<object\> | 否 | 自定义评分维度列表，仅 `qwen-custom-correction-v1` 支持 |

`dimensions` 中每个对象包含：
- `name`（string）：维度名称，如"内容完整度"
- `rubric`（string）：维度评分细则描述
- `maxScore`（integer）：该维度满分

### 异步批量任务特有参数

`SubmitEssayCorrectionTask` 通过 `tasks` 数组提交多个子任务，每个子任务额外支持 `customId`（用户自定义唯一标识，不可重复）。同时支持在请求顶层设置 `grade`、`subject`、`totalScore`、`question`、`otherReviewPoints` 作为公共默认值——**子任务中的同名字段优先级更高**。

### OCR 解析参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `url` | string | 否 | 图片公网 URL（与 `fileKey` 二选一） |
| `fileKey` | string | 否 | OSS 文件路径（与 `url` 二选一） |
| `modelId` | string | 否 | OCR 模型 ID |

## 使用方式

### 方式一：同步单篇批改

直接调用 [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md)，传入题目和作答内容，同步返回批改结果。

```
POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection
```

响应体结构：
```json
{
  "header": {
    "event": "task-finished",
    "sessionId": "...",
    "taskId": "..."
  },
  "payload": {
    "output": {
      "text": "审阅结果",
      "reasoningContent": "推理思考过程...",
      "score": 50,
      "dimensionResults": [...],
      "overallComment": "总评内容"
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  }
}
```

返回字段中 `reasoningContent` 包含模型的推理过程，`dimensionResults` 仅在使用自定义模型时返回各维度得分与分析。

### 方式二：异步批量批改

适用于一次提交多篇作文的场景，分两步完成：

**第一步：提交任务**

调用 [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md)，返回 `taskId`。

```
POST /{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask
```

**第二步：轮询结果**

调用 [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md)，传入 `taskId` 查询状态和结果。

```
GET /{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask?taskId=xxx
```

任务状态流转：`PENDING` → `RUNNING` → `SUCCESSED` / `FAILED` / `CANCELED`

结果中每个子任务通过 `customId` 关联，包含独立的 `result`、`score`、`dimensionResults`、`overallComment` 和 `usage`。顶层 `totalUsage` 汇总所有子任务的 token 消耗。

### 方式三：图片 OCR + 批改

对于手写作文图片，先调用 `RunOcrParse` 提取文字，再将 OCR 输出作为 `answer` 传入批改接口。

## 授权与鉴权

所有接口均需在 RAM 权限策略中配置对应的 Action：

| 接口 | RAM Action | 访问级别 |
|------|-----------|---------|
| RunEssayCorrection | `quanmiaolightapp:RunEssayCorrection` | create |
| SubmitEssayCorrectionTask | `quanmiaolightapp:SubmitEssayCorrectionTask` | create |
| GetEssayCorrectionTask | `quanmiaolightapp:GetEssayCorrectionTask` | get |
| RunOcrParse | `quanmiaolightapp:RunOcrParse` | create |

所有操作的资源类型均为"全部资源"，不支持资源级授权。

## 限制和注意事项

1. **自定义维度仅限特定模型**：`dimensions` 参数只有 `qwen-custom-correction-v1` 模型支持，使用其他模型时传入该参数无效。

2. **`customId` 不可重复**：批量任务中每个子任务的 `customId` 必须唯一，用于在结果中匹配对应任务。

3. **错误处理**：异步任务的子任务可能独立失败（如触发限流 `RateLimit`），需检查每个子任务的 `errorCode` 和 `errorMessage` 字段，不能仅依赖顶层 `status`。

4. **`workspaceId` 必传**：虽然 `GetEssayCorrectionTask` 文档将 `workspaceId` 标记为非必填，但它是路径参数，实际调用时必须提供正确的值，否则会返回 403 `NoPermission` 错误。

> **注意**：`GetEssayCorrectionTask` 的返回示例中 `success` 字段值为 `false`，但 `code` 和 `message` 均为 `successful`，这是文档示例的不一致之处。实际开发中应以 `success` 字段和 `data.status` 综合判断任务是否成功完成。

5. **Token 计量**：同步接口在 `payload.usage` 中返回 token 消耗；异步接口在每个子任务的 `usage` 和顶层 `totalUsage` 中分别返回，便于成本核算。

## 来源文档

- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)



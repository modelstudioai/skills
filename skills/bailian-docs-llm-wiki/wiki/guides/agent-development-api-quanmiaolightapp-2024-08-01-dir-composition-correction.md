# agent development api quanmiaolightapp 2024 08 01 dir composition correction

本页汇总百炼全妙轻应用（QuanMiaoLightApp）`2024-08-01` 版本下「作文批改」目录的 4 个 OpenAPI 接口：图片 OCR 解析、单篇同步批改、批量任务提交与任务结果查询。所有接口均以业务空间 ID（`workspaceId`）作为路径前缀，通过 RAM Action `quanmiaolightapp:*` 授权，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 接口总览

| 接口 | 方法与路径 | 用途 | 参考 |
| --- | --- | --- | --- |
| RunOcrParse | `POST /{workspaceId}/quanmiao/lightapp/runOcrParse` | 将作文图片解析为文本 | [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) |
| RunEssayCorrection | `POST /{workspaceId}/quanmiao/lightapp/runEssayCorrection` | 单篇作文/作业同步批改 | [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) |
| SubmitEssayCorrectionTask | `POST /{workspaceId}/quanmiao/lightapp/submitEssayCorrectionTask` | 提交批量批改任务，返回 `taskId` | [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) |
| GetEssayCorrectionTask | `GET /{workspaceId}/quanmiao/lightapp/getEssayCorrectionTask` | 按 `taskId` 轮询批改结果 | [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) |

目录索引见 [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md)。

## 支持的模型

批改类接口（`RunEssayCorrection`、`SubmitEssayCorrectionTask`）通过 `modelId` 选择模型：

| ModelId | 名称 | 说明 |
| --- | --- | --- |
| `qwen-correction-v1` | 作文批改模型 1 | `RunEssayCorrection` 的默认模型 |
| `qwen-correction-v1-lite` | 作文批改轻量模型 | 轻量版本 |
| `qwen-custom-correction-v1` | 自定义批改模型 | 唯一支持 `dimensions` 自定义评分维度的模型 |

`RunOcrParse` 也有 `modelId` 参数，但文档给出的示例值为 `qwen3.7-plus`，与批改模型列表不属于同一体系。

> **注意**：[RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) 未给出 OCR 可用模型的枚举列表，示例值 `qwen3.7-plus` 无法与批改模型列表对齐。建议 OCR 场景不传 `modelId`（使用服务端默认），或先在 OpenAPI Explorer 中验证。

## 关键参数

### 公共参数

- `workspaceId`（路径参数，string）：百炼业务空间 ID，形如 `llm-xxxxxxxx`。取值错误会返回 HTTP 403 `NoPermission`。
- `modelId`（string，可选）：见上表。

### 批改输入参数

`RunEssayCorrection` 为扁平结构；`SubmitEssayCorrectionTask` 将同样字段放在 `tasks` 数组的每个子任务中，并在顶层提供同名「公共值」。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `grade` | string | 年级。批量接口枚举：初中一年级/二年级/三年级、高中一年级/二年级/三年级 |
| `subject` | string | 科目。批量接口枚举：语文、英语应用文、英语读后续写 |
| `totalScore` | integer | 作文总分，如 60 |
| `question` | string | 作文题目 |
| `answer` | string | 学生作答内容（批量接口中仅存在于子任务，无公共值） |
| `otherReviewPoints` | string | 其他评审要点 |
| `customId` | string | 仅批量接口，用户自定义任务标识，**不可重复**，用于结果回填对齐 |
| `dimensions` | array\<object\> | 自定义评分维度，仅 `qwen-custom-correction-v1` 支持 |

`dimensions` 元素字段：`name`（维度名称）、`rubric`（维度细则描述）、`maxScore`（该维度满分，integer）。

取值优先级：子任务字段 > 顶层公共值。即批量提交时可在顶层统一设置 `grade`/`subject`/`totalScore`/`question`/`otherReviewPoints`，个别子任务再覆盖。

> **注意**：[RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) 中 `question` 的「必填」列标为「否」，但描述写的是「题目不能为空」；同时该接口未列出 `grade`/`subject` 的枚举值。实现时应按「`question` 实际必填」处理，年级/科目取值参照 [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) 的枚举。

### OCR 输入参数

- `url`：图片 URL。
- `fileKey`：文件标识，示例为 `oss://default/...` 形式。
- 两者**二选一**。

> **注意**：`RunOcrParse` 文档中 `url` 与 `fileKey` 的描述文字均为「图片 URL」，但 `fileKey` 示例是 `oss://` 路径，`url` 示例甚至是 `.txt` 文件。按示例理解：`url` 传可公网访问的 HTTP(S) 图片地址，`fileKey` 传 OSS 内部文件 key。

## 使用方式

### 流程一：图片作文的单篇同步批改

1. 调用 `RunOcrParse`，传 `url` 或 `fileKey`，从 `payload.output.text` 取得作文文本。
2. 调用 `RunEssayCorrection`，传 `question`、`answer`（上一步的 OCR 文本）、`grade`、`subject`、`totalScore`、`modelId`。
3. 直接从响应 `payload.output` 读取 `text`（审阅结果）、`score`（总分）、`reasoningContent`（推理过程）、`overallComment`（总评），自定义维度模式下额外读取 `dimensionResults`。

同步接口响应为消息头 + 消息体结构：

```json
{
  "header": { "event": "task-finished", "taskId": "xxxx", "traceId": "xxxxx" },
  "payload": {
    "output": {
      "text": "审阅结果",
      "score": 50,
      "dimensionResults": [
        { "name": "内容完整度", "analysis": "...", "score": 25.5, "maxScore": 30 }
      ],
      "overallComment": "整体表现良好..."
    },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  },
  "requestId": "117F5ABE-..."
}
```

### 流程二：批量异步批改

1. `SubmitEssayCorrectionTask` 提交 `tasks` 列表（每个子任务带唯一 `customId`），响应 `data.taskId` 即批次任务 ID。
2. 轮询 `GetEssayCorrectionTask?taskId=...`，读取 `data.status`：
   - `PENDING` 待执行 / `RUNNING` 执行中 → 继续轮询；
   - `SUCCESSED` 成功 / `FAILED` 失败 / `CANCELED` 已取消 → 终止轮询。
3. 从 `data.results[]` 按 `customId` 对齐业务侧记录，读取 `result`（评阅文本）、`score`、`dimensionResults`、`overallComment`；单条失败时该元素的 `errorCode`/`errorMessage` 有值（如 `RateLimit`「触发模型限流」）。
4. 用量统计：`results[].usage` 为单任务 token 消耗，`data.totalUsage` 为整批汇总（结构均为 `ModelUsage`：`inputTokens`/`outputTokens`/`totalTokens`）。

批量提交响应为 `PlainResult` 风格（`code`/`httpStatusCode`/`message`/`success`/`data`），与同步接口的 `header`/`payload` 风格不同，解析逻辑需分开实现。

## 限制和注意事项

- **自定义维度绑定模型**：`dimensions` 仅在 `modelId=qwen-custom-correction-v1` 时生效；使用 `qwen-correction-v1` 或 `-lite` 时不要期望 `dimensionResults` 返回。
- **customId 唯一性**：批量任务内 `customId` 重复会破坏结果对齐，务必由业务侧保证唯一。
- **分数字型不一致**：顶层 `score` 为 integer（如 50、58），而 `dimensionResults[].score`/`maxScore` 为 number，可能出现小数（如 25.5）。反序列化时不要统一用整型。
- **权限**：四个接口均为资源级不支持授权（`*全部资源`），RAM 策略中 `Action` 分别为 `quanmiaolightapp:RunOcrParse`、`RunEssayCorrection`、`SubmitEssayCorrectionTask`、`GetEssayCorrectionTask`。前三个访问级别为 `create`，`GetEssayCorrectionTask` 为 `get`。
- **错误处理**：已知公共错误码为 HTTP 403 `NoPermission`（提示检查 `workspaceId`）；其余错误码需查阅 QuanMiaoLightApp 2024-08-01 错误中心。子任务级限流错误通过 `results[].errorCode=RateLimit` 暴露，应做退避重试而非整批失败。
- **文档未覆盖的内容**：批量任务的 `tasks` 数量上限、图片格式/大小限制、轮询间隔与结果保留时长、是否支持流式输出，原文均未说明，需实测或咨询平台侧。

> **注意**：[GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) 把 `workspaceId` 和 `taskId` 都标为「否」（非必填），但 `taskId` 是定位批次的唯一依据，缺失无法查询；且其正常返回示例中 `code`/`message` 为 `successful` 而 `success` 为 `false`，属示例自相矛盾。判断成功请以 `httpStatusCode` 与 `data.status` 为主，不要仅依赖 `success` 字段的示例值。

> **注意**：`SubmitEssayCorrectionTask` 的成功示例中 `code` 为 `NoData`、`message` 为 `success`，`GetEssayCorrectionTask` 中 `code` 为 `successful`。两接口状态码取值不统一，且 `NoData` 语义与「提交成功」不符，建议以 `httpStatusCode == 200` 且 `data.taskId` 非空作为提交成功的判据。

## 来源文档

- [作文批改](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-composition--e6c80d7ecb0d1315.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-composition-correction)
- [RunOcrParse - 图片OCR解析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runocrparse-f7e2cdabacf0d9fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runocrparse)
- [RunEssayCorrection](../../raw/_short/api-quanmiaolightapp-2024-08-01-runessaycorrecti-d201fc8a34dcfe56.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runessaycorrection)
- [SubmitEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitessaycorre-1a8bc4a27bf6934c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitessaycorrectiontask)
- [GetEssayCorrectionTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getessaycorrecti-c0bccf1ecea446bb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getessaycorrectiontask)



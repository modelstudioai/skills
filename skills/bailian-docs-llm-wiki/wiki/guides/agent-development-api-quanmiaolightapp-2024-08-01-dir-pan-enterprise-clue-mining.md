# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

泛企业线索挖掘是百炼「全妙轻应用」系列（产品码 `QuanMiaoLightApp`，API 版本 `2024-08-01`）下的一组 OpenAPI，用于按自定义标签体系对文本进行结构化打标与线索抽取。该目录当前包含两个接口：`GenerateOutputFormat`（根据标签体系生成输出格式示例）与 `RunTagMiningAnalysis`（执行标签挖掘分析）。典型用法是先获取输出格式模板，再把模板作为约束传入分析接口，从而拿到稳定的 JSON 结果。

## 接口概览

| 接口 | 作用 | 请求路径 | RAM Action | 访问级别 |
| --- | --- | --- | --- | --- |
| GenerateOutputFormat | 生成输出格式示例（Prompt 片段） | `POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat` | `quanmiaolightapp:GenerateOutputFormat` | none |
| RunTagMiningAnalysis | 按标签体系分析文本并输出结果 | `POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis` | `quanmiaolightapp:RunTagMiningAnalysis` | create |

两个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。目录索引见 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md)。

## 功能与模型

- **业务类型**：两个接口的 `businessType` 示例值均为 `clueMining`（线索挖掘），非必填。
- **标签体系**：通过 `tags` 数组传入，每个元素包含 `tagName`（标签名）、`tagDefinePrompt`（标签定义提示词）、`extraInfo`（额外信息）。标签定义提示词是控制打标质量的主要手段。
- **模型选择**：仅 `RunTagMiningAnalysis` 暴露 `modelId` 参数，示例值为 `qwen-max`；`GenerateOutputFormat` 不接受模型参数，由服务端决定。
- **输出形态**：`GenerateOutputFormat` 返回一段可直接拼入 Prompt 的 `outputFormat` 文本（要求模型「直接以如下 JSON 格式输出，不要输出其他内容」）；`RunTagMiningAnalysis` 的实际结果位于 `payload.output.text`，为模型输出文本（需自行解析 JSON）。

## 关键参数

### GenerateOutputFormat

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 业务空间唯一标识（路径参数），示例 `llm-xxxxxxx` |
| businessType | string | 否 | 业务类型，示例 `clueMining` |
| taskDescription | string | 否 | 任务描述，如「按照标签体系对数据进行打标」 |
| content | string | 否 | 待分析文本（用于生成更贴合的格式示例） |
| tags | array&lt;object&gt; | 是 | 标签体系列表，元素字段见上文 |

返回体核心字段：`code`（如 `successful`）、`success`、`httpStatusCode`、`message`、`requestId`，以及 `data.outputFormat`。完整字段与示例见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)。

### RunTagMiningAnalysis

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 业务空间 ID（路径参数），示例 `w-08a4a3ba7104917c` |
| content | string | 是 | 待分析文本 |
| modelId | string | 否 | 模型 ID，示例 `qwen-max` |
| businessType | string | 否 | 业务类型，示例 `clueMining` |
| taskDescription | string | 否 | 任务描述 |
| tags | array&lt;object&gt; | 否 | 标签体系列表 |
| outputFormat | string | 否 | 输出格式约束，如 `请返回如下JSON格式，{"key1":"","key2":""}` |
| apiKey | string | 否 | 集成接入的 API-KEY |
| extraInfo | string | 否 | 额外信息（标签对象内字段） |

返回体为「header + payload」结构：

- `header`：`event`（如 `task-finished`）、`errorCode`、`errorMessage`、`sessionId`、`taskId`、`traceId`。
- `payload.output.text`：模型输出文本。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`。
- 顶层 `requestId`。

字段定义与返回示例见 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)。

## 使用方式

推荐调用链：

1. 定义标签体系（`tagName` + `tagDefinePrompt`），调用 `GenerateOutputFormat` 获取 `data.outputFormat`。
2. 将上一步得到的字符串原样填入 `RunTagMiningAnalysis` 的 `outputFormat`，同时传入相同的 `tags`、`taskDescription` 与待分析 `content`。
3. 读取 `payload.output.text`，按 JSON 解析；用 `payload.usage` 做成本统计，用 `header.traceId` / `requestId` 做问题排查。

请求示例（示意，签名与 Host 由 SDK 处理）：

```http
POST /llm-xxxxxxx/quanmiao/lightapp/runTagMiningAnalysis HTTP/1.1

{
  "businessType": "clueMining",
  "modelId": "qwen-max",
  "taskDescription": "给你一条待分析文本数据，请你按照标签体系来对数据进行打标。",
  "content": "客户咨询三居室，预算 500 万，计划全款……",
  "tags": [
    { "tagName": "客户买房预算", "tagDefinePrompt": "客户明确表达的总价预算区间" },
    { "tagName": "房间数量需求", "tagDefinePrompt": "客户期望的居室数量" }
  ],
  "outputFormat": "请直接以如下JSON格式输出，不要输出其他内容：{\"客户买房预算\":\"\",\"房间数量需求\":\"\"}"
}
```

调试建议：两个接口均可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例，免去手工签名：

- `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/GenerateOutputFormat`
- `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunTagMiningAnalysis`

## 限制与注意事项

- **权限**：需在 RAM 策略中授予对应 Action；由于不支持资源级授权，`Resource` 需写 `*`。两个接口共同的错误码为 HTTP 403 / `NoPermission`（`You are not authorized to perform this action, Please check the assignment of the workspaceId.`），优先核对 `workspaceId` 是否属于当前账号/子账号有权访问的业务空间。更多错误码见错误中心 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
- **输出解析**：`outputFormat` 只是 Prompt 级约束，不保证模型 100% 输出合法 JSON，业务侧应做容错解析与重试。
- **结果判定**：`RunTagMiningAnalysis` 顶层没有 `success` 字段，需结合 `header.event`（`task-finished`）与 `header.errorCode` / `errorMessage` 判断成败，不要仅凭 HTTP 200 认定成功。

> **注意**：两篇接口文档中 `tags` 与 `content` 的必填性不一致——`GenerateOutputFormat` 中 `tags` 必填、`content` 选填；`RunTagMiningAnalysis` 中 `content` 必填、`tags` 选填。这是两个接口各自的约束，不是同一套参数表，集成时请分别校验；若 `RunTagMiningAnalysis` 不传 `tags`，则必须通过 `outputFormat` 或 `taskDescription` 明确标签，否则打标结果不可控。

> **注意**：`workspaceId` 的示例值在两篇文档中形态不同（`llm-xxxxxxx` 与 `w-08a4a3ba7104917c`）。请以控制台实际获取的业务空间 ID 为准，不要按示例前缀做格式校验。

> **注意**：`RunTagMiningAnalysis` 的「正常返回示例」中 `header.errorCode` 为 `AccessForbidden`、`errorMessage` 为「错误信息」，属于文档示例占位值，不代表成功响应的真实取值；成功场景下应以 `event=task-finished` 且无错误码为准。

> **注意**：`GenerateOutputFormat` 的 RAM 访问级别标注为 `none`，而 `RunTagMiningAnalysis` 为 `create`，与文档开头「取值为 Write/Read/List」的说明不一致。授权时以具体 Action 名称为准，不要依赖访问级别字段推断权限范围。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)



# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

妙读-生成类是百炼「全妙解决方案」中 AiMiaoBi（API 版本 `2023-08-01`）下的一组文档理解与生成接口，覆盖文档摘要、导读、脑图、改写以及评论预测等场景。所有接口均为 `POST` 调用、以 SSE 流式返回，输入可以是已入库的 `DocId`，也可以直接传入原文内容。本文汇总各接口的能力边界、公共参数与差异点，便于开发者快速选型和接入。

## 接口清单与能力

完整目录见 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md)。

| 接口 | 能力 | 请求路径 |
| --- | --- | --- |
| RunDocSummary | 单篇文章/视频/URL 的全文总结 | `POST /miaodu/stream/runDocSummary` |
| RunDocIntroduction | 单篇导读：全文总结 + 关键要点 + 章节速览（分段标题、段落摘要、位置信息） | `POST /miaodu/stream/runDocIntroduction` |
| RunMultiDocIntroduction | 多篇文档聚合摘要（总分结构：综合概述 + 关键要点及来源） | `POST /miaodu/stream/runMultiDocIntroduction` |
| RunDocBrainmap | 文章/书籍三级脑图，可控二级节点数与叶子字数 | `POST /miaodu/stream/runDocBrainmap` |
| RunBookBrainmap | 书籍脑图 | `POST /miaodu/stream/runBookBrainmap` |
| RunBookIntroduction | 书籍内容概要 + 结构化卖点、热词 | `POST /miaodu/stream/runBookIntroduction` |
| RunDocWashing | 按指定文体改写文章 | `POST /quanmiao/aimiaobi/runDocWashing` |
| RunCommentGeneration | 针对文章预测「客户之声」评论 | `POST /quanmiao/aimiaobi/runCommentGeneration` |

选型建议：只要全文总结用 RunDocSummary；需要分段结构与定位信息用 RunDocIntroduction；跨文档综述用 RunMultiDocIntroduction。详见 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)。

> **注意**：RunDocWashing 与 RunCommentGeneration 的路径前缀为 `/quanmiao/aimiaobi/`，其余接口为 `/miaodu/stream/`，不要按同一前缀拼接 URL。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 必填，百炼业务空间 ID（如 `llm-xxx`）。取值错误会返回 403 `NoPermission` |
| SessionId | string | 会话/对话 ID。除 RunDocWashing、RunCommentGeneration 为选填外，其余接口必填 |
| DocId / DocIds | string / array\<string\> | 文档标识；RunMultiDocIntroduction 使用 `DocIds` 数组 |
| CleanCache | boolean | 是否清除历史缓存，重新生成 |
| ModelName / ModelId | string | 自定义模型，取值 `quanmiao-max`、`quanmiao-plus` |

> **注意**：模型参数名不统一——`/miaodu/stream/*` 系列用 `ModelName`，RunDocWashing 与 RunCommentGeneration 用 `ModelId`；[RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) 的请求参数表中未列出模型参数，如需指定模型请以 OpenAPI Explorer 中的最新定义为准。

### 直接传入原文（优先级高于 DocId）

| 接口 | 参数名 |
| --- | --- |
| RunDocIntroduction / RunDocBrainmap | `referenceContent`（首字母小写） |
| RunDocSummary | `RecommendContent`（此时 `DocId` 为选填） |
| RunDocWashing | `ReferenceContent`（必填） |
| RunCommentGeneration | `SourceMaterial`（必填） |

> **注意**：原文内容字段在不同接口中大小写与命名均不一致（`referenceContent` / `ReferenceContent` / `RecommendContent` / `SourceMaterial`），序列化时须严格按各接口文档拼写，否则参数会被忽略并回退到 `DocId`。

### Prompt 类参数

- RunDocIntroduction：`SummaryPrompt`（总结）、`KeyPointPrompt`（要点）、`IntroductionPrompt`（导读）。
- RunMultiDocIntroduction：`SummaryPrompt`、`KeyPointPrompt`。
- RunBookIntroduction：`SummaryPrompt`、`KeyPointPrompt`。
- RunDocSummary：`Query`（自定义要求）。
- RunDocBrainmap / RunBookBrainmap / RunDocWashing：`Prompt`（附加要求，如「按英文输出」）。

### 脑图专用

`NodeNumber`（第二级节点数，示例 3）、`WordNumber`（节点文字个数，示例 20）、`ResponseFormat`（integer，示例 0，文档未给出取值含义）。返回 `Payload.Output.Content` 为脑图 JSON 字符串，需二次解析。参见 [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md)。

### 改写专用（RunDocWashing）

- `WritingTypeName`：小红书文体 / 朋友圈文体 / 专业新闻文体 / 政府公文文体 / 报纸文章文体 / 意见信文体。
- `WritingTypeRefDoc`：文体示例文章，非空时优先于 `WritingTypeName`。
- `Topic`：改写主题；`WordNumber`：目标字数。

### 评论预测专用（RunCommentGeneration）

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| NumComments | 是 | 评论条数（string） |
| SourceMaterial | 是 | 待评论文章 |
| Type | 是 | 类型占比 map，key：`emotion`/`opinion`/`interaction`/`experience`/`humor` |
| Sentiment | 是 | 情感占比 map，key：`positive`/`neutral`/`negative` |
| LengthRange | 是 | 长度占比 map，key：`short`(≤20 字)/`medium`(20–50)/`long`(50–100) |
| Length | 否 | 单条评论长度 |
| Style / AllowEmoji / ExtraInfo | 否 | 风格、是否允许表情（默认 false）、补充要求 |

占比 map 的 value 为字符串数字（如 `{"emotion":"50","opinion":"50"}`），建议各维度合计为 100。`Length` 与 `LengthRange` 同时存在时的优先级文档未说明，建议只使用 `LengthRange`。详见 [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md)。

## 使用方式

1. 在 OpenAPI Explorer（产品 `AiMiaoBi`，版本 `2023-08-01`）中调试并自动生成 SDK 示例，免去手工签名。
2. 配置 RAM 权限：Action 形如 `aimiaobi:RunDocSummary`、`aimiaobi:RunDocBrainmap`，资源类型为「全部资源」`*`，不支持资源级授权，无条件关键字与关联操作。
3. 按上表拼接路径与参数发起 `POST`，以 SSE 逐包读取。

### 返回结构

统一为 `RequestId` + `Header` + `Payload`：

- `Header`：`ErrorCode`、`ErrorMessage`、`Event`、`EventInfo`、`SessionId`、`TaskId`、`TraceId`。
- `Payload.Output`：
  - 文本类（RunDocSummary）：`Content`；
  - 流式文本类（RunDocWashing、RunCommentGeneration）：`Text`，配合顶层 `End` 判断流是否结束；
  - 导读类：`Summary`、`KeyPoint`、`Introductions[]`（含 `Title`、`Summary`、`Blocks[]` 的 `PageId`/`X`/`Y`/`Width`/`Height`/`BeginTime`/`EndTime`，用于原文定位与音视频时间轴跳转）；
  - 多文档聚合：`Summary` + `KeyPoints[]`（`KeyPoint`、`Source`）；
  - 脑图类：`Content`（JSON 字符串）。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`。

## 限制和注意事项

- **权限**：所有接口在 `WorkspaceId` 不匹配或未授权时返回 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`），排查时先核对业务空间 ID。
- **缓存**：`CleanCache=true` 会丢弃此前结果重新生成，会增加 Token 消耗；RunMultiDocIntroduction 未提供该参数。
- **多语言**：摘要、导读、脑图类接口支持多语种输入输出，可通过 Prompt（如「用英文输出」）控制。
- **脑图层级固定为三级**，仅二级节点数与叶子字数可控。
- **流式解析**：`/miaodu/stream/*` 接口需按 SSE 处理，不能按单次 JSON 响应解析；`End` 字段仅在 RunDocWashing、RunCommentGeneration 中定义。

> **注意**：各文档「正常返回示例」中的 `Header.Event` 取值不一致，甚至出现 `task-failed`（RunDocBrainmap、RunBookBrainmap）与 `task-started`、`finished`、`task-finished`、`result-generated` 混用；`ErrorCode` 示例也分别写作 `success`、`Success`、`200`。这些示例值仅为占位，实际请以 `Event` 语义与 `ErrorCode` 判断结果，不要硬编码示例字符串。

> **注意**：Token 字段类型在不同文档中标注为 `integer` 或 `long`（如 RunDocBrainmap 为 integer、RunDocSummary 为 long），建议统一按 64 位整型解析以避免溢出。

- 更多错误码参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`；接口变更以各 API 的「变更历史」为准。

## 来源文档

- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)
- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)



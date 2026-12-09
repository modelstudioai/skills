# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

妙读-生成类是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的一组内容生成接口，覆盖文档摘要、导读、脑图、改写、书籍解读和客户之声预测等场景。所有接口均以 POST 方式调用，多数走 SSE 流式返回，支持通过自定义 Prompt 控制输出语言与风格。完整接口清单见 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md)。

## 接口一览

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunDocSummary | 单篇文档全文总结 | `/miaodu/stream/runDocSummary` |
| RunDocIntroduction | 单篇文档导读（总结 + 要点 + 章节速览） | `/miaodu/stream/runDocIntroduction` |
| RunMultiDocIntroduction | 多文档聚合摘要（总分结构） | `/miaodu/stream/runMultiDocIntroduction` |
| RunDocBrainmap | 文章/书三级脑图 | `/miaodu/stream/runDocBrainmap` |
| RunBookIntroduction | 书籍概要、卖点、热词 | `/miaodu/stream/runBookIntroduction` |
| RunBookBrainmap | 书籍脑图 | `/miaodu/stream/runBookBrainmap` |
| RunDocWashing | 按指定文体改写文章 | `/quanmiao/aimiaobi/runDocWashing` |
| RunCommentGeneration | 针对文章预测用户评论 | `/quanmiao/aimiaobi/runCommentGeneration` |

> **注意**：改写与客户之声预测两个接口的路径前缀为 `/quanmiao/aimiaobi/`，其余六个为 `/miaodu/stream/`，接入时不要混用。

## 支持的模型

各接口均可选传模型参数，取值为 `quanmiao-max` 或 `quanmiao-plus`。

> **注意**：模型参数的字段名在不同接口中不一致——RunDocSummary、RunDocIntroduction、RunMultiDocIntroduction、RunDocBrainmap 使用 `ModelName`；而 [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) 和 [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) 使用 `ModelId`。RunBookIntroduction 与 RunBookBrainmap 的文档未列出模型参数。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间 ID，形如 `llm-xxxx`。
- `SessionId`（string）：会话 ID。除 RunDocWashing、RunCommentGeneration 中为可选外，其余接口均必填。
- `CleanCache`（boolean，可选）：清除该会话此前的缓存结果，多数接口支持。

### 内容输入

- 基于已上传文档：传 `DocId`（多文档接口传 `DocIds` 数组）。
- 直接传文本：RunDocIntroduction / RunDocBrainmap 支持 `referenceContent`，RunDocSummary 支持 `RecommendContent`，RunDocWashing 使用必填的 `ReferenceContent`，RunCommentGeneration 使用必填的 `SourceMaterial`。传入文本内容时优先级高于 `DocId`。

### 各接口特有参数

- **摘要/导读类**：`SummaryPrompt`、`KeyPointPrompt`、`IntroductionPrompt`（仅导读）、`Query`（仅 RunDocSummary），用于自定义总结、要点、导读的输出要求，例如"用英文输出"。
- **脑图类**（[RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md)、RunBookBrainmap）：`NodeNumber` 控制第二级节点数量，`WordNumber` 控制叶子节点字数，`Prompt` 附加要求，`ResponseFormat` 输出格式。脑图以 JSON 字符串形式在 `Payload.Output.Content` 中返回。
- **改写**（RunDocWashing）：`WritingTypeName` 指定文体（小红书文体、朋友圈文体、专业新闻文体、政府公文文体、报纸文章文体、意见信文体），`WritingTypeRefDoc` 传示例文章（非空时优先于文体名），`Topic` 主题，`WordNumber` 目标字数。
- **客户之声预测**（RunCommentGeneration）：`NumComments`（必填）评论条数；`Type`（必填）评论类型分布，key 可选 `emotion`/`opinion`/`interaction`/`experience`/`humor`；`Sentiment`（必填）情感分布，key 可选 `positive`/`neutral`/`negative`；`LengthRange`（必填）长度分布，key 可选 `short`（≤20 字）/`medium`（20–50 字）/`long`（50–100 字）。value 为百分比字符串，如 `{"positive":"50","negative":"50"}`。另有 `AllowEmoji`、`Style`、`ExtraInfo` 可选项。

## 使用方式

1. 获取 `WorkspaceId`，为 RAM 用户授予对应 Action 权限（如 `aimiaobi:RunDocSummary`，资源类型为全部资源 `*`）。
2. 以 POST 调用对应路径，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。
3. 解析流式响应。响应结构统一为 `Header` + `Payload`：
   - `Header`：`Event`（事件类型，如 `task-started`、`finished`、`result-generated`）、`ErrorCode`、`ErrorMessage`、`SessionId`、`TaskId`、`TraceId`。
   - `Payload.Output`：生成结果。摘要类返回 `Summary`/`KeyPoints`；导读类额外返回 `Introductions` 分段数组（含标题、段落摘要及 `Blocks` 位置信息：页号、坐标、起止时间）；脑图类返回 `Content`（JSON 字符串）；改写与评论返回 `Text`。
   - `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`，用于计量。
4. RunDocWashing 与 RunCommentGeneration 的响应顶层带 `End` 布尔字段标识流是否结束。

若只需全文总结，用 RunDocSummary 即可；需要要点与章节速览时用 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)；跨多篇内容综合概述用 [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md)。

## 限制和注意事项

- 权限不足时返回 HTTP 403 / `NoPermission`，通常是 `WorkspaceId` 赋值错误或未授权，先检查该参数。
- 多语言输入输出均支持，可通过 Prompt 类参数指定输出语言。
- `DocId` 的必填性因接口而异：RunDocIntroduction、RunMultiDocIntroduction（`DocIds`）、RunDocBrainmap、书籍类接口必填；RunDocSummary 中可选（可用 `RecommendContent` 替代）。
- 相同会话重复调用可能命中缓存，需要重新生成时传 `CleanCache=true`。

> **注意**：部分原始文档的返回示例存在自相矛盾之处，例如 RunDocBrainmap、RunBookBrainmap 的"正常返回示例"中 `Event` 为 `task-failed`，RunMultiDocIntroduction 示例中 `ErrorCode` 为 `200` 但 `ErrorMessage` 为 "Message does not exist."。这些应为文档示例笔误，实际开发请以 `Event` 与 `ErrorCode` 的真实语义判断任务状态，不要照抄示例值做成功判定。

## 来源文档

- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)



# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

妙读（AiMiaoBi）生成类 API 是百炼平台全妙解决方案中面向文档/书籍内容理解与生成的接口集合，API 版本为 `2023-08-01`。该目录下的接口覆盖摘要、导读、脑图、改写、客户之声预测等场景，均以 SSE 流式方式返回结果，支持多语言输入输出。完整接口清单见 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md)。

## 接口一览

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunMultiDocIntroduction | 多文档聚合摘要（总分结构：综合概述 + 关键要点） | `POST /miaodu/stream/runMultiDocIntroduction` |
| RunDocIntroduction | 单文档导读（全文总结 + 关键要点 + 章节速览） | `POST /miaodu/stream/runDocIntroduction` |
| RunDocSummary | 单文档摘要（仅全文总结） | `POST /miaodu/stream/runDocSummary` |
| RunDocBrainmap | 文章/书籍三级脑图 | `POST /miaodu/stream/runDocBrainmap` |
| RunBookIntroduction | 书籍概要、结构化卖点与热词 | `POST /miaodu/stream/runBookIntroduction` |
| RunBookBrainmap | 书籍脑图 | `POST /miaodu/stream/runBookBrainmap` |
| RunDocWashing | 按指定文体改写文章 | `POST /quanmiao/aimiaobi/runDocWashing` |
| RunCommentGeneration | 针对文章预测用户评论（客户之声） | `POST /quanmiao/aimiaobi/runCommentGeneration` |

选型建议：只需要全文总结时用 [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md)；需要分段标题、段落摘要及位置信息（页号、坐标、时间戳）时用 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)；跨多篇内容做综合概述时用 [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md)。

> **注意**：多数接口路径前缀为 `/miaodu/stream/`，但 RunDocWashing 和 RunCommentGeneration 使用 `/quanmiao/aimiaobi/` 前缀，接入时不要统一拼接路径。

## 支持的模型

各接口均可通过可选参数指定模型，取值为 `quanmiao-max` 或 `quanmiao-plus`。

> **注意**：模型参数命名不一致——摘要/导读/脑图类接口使用 `ModelName`，而 RunDocWashing 和 RunCommentGeneration 使用 `ModelId`。另外 RunBookIntroduction 的请求参数中未列出模型选择参数。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间 ID，所有接口均需提供。
- `SessionId`（string）：会话 ID。在摘要/导读/脑图类接口中必填；在 RunDocWashing、RunCommentGeneration 中可选。
- `CleanCache`（boolean，可选）：清除之前的缓存结果，多数生成接口支持。

### 内容来源参数

- `DocId` / `DocIds`：已上传文档的 ID。RunMultiDocIntroduction 接收 `DocIds` 数组；其余单文档接口接收 `DocId`。
- 直接传入文本可绕过 DocId：
  - RunDocIntroduction：`referenceContent`（非空时优先于 DocId）
  - RunDocBrainmap：`referenceContent`（优先级高于 DocId）
  - RunDocSummary：`RecommendContent`（此时 DocId 可选）
  - RunDocWashing：`ReferenceContent`（必填）
  - RunCommentGeneration：`SourceMaterial`（必填）

> **注意**：直传文本的参数名大小写不统一（`referenceContent` vs `ReferenceContent` vs `RecommendContent`），请以各接口文档为准。

### 自定义 Prompt

- 摘要/导读类：`SummaryPrompt`（总结要求）、`KeyPointPrompt`（关键点要求）、`IntroductionPrompt`（导读要求，仅 RunDocIntroduction）。
- 脑图类：`Prompt`（如"请按英文输出"）。
- RunDocSummary 使用 `Query` 作为自定义要求。

### 脑图专属参数

[RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) 与 RunBookBrainmap 支持：

- `NodeNumber`（integer）：第二级节点数量。
- `WordNumber`（integer）：叶子节点文字个数。
- `ResponseFormat`（integer）：响应格式控制（示例值 `0`，文档未给出取值说明）。

脑图结果在 `Payload.Output.Content` 中以 JSON 字符串形式返回，需二次解析。

### 改写专属参数（RunDocWashing）

- `WritingTypeName`：目标文体，如小红书文体、朋友圈文体、专业新闻文体、政府公文文体、报纸文章文体、意见信文体。
- `WritingTypeRefDoc`：文体示例文章，非空时优先于 `WritingTypeName`。
- `Topic`：改写主题；`WordNumber`：目标字数；`Prompt`：附加要求。

### 评论生成专属参数（RunCommentGeneration）

详见 [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md)。核心必填项：

- `NumComments`（string）：评论条数。
- `Type`（object）：评论类型占比，key 可选 `emotion` / `opinion` / `interaction` / `experience` / `humor`，如 `{"emotion":"50","opinion":"50"}`。
- `Sentiment`（object）：情感倾向占比，key 可选 `positive` / `neutral` / `negative`。
- `LengthRange`（object）：长度分布，key 可选 `short`（≤20 字）/ `medium`（20–50 字）/ `long`（50–100 字）。

可选：`Style`（风格）、`AllowEmoji`（默认 false）、`ExtraInfo`（补充要求）、`Length`（单条评论长度）。

## 使用方式

1. 获取 WorkspaceId，并为目标 RAM 用户/角色授予对应权限点（如 `aimiaobi:RunDocSummary`），资源类型为全部资源（`*`），无条件关键字与关联操作。
2. 以 POST 方式调用对应路径，可在 OpenAPI Explorer 中在线调试并自动生成 SDK 示例代码。
3. 处理 SSE 流式响应。响应结构统一为：
   - `Header`：包含 `Event`（事件类型，如 `task-started`、`result-generated`、`finished`、`task-finished`）、`ErrorCode`、`ErrorMessage`、`SessionId`、`TaskId`、`TraceId`。
   - `Payload.Output`：生成结果。摘要类为 `Summary` / `KeyPoints` / `Content`；导读类为 `Introductions`（含 `Title`、`Summary`、`Blocks` 位置信息）；改写与评论类为 `Text`；脑图类为 `Content`（JSON 字符串）。
   - `Payload.Usage`：`InputTokens` / `OutputTokens` / `TotalTokens` 用量统计。
4. RunDocWashing 与 RunCommentGeneration 额外返回顶层 `End`（boolean）标识流是否结束。

## 限制和注意事项

- 权限错误：HTTP 403 `NoPermission` 通常由 `WorkspaceId` 赋值错误导致，请优先检查该参数。更多错误码参见 AiMiaoBi 错误中心。
- RunMultiDocIntroduction 的 `DocIds`、`SessionId` 均为必填，且不支持直传文本，只能引用已有文档 ID。
- RunBookIntroduction / RunBookBrainmap 必须提供 `DocId`，不支持直传文本。
- 导读返回的 `Blocks` 位置信息（`PageId`、`X/Y`、`Width/Height`、`BeginTime/EndTime`）可用于 PDF 页面定位或音视频时间轴对齐。

> **注意**：部分文档的"正常返回示例"存在自相矛盾之处——RunDocBrainmap 与 RunBookBrainmap 的示例中 `Event` 为 `task-failed` 但 `ErrorCode` 为 `success`；RunMultiDocIntroduction 示例中 `ErrorCode` 为 `200` 而其他接口为 `"success"`。判断任务成败时应以 `ErrorCode`/`ErrorMessage` 为准，不要依赖示例中的 `Event` 字面值。

> **注意**：Usage 中 Token 字段类型在不同文档中标注不一致（`long` vs `integer`），反序列化时建议按 64 位整数处理。

## 来源文档

- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)
- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)



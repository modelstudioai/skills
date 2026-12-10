# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

妙读（AiMiaoBi `2023-08-01`）生成类 API 提供面向文档、书籍和在线内容的一组文本生成能力，包括摘要、导读、脑图、改写和客户之声预测。所有接口均通过百炼业务空间（WorkspaceId）鉴权，以 SSE 流式方式返回结果，适用于构建阅读辅助、内容加工和舆情模拟类应用。完整接口清单见 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md)。

## 接口一览

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunDocSummary | 单篇全文总结 | `POST /miaodu/stream/runDocSummary` |
| RunDocIntroduction | 导读：总结 + 要点 + 章节速览 | `POST /miaodu/stream/runDocIntroduction` |
| RunMultiDocIntroduction | 多篇聚合摘要（总分结构） | `POST /miaodu/stream/runMultiDocIntroduction` |
| RunDocBrainmap | 文章/书三级脑图 | `POST /miaodu/stream/runDocBrainmap` |
| RunBookBrainmap | 书籍脑图 | `POST /miaodu/stream/runBookBrainmap` |
| RunBookIntroduction | 书籍简介 + 卖点 + 分段信息 | `POST /miaodu/stream/runBookIntroduction` |
| RunDocWashing | 按指定文体改写 | `POST /quanmiao/aimiaobi/runDocWashing` |
| RunCommentGeneration | 客户之声（评论）预测 | `POST /quanmiao/aimiaobi/runCommentGeneration` |

> **注意**：多数接口位于 `/miaodu/stream/` 前缀下，但 RunDocWashing 与 RunCommentGeneration 使用 `/quanmiao/aimiaobi/` 前缀，接入时不要统一拼接路径。

## 支持的模型

各接口的模型参数示例值均为 `quanmiao-max`、`quanmiao-plus`，可按效果/成本需求选择。

> **注意**：模型参数命名不一致——RunDocSummary、RunDocIntroduction、RunMultiDocIntroduction、RunDocBrainmap 使用 `ModelName`；而 [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) 和 RunCommentGeneration 使用 `ModelId`。RunBookBrainmap、RunBookIntroduction 未列出模型参数。

## 关键参数

### 公共参数

- `WorkspaceId`（string，必填）：百炼业务空间 ID，形如 `llm-xxxx`。
- `SessionId`（string）：会话 ID。在 Doc/Book 系列中为必填；在 RunDocWashing、RunCommentGeneration 中为可选。
- `CleanCache`（boolean，可选）：清除该会话此前的缓存结果，重新生成。

### 内容输入方式

- **DocId 模式**：传入已上传文档的 ID（`DocId`，多文档接口为 `DocIds` 数组）。
- **直传文本模式**：部分接口支持直接传内容，且优先级高于 DocId：
  - RunDocIntroduction / RunDocBrainmap：`referenceContent`（注意小写开头）
  - RunDocSummary：`RecommendContent`
  - RunDocWashing：`ReferenceContent`（必填）
  - RunCommentGeneration：`SourceMaterial`（必填）

> **注意**：直传文本字段在不同接口中大小写和命名不统一（`referenceContent` vs `ReferenceContent` vs `RecommendContent`），请以各接口文档为准。另外 [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) 中 `DocId` 标记为非必填，与其他 Doc 系列接口（必填）不同，实际使用时应保证 DocId 与直传内容至少提供其一。

### 各接口特有参数

- **Prompt 定制**：RunDocIntroduction 支持 `SummaryPrompt` / `KeyPointPrompt` / `IntroductionPrompt` 分别控制总结、要点、章节导读；RunMultiDocIntroduction 支持 `SummaryPrompt` / `KeyPointPrompt`；脑图类接口用单一 `Prompt`。可用于指定输出语言（如"用英文输出"）。
- **脑图控制**（RunDocBrainmap / RunBookBrainmap）：`NodeNumber` 控制第二级节点数量，`WordNumber` 控制叶子节点字数，`ResponseFormat`（integer）控制返回格式。输出为 JSON 字符串（`Payload.Output.Content`），需自行解析渲染。
- **改写控制**（RunDocWashing）：`WritingTypeName` 指定文体（小红书文体、朋友圈文体、专业新闻文体、政府公文文体、报纸文章文体、意见信文体）；`WritingTypeRefDoc` 传示例文章时优先于文体名；另有 `Topic`、`WordNumber`、`Prompt`。
- **评论生成**（[RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md)）：
  - `NumComments`（必填）：评论条数；`Length`：单条长度；`AllowEmoji`：是否允许表情，默认 false。
  - `Type`（必填，object）：类型配比，key 为 `emotion` / `opinion` / `interaction` / `experience` / `humor`，值为百分比字符串，如 `{"emotion":"50","opinion":"50"}`。
  - `Sentiment`（必填，object）：情感配比，key 为 `positive` / `neutral` / `negative`。
  - `LengthRange`（必填，object）：长度分布，key 为 `short`（≤20 字）/ `medium`（20–50 字）/ `long`（50–100 字）。

## 使用方式

1. 获取 WorkspaceId 并配置 RAM 权限。每个接口对应独立的 Action（如 `aimiaobi:RunDocSummary`），资源类型为全部资源（`*`），不支持资源级授权。
2. 以 POST 调用对应路径，可在 OpenAPI Explorer 中在线调试并自动生成 SDK 示例代码。
3. 按 SSE 流式消费响应。响应结构统一为：
   - `Header`：`Event`（事件类型）、`ErrorCode` / `ErrorMessage`、`SessionId`、`TaskId`、`TraceId`。
   - `Payload.Output`：生成结果。摘要/脑图为 `Content` 或 `Summary`+`KeyPoints`；导读类含 `Introductions` 数组（每段 `Title`、`Summary` 及 `Blocks` 位置信息：页号、坐标、宽高、起止时间，可用于原文定位与音视频跳转）；改写/评论为 `Text`。
   - `Payload.Usage`：`InputTokens` / `OutputTokens` / `TotalTokens`，用于计量。
4. 若仅需全文总结，用 RunDocSummary；需要结构化导读（分段+要点）时用 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)，避免不必要的开销。

## 限制和注意事项

- **权限错误**：所有接口共用错误码 `403 NoPermission`（"You are not authorized to perform this action."），通常由 WorkspaceId 赋值错误或 RAM 授权缺失导致。更多错误码见 AiMiaoBi 错误中心。
- **事件语义**：`Event` 取值在各接口示例中不统一（`task-started`、`finished`、`task-finished`、`result-generated`、`task-failed` 等），客户端应按流式协议处理事件而非硬编码单一取值。

> **注意**：RunDocBrainmap 与 RunBookBrainmap 的"正常返回示例"中 `Event` 为 `task-failed`，与 `ErrorCode: success` 矛盾，疑为文档示例错误；判断成功与否应以 ErrorCode 为准。此外 RunMultiDocIntroduction 示例中 `ErrorCode` 为数字 `200`，而其他接口为字符串 `success`，解析时需兼容两种形式。

- **缓存行为**：同一 SessionId 下的结果可能被缓存，修改 Prompt 后若不生效，可设置 `CleanCache=true` 强制重新生成。
- **多语言**：摘要、导读、脑图类接口支持多语言输入输出，通过 Prompt 指定目标语言即可。
- RunBookIntroduction 不支持直传文本，必须提供书籍 `DocId`；其返回的 `KeyPoint` 语义为"书籍卖点"，与导读接口中的"关键要点"含义不同。

## 来源文档

- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)



# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

妙读（AiMiaoBi）生成类 API 是百炼平台全妙解决方案中面向文档/书籍内容理解与生成的接口集合，API 版本为 `2023-08-01`。该目录下的接口覆盖摘要、导读、脑图、改写和客户之声预测等场景，均以 SSE 流式方式返回结果，支持多语言输入输出和自定义 Prompt。本文汇总各接口的能力边界、公共参数约定与调用差异，便于开发者快速选型和集成。

## 接口总览

完整接口清单见 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md)，共 8 个接口：

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunDocSummary | 单篇全文总结 | `POST /miaodu/stream/runDocSummary` |
| RunDocIntroduction | 导读（总结 + 要点 + 章节速览） | `POST /miaodu/stream/runDocIntroduction` |
| RunMultiDocIntroduction | 多篇聚合摘要（总分结构） | `POST /miaodu/stream/runMultiDocIntroduction` |
| RunDocBrainmap | 文章/书三级脑图 | `POST /miaodu/stream/runDocBrainmap` |
| RunBookIntroduction | 书籍概要 + 卖点/热词 | `POST /miaodu/stream/runBookIntroduction` |
| RunBookBrainmap | 书籍脑图 | `POST /miaodu/stream/runBookBrainmap` |
| RunDocWashing | 指定文体改写 | `POST /quanmiao/aimiaobi/runDocWashing` |
| RunCommentGeneration | 客户之声（评论）预测 | `POST /quanmiao/aimiaobi/runCommentGeneration` |

> **注意**：多数接口位于 `/miaodu/stream/` 路径下，但 `RunDocWashing` 与 `RunCommentGeneration` 使用 `/quanmiao/aimiaobi/` 前缀，且响应结构不同（顶层含 `End` 字段、无 `ErrorCode`）。封装统一客户端时需区分处理。

### 选型建议

- 只需全文总结 → `RunDocSummary`；需要分段标题、段落摘要及原文位置信息（页码/坐标/时间戳）→ [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)。
- 多篇文章/视频/URL 的综合概述与关键要点 → `RunMultiDocIntroduction`，其 `KeyPoints` 数组带 `Source` 溯源字段。
- 结构化脑图（JSON）→ `RunDocBrainmap` / `RunBookBrainmap`，可控制第二级节点数与叶子节点字数。

## 支持的模型

所有接口均可通过模型参数指定 `quanmiao-max` 或 `quanmiao-plus`，不传时使用默认模型。

> **注意**：模型参数命名不一致——摘要/导读/脑图类接口使用 `ModelName`，而 `RunDocWashing` 和 `RunCommentGeneration` 使用 `ModelId`，取值相同。跨接口复用配置时需注意字段名映射。

## 公共参数与约定

### 请求侧

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 必填，百炼业务空间 ID（形如 `llm-xxx`），所有接口一致 |
| `SessionId` | 会话 ID。摘要/导读/脑图类接口必填；`RunDocWashing`、`RunCommentGeneration` 中可选 |
| `DocId` / `DocIds` | 已上传文档的 ID；`RunMultiDocIntroduction` 接收字符串数组 `DocIds` |
| `CleanCache` | boolean，是否清除之前的缓存结果，重新生成 |
| 自定义 Prompt | 各接口字段不同：`Query`（Summary）、`SummaryPrompt`/`KeyPointPrompt`/`IntroductionPrompt`（Introduction）、`Prompt`（Brainmap/Washing） |

直接传入文本内容的参数（优先级高于 `DocId`）：

- `RunDocIntroduction` / `RunDocBrainmap`：`referenceContent`（小写开头）
- `RunDocSummary`：`RecommendContent`
- `RunDocWashing`：`ReferenceContent`（必填）
- `RunCommentGeneration`：`SourceMaterial`（必填）

> **注意**：同语义参数在不同接口中大小写和命名不统一（`referenceContent` vs `ReferenceContent` vs `RecommendContent`），序列化时请严格按各接口文档拼写，不要自行归一化。另外 `RunDocSummary` 的 `DocId` 为可选，与其他导读类接口（必填）不同。

### 响应侧

`/miaodu/stream/*` 接口的响应统一为三段结构：

```json
{
  "RequestId": "...",
  "Header": {
    "ErrorCode": "success",
    "Event": "task-started",
    "SessionId": "...", "TaskId": "...", "TraceId": "..."
  },
  "Payload": {
    "Output": { "...": "各接口不同的输出体" },
    "Usage": { "InputTokens": 100, "OutputTokens": 100, "TotalTokens": 200 }
  }
}
```

- `Header.Event` 为 SSE 事件类型，观测到的取值包括 `task-started`、`finished`、`task-finished`、`result-generated`、`task-failed`，客户端应以事件驱动方式消费流并处理失败事件。
- `Payload.Usage` 返回 Token 用量，可用于计费统计。
- 输出体差异：Summary/Brainmap 为 `Content` 字符串（脑图为 JSON 字符串，需二次解析）；Introduction 为 `Summary` + `KeyPoint` + `Introductions[]`（含 `Blocks` 位置信息：`PageId`、`X/Y/Width/Height`、`BeginTime/EndTime`）；Washing/CommentGeneration 为 `Text`，并以顶层 `End` 标识流结束。

## 各接口特有关键参数

### RunDocBrainmap / RunBookBrainmap

参见 [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md)：

- `NodeNumber`：第二级节点数量（示例值 3）
- `WordNumber`：节点文字个数（示例值 20）
- `ResponseFormat`：integer，文档未给出取值说明，示例为 `0`
- `RunDocBrainmap` 额外支持 `referenceContent` 直传内容；`RunBookBrainmap` 仅支持 `DocId`

### RunDocWashing

- `WritingTypeName`：目标文体，可选值包括小红书文体、朋友圈文体、专业新闻文体、政府公文文体、报纸文章文体、意见信文体
- `WritingTypeRefDoc`：文体示例文章，非空时优先于 `WritingTypeName`
- `Topic`：改写主题；`WordNumber`：目标字数

### RunCommentGeneration

参见 [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md)，通过三个百分比分布对象控制评论构成（key 为枚举、value 为占比字符串）：

- `Type`（必填）：`emotion` / `opinion` / `interaction` / `experience` / `humor`
- `Sentiment`（必填）：`positive` / `neutral` / `negative`
- `LengthRange`（必填）：`short`（≤20 字）/ `medium`（20–50 字）/ `long`（50–100 字）
- `NumComments`（必填，string 类型）、`AllowEmoji`（默认 false）、`Style`、`ExtraInfo`

> **注意**：`NumComments`、`Length` 及各分布对象的 value 均为 string 而非数值类型；同时存在 `Length`（单条评论长度）与 `LengthRange`（长度分布）两个参数，文档未说明二者冲突时的优先级，建议只使用 `LengthRange`。

## 使用方式

1. **鉴权**：使用阿里云 AK 签名调用，可在 OpenAPI Explorer 在线调试并自动生成 SDK 示例代码。RAM 授权 Action 为 `aimiaobi:<接口名>`（如 `aimiaobi:RunDocSummary`），资源类型为全部资源（`*`），不支持资源级授权。
2. **准备内容**：先上传文档获得 `DocId`，或对支持的接口直接传入文本内容参数。
3. **发起请求**：`POST` 对应路径，携带 `WorkspaceId`、`SessionId` 及业务参数，按 SSE 流式读取响应，依据 `Event` / `End` 判断任务状态与结束。
4. **错误处理**：常见错误为 HTTP 403 `NoPermission`（"You are not authorized to perform this action."），通常由 `WorkspaceId` 赋值错误或 RAM 权限缺失导致；更多错误码见 AiMiaoBi 错误中心。

## 限制与注意事项

- 所有接口均为流式生成接口，客户端需实现 SSE 消费逻辑，不能按普通同步 JSON 接口处理。
- 脑图输出的 `Content` 是 JSON 字符串（非对象），需自行反序列化后渲染。
- `CleanCache=true` 会丢弃缓存重新生成，会增加 Token 消耗与延迟；重复请求同一文档时建议保留缓存。
- 多语言输出通过自定义 Prompt 控制（如"用英文输出"），无独立的语言参数。

> **注意**：部分原始文档的"正常返回示例"中 `Event` 为 `task-failed`（如 RunDocBrainmap、RunBookBrainmap），与示例语义矛盾，应为文档笔误；实际集成时请以 `ErrorCode` 与事件语义联合判断成功与否，勿直接复制示例中的事件值作为成功标志。

## 来源文档

- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)



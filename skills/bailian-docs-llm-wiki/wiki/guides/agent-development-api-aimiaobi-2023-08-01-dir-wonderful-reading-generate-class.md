# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

本页汇总 AiMiaoBi（全妙/妙读）`2023-08-01` 版本下「妙读-生成类」目录的 8 个 API，涵盖文档摘要、导读、脑图、书籍简介、改写与客户之声预测。这些接口均为 POST + SSE 流式返回，输入可以是已上传的文档 ID，也可以直接传入原文内容。以下内容面向集成开发者，聚焦路径、参数差异与调用注意事项。

## 接口总览

目录索引见 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md)。

| 接口 | 请求路径 | 功能 | 主要输出字段 |
| --- | --- | --- | --- |
| RunMultiDocIntroduction | `POST /miaodu/stream/runMultiDocIntroduction` | 多文档/视频/URL 聚合摘要（总分结构） | `Output.Summary`、`Output.KeyPoints[]`（含 `Source`） |
| RunDocIntroduction | `POST /miaodu/stream/runDocIntroduction` | 单文档导读：全文总结 + 关键要点 + 章节速览 | `Output.Summary`、`Output.KeyPoint`、`Output.Introductions[]` |
| RunDocSummary | `POST /miaodu/stream/runDocSummary` | 单文档全文总结 | `Output.Content` |
| RunDocBrainmap | `POST /miaodu/stream/runDocBrainmap` | 文章/书籍三级脑图 | `Output.Content`（脑图 JSON 字符串） |
| RunBookIntroduction | `POST /miaodu/stream/runBookIntroduction` | 书籍简介 + 结构化卖点/热词 | `Output.Summary`、`Output.KeyPoint`、`Output.Introductions[]` |
| RunBookBrainmap | `POST /miaodu/stream/runBookBrainmap` | 书籍脑图 | `Output.Content` |
| RunDocWashing | `POST /quanmiao/aimiaobi/runDocWashing` | 按指定文体改写文章 | `Output.Text` |
| RunCommentGeneration | `POST /quanmiao/aimiaobi/runCommentGeneration` | 预测用户评论（客户之声） | `Output.Text` |

> **注意**：路径前缀不统一。摘要/导读/脑图/书籍类走 `/miaodu/stream/`，而 [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) 与 RunCommentGeneration 走 `/quanmiao/aimiaobi/`。不要按同一模板拼接 URL。

## 通用约定

- **鉴权**：RAM Action 为 `aimiaobi:<接口名>`，访问级别 `get`，资源类型为「全部资源」（`*`），无条件关键字与关联操作。
- **WorkspaceId**：所有接口必填，百炼业务空间标识（如 `llm-2setzb9x4ewsd`）。取值错误会直接返回 `403 NoPermission`。
- **SessionId**：会话/通道 ID。除 RunDocWashing、RunCommentGeneration 为选填外，其余接口均为必填。
- **响应结构**：统一为 `RequestId` + `Header`（`ErrorCode`/`ErrorMessage`/`Event`/`EventInfo`/`SessionId`/`TaskId`/`TraceId`）+ `Payload`（`Output` + `Usage`）。
- **Usage**：`InputTokens` / `OutputTokens` / `TotalTokens`，用于计费与用量统计。
- **流式结束判定**：RunDocWashing、RunCommentGeneration 额外返回顶层 `End`（boolean）；其余接口通过 `Header.Event` 判断（如 `task-started`、`result-generated`、`finished`、`task-failed`）。
- **调试**：可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`）直接运行并生成 SDK 示例，免手工签名。

## 关键参数

### 内容来源与优先级

| 接口 | 文档入参 | 直接传文本的入参 | 优先级 |
| --- | --- | --- | --- |
| RunMultiDocIntroduction | `DocIds`（array，必填） | 不支持 | — |
| RunDocIntroduction | `DocId`（必填） | `referenceContent` | 文本非空时优先于 `DocId` |
| RunDocBrainmap | `DocId`（必填） | `referenceContent` | 文本优先于 `docId` |
| RunDocSummary | `DocId`（**选填**） | `RecommendContent` | 二者至少提供其一 |
| RunBookIntroduction / RunBookBrainmap | `DocId`（必填） | 不支持 | — |
| RunDocWashing | 不支持 | `ReferenceContent`（必填） | — |
| RunCommentGeneration | 不支持 | `SourceMaterial`（必填） | — |

> **注意**：文本入参命名在不同接口间不一致（`referenceContent` 小写开头、`RecommendContent`、`ReferenceContent`、`SourceMaterial`），且 [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) 的 `DocId` 标注为选填，而同类导读/脑图接口为必填。序列化时请严格按各接口文档的大小写拼写，勿复用同一 DTO。

### 模型选择

- 支持 `quanmiao-max`、`quanmiao-plus`。
- 参数名：RunMultiDocIntroduction / RunDocIntroduction / RunDocSummary / RunDocBrainmap 使用 **`ModelName`**；RunDocWashing / RunCommentGeneration 使用 **`ModelId`**。
- RunBookIntroduction、RunBookBrainmap 未暴露模型参数，使用服务默认模型。

### Prompt 与生成控制

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `SummaryPrompt` | MultiDoc / DocIntroduction / BookIntroduction | 总结部分自定义要求，如「用英文输出」 |
| `KeyPointPrompt` | MultiDoc / DocIntroduction / BookIntroduction | 关键要点自定义要求 |
| `IntroductionPrompt` | RunDocIntroduction | 导读（章节速览）自定义要求 |
| `Query` | RunDocSummary | 自定义要求，如「请总结一下这篇文档」 |
| `Prompt` | DocBrainmap / BookBrainmap / DocWashing | 附加要求提示词 |
| `CleanCache` | DocIntroduction / DocSummary / DocBrainmap / BookIntroduction / BookBrainmap | 是否清除历史缓存，重新生成 |
| `NodeNumber` | DocBrainmap / BookBrainmap | 脑图第二级节点数量，如 `3` |
| `WordNumber` | DocBrainmap / BookBrainmap（节点字数）；DocWashing（改写后总字数） | 语义随接口不同 |
| `ResponseFormat` | DocBrainmap / BookBrainmap | integer，示例 `0`，原文未给出取值说明 |
| `WritingTypeName` / `WritingTypeRefDoc` | RunDocWashing | 文体名（小红书/朋友圈/专业新闻/政府公文/报纸文章/意见信）或示例文章；示例文章非空时优先 |
| `Topic` | RunDocWashing | 改写主题 |

### RunCommentGeneration 专有参数

- `NumComments`（string，必填）：评论条数。
- `Type`（object，必填）：评论类型占比，key 取 `emotion` / `opinion` / `interaction` / `experience` / `humor`，例 `{"emotion":"50","opinion":"50"}`。
- `Sentiment`（object，必填）：情感占比，key 取 `positive` / `neutral` / `negative`。
- `LengthRange`（object，必填）：长度分布，key 取 `short`（≤20 字）/ `medium`（20–50 字）/ `long`（50–100 字）。
- `Length`（string，选填）：单条评论长度；`Style`（选填）：风格，如「积极正面」；`AllowEmoji`（boolean，默认 `false`）；`ExtraInfo`：补充要求。

> **注意**：`Length` 与 `LengthRange` 同时存在且原文未说明二者冲突时的优先级；建议只用 `LengthRange` 控制长度分布，避免歧义。占比类 object 的 value 在文档示例中均为字符串（如 `"50"`），请按字符串传递。

## 使用方式

1. 获取业务空间 ID（WorkspaceId），并为 RAM 用户/角色授予对应 `aimiaobi:Run*` 权限。
2. 若使用 `DocId` / `DocIds`，先通过妙读文档上传/解析接口拿到文档 ID；若直接传文本，则填写该接口对应的文本入参。
3. 自行生成并维护 `SessionId`（UUID 形式），同一会话复用可命中缓存；需要强制重算时置 `CleanCache=true`。
4. 以 POST 发起请求并按 SSE 逐包读取，累积 `Payload.Output`，直到 `End=true` 或收到终态 `Event`。
5. 累加各包 `Usage` 或取终态包的用量做统计。

请求体示例（RunDocIntroduction，直接传文本）：

```json
{
  "WorkspaceId": "llm-2setzb9x4ewsd",
  "SessionId": "a3b5eb35-6b28-4cf9-ac09-1dec25ab4df6",
  "DocId": "12345",
  "referenceContent": "要进行导读的内容",
  "SummaryPrompt": "用英文输出",
  "CleanCache": true,
  "ModelName": "quanmiao-plus"
}
```

响应包示例（RunDocBrainmap）：

```json
{
  "Header": {
    "ErrorCode": "success",
    "Event": "task-failed",
    "SessionId": "07181f55-2311-48af-8048-132a77dee020",
    "TaskId": "161816",
    "TraceId": "6427cdf4-2ffe-4d05-b0ef-c4adceea90f4"
  },
  "Payload": {
    "Output": { "Content": "{\"xxxx\":\"xxx\"}" },
    "Usage": { "InputTokens": 65, "OutputTokens": 100, "TotalTokens": 165 }
  },
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5"
}
```

## 输出结构要点

- **导读/书籍简介的分段定位**：`Introductions[]` 中每段含 `Title`、`Summary`、`StartPageId` 与 `Blocks[]`；`Blocks` 提供 `PageId`、`X`/`Y`/`Width`/`Height` 以及 `BeginTime`/`EndTime`，可用于 PDF 高亮或音视频时间轴跳转。详见 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)。
- **脑图**：`Output.Content` 是 JSON **字符串**（三级结构），需二次 `JSON.parse` 后渲染，不要当作对象直接取字段。
- **聚合摘要**：`KeyPoints[]` 每项含 `KeyPoint` 与 `Source`，可用于溯源展示。
- **字段语义差异**：`KeyPoint` 在 RunDocIntroduction 中是「关键要点」（分号分隔的字符串），在 [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) 中是「书籍卖点」。

## 限制与注意事项

- **能力选型**：只需全文总结时用 RunDocSummary，成本更低；需要章节速览与定位信息时才用 RunDocIntroduction。多来源聚合只能用 RunMultiDocIntroduction（`DocIds` 数组，不支持直接传文本）。
- **多语言**：摘要、导读、聚合摘要、脑图均支持多语言输入输出，通过对应 Prompt（如「按英文输出」）控制。
- **缓存**：`CleanCache` 仅在部分接口提供；RunMultiDocIntroduction、RunDocWashing、RunCommentGeneration 无该参数，重复调用会重复计费。
- **权限错误**：所有接口共同的显式错误码为 `403 NoPermission`（`You are not authorized to perform this action.`），排查方向为 WorkspaceId 赋值与 RAM 授权。完整错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **未文档化字段**：`ResponseFormat` 无取值说明，`RunBookIntroduction` 的 `Introductions` 子字段无描述，集成时建议做容错解析。

> **注意**：各接口 `Header.ErrorCode` 的示例值不一致——RunMultiDocIntroduction 为 `200`，多数接口为 `success`，RunBookBrainmap 为 `Success`（首字母大写）。判断成功时请做大小写无关比较，或同时兼容数字码与字符串码，不要硬编码单一字面量。

> **注意**：RunDocBrainmap 与 RunBookBrainmap 的「正常返回示例」中 `Event` 取值为 `task-failed`，与「正常」语义矛盾，属文档示例遗留问题。实际实现应以 `ErrorCode`/`ErrorMessage` 与流结束标志共同判定结果，不要以示例中的 `Event` 值作为成功依据。

> **注意**：`Usage` 中 Token 字段类型在不同文档间标注为 `long` 或 `integer`，且部分描述存在笔误（「总 oken 数量」）。反序列化时统一按 64 位整型处理更安全。

## 来源文档

- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)



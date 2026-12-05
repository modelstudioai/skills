# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

妙读（AiMiaoBi）生成类 API 是百炼平台全妙解决方案中面向文档/书籍内容理解与生成的接口集合，API 版本为 `2023-08-01`。该目录共包含 8 个接口，覆盖摘要、导读、脑图、改写和客户之声预测等场景，均以 POST + SSE 流式方式返回结果。本文汇总各接口的能力边界、公共参数约定与差异点，便于开发者快速选型和接入。

## 接口总览

完整接口清单见 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md)。

| 接口 | 功能 | 输入对象 | 请求路径 |
| --- | --- | --- | --- |
| RunDocSummary | 全文总结（纯摘要） | 单篇文章 / 视频 / URL | `/miaodu/stream/runDocSummary` |
| RunDocIntroduction | 导读：全文总结 + 关键要点 + 章节速览（分段标题、段落摘要、位置信息） | 单篇文章 / 视频 / URL | `/miaodu/stream/runDocIntroduction` |
| RunMultiDocIntroduction | 多文档聚合摘要，总分结构（综合概述 + 带来源的关键要点） | 多篇文档 | `/miaodu/stream/runMultiDocIntroduction` |
| RunDocBrainmap | 三级脑图，可控二级节点数与叶子字数 | 文章或书 | `/miaodu/stream/runDocBrainmap` |
| RunBookIntroduction | 书籍概要 + 结构化卖点 / 热词 | 一本书 | `/miaodu/stream/runBookIntroduction` |
| RunBookBrainmap | 书籍脑图 | 一本书 | `/miaodu/stream/runBookBrainmap` |
| RunDocWashing | 按指定文体改写文章 | 原文文本 | `/quanmiao/aimiaobi/runDocWashing` |
| RunCommentGeneration | 客户之声预测（模拟用户评论） | 原文文本 | `/quanmiao/aimiaobi/runCommentGeneration` |

> **注意**：前 6 个接口走 `/miaodu/stream/*` 路径，而 RunDocWashing 与 RunCommentGeneration 走 `/quanmiao/aimiaobi/*` 路径，且后两者的响应体多出顶层 `End` 字段、Header 中不含 `ErrorCode`/`ErrorMessage`。封装统一客户端时需区分这两类协议。

### 选型建议

- 只需要一段全文总结 → 用 [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md)，成本最低。
- 需要"总结 + 要点 + 分段速览"的完整导读页 → 用 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)，其返回的 `Blocks`（PageId/X/Y/Width/Height、BeginTime/EndTime）可用于在原文 PDF 或视频时间轴上做定位高亮。
- 跨文档综述 → RunMultiDocIntroduction，`KeyPoints[].Source` 会标注信息来源。
- 可视化知识结构 → RunDocBrainmap / RunBookBrainmap，输出为 JSON 字符串（`Payload.Output.Content`），需二次 `JSON.parse`。

## 支持的模型

所有接口均可通过模型参数指定后端模型，文档给出的可选值为：

- `quanmiao-max`
- `quanmiao-plus`

> **注意**：模型参数名不统一。摘要/导读/脑图类接口使用 `ModelName`，而 RunDocWashing 和 RunCommentGeneration 使用 `ModelId`，取值相同但字段名不同，请勿混用。

## 公共参数与响应结构

### 公共请求参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 必填，百炼业务空间 ID（形如 `llm-xxxx`）。所有接口的 403 `NoPermission` 错误几乎都源于此值错误或无权限 |
| SessionId | string | 会话 ID。摘要/导读/脑图类接口为**必填**；RunDocWashing、RunCommentGeneration 为选填 |
| DocId / DocIds | string / array | 已入库文档的 ID。RunMultiDocIntroduction 使用 `DocIds` 数组 |
| CleanCache | boolean | 是否清除该会话此前的生成缓存，重新生成时置 `true` |
| ModelName / ModelId | string | 指定模型，见上文 |

### 直传文本 vs. DocId

部分接口支持绕过文档库直接传入原文，且**直传内容优先级高于 DocId**：

| 接口 | 直传字段 | 备注 |
| --- | --- | --- |
| RunDocIntroduction | `referenceContent` | 非空时优先于 DocId |
| RunDocBrainmap | `referenceContent` | 非空时优先于 DocId |
| RunDocSummary | `RecommendContent` | 要总结的内容 |
| RunDocWashing | `ReferenceContent` | **必填**，无 DocId 入参 |
| RunCommentGeneration | `SourceMaterial` | **必填**，无 DocId 入参 |

> **注意**：直传字段命名大小写不一致（`referenceContent` / `ReferenceContent` / `RecommendContent` / `SourceMaterial`），以各接口文档为准，不要按统一直觉拼写。另外 RunDocSummary 中 `DocId` 为选填，而 RunDocIntroduction、RunDocBrainmap、RunBookIntroduction、RunBookBrainmap 中 `DocId` 为必填——即使打算用 `referenceContent` 直传，也需按文档要求处理必填校验。

### 公共响应结构

```json
{
  "RequestId": "...",
  "Header": {
    "ErrorCode": "success",
    "ErrorMessage": "success",
    "Event": "task-started",
    "SessionId": "...",
    "TaskId": "...",
    "TraceId": "..."
  },
  "Payload": {
    "Output": { "...": "各接口不同的业务输出" },
    "Usage": { "InputTokens": 100, "OutputTokens": 100, "TotalTokens": 200 }
  }
}
```

- `Header.Event` 为 SSE 事件标识，文档中出现过的取值包括 `task-started`、`result-generated`、`finished`、`task-finished`、`task-failed`。消费流时应以事件类型判断阶段，以 `task-failed` 判定失败。
- `Usage` 提供 token 计量，用于计费核对。
- 排查问题时保留 `TraceId`（全链路 ID）与 `RequestId`。

> **注意**：RunDocBrainmap 与 RunBookBrainmap 的"正常返回示例"中 `Event` 竟为 `task-failed`，且 RunMultiDocIntroduction 示例的 `ErrorCode` 为数字 `200` 而其他接口为字符串 `success`。这些属于原始文档示例的不一致，实际开发请以 `ErrorCode`/`Event` 的语义判断成功与否，不要照抄示例值做断言。

## 各接口特有参数

### 摘要与导读类

- **RunDocSummary**：`Query`（自定义要求，如"请总结一下这篇文档"）。输出 `Payload.Output.Content`。
- **RunDocIntroduction**：三个独立 Prompt——`SummaryPrompt`（总结）、`KeyPointPrompt`（要点）、`IntroductionPrompt`（导读），可分别控制语言与风格。输出含 `Summary`、`KeyPoint`、`Introductions[]`（每段 `Title`/`Summary`/`Blocks`/`StartPageId`）。
- **RunMultiDocIntroduction**：`DocIds`（必填数组）、`SummaryPrompt`、`KeyPointPrompt`。输出 `Summary` + `KeyPoints[]`（每项含 `KeyPoint` 与 `Source`）。详见 [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md)。
- **RunBookIntroduction**：`SummaryPrompt`、`KeyPointPrompt`。输出 `Summary`（书籍简介）、`KeyPoint`（卖点）及分段 `Introductions`。

以上接口均支持多语言输入输出，可通过 Prompt（如"用英文输出"）控制目标语言。

### 脑图类

RunDocBrainmap 与 RunBookBrainmap 参数基本一致：

| 参数 | 说明 |
| --- | --- |
| Prompt | 附加要求，如"按英文输出" |
| NodeNumber | 第二级节点数量（如 3） |
| WordNumber | 每个节点文字个数上限（如 20） |
| ResponseFormat | integer，文档未给出取值说明，示例为 `0` |

固定生成三级脑图；输出为 `Content` 字段内的 JSON 字符串。RunDocBrainmap 额外支持 `referenceContent` 直传，RunBookBrainmap 不支持。

### RunDocWashing（改写）

| 参数 | 说明 |
| --- | --- |
| ReferenceContent | 必填，待改写原文 |
| WritingTypeName | 文体名称：小红书文体 / 朋友圈文体 / 专业新闻文体 / 政府公文文体 / 报纸文章文体 / 意见信文体 |
| WritingTypeRefDoc | 文体示例文章，**非空时优先于 WritingTypeName** |
| Topic | 改写主题（如"云南旅游主题"） |
| WordNumber | 目标字数 |
| Prompt | 附加要求 |

输出为流式 `Payload.Output.Text`，配合顶层 `End` 判断流结束。

### RunCommentGeneration（客户之声预测）

必填参数较多，用于按比例配置评论分布（value 为百分比字符串）：

| 参数 | 说明 |
| --- | --- |
| SourceMaterial | 必填，被评论的文章 |
| NumComments | 必填，评论条数 |
| Type | 必填，评论类型分布：`emotion`（情感表达）/ `opinion`（观点阐述）/ `interaction`（互动交流）/ `experience`（经验分享）/ `humor`（幽默调侃），如 `{"emotion":"50","opinion":"50"}` |
| Sentiment | 必填，情感分布：`positive` / `neutral` / `negative` |
| LengthRange | 必填，长度分布：`short`（≤20 字）/ `medium`（20–50 字）/ `long`（50–100 字） |
| Length | 选填，单条评论长度 |
| Style | 选填，风格描述（如"积极正面"） |
| AllowEmoji | 选填，是否允许表情，默认 `false` |
| ExtraInfo | 选填，补充要求 |

> **注意**：`Length` 与 `LengthRange` 同时存在且语义重叠，原始文档未说明二者冲突时的优先级；建议只使用 `LengthRange` 按比例控制长度，避免歧义。

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台业务空间页面获取，格式为 `llm-` 前缀字符串。
2. **准备文档**：文档库类接口需先完成文档入库拿到 `DocId`；直传类接口直接传原文即可。
3. **发起调用**：所有接口均为 `POST`，可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocSummary) 在线调试并自动生成 SDK 示例代码，免去手工签名。
4. **消费 SSE 流**：按 `Header.Event` 处理生命周期事件，累积 `Payload.Output` 中的内容；改写/评论类接口另需检查顶层 `End`。
5. **RAM 授权**：每个接口对应独立的 Action（如 `aimiaobi:RunDocSummary`、`aimiaobi:RunDocBrainmap`），资源类型为全部资源（`*`），不支持资源级授权。为 RAM 用户/角色配置策略时按需授予对应 Action。

## 限制与注意事项

- **权限错误**：所有接口共同的错误码为 HTTP 403 / `NoPermission`（"You are not authorized to perform this action."），优先检查 `WorkspaceId` 是否正确及 RAM 授权。更多错误码见[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **缓存行为**：同一 SessionId 下的生成结果可能被缓存，需要重新生成时显式传 `CleanCache=true`（RunMultiDocIntroduction 与 RunCommentGeneration 未提供该参数）。
- **脑图输出解析**：`Content` 是序列化后的 JSON 字符串而非对象，客户端需自行反序列化；`ResponseFormat` 的具体枚举值文档缺失，接入前建议实测确认。
- **Token 计量字段类型**：不同文档中 `InputTokens` 等字段有的标注为 `long`、有的为 `integer`，建议统一按 64 位整数处理。
- **接口演进**：RunDocBrainmap、RunBookIntroduction、RunBookBrainmap 在 OpenAPI 门户提供变更历史，升级 SDK 前建议核对[变更详情](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/RunDocBrainmap#workbench-doc-change-demo)。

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



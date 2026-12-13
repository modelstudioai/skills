# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

本页汇总 AiMiaoBi（2023-08-01）「妙读-生成类」目录下的全部生成型 API，覆盖文档导读、摘要、多文档聚合摘要、脑图（文章/书籍）、改写与客户之声预测。这些接口均以 `POST` 方式调用、以 SSE 流式返回，输入可以是已入库的 `DocId`，也可以是直接传入的原文内容，输出统一封装在 `Header` + `Payload.Output` + `Payload.Usage` 结构中。

## 接口总览

目录索引见 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md)。

| 接口 | 请求路径 | 作用 | 主要输出字段 |
| --- | --- | --- | --- |
| RunDocIntroduction | `/miaodu/stream/runDocIntroduction` | 单篇文章/视频/URL 的导读：全文总结 + 关键要点 + 章节速览 | `Summary`、`KeyPoint`、`Introductions[]` |
| RunDocSummary | `/miaodu/stream/runDocSummary` | 单篇全文总结（轻量版导读） | `Content` |
| RunMultiDocIntroduction | `/miaodu/stream/runMultiDocIntroduction` | 多篇文档聚合的总分结构摘要 | `Summary`、`KeyPoints[]`（含 `Source`） |
| RunDocBrainmap | `/miaodu/stream/runDocBrainmap` | 文章/书籍三级脑图，多语种 | `Content`（脑图 JSON 字符串） |
| RunBookIntroduction | `/miaodu/stream/runBookIntroduction` | 书籍简介、结构化卖点、热词 | `Summary`、`KeyPoint`、`Introductions[]` |
| RunBookBrainmap | `/miaodu/stream/runBookBrainmap` | 书籍脑图 | `Content`（脑图 JSON 字符串） |
| RunDocWashing | `/quanmiao/aimiaobi/runDocWashing` | 按指定文体改写文章 | `Text` |
| RunCommentGeneration | `/quanmiao/aimiaobi/runCommentGeneration` | 针对文章预测用户评论（客户之声） | `Text` |

> **注意**：路径前缀不统一。妙读阅读类接口使用 `/miaodu/stream/`，而改写与客户之声使用 `/quanmiao/aimiaobi/`，接入时不要按同一前缀拼接。

## 支持的模型

- 文档类接口（RunDocIntroduction、RunDocSummary、RunMultiDocIntroduction、RunDocBrainmap）通过 `ModelName` 指定模型，示例值：`quanmiao-max`、`quanmiao-plus`。
- 改写与评论类接口（RunDocWashing、RunCommentGeneration）通过 `ModelId` 指定，示例值同为 `quanmiao-max`、`quanmiao-plus`。
- RunBookIntroduction、RunBookBrainmap 的请求参数中**未列出模型参数**，只能使用服务默认模型。

> **注意**：同一组接口中模型参数名不一致（`ModelName` vs `ModelId`），且书籍类接口缺少该参数。以各接口原文的参数表为准，不要跨接口复用同一份请求体。

## 关键参数

### 通用参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | string | 必填，百炼业务空间 ID（形如 `llm-xxx`）。取值错误会返回 403 `NoPermission` |
| `SessionId` | string | 会话/对话 ID。文档类接口必填；RunDocWashing、RunCommentGeneration 中为可选 |
| `DocId` / `DocIds` | string / array | 已入库文档 ID。RunMultiDocIntroduction 使用 `DocIds` 数组 |
| `CleanCache` | boolean | 是否清除之前的缓存，重新生成时置 `true` |
| `*Prompt` | string | 自定义要求，如 `SummaryPrompt`、`KeyPointPrompt`、`IntroductionPrompt`、`Prompt` |

### 原文直传参数（优先级高于 DocId）

- RunDocIntroduction、RunDocBrainmap：`referenceContent`（小写开头），非空时优先于 `DocId`。
- RunDocSummary：`RecommendContent`，且此接口的 `DocId` 为**可选**。
- RunDocWashing：`ReferenceContent`（大写开头），**必填**。
- RunCommentGeneration：`SourceMaterial`，**必填**。

> **注意**：原文字段命名在不同接口间大小写与名称均不一致（`referenceContent` / `ReferenceContent` / `RecommendContent` / `SourceMaterial`），序列化时区分大小写，否则参数会被忽略并回退到 `DocId`。

### 脑图类（RunDocBrainmap / RunBookBrainmap）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `NodeNumber` | integer | 第二级节点数量，如 `3` |
| `WordNumber` | integer | 叶子节点文字个数，如 `20` |
| `Prompt` | string | 附加要求，如「请按英文输出」 |
| `ResponseFormat` | integer | 原文未给出取值说明，示例为 `0` |

详见 [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) 与 [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md)。RunDocBrainmap 额外支持 `referenceContent`，RunBookBrainmap 只接受 `DocId`。

### 改写（RunDocWashing）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WritingTypeName` | string | 文体名：小红书文体、朋友圈文体、专业新闻文体、政府公文文体、报纸文章文体、意见信文体 |
| `WritingTypeRefDoc` | string | 文体示例文章，非空时优先于 `WritingTypeName` |
| `Topic` | string | 改写主题 |
| `WordNumber` | integer | 改写后字数要求 |
| `Prompt` | string | 附加要求 |

### 客户之声（RunCommentGeneration）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `NumComments` | string | 是 | 评论条数 |
| `SourceMaterial` | string | 是 | 待评论文章 |
| `Type` | object | 是 | 评论类型配比，key：`emotion`/`opinion`/`interaction`/`experience`/`humor`，如 `{"emotion":"50","opinion":"50"}` |
| `Sentiment` | object | 是 | 情感配比，key：`positive`/`neutral`/`negative` |
| `LengthRange` | object | 是 | 长度配比，key：`short`（≤20 字）/`medium`（20–50 字）/`long`（50–100 字） |
| `Length` | string | 否 | 单条评论长度 |
| `Style` | string | 否 | 评论风格，如「积极正面」 |
| `AllowEmoji` | boolean | 否 | 是否允许表情，默认 `false` |
| `ExtraInfo` | string | 否 | 补充要求 |

> **注意**：`Length`（单条长度）与必填的 `LengthRange`（长度分布）语义重叠，原文未说明二者冲突时的优先级；建议只使用 `LengthRange` 控制长度。三个配比对象的 value 在示例中均为字符串型百分比，未明确说明是否必须合计为 100，建议自行归一。

## 使用方式

1. **授权**：为 RAM 用户/角色授予对应 Action，如 `aimiaobi:RunDocIntroduction`、`aimiaobi:RunDocBrainmap`。所有操作的资源类型为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。
2. **调试**：可在 OpenAPI Explorer 中直接运行（如 RunDocSummary、RunMultiDocIntroduction、RunDocWashing、RunCommentGeneration 均提供调试入口），成功后自动生成 SDK 示例代码，免去手工签名。
3. **调用**：按上表路径发起 `POST`，流式读取 SSE 事件。事件字段为 `Header.Event`，原文出现的取值包括 `task-started`、`result-generated`、`task-finished`、`finished`、`task-failed`；`Header.EventInfo` 为事件描述。
4. **解析结果**：业务内容在 `Payload.Output`，Token 消耗在 `Payload.Usage`（`InputTokens`/`OutputTokens`/`TotalTokens`）；`RequestId`、`Header.TraceId` 用于排障。RunDocWashing、RunCommentGeneration 顶层还有 `End`（boolean）标识流是否结束。

典型返回骨架（以 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) 为例）：

```json
{
  "Header": {
    "ErrorCode": "success",
    "Event": "task-started",
    "SessionId": "...",
    "TaskId": "...",
    "TraceId": "..."
  },
  "Payload": {
    "Output": {
      "Summary": "大纲摘要内容",
      "KeyPoint": "要点1；要点2；",
      "Introductions": [
        {
          "Title": "本段标题内容",
          "Summary": "本段摘要内容",
          "StartPageId": 10,
          "Blocks": [
            {"PageId": 10, "X": 10, "Y": 10, "Width": 600, "Height": 600,
             "BeginTime": 0, "EndTime": 1200}
          ]
        }
      ]
    },
    "Usage": {"InputTokens": 100, "OutputTokens": 100, "TotalTokens": 200}
  },
  "RequestId": "..."
}
```

`Blocks` 提供文本块在原文中的定位信息（页号 `PageId`、坐标 `X`/`Y`、宽高）与音视频时间区间（`BeginTime`/`EndTime`），可用于前端高亮回跳。RunBookIntroduction 的 `Introductions` 结构类似但不含 `StartPageId`。

### 选型建议

- 只要全文总结：用 [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md)，成本与延迟低于导读。
- 需要章节速览与原文定位：用 RunDocIntroduction。
- 多篇素材综述并需要溯源：用 [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md)，其 `KeyPoints[].Source` 给出信息来源。
- 整书场景：RunBookIntroduction / RunBookBrainmap；单篇文章脑图用 RunDocBrainmap。

## 限制和注意事项

- **权限**：所有接口在 `WorkspaceId` 赋值错误或未授权时返回 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`）。更多错误码见 AiMiaoBi 2023-08-01 错误中心。
- **必填差异**：`DocId` 在 RunDocIntroduction / RunDocBrainmap / RunBookIntroduction / RunBookBrainmap 中必填，在 RunDocSummary 中可选；RunMultiDocIntroduction 必须传 `DocIds` 数组且不支持原文直传。
- **多语种**：文档导读、摘要、多文档聚合摘要、脑图均声明支持多语种输入输出，实际通过 Prompt（如「用英文输出」）控制，无独立语言参数。
- **缓存**：`CleanCache=true` 会丢弃此前结果重新生成，会增加 Token 消耗；RunMultiDocIntroduction 未提供该参数。
- **脑图输出为字符串**：`Payload.Output.Content` 是 JSON 字符串（示例 `{"xxxx":"xxx"}`），需二次 `JSON.parse`；原文未给出脑图节点 schema，建议先实测再定义解析结构。
- **访问级别标注**：各接口授权表中访问级别标为 `get`，但请求语法均为 `POST` 且会消耗模型 Token，属于写/计算型操作，按 POST 实现即可。

> **注意**：原文示例存在不一致，不要据此判断成功与否：RunDocBrainmap、RunBookBrainmap 的「正常返回示例」中 `Event` 为 `task-failed`；RunMultiDocIntroduction 的 `ErrorCode` 示例为数字 `200` 且 `ErrorMessage` 为 `Message does not exist.`，而其他接口为字符串 `success`。运行时请以 `ErrorCode`/`ErrorMessage` 的实际值与流结束标志（`End` 或结束类事件）联合判断，并对 `ErrorCode` 做字符串/数字兼容处理。

> **注意**：`ResponseFormat`（RunDocBrainmap、RunBookBrainmap）在原文中描述为空，取值含义未公开；`RunBookIntroduction` 的 `CleanCache` 同样无描述。生产接入前建议通过 OpenAPI Explorer 验证行为，或查阅对应接口的变更历史。

## 来源文档

- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)
- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)



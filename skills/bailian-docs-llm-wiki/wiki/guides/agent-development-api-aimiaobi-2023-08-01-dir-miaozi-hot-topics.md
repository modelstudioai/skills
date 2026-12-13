# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

本页汇总 AiMiaoBi（2023-08-01）「妙策-选题热点」目录下的全部 OpenAPI，覆盖热榜源查询、热点话题检索、四类选题视角生成、选题策划列表与导出，以及基于大模型的选题融合。这些接口构成一条「找热点 → 选视角 → 出策划 → 导出/融合」的完整链路，供开发者在自有内容生产系统中集成妙策能力。所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 代码。

## 接口总览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| ListHotSources | 获取三方热榜源列表 | `aimiaobi:ListHotSources` | list |
| ListHotTopics | 获取热点话题列表（支持多维筛选） | `aimiaobi:ListHotTopics` | list |
| GetTopicById | 按 ID 获取单个热点对象 | `aimiaobi:GetTopicById` | get |
| ListHotNewsWithType | 按新闻类别获取选题热点新闻 | `aimiaobi:ListHotNewsWithType` | list |
| ListHotViewPoints | 热门视角列表（含相关新闻） | `aimiaobi:ListHotViewPoints` | list |
| ListTimedViewAttitude | 时效性视角列表 | `aimiaobi:ListTimedViewAttitude` | list |
| ListFreshViewPoints | 新颖视角列表 | `aimiaobi:ListFreshViewPoints` | list |
| ListWebReviewPoints | 网友视角列表（含评论） | `aimiaobi:ListWebReviewPoints` | list |
| ListPlanningProposal | 获取选题策划列表（标题+摘要+大纲） | `aimiaobi:ListPlanningProposal` | list |
| ExportHotTopicPlanningProposals | 导出选题策划为 word/xmind | `aimiaobi:ExportHotTopicPlanningProposals` | get |
| RunTopicSelectionMerge | 多个选题视角融合（流式生成） | `aimiaobi:RunTopicSelectionMerge` | create |

接口清单见 [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md)。所有操作的资源类型均为「全部资源」，不支持资源级授权，无条件关键字与关联操作。

## 支持的数据源与视角类型

### 热榜源（TopicSource）

由 [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) 动态返回，每项包含 `Source`（标识）、`Description`、`Sort`（排序值）、`Show`（是否控制台展示）。文档中明确枚举的取值：

- `Toutiao`：头条
- `Quark`：夸克
- `Baidu`：百度
- `Sina`：新浪
- `Custom`：自定义
- `Aggregation`：聚合后的全国热点话题榜

> **注意**：`Show=false` 的热榜源不在控制台展示，但仍可能通过 API 返回；实际可用源应以 `ListHotSources` 的实时结果为准，不要硬编码枚举。

### 新闻类别（NewsType / NewsTypes）

`ListHotNewsWithType` 专用：`society`（社会时事）、`person`（人物新闻）、`government`（党政时事）。`NewsType` 单选、`NewsTypes` 多选数组。

### 选题策划类型（ViewPointType）

`ListPlanningProposal` 与 `ExportHotTopicPlanningProposals` 共用：

| 取值 | 含义 | 对应视角接口 |
| --- | --- | --- |
| `HotViewPoints` | 热门视角 | ListHotViewPoints |
| `TimedViewPoints` | 时效性视角 | ListTimedViewAttitude |
| `WebReviewPoints` | 网友视角 | ListWebReviewPoints |
| `FreshViewPoints` | 新颖视角 | ListFreshViewPoints |
| `CustomViewPoints` | 自定义视角 | 需配合 `CustomViewPointId(s)` |

## 关键参数

### 身份标识

- 绝大多数接口使用 **`AgentKey`**（必填，业务空间唯一标识，形如 `xxxxx_p_efm`）。
- `RunTopicSelectionMerge` 使用 **`WorkspaceId`**（必填，业务空间 ID）。

> **注意**：同一目录下两套身份参数并存，`AgentKey` 与 `WorkspaceId` 不可互换。调用融合接口时若沿用 `AgentKey` 会返回 403 `NoPermission`（错误信息提示「请检查 workspaceId 的赋值」）。

### 分页

- 视角类、`ListHotTopics`、`ListHotSources`、`ListPlanningProposal`：游标分页，`NextToken` + `MaxResults`，响应回传 `NextToken`、`MaxResults`、`TotalCount`。`NextToken` 为空表示已到末页。
- `ListHotNewsWithType`：页码分页，`Current`（当前页码）+ `Size`（每页记录数），响应中每个类别对象带 `TotalPages`。

> **注意**：不要在 `ListHotNewsWithType` 上套用 `NextToken` 逻辑，两种分页模型不通用。

### 定位热点的三元组

`TopicSource` + `Topic`（+ 可选 `TopicVersion`）是视角类接口与策划类接口的定位键，均为必填（`ListPlanningProposal` 中 `ViewPointType` 也必填）。`TopicVersion` 为数据版本，示例格式 `2024-09-10_08`，用于锁定某一批次的热点快照。

### ListHotTopics 的筛选能力

参见 [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md)：

| 参数 | 说明 |
| --- | --- |
| `TopicSource` | 热榜源筛选 |
| `Topics` / `TopicIds` | 按主题名称 / 主题 ID 列表筛选 |
| `TopicQuery` | 主题全文检索 |
| `TopicVersion` | 数据版本筛选 |
| `WithNews` | 响应是否携带新闻 |
| `CustomField` | 自定义业务字段，keyword 精确匹配，**上限 255 字符** |
| `CreateTimeStart` / `CreateTimeEnd` | 创建时间区间（闭区间），格式 `yyyy-MM-dd HH:mm:ss` |

### RunTopicSelectionMerge 参数

- `WorkspaceId`（必填）
- `Topics`（必填，`TopicSelection` 对象数组）：待融合的选题视角，单个对象含 `Point`（视角）、`Summary`（摘要）、`Outlines[{Outline, Summary}]`
- `Prompt`（可选）：自定义融合 prompt，例如「请从 xxxx 的角度，分析 xxxx 事件」

详见 [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md)。

## 使用方式

### 典型调用链

1. `ListHotSources` → 拿到可用 `Source` 列表。
2. `ListHotTopics`（传 `TopicSource`，可加 `TopicQuery`/时间区间）→ 拿到 `Topic`、`Version`、`HotValue`、`StructureSummary`。需要单条详情时用 `GetTopicById`（传 `Id`）。
3. 按需调用 `ListHotViewPoints` / `ListTimedViewAttitude` / `ListFreshViewPoints` / `ListWebReviewPoints`（传 `TopicSource` + `Topic`）→ 拿到 `ViewPoints[].Point` 及其 `Outlines`。
4. `ListPlanningProposal`（传 `ViewPointType` + `TopicSource` + `Topic`，可用 `Titles` 过滤）→ 拿到成稿的策划标题、摘要、大纲。
5. 二选一收尾：
   - `ExportHotTopicPlanningProposals` → 返回可公开访问的文档 URL；
   - `RunTopicSelectionMerge` → 将多个视角融合为一个 `TopicSelection`。

若只想要按类别的原始热点新闻（不经过话题聚合），直接使用 `ListHotNewsWithType`。

### 请求示例

获取某热榜下的热门视角：

```json
{
  "AgentKey": "xxxxx_p_efm",
  "TopicSource": "Aggregation",
  "Topic": "某热点主题名称",
  "MaxResults": 20
}
```

导出指定类型的策划文档：

```json
{
  "AgentKey": "xxxxx_p_efm",
  "TopicSource": "Quark",
  "Topic": "某热点主题名称",
  "ViewPointType": "HotViewPoints",
  "ExportType": "word",
  "Titles": ["视角标题A", "视角标题B"]
}
```

融合多个视角（流式）：

```json
{
  "WorkspaceId": "llm-xxxxxxxx",
  "Prompt": "请从产业影响的角度，分析该事件",
  "Topics": [
    { "Point": "视角一", "Summary": "摘要一", "Outlines": [{ "Outline": "大纲", "Summary": "大纲摘要" }] },
    { "Point": "视角二", "Summary": "摘要二", "Outlines": [] }
  ]
}
```

### 返回结构

- **PageResult2**（列表类）：`Code`、`Data[]`、`HttpStatusCode`、`MaxResults`、`Message`、`NextToken`、`RequestId`、`Success`、`TotalCount`。
- **PlainResult**（`GetTopicById`、`ExportHotTopicPlanningProposals`）：同上但无分页字段，`Data` 为对象或字符串。
- **BaseLlmResponse**（`RunTopicSelectionMerge`）：SSE 流式包，结构为 `Header` + `Payload` + `RequestId` + `End`。
  - `Header.Event`：`task-started` / `task-finished` / `task-failed`；另有 `SessionId`、`OriginSessionId`、`TaskId`、`TraceId`、`StatusCode`、`ErrorCode`、`ErrorMessage`。
  - `Payload.Output.Text`：文本生成结果；`Payload.Output.Topic`：融合后的 `TopicSelection`。
  - `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`、`TokenMap`（分模型/环节的 token 明细）。
  - `End=true` 表示响应包结束，客户端应据此关闭流。

视角类接口的公共数据形态：`ViewPoints[]` 内为 `{Point, Summary, Outlines[{Outline, Summary}]}`；`ListHotViewPoints` 额外带 `News[]`（含 `DocId`、`DocUuid`、`Content`、`ImageUrls`、`PubTime`、`Tags` 等）与 `Attitude`/`AttitudeType`/`Ratio`；`ListWebReviewPoints` 用 `Comments[]`（`Username`、`Text`、`Source`、`Url`）替代 `News[]`；`ListTimedViewAttitude` 直接平铺 `Title`/`Url`/`Source`/`PubTime`；`ListFreshViewPoints` 只返回视角本身，无观点聚合层。

## 限制和注意事项

- **导出链接有效期 1 小时**：`ExportHotTopicPlanningProposals` 的 `Data` 是可公开访问的 URL，一小时后失效，需及时下载转存，不要作为长期存储地址落库。`ExportType` 仅支持 `word` 与 `xmind`。
- **自定义主题异步任务**：`ListHotTopics` / `GetTopicById` 在 `TopicSource=Custom` 场景下返回 `AsyncTaskId`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage`。`Status` 枚举为 `PENDING`/`RUNNING`/`SUCCESSED`/`SUSPENDED`/`FAILED`/`CANCELED`；`TaskStatus` 为整数 `0` 待执行、`1` 执行中、`2` 成功、`3` 暂停（暂不使用）、`4` 失败、`6` 取消。

  > **注意**：`Status`（字符串）与 `TaskStatus`（整数）语义重复且枚举不完全对齐（`SUCCESSED` 拼写沿用原文）。建议以字符串 `Status` 为准做状态判断；文档中 `TaskStatus` 的示例值（如 `26`、`14`）超出枚举范围，属占位示例，不可作为取值参考。

- **字段覆盖不一致**：`ListHotTopics` 返回包含 `CustomField`、`CreateTime`、`TopicUrl`，而 [GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) 的返回参数表中未列出这三项。

  > **注意**：若业务依赖 `CustomField` 或 `CreateTime`，请从 `ListHotTopics` 获取，不要假定 `GetTopicById` 一定返回；两接口的字段集需按实际响应做兼容处理。

- **时间格式不统一**：`CreateTimeStart/End`、`CreateTime`、`ListHotViewPoints.News.PubTime` 为 `yyyy-MM-dd HH:mm:ss`；而 `ListTimedViewAttitude` 的 `PubTime` 示例为 `2024-01-22 10:29`（缺秒）。解析时建议做宽松匹配。
- **`ViewPointType` 必填性不同**：在 `ListPlanningProposal` 中必填，在 `ExportHotTopicPlanningProposals` 中可选（不传即不按类型过滤）。使用 `CustomViewPoints` 时须同时提供 `CustomViewPointId` 或 `CustomViewPointIds`。
- **`Titles` 语义**：在 `ListPlanningProposal` 中对应各视角类型的视角名称，在导出接口中对应策划标题，二者用于同一维度的过滤，需与上游返回的 `Point`/`Title` 保持一致。
- **权限与错误码**：所有接口需在 RAM 策略中授予对应 `aimiaobi:*` Action。已明确列出的错误码为 `403 NoPermission`（`You are not authorized to perform this action.`），其余统一查阅 AiMiaoBi 2023-08-01 错误中心。
- **示例值仅为占位**：多篇文档的 `Code` 示例为 `NoData`、`Message` 为 `success`，`Data` 中出现「业务数据」等中文占位符。判断成功请以 `Success` 与 `HttpStatusCode` 为准，不要匹配 `Code` 字符串。
- **请求语法信息缺失**：`ListHotTopics` 文档的请求语法仅给出 `POST  HTTP/1.1`（无路径）。建议通过 OpenAPI Explorer 或官方 SDK 生成请求，避免手工拼接签名与路径。
- **iframe 集成**：全妙产品支持 iframe 嵌入，`RunTopicSelectionMerge` 的接口说明中指向「客户对接_全妙公有云 iframe 定制方案」，纯前端集成场景可优先评估该方案而非逐接口自研。

## 来源文档

- [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics)
- [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtopicselectionmerge)
- [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotsources)
- [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhottopics)
- [GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicbyid)
- [ListHotViewPoints - 获取热门视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotviewpoints-f5b56834fe3de5e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotviewpoints)
- [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotnewswithtype)
- [ListFreshViewPoints - 获取新颖视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listfreshviewpoints-5ac76a5b6c3f4436.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listfreshviewpoints)
- [ListWebReviewPoints - 获取网友视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listwebreviewpoints-3943abfd6701e5cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwebreviewpoints)
- [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listplanningproposal)
- [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exporthottopicplanningproposals)
- [ListTimedViewAttitude - 获取时效性视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listtimedviewattitude-87c50823d6877c36.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtimedviewattitude)



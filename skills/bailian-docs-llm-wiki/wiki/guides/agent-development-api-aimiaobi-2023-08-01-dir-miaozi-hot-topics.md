# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

本页汇总百炼「全妙」解决方案中 **妙策-选题热点** 目录下的 AiMiaoBi 2023-08-01 版本 API。这组接口覆盖「热榜源 → 热点话题 → 多维视角 → 选题策划 → 导出/融合」的完整链路，除 `RunTopicSelectionMerge` 为流式生成接口外，其余均为分页查询类接口。接口清单见 [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md)。

## 接口总览

| 接口 | 用途 | 必填参数 | 返回结构 |
| --- | --- | --- | --- |
| `ListHotSources` | 获取三方热榜源列表 | `AgentKey` | `PageResult2`，元素含 `Source`/`Description`/`Show`/`Sort` |
| `ListHotTopics` | 获取热点话题列表（支持多条件筛选） | `AgentKey` | `PageResult2`，热点事件对象 |
| `GetTopicById` | 按 ID 获取单个热点对象 | `AgentKey`、`Id` | `PlainResult`，单个热点事件对象 |
| `ListHotNewsWithType` | 按新闻类别获取选题热点新闻 | `AgentKey` | `PlainResult<List>`，按 `NewsType` 分组 |
| `ListHotViewPoints` | 热门视角列表 | `AgentKey`、`TopicSource`、`Topic` | `PageResult2`，观点 + `News` + `ViewPoints` |
| `ListTimedViewAttitude` | 时效性视角列表 | 同上 | `PageResult2`，观点 + 单条新闻字段 + `ViewPoints` |
| `ListWebReviewPoints` | 网友视角列表 | 同上 | `PageResult2`，观点 + `Comments` + `ViewPoints` |
| `ListFreshViewPoints` | 新颖视角列表 | 同上 | `PageResult2`，直接返回 `Point`/`Summary`/`Outlines` |
| `ListPlanningProposal` | 获取选题策划列表 | `AgentKey`、`ViewPointType`、`TopicSource`、`Topic` | `PageResult2`，`Title`/`Summary`/`Outlines` |
| `ExportHotTopicPlanningProposals` | 导出选题策划文档（word/xmind） | `AgentKey`、`TopicSource`、`Topic` | `Data` 为可公开访问 URL |
| `RunTopicSelectionMerge` | 选题视角融合生成（SSE） | `WorkspaceId`、`Topics` | `BaseLlmResponse`（Header/Payload/End） |

## 关键参数

### 业务空间标识

- 绝大多数接口使用 `AgentKey`（形如 `xxxxx_p_efm`），获取方式参见各接口文档中的 AgentKey 指引。
- `RunTopicSelectionMerge` 使用 `WorkspaceId`，详见 [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md)。

> **注意**：同一目录内业务空间参数不统一——查询类接口用 `AgentKey`，融合生成接口用 `WorkspaceId`。封装 SDK 时需分别配置，不要复用同一个字段；`RunTopicSelectionMerge` 返回 403 `NoPermission` 时，官方提示优先检查 `WorkspaceId` 赋值。

### TopicSource（热榜源）

`ListHotTopics` / `GetTopicById` 明确列出取值：

| 取值 | 含义 |
| --- | --- |
| `Toutiao` | 头条 |
| `Quark` | 夸克 |
| `Baidu` | 百度 |
| `Sina` | 新浪 |
| `Custom` | 自定义 |
| `Aggregation` | 聚合后的全国热点话题榜 |

实际可用源以 [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) 返回的 `Source` 为准；`Show=false` 表示不在控制台展示。视角类接口的 `TopicSource` 仅描述为「热榜源」，未枚举，建议先调用 `ListHotSources` 动态获取。

### ViewPointType（视角/策划类型）

`ListPlanningProposal`（必填）与 `ExportHotTopicPlanningProposals`（选填）共用同一枚举：

- `CustomViewPoints`：自定义视角，需配合 `CustomViewPointId` / `CustomViewPointIds`
- `HotViewPoints`：热门视角，对应 `ListHotViewPoints`
- `TimedViewPoints`：时效性视角，对应 `ListTimedViewAttitude`
- `WebReviewPoints`：网友视角，对应 `ListWebReviewPoints`
- `FreshViewPoints`：新颖视角，对应 `ListFreshViewPoints`

> **注意**：`ViewPointType` 在 [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) 中为**必填**，在 [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) 中标为**选填**。为保证导出结果与列表一致，建议导出时始终显式传入相同的 `ViewPointType` 与 `Titles`。

### ListHotTopics 筛选参数

| 参数 | 说明 |
| --- | --- |
| `TopicSource` | 热榜源筛选，`Aggregation` 表示聚合全国榜 |
| `Topics` / `TopicIds` | 按主题名称 / 主题 ID 列表筛选 |
| `TopicQuery` | 主题全文检索 |
| `TopicVersion` | 数据版本筛选（如 `2024-09-10_08`，见 `ListPlanningProposal` 示例） |
| `WithNews` | 响应是否携带新闻 |
| `CustomField` | 自定义业务字段，keyword 精确匹配，长度上限 255 字符 |
| `CreateTimeStart` / `CreateTimeEnd` | 创建时间闭区间，格式 `yyyy-MM-dd HH:mm:ss` |

返回的热点对象核心字段：`Id`、`Topic`、`TopicSource`、`Version`、`HotValue`、`Summary`、`StructureSummary`（结构化摘要，每项含 `Title`/`Summary`/`DocList`，`DocList` 元素含 `Source`/`Title`/`Url`）、`TopicUrl`、`CustomField`、`CreateTime`，以及自定义主题场景下的 `AsyncTaskId`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage`。

> **注意**：`Status`（字符串枚举 `PENDING/RUNNING/SUCCESSED/SUSPENDED/FAILED/CANCELED`）与 `TaskStatus`（整型 `0/1/2/3/4/6`）语义重复，且 `3-暂停` 标注「暂不使用」而字符串枚举仍保留 `SUSPENDED`。文档示例中的 `TaskStatus: 26`、`14` 超出枚举范围，属占位值，不可作为判断依据。建议以字符串 `Status` 为准，并对未知值做兜底。另外 `CustomField`、`CreateTime`、`TopicUrl` 仅在 `ListHotTopics` 返回中列出，[GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) 的返回表未包含，两接口字段并非完全对齐。

### 新闻类别（ListHotNewsWithType）

`NewsType`（单选）与 `NewsTypes`（多选数组）取值：`society`（社会时事）、`person`（人物新闻）、`government`（党政时事）。返回按类别分组，每组含 `News` 数组、`NewsType`、`NewsTypeName`、`TotalPages`。新闻对象字段包括 `Title`、`Content`、`Summary`、`Author`、`Source`、`SearchSource`/`SearchSourceName`、`Tag`、`PubTime`、`UpdateTime`、`Url`、`ImageUrls`、`DocUuid`。详见 [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md)。

### 分页

两套分页机制并存：

- **Token 分页**（`ListHotSources`、`ListHotTopics`、四个视角接口、`ListPlanningProposal`）：请求 `NextToken` + `MaxResults`，响应回传 `NextToken`、`MaxResults`、`TotalCount`。首次请求不传 `NextToken`，之后透传上一次返回值直到为空。
- **页码分页**（`ListHotNewsWithType`）：请求 `Current`（页码）+ `Size`（每页条数），响应用 `TotalPages`。

> **注意**：不要把 `NextToken` 分页逻辑套用到 `ListHotNewsWithType`，该接口无 `NextToken`/`TotalCount` 字段。

### 视角对象的公共结构

四个视角接口均返回「视角」结构：`Point`（生成的视角）、`Summary`（摘要）、`Outlines[]`（每项含 `Outline` 大纲与 `Summary` 大纲摘要）。差异在于外层聚合维度：

- `ListHotViewPoints` / `ListTimedViewAttitude` / `ListWebReviewPoints`：以观点为单位，含 `Attitude`、`AttitudeType`、`Ratio`（观点占比）与 `ViewPoints[]`；证据分别为 `News[]`（新闻列表）、单条新闻字段（`Title`/`Source`/`PubTime`/`Url`）、`Comments[]`（`Username`/`Text`/`Source`/`Title`/`Url`）。
- `ListFreshViewPoints`：无观点聚合层，`Data` 直接是视角对象数组。

> **注意**：`ListHotViewPoints` 中 `DocUuid` 声明为 string，但示例给出数值 `123456`；`Tags` 声明为字符串数组，示例却是嵌套数组 `"标签1","标签2"`。解析时建议做宽松类型处理。`ListTimedViewAttitude` 的 `PubTime` 示例为 `2024-01-22 10:29`（缺秒），与其他接口的 `YYYY-MM-dd HH:mm:ss` 不一致。

## 使用方式

### 典型调用链路

1. `ListHotSources` → 拿到可用 `Source` 列表。
2. `ListHotTopics`（传 `TopicSource`，可加 `TopicQuery`/时间区间）→ 拿到 `Topic`、`Version`、`Id`；需要详情时用 `GetTopicById`。
3. 以 `TopicSource` + `Topic` 调用 `ListHotViewPoints` / `ListTimedViewAttitude` / `ListWebReviewPoints` / `ListFreshViewPoints`，获取候选视角与大纲。
4. `ListPlanningProposal`（传 `ViewPointType`、可选 `TopicVersion`、`Titles`）→ 获取成型的选题策划。
5. 分流：
   - 需要文档交付 → `ExportHotTopicPlanningProposals`（`ExportType=word|xmind`）。
   - 需要多视角合并 → `RunTopicSelectionMerge`。

### 流式融合：RunTopicSelectionMerge

请求：`WorkspaceId`（必填）、`Topics`（必填，`TopicSelection` 数组，元素结构为 `Point` + `Summary` + `Outlines[]`）、`Prompt`（选填，自定义融合提示词，如「请从 xxxx的角度，分析xxxx事件」）。

响应为 `BaseLlmResponse`，按 SSE 分包：

- `Header.Event`：`task-started`（开始）/ `task-finished`（结束）/ `task-failed`（失败）；同时携带 `SessionId`、`OriginSessionId`、`TaskId`、`TraceId`、`StatusCode`、`ErrorCode`/`ErrorMessage`。
- `Payload.Output.Text`：增量文本；`Payload.Output.Topic`：融合后的 `TopicSelection` 对象。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`、`TokenMap`（明细）。
- `End`：布尔值，标识响应包是否结束，客户端应以此作为流终止条件之一。

该接口同时说明全妙产品支持 iframe 嵌入，若只需前端集成而非服务端编排，可参考「客户对接_全妙公有云 iframe 定制方案」。

### 调试与授权

- 所有接口均可在 OpenAPI Explorer 直接调试并生成 SDK 示例，无需手工计算签名。
- RAM 授权 Action 形如 `aimiaobi:<接口名>`，资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。访问级别：查询类为 `list`，`GetTopicById` 与 `ExportHotTopicPlanningProposals` 为 `get`，`RunTopicSelectionMerge` 为 `create`。

## 限制和注意事项

- **导出链接有效期 1 小时**：`ExportHotTopicPlanningProposals` 返回的 `Data` 是可公开访问 URL，一小时后失效。需长期留存请立即下载转存，且不要将该 URL 作为持久化字段入库。
- **自定义视角需带 ID**：`ViewPointType=CustomViewPoints` 时，`ListPlanningProposal` 与导出接口需传 `CustomViewPointId` 或 `CustomViewPointIds`，否则无法定位策划内容。
- **自定义主题为异步**：`TopicSource=Custom` 场景下热点对象带 `AsyncTaskId`/`Status`，需轮询状态成功后再取 `StructureSummary`，失败时读 `TaskErrorMessage`。
- **示例值不可当作真实语义**：多数接口示例中 `Code` 为 `NoData` 却同时 `Success: true`、`Message: success`，`MaxResults`/`TotalCount` 为随机数。判断成功请以 `Success` 与 `HttpStatusCode` 为准，不要依赖 `Code` 字面值。
- **请求语法信息不完整**：[ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) 的「请求语法」仅给出 `POST HTTP/1.1`，未含路径；其余接口未列请求语法。实际 endpoint、路径与协议版本请以 OpenAPI Explorer 或官方 SDK 为准。
- **字段类型跨接口不一致**：`HotValue` 在 `ListHotTopics` 中为 `integer`，在 `GetTopicById` 中为 `long`，建议统一按 64 位整型解析。
- **错误码**：仅 `RunTopicSelectionMerge` 显式列出 403 `NoPermission`（提示检查 workspaceId）；其余接口需查阅 AiMiaoBi 2023-08-01 错误中心。
- **版本演进**：各接口均提供「变更历史」链接，`CustomField`、`CreateTimeStart/End`、`TopicUrl` 等属较新增字段，老版本 SDK 可能不含，升级前请核对变更详情。

## 来源文档

- [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics)
- [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtopicselectionmerge)
- [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotnewswithtype)
- [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotsources)
- [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhottopics)
- [GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicbyid)
- [ListHotViewPoints - 获取热门视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotviewpoints-f5b56834fe3de5e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotviewpoints)
- [ListTimedViewAttitude - 获取时效性视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listtimedviewattitude-87c50823d6877c36.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtimedviewattitude)
- [ListFreshViewPoints - 获取新颖视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listfreshviewpoints-5ac76a5b6c3f4436.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listfreshviewpoints)
- [ListWebReviewPoints - 获取网友视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listwebreviewpoints-3943abfd6701e5cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwebreviewpoints)
- [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exporthottopicplanningproposals)
- [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listplanningproposal)



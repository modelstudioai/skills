# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

妙策（MiaoCe）选题热点 API 是 AiMiaoBi `2023-08-01` 版本下的一组接口，覆盖「热榜源 → 热点话题 → 多维视角 → 选题策划 → 导出」的完整链路。开发者可用它拉取头条/夸克/百度/新浪等三方热榜及聚合话题，获取热门、时效性、新颖、网友四类视角，并将多个视角融合为带大纲的选题策划文档。除 `RunTopicSelectionMerge` 为 SSE 流式生成接口外，其余均为普通查询/导出接口。

## 接口总览

完整清单见 [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md)。

| 接口 | 用途 | RAM Action / 访问级别 |
| --- | --- | --- |
| ListHotSources | 获取三方热榜源列表 | `aimiaobi:ListHotSources` / list |
| ListHotNewsWithType | 按新闻类别获取选题热点新闻列表 | `aimiaobi:ListHotNewsWithType` / list |
| ListHotTopics | 获取热点话题列表（支持多条件筛选） | `aimiaobi:ListHotTopics` / list |
| GetTopicById | 按 ID 获取单个热点对象 | `aimiaobi:GetTopicById` / get |
| ListHotViewPoints | 热门视角列表 | `aimiaobi:ListHotViewPoints` / list |
| ListTimedViewAttitude | 时效性视角列表 | `aimiaobi:ListTimedViewAttitude` / list |
| ListFreshViewPoints | 新颖视角列表 | `aimiaobi:ListFreshViewPoints` / list |
| ListWebReviewPoints | 网友视角列表 | `aimiaobi:ListWebReviewPoints` / list |
| ListPlanningProposal | 获取选题策划列表（含大纲） | `aimiaobi:ListPlanningProposal` / list |
| ExportHotTopicPlanningProposals | 导出选题策划为 word/xmind | `aimiaobi:ExportHotTopicPlanningProposals` / get |
| RunTopicSelectionMerge | 多视角融合生成选题策划（SSE） | `aimiaobi:RunTopicSelectionMerge` / create |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 数据模型与关键参数

### 热榜源与新闻类别

- `TopicSource` 取值：`Toutiao`（头条）、`Quark`（夸克）、`Baidu`（百度）、`Sina`（新浪）、`Custom`（自定义）、`Aggregation`（聚合后的全国热点话题榜）。可通过 [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) 动态获取，返回项含 `Source`、`Description`、`Sort`、`Show`（是否控制台展示）。
- `NewsType` / `NewsTypes`（ListHotNewsWithType）：`society` 社会时事、`person` 人物新闻、`government` 党政时事。单值与数组两种入参并存，多选场景用 `NewsTypes`。

### 热点话题筛选（ListHotTopics）

[ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) 支持的筛选维度最多：

| 参数 | 说明 |
| --- | --- |
| `TopicSource` | 热榜源筛选，`Aggregation` 表示聚合话题榜 |
| `Topics` / `TopicIds` | 主题名称列表 / 主题 ID 列表 |
| `TopicQuery` | 主题全文检索 |
| `TopicVersion` | 数据版本，形如 `2024-09-10_08` |
| `WithNews` | 响应是否携带关联新闻 |
| `CustomField` | 自定义业务字段，keyword 精确匹配，≤255 字符 |
| `CreateTimeStart` / `CreateTimeEnd` | 创建时间闭区间，`yyyy-MM-dd HH:mm:ss` |
| `NextToken` / `MaxResults` | 游标分页 |

返回的热点对象核心字段：`Id`、`Topic`、`TopicSource`、`HotValue`、`Summary`、`StructureSummary`（结构化摘要 + `DocList` 引用文章）、`Version`、`TopicUrl`、`CreateTime`。自定义主题场景额外返回 `AsyncTaskId`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage`。

> **注意**：异步任务状态存在两套表达——字符串枚举 `Status`（`PENDING`/`RUNNING`/`SUCCESSED`/`SUSPENDED`/`FAILED`/`CANCELED`）与整型 `TaskStatus`（0 待执行、1 执行中、2 成功、3 暂停「暂不使用」、4 失败、6 取消）。二者语义重叠且整型缺少 5，建议以 `Status` 为准判断终态；另外 `SUCCESSED` 为文档原文拼写，勿写成 `SUCCEEDED`。

> **注意**：`GetTopicById` 的返回体不含 `CustomField`、`CreateTime`、`TopicUrl`，而 `ListHotTopics` 含有；`HotValue` 在前者标注为 `long`、后者为 `integer`。若依赖这些新增字段，请走列表接口而非详情接口。

### 视角对象

四类视角接口返回结构不完全一致：

- 热门视角（[ListHotViewPoints - 获取热门视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotviewpoints-f5b56834fe3de5e8.md)）：`Attitude`、`AttitudeType`、`Ratio`（观点占比）、`News[]`（相关新闻）、`ViewPoints[]`。
- 时效性视角：`Attitude`、`AttitudeType`、`Ratio`、`PubTime`、`Source`、`Title`、`Url`、`ViewPoints[]`，无 `News` 数组，观点本身即一条新闻。
- 网友视角：`Attitude`、`AttitudeType`、`Ratio`、`Comments[]`（`Username`/`Text`/`Source`/`Url`）、`ViewPoints[]`。
- 新颖视角：直接返回 `Point`、`Summary`、`Outlines[]`，不带观点聚合层。

`ViewPoints[]` 元素统一为 `{ Point, Summary, Outlines: [{ Outline, Summary }] }`，可直接作为 `RunTopicSelectionMerge` 的 `Topics` 输入（`TopicSelection` 结构）。

## 使用方式

### 典型调用链

1. `ListHotSources` 拿到可用热榜源。
2. `ListHotTopics`（可加 `TopicSource=Aggregation`、时间区间、`CustomField`）定位话题，拿到 `Topic` + `TopicSource` + `Version`。
3. 用 `TopicSource` + `Topic`（三者均为必填）调用任一视角接口，或用 `ListPlanningProposal` 直接取策划。
4. 需要定制融合时调用 `RunTopicSelectionMerge`；需要落盘时调用 `ExportHotTopicPlanningProposals`。

### 身份标识：AgentKey vs WorkspaceId

绝大多数接口以 `AgentKey`（形如 `xxxxx_p_efm`）作为业务空间唯一标识且必填；但 [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) 使用 `WorkspaceId`。

> **注意**：同一目录下的接口鉴权入参不统一（`AgentKey` 与 `WorkspaceId` 混用），封装 SDK 时需分别处理，不要复用同一个「空间 ID」字段。`RunTopicSelectionMerge` 在 `WorkspaceId` 赋值错误时返回 HTTP 403 `NoPermission`。

### 分页

- 游标分页（多数接口）：请求 `NextToken` + `MaxResults`，响应回传 `NextToken`、`MaxResults`、`TotalCount`；`NextToken` 为空表示结束。
- 页码分页（仅 `ListHotNewsWithType`）：请求 `Current` + `Size`，响应用 `TotalPages`。

> **注意**：`ListHotNewsWithType` 与其他接口的分页协议不同，且其 `Data` 是按 `NewsType` 分组的数组（每组内含 `News[]` 与 `TotalPages`），不是扁平列表，解析时勿套用通用分页逻辑。

### 流式融合接口

`RunTopicSelectionMerge` 入参：`WorkspaceId`（必填）、`Topics`（必填，`TopicSelection` 数组）、`Prompt`（可选，自定义融合提示词，如「请从 xxx 的角度，分析 xxx 事件」）。

响应为 SSE 分包，结构为 `Header` + `Payload` + `RequestId` + `End`：

- `Header.Event`：`task-started` / `task-finished` / `task-failed`；另有 `SessionId`、`OriginSessionId`、`TaskId`、`TraceId`、`StatusCode`、`ErrorCode`、`ErrorMessage`。
- `Payload.Output.Text`：增量文本；`Payload.Output.Topic`：融合后的 `TopicSelection`（`Point` / `Summary` / `Outlines`）。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`、`TokenMap`（明细）。
- `End=true` 标识响应包结束。

> **注意**：文档示例中 `TotalTokens=38` 小于 `InputTokens=78`，示例数值不自洽，仅作字段示意，实际用量以运行时返回为准。

### 导出

`ExportHotTopicPlanningProposals` 必填 `AgentKey`、`TopicSource`、`Topic`；可选 `ExportType`（`word` / `xmind`）、`ViewPointType`、`Titles`、`CustomViewPointIds`。返回 `Data` 为一个可公开访问的下载 URL，**一小时后失效**，需及时下载或转存。

`ViewPointType` 枚举（`ListPlanningProposal` 必填、导出接口可选）：`CustomViewPoints`、`HotViewPoints`、`TimedViewPoints`、`WebReviewPoints`、`FreshViewPoints`。注意时效性视角在此处为 `TimedViewPoints`，而对应查询接口名为 `ListTimedViewAttitude`，命名不一致。

## 限制与注意事项

- **响应外壳不统一**：查询类接口为 `Code` / `Message` / `HttpStatusCode` / `Success` / `RequestId` / `Data`；流式接口为 `Header` / `Payload` / `End`。判成功请用 `Success` 字段，不要只看 HTTP 200。
- **`Code` 示例值为 `NoData`**：多篇文档的正常返回示例把 `Code` 写成 `NoData`、`Message` 写成 `success`，属示例噪声；`ListHotNewsWithType` 用的是 `successful`。不要把 `NoData` 当作成功码硬编码。
- **必填组合**：所有视角接口与 `ListPlanningProposal`、导出接口都要求 `TopicSource` + `Topic` 成对传入，缺一会失败；`Topic` 是「主题唯一名称」而非 `Id`，`GetTopicById` 才用 `Id`。
- **自定义视角场景**：`CustomViewPointId` / `CustomViewPointIds` 仅在 `ViewPointType=CustomViewPoints` 时有意义；自定义主题的热点数据由异步任务产出，需先轮询 `Status` 到终态再取视角。
- **字段类型漂移**：`ListHotViewPoints` 中 `DocUuid` 参数表标注 string，JSON 示例却是数字 `123456`；`Tags` 示例出现嵌套数组。反序列化建议宽松处理。
- **时间格式不一致**：`PubTime` 在热门视角为 `YYYY-MM-dd HH:mm:ss`，在时效性视角示例为 `2024-01-22 10:29`（无秒）；话题时间筛选统一要求 `yyyy-MM-dd HH:mm:ss`。
- **权限**：全部接口需在 RAM 策略中授予对应 `aimiaobi:*` Action，资源写 `*`。
- **前端集成**：全妙产品支持 iframe 嵌入，`RunTopicSelectionMerge` 文档中指向《客户对接_全妙公有云 iframe 定制方案》，纯前端场景可优先考虑该方案而非自行拼装 API。
- 调试可在 OpenAPI Explorer 直接运行并生成 SDK 示例；错误码统一查阅 AiMiaoBi `2023-08-01` 错误中心。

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
- [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listplanningproposal)
- [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exporthottopicplanningproposals)



# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

本页汇总 AiMiaoBi（`2023-08-01`）「妙策-选题热点」目录下的 11 个 OpenAPI，覆盖从三方热榜源、热点话题、多维视角（热门/时效性/新颖/网友）到选题策划与文档导出的完整链路。除 `RunTopicSelectionMerge` 为 SSE 流式生成接口外，其余均为同步查询接口，统一以 `AgentKey` 标识业务空间。目录索引见 [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md)。

## 接口清单与能力分层

| 层级 | 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 数据源 | `ListHotSources` | 获取三方热榜源列表（含 `Source` 标识、`Show`、`Sort`） | `aimiaobi:ListHotSources` / list |
| 素材 | `ListHotNewsWithType` | 按新闻类别获取选题热点新闻列表 | `aimiaobi:ListHotNewsWithType` / list |
| 话题 | `ListHotTopics` | 热点话题列表，支持多条件筛选 | `aimiaobi:ListHotTopics` / list |
| 话题 | `GetTopicById` | 按 `Id` 获取单个热点对象 | `aimiaobi:GetTopicById` / get |
| 视角 | `ListHotViewPoints` | 热门视角（观点聚类 + 相关新闻 + 视角大纲） | `aimiaobi:ListHotViewPoints` / list |
| 视角 | `ListTimedViewAttitude` | 时效性视角（带 `PubTime` 的观点） | `aimiaobi:ListTimedViewAttitude` / list |
| 视角 | `ListFreshViewPoints` | 新颖视角（直接返回 `Point`/`Summary`/`Outlines`） | `aimiaobi:ListFreshViewPoints` / list |
| 视角 | `ListWebReviewPoints` | 网友视角（`Comments` 评论列表 + 观点占比） | `aimiaobi:ListWebReviewPoints` / list |
| 策划 | `ListPlanningProposal` | 按视角类型获取选题策划（标题 + 摘要 + 大纲） | `aimiaobi:ListPlanningProposal` / list |
| 策划 | `RunTopicSelectionMerge` | 多个选题视角融合生成，SSE 流式返回 | `aimiaobi:RunTopicSelectionMerge` / create |
| 导出 | `ExportHotTopicPlanningProposals` | 导出 word / xmind，返回临时 URL | `aimiaobi:ExportHotTopicPlanningProposals` / get |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`。除 `RunTopicSelectionMerge` 外全部接口使用。
- `TopicSource` + `Topic`：视角类与策划类接口的定位二元组，均为必填。`TopicSource` 取值来自 `ListHotSources`，已知枚举：`Toutiao`（头条）、`Quark`（夸克）、`Baidu`（百度）、`Sina`（新浪）、`Custom`（自定义）、`Aggregation`（聚合后的全国热点话题榜）。
- 分页：`NextToken` + `MaxResults`（游标式），响应回传 `NextToken`、`MaxResults`、`TotalCount`。

> **注意**：`RunTopicSelectionMerge` 使用 `WorkspaceId`（业务空间 ID）而非 `AgentKey`，两者不可混用；该接口返回 403 `NoPermission` 时，官方描述为「请检查 workspaceId 的赋值」。参见 [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md)。

> **注意**：`ListHotNewsWithType` 采用页码式分页（`Current` + `Size`，响应含 `TotalPages`），与其余接口的 `NextToken`/`MaxResults` 游标分页不一致，封装通用分页逻辑时需区分。参见 [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md)。

### ListHotTopics 筛选参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `TopicSource` | string | 热榜源筛选；`Aggregation` 表示聚合全国热点榜 |
| `Topics` / `TopicIds` | array\<string\> | 按主题名称 / 主题 ID 批量筛选 |
| `TopicQuery` | string | 主题全文检索 |
| `TopicVersion` | string | 数据版本筛选（如 `2024-09-10_08`） |
| `WithNews` | boolean | 响应是否携带新闻明细 |
| `CustomField` | string | 自定义业务字段，keyword 精确匹配，≤255 字符 |
| `CreateTimeStart` / `CreateTimeEnd` | string | 创建时间闭区间，`yyyy-MM-dd HH:mm:ss` |

返回对象核心字段：`Id`、`Topic`、`TopicSource`、`HotValue`、`Summary`、`StructureSummary[]`（`Title`/`Summary`/`DocList[]`，`DocList` 含 `Source`/`Title`/`Url`）、`Version`、`CustomField`、`CreateTime`、`TopicUrl`；自定义主题场景另有 `AsyncTaskId`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage`。详见 [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md)。

> **注意**：异步任务状态存在两套表达——字符串 `Status`（`PENDING`/`RUNNING`/`SUCCESSED`/`SUSPENDED`/`FAILED`/`CANCELED`）与整型 `TaskStatus`（0 待执行、1 执行中、2 成功、3 暂停（暂不使用）、4 失败、6 取消）。文档示例值给出 `26`、`14` 等超出枚举范围的取值，属示例噪声，请以枚举定义为准，并优先使用 `Status`。

> **注意**：`CustomField`、`CreateTime`、`TopicUrl` 仅在 `ListHotTopics` 的响应中定义，[GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) 的返回结构未包含这些字段，单条查询不要依赖它们。

### 视角类型枚举（ViewPointType）

`ListPlanningProposal`（必填）与 `ExportHotTopicPlanningProposals`（可选）共用：

- `CustomViewPoints`：自定义视角，需配合 `CustomViewPointId` / `CustomViewPointIds`
- `HotViewPoints`：热门视角
- `TimedViewPoints`：时效性视角
- `WebReviewPoints`：网友视角
- `FreshViewPoints`：新颖视角

> **注意**：枚举值为 `TimedViewPoints`，而对应查询接口名为 `ListTimedViewAttitude`，命名不对称，勿按接口名拼枚举。另外 `ViewPointType` 在 `ListPlanningProposal` 中必填、在导出接口中可选，缺省时导出范围以服务端默认行为为准。

### RunTopicSelectionMerge 参数与响应

请求：`WorkspaceId`（必填）、`Topics`（必填，`TopicSelection` 数组）、`Prompt`（可选，自定义融合提示词，如「请从 xxxx 的角度，分析 xxxx 事件」）。

响应为 `BaseLlmResponse` 流式包：

- `Header`：`Event`（`task-started` / `task-finished` / `task-failed`）、`SessionId`、`OriginSessionId`、`TaskId`、`TraceId`、`StatusCode`、`ErrorCode`、`ErrorMessage`
- `Payload.Output`：`Text`（增量文本）、`Topic`（融合后的 `TopicSelection`：`Point`、`Summary`、`Outlines[{Outline, Summary}]`）
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`、`TokenMap`
- `End`（boolean）：流结束标志，客户端应以此终止读取

## 使用方式

典型集成链路：

1. `ListHotSources` 拉取可用热榜源，缓存 `Source` 标识（`Show=false` 的源不在控制台展示，按需过滤）。
2. `ListHotTopics`（可设 `TopicSource=Aggregation` 获取聚合榜）拿到 `Topic`、`TopicSource`、`Version`；需要单条详情时用 `GetTopicById(Id)`。
3. 并行调用四类视角接口（`ListHotViewPoints` / `ListTimedViewAttitude` / `ListFreshViewPoints` / `ListWebReviewPoints`），入参统一为 `AgentKey + TopicSource + Topic`。
4. `ListPlanningProposal` 按 `ViewPointType` 获取策划标题与大纲；如需素材原文，用 `ListHotNewsWithType`（`NewsType`/`NewsTypes`：`society` 社会时事、`person` 人物新闻、`government` 党政时事）。
5. 需要跨视角合并时调用 `RunTopicSelectionMerge`，按 SSE 消费 `Payload.Output.Text` 直至 `End=true`。
6. `ExportHotTopicPlanningProposals` 导出 `word` 或 `xmind`，`Data` 为可公开访问 URL。

调试与 SDK：所有接口可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ApiName>`）直接运行并自动生成 SDK 示例，免去手工签名。全妙产品同时支持 iframe 嵌入，前端集成可参考「客户对接_全妙公有云 iframe 定制方案」。

## 限制和注意事项

- **导出链接时效**：`ExportHotTopicPlanningProposals` 返回的 URL 为公开可访问地址，**1 小时后失效**，需立即下载或转存，不要作为长期链接分发。
- **成功判定**：查询类接口以 `Success`（boolean）为准，`Code` 可能为 `NoData`、`Message` 为 `success`，示例中 `Code=NoData` 与 `Success=true` 并存，不要把 `Code` 当作唯一成功标志。
- **字段类型不稳定**：`ListHotViewPoints` 文档定义 `DocUuid` 为 string，示例中却为数字 `123456`；`Tags` 定义为 string 数组，示例为嵌套数组。反序列化建议宽松处理（字符串/数字兼容、数组扁平化）。
- **时间格式不统一**：`PubTime` 在 `ListHotNewsWithType`/`ListHotViewPoints` 为 `yyyy-MM-dd HH:mm:ss`，在 `ListTimedViewAttitude` 示例为 `2024-01-22 10:29`（缺秒），解析需容错。
- **请求语法缺失**：`ListHotTopics` 文档的「请求语法」仅给出 `POST HTTP/1.1` 而无路径，实际调用请通过 SDK 或 OpenAPI Explorer 生成的签名请求，不要手工拼 URL。
- **权限**：调用前为 RAM 用户/角色授予对应 `aimiaobi:*` Action；由于不支持资源级授权，策略 `Resource` 需为 `*`。
- **错误码**：除 `RunTopicSelectionMerge` 明确列出 403 `NoPermission` 外，其余接口统一指向错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **自定义主题异步语义**：`AsyncTaskId`、`CreateUser`、`Status`、`TaskStatus`、`TaskErrorMessage` 仅在 `TopicSource=Custom` 场景有意义；`TaskStatus=3`（暂停）标注为「暂不使用」，`SUCCESSED` 为官方拼写，勿写成 `SUCCEEDED`。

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



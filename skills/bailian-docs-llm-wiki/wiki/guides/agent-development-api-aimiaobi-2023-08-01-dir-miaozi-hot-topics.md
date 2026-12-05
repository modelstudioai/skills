# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

妙策（AiMiaoBi `2023-08-01`）选题热点 API 组提供从热榜数据获取、多维度视角分析到选题策划生成与导出的完整链路。开发者可通过这组接口实现自动化内容选题工作流，涵盖热点新闻聚合、热门/时效性/新颖/网友四类视角提取，以及选题融合与文档导出能力。

## API 总览

本目录包含以下 11 个接口，按功能可分为三层：

| 层级 | 接口 | 用途 |
|------|------|------|
| **数据源** | [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) | 获取所有可用热榜平台 |
| **数据源** | ListHotNewsWithType | 按新闻类别获取热点新闻列表 |
| **数据源** | ListHotTopics | 获取聚合后的热点话题列表 |
| **数据源** | GetTopicById | 根据 ID 获取单个热点事件详情 |
| **视角分析** | ListHotViewPoints | 热门视角（含观点占比与相关新闻） |
| **视角分析** | ListTimedViewAttitude | 时效性视角（按时间维度） |
| **视角分析** | ListFreshViewPoints | 新颖视角（差异化角度） |
| **视角分析** | ListWebReviewPoints | 网友视角（含评论原文） |
| **策划输出** | ListPlanningProposal | 获取选题策划列表（大纲+摘要） |
| **策划输出** | RunTopicSelectionMerge | 多视角融合生成选题策划（SSE 流式） |
| **策划输出** | ExportHotTopicPlanningProposals | 导出策划文档（word/xmind） |

完整接口目录参见 [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md)。

## 支持的热榜源

通过 `ListHotSources` 可动态获取全部热榜源。已知内置源包括：

- **Toutiao** — 头条
- **Quark** — 夸克
- **Baidu** — 百度
- **Sina** — 新浪
- **Custom** — 自定义主题
- **Aggregation** — 聚合后的全国热点话题榜

`ListHotNewsWithType` 额外支持按新闻类别筛选：`society`（社会时事）、`person`（人物新闻）、`government`（党政时事）。

## 关键参数说明

### 公共参数

| 参数 | 说明 |
|------|------|
| `AgentKey` | 业务空间唯一标识，大部分接口必填。格式如 `xxxxx_p_efm` |
| `WorkspaceId` | 仅 `RunTopicSelectionMerge` 使用，替代 AgentKey |
| `TopicSource` | 热榜源标识，视角类接口和策划类接口必填 |
| `Topic` | 热榜主题名称，视角类接口和策划类接口必填 |

> **注意**：`RunTopicSelectionMerge` 使用 `WorkspaceId` 而非 `AgentKey` 作为空间标识，与其他接口不一致，集成时需注意区分。详见 [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md)。

### 分页模式

接口采用两种分页方式：

- **Token 分页**（多数接口）：通过 `NextToken` + `MaxResults` 翻页，响应中返回下一页 Token 和 `TotalCount`。
- **页码分页**（`ListHotNewsWithType`）：通过 `Current`（页码）+ `Size`（每页条数）翻页，响应中返回 `TotalPages`。

### 视角类型枚举（ViewPointType）

用于 `ListPlanningProposal` 和 `ExportHotTopicPlanningProposals`：

| 值 | 含义 |
|----|------|
| `CustomViewPoints` | 自定义视角 |
| `HotViewPoints` | 热门视角 |
| `TimedViewPoints` | 时效性视角 |
| `WebReviewPoints` | 网友视角 |
| `FreshViewPoints` | 新颖视角 |

### 异步任务状态（自定义主题场景）

`GetTopicById` 和 `ListHotTopics` 返回的 `TaskStatus` 字段：

| 值 | 状态 |
|----|------|
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 4 | 执行失败 |
| 6 | 任务取消 |

对应字符串状态 `Status`：`PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `CANCELED`。

## 典型调用流程

```
1. ListHotSources          → 获取可用热榜源
2. ListHotTopics           → 拉取热点话题列表（可按源、关键词、时间范围筛选）
3. ListHotViewPoints       → 对目标话题提取热门视角
   ListTimedViewAttitude   → 提取时效性视角
   ListFreshViewPoints     → 提取新颖视角
   ListWebReviewPoints     → 提取网友视角
4. ListPlanningProposal    → 获取各视角下的选题策划（大纲+摘要）
5. RunTopicSelectionMerge  → 将多个视角融合为一个选题策划（流式返回）
6. ExportHotTopicPlanningProposals → 导出为 word 或 xmind 文档
```

### RunTopicSelectionMerge 流式响应

该接口通过 SSE 返回，事件类型：
- `task-started` — 任务开始
- `task-finished` — 任务完成
- `task-failed` — 任务失败

响应体包含 `Output.Text`（文本结果）和 `Output.Topic`（结构化选题对象，含 `Point`、`Summary`、`Outlines`），以及 `Usage`（Token 用量统计）。

请求参数中 `Topics` 为 `TopicSelection` 结构数组，`Prompt` 可选传入自定义融合提示词。

### 导出文档

[ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) 返回一个可公开访问的 URL，**有效期仅 1 小时**。支持 `word` 和 `xmind` 两种格式（通过 `ExportType` 指定）。

## 限制与注意事项

1. **权限**：所有接口均需 RAM 授权，Action 格式为 `aimiaobi:<接口名>`，资源类型为全部资源（不支持资源级授权）。`RunTopicSelectionMerge` 的访问级别为 `create`，其余查询类为 `list` 或 `get`。
2. **错误处理**：`RunTopicSelectionMerge` 在 `WorkspaceId` 无效时返回 HTTP 403（`NoPermission`）。其他接口统一通过 `Code` + `Success` 字段判断结果。
3. **ListHotTopics 扩展筛选**：支持 `CustomField`（精确匹配，上限 255 字符）、`CreateTimeStart` / `CreateTimeEnd`（格式 `yyyy-MM-dd HH:mm:ss`）、`TopicQuery`（全文检索）等高级过滤条件。
4. **自定义主题**：使用 `TopicSource=Custom` 时，热点数据为异步生成，需轮询 `TaskStatus` 等待完成后再调用视角类接口。
5. **iframe 嵌入**：全妙产品支持 iframe 嵌入方式对接，具体方案见产品文档中的 iframe 定制方案说明。

## 来源文档

- [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics)
- [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtopicselectionmerge)
- [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotnewswithtype)
- [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotsources)
- [GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicbyid)
- [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhottopics)
- [ListHotViewPoints - 获取热门视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotviewpoints-f5b56834fe3de5e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotviewpoints)
- [ListFreshViewPoints - 获取新颖视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listfreshviewpoints-5ac76a5b6c3f4436.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listfreshviewpoints)
- [ListWebReviewPoints - 获取网友视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listwebreviewpoints-3943abfd6701e5cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwebreviewpoints)
- [ListTimedViewAttitude - 获取时效性视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listtimedviewattitude-87c50823d6877c36.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtimedviewattitude)
- [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listplanningproposal)
- [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exporthottopicplanningproposals)



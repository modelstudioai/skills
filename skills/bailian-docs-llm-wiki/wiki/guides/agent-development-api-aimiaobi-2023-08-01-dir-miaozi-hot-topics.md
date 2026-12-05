# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

妙策（AiMiaoBi）选题热点 API 组提供从热榜数据采集、多维视角分析到选题策划生成与导出的完整链路。开发者可通过这组接口获取多平台热点事件，提取热门/时效性/网友/新颖等多维度视角，并将多个视角融合为结构化的选题策划方案。所有接口归属 `AiMiaoBi/2023-08-01` 版本，通过阿里云 OpenAPI 调用。

## 接口总览

本目录包含 11 个接口，按功能可分为三层：

| 层级 | 接口 | 用途 |
|------|------|------|
| 数据获取 | [ListHotSources](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) | 获取三方热榜源列表 |
| 数据获取 | ListHotNewsWithType | 按新闻类别获取热点新闻列表 |
| 数据获取 | ListHotTopics | 获取聚合后的热点话题列表 |
| 数据获取 | GetTopicById | 根据 ID 获取单个热点事件详情 |
| 视角分析 | ListHotViewPoints | 热门视角（含观点占比与相关新闻） |
| 视角分析 | ListTimedViewAttitude | 时效性视角（按时间线组织观点） |
| 视角分析 | ListWebReviewPoints | 网友视角（含评论原文） |
| 视角分析 | ListFreshViewPoints | 新颖视角（差异化切入角度） |
| 策划输出 | ListPlanningProposal | 获取选题策划列表（大纲+摘要） |
| 策划输出 | RunTopicSelectionMerge | 将多个视角融合为一个选题策划 |
| 策划输出 | ExportHotTopicPlanningProposals | 导出策划文档（Word/XMind） |

## 支持的热榜源

通过 `ListHotSources` 可动态获取当前可用的热榜源。已知内置源包括：

- **Toutiao** — 头条
- **Quark** — 夸克
- **Baidu** — 百度
- **Sina** — 新浪
- **Custom** — 自定义主题
- **Aggregation** — 聚合后的全国热点话题榜

`ListHotNewsWithType` 额外支持按新闻类别筛选：`society`（社会时事）、`person`（人物新闻）、`government`（党政时事）。

## 关键参数说明

### 鉴权标识

> **注意**：本组接口存在两种业务空间标识方式。大部分接口使用 `AgentKey`（格式如 `xxxxx_p_efm`），而 [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) 使用 `WorkspaceId`。两者获取方式不同，请根据具体接口文档确认。

### 分页机制

接口采用两种分页模式：

- **Token 分页**（多数接口）：请求传 `NextToken` + `MaxResults`，响应返回下一页 `NextToken` 和 `TotalCount`。首次请求不传 `NextToken`。
- **页码分页**（ListHotNewsWithType）：请求传 `Current`（页码）+ `Size`（每页条数），响应返回 `TotalPages`。

### 视角分析接口的公共必填参数

四个视角接口（ListHotViewPoints / ListTimedViewAttitude / ListWebReviewPoints / ListFreshViewPoints）均需传入：

| 参数 | 类型 | 说明 |
|------|------|------|
| AgentKey | string | 业务空间标识 |
| TopicSource | string | 热榜源标识（如 `Toutiao`） |
| Topic | string | 热榜主题名称（精确匹配） |

### 选题策划类型枚举

[ListPlanningProposal](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) 和 ExportHotTopicPlanningProposals 的 `ViewPointType` 取值：

- `CustomViewPoints` — 自定义视角
- `HotViewPoints` — 热门视角
- `TimedViewPoints` — 时效性视角
- `WebReviewPoints` — 网友视角
- `FreshViewPoints` — 新颖视角

## 典型调用流程

```
1. ListHotSources → 获取可用热榜源
2. ListHotTopics(TopicSource=xxx) → 获取热点话题列表，拿到 Topic 名称
3. ListHotViewPoints / ListFreshViewPoints / ... → 获取各维度视角
4. ListPlanningProposal(ViewPointType=xxx, Topic=xxx) → 获取策划大纲
5. RunTopicSelectionMerge(Topics=[...]) → 融合多个视角为最终策划
6. ExportHotTopicPlanningProposals → 导出为 Word 或 XMind
```

### RunTopicSelectionMerge 特殊说明

该接口为 SSE 流式响应，返回结构包含 `Header.Event` 字段标识任务状态（`task-started` / `task-finished` / `task-failed`）。响应体中 `Payload.Output.Topic` 为融合后的结构化选题对象，包含 `Point`（视角）、`Summary`（摘要）、`Outlines`（大纲列表）。同时返回 Token 用量统计。

请求参数 `Prompt` 可选，用于自定义融合提示词；`Topics` 数组传入待融合的 `TopicSelection` 对象列表。

### 导出接口注意事项

[ExportHotTopicPlanningProposals](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) 返回的下载 URL **一小时后失效**，需及时下载。支持 `word` 和 `xmind` 两种导出格式。

## 异步任务状态（自定义主题场景）

GetTopicById 和 ListHotTopics 在自定义主题场景下返回异步任务状态：

| TaskStatus 值 | Status 字符串 | 含义 |
|---------------|--------------|------|
| 0 | PENDING | 待执行 |
| 1 | RUNNING | 执行中 |
| 2 | SUCCESSED | 成功 |
| 3 | SUSPENDED | 暂停（暂不使用） |
| 4 | FAILED | 失败 |
| 6 | CANCELED | 取消 |

> **注意**：`TaskStatus` 为整型字段，`Status` 为字符串字段，两者表达同一状态但类型不同。示例文档中 `TaskStatus` 出现了超出枚举范围的示例值（如 14、26），实际使用时应以上述枚举为准。

## RAM 授权

所有接口的资源类型均为"全部资源"，不支持资源级授权。Action 格式为 `aimiaobi:<接口名>`，例如 `aimiaobi:ListHotTopics`。RunTopicSelectionMerge 的访问级别为 `create`，其余查询类接口为 `list` 或 `get`。

常见错误码：HTTP 403 + `NoPermission` 通常表示 `WorkspaceId` 或 `AgentKey` 赋值有误。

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



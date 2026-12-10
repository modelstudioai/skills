# agent development api aimiaobi 2023 08 01 dir miaozi hot topics

妙策（AiMiaoBi `2023-08-01`）选题热点 API 组提供从热榜源发现、热点话题检索、多维度视角分析到选题策划生成与导出的完整链路。开发者可通过这组接口构建自动化的内容选题工作流，支持头条、夸克、百度、新浪等主流热榜源以及自定义主题。所有接口均通过阿里云 OpenAPI 调用，需配置 RAM 权限并传入业务空间标识。

## 接口总览

本目录包含 11 个接口，按功能可分为四层：

| 层级 | 接口 | 用途 |
|------|------|------|
| 数据源 | [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) | 枚举可用热榜平台 |
| 热点检索 | ListHotTopics、ListHotNewsWithType、GetTopicById | 获取热点话题及关联新闻 |
| 视角分析 | ListHotViewPoints、ListTimedViewAttitude、ListFreshViewPoints、ListWebReviewPoints | 从不同维度生成选题视角 |
| 策划输出 | ListPlanningProposal、RunTopicSelectionMerge、ExportHotTopicPlanningProposals | 聚合策划方案并导出文档 |

## 支持的热榜源

通过 `ListHotSources` 可动态获取当前可用的热榜源列表。根据 [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) 和 GetTopicById 的返回参数文档，目前已知支持的热榜源标识包括：

- **Toutiao** — 头条
- **Quark** — 夸克
- **Baidu** — 百度
- **Sina** — 新浪
- **Custom** — 自定义主题
- **Aggregation** — 聚合后的全国热点话题榜

> **注意**：`ListHotNewsWithType` 使用 `AgentKey` 作为业务空间标识，而 `RunTopicSelectionMerge` 使用 `WorkspaceId`。两者含义相同但参数名不一致，集成时需注意区分。此外，`ListHotNewsWithType` 的分页采用 `Current`/`Size` 模式，其余列表接口统一使用 `NextToken`/`MaxResults` 游标分页。

## 关键参数说明

### 公共必填参数

大多数接口需要以下参数：

- **AgentKey**（string）：业务空间唯一标识，格式如 `xxxxx_p_efm`。`RunTopicSelectionMerge` 例外，使用 `WorkspaceId`。
- **TopicSource**（string）：热榜源标识，视角类和策划类接口必填。
- **Topic**（string）：热榜主题名称，视角类和策划类接口必填。

### 视角类型枚举（ViewPointType）

在 [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) 和 ExportHotTopicPlanningProposals 中使用：

| 值 | 含义 | 对应视角接口 |
|----|------|-------------|
| HotViewPoints | 热门视角 | ListHotViewPoints |
| TimedViewPoints | 时效性视角 | ListTimedViewAttitude |
| FreshViewPoints | 新颖视角 | ListFreshViewPoints |
| WebReviewPoints | 网友视角 | ListWebReviewPoints |
| CustomViewPoints | 自定义视角 | 需传入 CustomViewPointId |

### 新闻类别（NewsType）

`ListHotNewsWithType` 支持按类别筛选：`society`（社会时事）、`person`（人物新闻）、`government`（党政时事）。可通过 `NewsTypes` 数组多选。

### 异步任务状态

自定义主题场景下，ListHotTopics 和 GetTopicById 返回异步任务状态：

- 字符串形式（`Status`）：PENDING / RUNNING / SUCCESSED / SUSPENDED / FAILED / CANCELED
- 整数形式（`TaskStatus`）：0-待执行 / 1-执行中 / 2-成功 / 3-暂停 / 4-失败 / 6-取消

## 典型使用流程

```
1. ListHotSources → 获取可用热榜源
2. ListHotTopics(TopicSource=Quark) → 拿到热点话题列表及 Id
3. GetTopicById(Id=xxx) → 获取话题详情与结构化摘要
4. ListHotViewPoints / ListTimedViewAttitude / ... → 获取各维度视角
5. ListPlanningProposal(ViewPointType=HotViewPoints) → 获取选题策划
6. RunTopicSelectionMerge(Topics=[...]) → 融合多个视角为统一策划（SSE 流式返回）
7. ExportHotTopicPlanningProposals(ExportType=word) → 导出为 Word/XMind 文档
```

### RunTopicSelectionMerge 流式响应

该接口返回 SSE 事件流，Header 中的 `Event` 字段标识阶段：`task-started`（开始）、`task-finished`（结束）、`task-failed`（失败）。Payload 中包含生成的文本（`Output.Text`）和结构化选题对象（`Output.Topic`），以及 Token 用量统计。支持通过 `Prompt` 参数自定义融合提示词。

### 导出文档

[ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) 返回一个公开可访问的 URL，支持 `word` 和 `xmind` 两种格式。**该 URL 一小时后失效**，需及时下载。

## 限制和注意事项

- **权限**：所有接口的 RAM Action 前缀为 `aimiaobi:`，资源类型为全部资源（不支持资源级授权）。`RunTopicSelectionMerge` 的访问级别为 `create`（写入），其余查询接口为 `list` 或 `get`。
- **错误处理**：`RunTopicSelectionMerge` 在 WorkspaceId 无效时返回 HTTP 403（`NoPermission`）。其他接口错误码参见阿里云错误中心。
- **分页差异**：`ListHotNewsWithType` 使用传统页码分页（`Current` + `Size`），其余接口使用游标分页（`NextToken` + `MaxResults`），不要混用。
- **ListHotTopics 扩展筛选**：支持 `CustomField`（精确匹配，上限 255 字符）、`CreateTimeStart`/`CreateTimeEnd`（格式 `yyyy-MM-dd HH:mm:ss`）、`TopicQuery`（全文检索）等高级过滤条件。
- **iframe 嵌入**：全妙产品支持 iframe 嵌入方式对接，具体方案参见客户对接文档。

## 来源文档

- [妙策-选题热点](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics-31b6703b9b4c5394.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaozi-hot-topics)
- [RunTopicSelectionMerge](../../raw/_short/api-aimiaobi-2023-08-01-runtopicselectionmerge-3593266936554a26.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtopicselectionmerge)
- [ListHotNewsWithType](../../raw/_short/api-aimiaobi-2023-08-01-listhotnewswithtype-65411800b9013884.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotnewswithtype)
- [ListHotTopics](../../raw/_short/api-aimiaobi-2023-08-01-listhottopics-c4f5349d89ca55f4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhottopics)
- [ListHotViewPoints - 获取热门视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotviewpoints-f5b56834fe3de5e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotviewpoints)
- [ListTimedViewAttitude - 获取时效性视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listtimedviewattitude-87c50823d6877c36.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listtimedviewattitude)
- [ListFreshViewPoints - 获取新颖视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listfreshviewpoints-5ac76a5b6c3f4436.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listfreshviewpoints)
- [ListHotSources - 获取三方热榜源列表](../../raw/_short/api-aimiaobi-2023-08-01-listhotsources-0d21da74b7aa0b35.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listhotsources)
- [ListWebReviewPoints - 获取网友视角列表](../../raw/_short/api-aimiaobi-2023-08-01-listwebreviewpoints-3943abfd6701e5cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwebreviewpoints)
- [ExportHotTopicPlanningProposals - 导出选题策划文档](../../raw/_short/api-aimiaobi-2023-08-01-exporthottopicplanningpr-87a00d2165ad9bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-exporthottopicplanningproposals)
- [ListPlanningProposal - 获取选题策划列表](../../raw/_short/api-aimiaobi-2023-08-01-listplanningproposal-7fadcb3c2ad047a5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listplanningproposal)
- [GetTopicById - 获取热点对象](../../raw/_short/api-aimiaobi-2023-08-01-gettopicbyid-cec5b365c1dfb4bf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicbyid)



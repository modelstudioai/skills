# agent development api aimiaobi 2023 08 01 dir tips openapi

本页汇总妙策（AiMiaoBi）产品 `2023-08-01` 版本下「选题与内容聚合」相关的 OpenAPI，共 6 个接口，覆盖内容聚合、选题热点视角分析、自定义选题视角分析三类能力。所有接口均采用「提交任务 → 轮询获取结果」的异步模式，通过 `AgentKey` 标识业务空间，返回统一的 `PlainResult` 结构。完整接口清单见 [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md)。

## 接口总览

| 能力 | 提交接口 | 查询接口 | RAM Action 前缀 |
| --- | --- | --- | --- |
| 内容聚合（文档聚类） | `SubmitDocClusterTask` | `GetDocClusterTask` | `aimiaobi:` |
| 选题热点视角分析 | `SubmitTopicSelectionPerspectiveAnalysisTask` | `GetTopicSelectionPerspectiveAnalysisTask` | `aimiaobi:` |
| 自定义选题视角分析 | `SubmitCustomTopicSelectionPerspectiveAnalysisTask` | `GetCustomTopicSelectionPerspectiveAnalysisTask` | `aimiaobi:` |

- Submit 类接口访问级别为 `create`，Get 类为 `get`；资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。
- 所有接口可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码，无需手工计算签名。

## 通用约定

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，形如 `xxxxx_p_efm` |
| TaskId | string | Get 接口使用 | 由对应 Submit 接口返回的任务 ID |

### 公共返回结构（PlainResult）

```json
{
  "Code": "NoData",
  "Data": { },
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

判断调用是否成功应同时检查 `Success` / `HttpStatusCode`；任务本身的执行状态需读取 `Data.Status`，两者含义不同。

### 任务状态枚举

`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELED`（取消）。

> **注意**：成功状态的枚举值拼写为 `SUCCESSED`（非标准英文 `SUCCEEDED`），编码时请按原文字面量匹配，避免状态判断失效。

## 内容聚合

用于将一批文档按主题聚类，并为每个聚类生成标题与摘要。

**提交**：[SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Documents | array&lt;object&gt; | 是 | 文档列表 |
| Documents[].Content | string | 是 | 文档内容 |
| Documents[].DocId | string | 否 | 文档 ID，用于在聚类结果中标识文章 |
| Documents[].Title | string | 否 | 文档标题 |
| TopicCount | integer | 否 | 最大聚合总数（示例 15） |
| TitleLength | integer | 否 | 生成聚类标题的字数限制 |
| SummaryLength | integer | 否 | 生成聚类摘要的字数限制 |

`DocId` 有一致性约束：**要么全部文档都传，要么全部不传**。全部不传时系统以数组索引作为 ID；部分传会直接报错。

返回 `Data.TaskId`，用于后续查询。

**查询**：[GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md)

`Data` 中包含 `Status`、`ErrorMessage` 与 `Topics` 数组，每个 Topic 含：

- `Title`：聚类主题名
- `Summary`：聚类主题摘要
- `DocIds`：该主题下的文档 ID 列表（与提交时的 `DocId` 或数组索引对应）

## 选题热点视角分析

对给定主题或文档集合，从多个维度产出选题视角、观点分布及写作大纲。

**提交**：[SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)

关键参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Topic | string | 否 | 待分析主题名 |
| Documents | array&lt;object&gt; | 否 | 待分析文档列表 |
| Documents[].Content | string | 是（传 Documents 时） | 文章内容 |
| Documents[].Title / Summary / Source / Author / Url | string | 否 | 文章元信息 |
| Documents[].PubTime | string | 否 | 发布时间，格式 `YYYY-MM-dd HH:mm:ss` |
| Documents[].Comments | array&lt;object&gt; | 否 | 评论列表，元素含 `Text`、`Username` |
| PerspectiveTypes | array&lt;string&gt; | 否 | 指定要分析的视角类型，为空表示全部分析 |

**输入约束**：`Documents` 与 `Topic` 至少传一个。

`PerspectiveTypes` 可选值：

| 取值 | 含义 | 对应结果字段 |
| --- | --- | --- |
| `TopicSummary` | 主题事件摘要 | `TopicSummaryResult` |
| `HotViewPoints` | 热门视角选题 | `HotViewPointsResult` |
| `TimedViewPoints` | 时效视角选题 | `TimedViewPointsResult` |
| `WebReviewPoints` | 网评视角选题 | `WebReviewPointsResult` |
| `FreshViewPoints` | 新颖视角选题 | `FreshViewPointsResult` |

返回 `Data.TaskId` 与 `Data.TaskName`。

**查询**：[GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)

`Data` 顶层含 `Status`、`ErrorMessage`、`Topic`（热点主题事件）以及上表五类结果对象。各 `*ViewPointsResult` 结构基本一致：

```
Attitudes[]                 // 观点列表
  ├─ Attitude               // 当前观点文本
  ├─ AttitudeType           // 观点类型
  ├─ Ratio                  // 该观点占比（string）
  └─ ViewPoints[]
       ├─ Point             // 生成的视角
       ├─ Summary           // 视角摘要
       └─ Outlines[]        // 大纲：Outline + Summary
```

差异化字段：

- `HotViewPointsResult.Attitudes[].News[]`：相关新闻，含 `Content`、`DocId`、`DocUuid`、`ImageUrls`、`Source`、`Summary`、`Tags`、`Title`、`Topic`、`Url`、`CreateTime`、`PubTime`。
- `TimedViewPointsResult.Attitudes[]`：直接在观点层携带 `PubTime`、`Source`、`Title`、`Url`。
- `WebReviewPointsResult.Attitudes[].Comments[]`：网友评论，含 `Source`、`Text`、`Title`、`Url`、`Username`。
- `TopicSummaryResult.Summaries[]`：`Title` + `Summary` + `DocList[]`（引用文章的 `Source`、`Title`、`Url`）。

> **注意**：`Ratio` 定义为 string 而非数值类型，参与计算前需自行转换；`DocUuid` 在参数表中标注为 string，但返回示例中为数字（`123456`），反序列化时建议做宽松类型处理。

## 自定义选题视角分析

在标准视角之外，通过自定义 Prompt 指定分析角度。

**提交**：[SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Prompt | string | 是 | 自定义观点的输入 Prompt |
| Topic | string | 否 | 待分析主题名 |
| Documents | array&lt;object&gt; | 否 | 文档列表，字段同标准分析接口（`Content` 必填，其余为元信息） |

与标准接口的差异：`Prompt` 为必填项；不支持 `PerspectiveTypes`，也不支持 `Documents[].Comments`。返回仅含 `Data.TaskId`（无 `TaskName`）。

**查询**：[GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md)

`Data.CustomViewPointsResult` 含 `Topic` 与 `Attitudes[]`，结构与标准视角结果一致（`Attitude` / `AttitudeType` / `Ratio` / `ViewPoints[].Point|Summary|Outlines[]`）。默认会根据 Prompt 生成一个观点。

## 使用方式

典型调用流程：

1. 准备 `AgentKey`（业务空间标识），并在 RAM 策略中授予对应的 `aimiaobi:Submit*` / `aimiaobi:Get*` 权限。
2. 调用 Submit 接口提交任务，保存返回的 `Data.TaskId`。
3. 以固定间隔轮询对应 Get 接口，读取 `Data.Status`：
   - `PENDING` / `RUNNING`：继续等待；
   - `SUCCESSED`：解析结果字段；
   - `FAILED` / `CANCELED` / `SUSPENDED`：读取 `Data.ErrorMessage` 并终止轮询。
4. 需要多类视角时，优先在标准分析接口中通过 `PerspectiveTypes` 一次性指定，减少任务数与轮询开销。

调试建议直接使用 OpenAPI Explorer（如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitDocClusterTask`），可自动完成签名并生成多语言 SDK 代码。

## 限制与注意事项

- **异步语义**：Submit 返回成功仅代表任务已受理，不代表分析完成；必须以 Get 接口的 `Status` 为准。
- **DocId 一致性**：内容聚合任务中 `DocId` 不允许部分传入，否则报错。
- **输入互斥约束**：选题分析类接口 `Documents` 与 `Topic` 至少提供其一；自定义接口额外强制要求 `Prompt`。
- **时间格式**：`PubTime` 必须为 `YYYY-MM-dd HH:mm:ss`；返回结果中的时间字段格式不完全统一（如 `2024-01-22 10:29`），解析时需容错。
- **字数控制**：`TitleLength`、`SummaryLength`、`TopicCount` 仅在内容聚合接口中可用，选题分析接口不提供等价参数。
- **错误码**：统一参见 AiMiaoBi 2023-08-01 的错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`）。

> **注意**：`GetDocClusterTask` 与 `GetCustomTopicSelectionPerspectiveAnalysisTask` 的 `TaskId` 标注为「必填」，而 `GetTopicSelectionPerspectiveAnalysisTask` 标注为「非必填」，且三者描述均沿用了「TaskId 默认无需填写，系统将自动生成」这段提交侧文案。查询场景下 `TaskId` 应始终由 Submit 返回值传入，请勿依赖「自动生成」的说法。

## 来源文档

- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)



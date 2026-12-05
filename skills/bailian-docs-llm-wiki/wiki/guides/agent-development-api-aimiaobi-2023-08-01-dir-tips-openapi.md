# agent development api aimiaobi 2023 08 01 dir tips openapi

妙策（AiMiaoBi）OpenAPI 的「选题与内容聚合」接口组，提供文档聚类、热点选题视角分析、自定义视角分析三类能力，共 6 个接口。所有接口均采用**异步任务模式**：先调用 `Submit*` 提交任务拿到 `TaskId`，再轮询对应的 `Get*` 接口获取结果。接口版本为 `2023-08-01`，产品代号 `AiMiaoBi`。

## 接口总览

按 [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) 目录，本组包含三对提交/查询接口：

| 能力 | 提交接口 | 查询接口 | RAM Action 前缀 |
| --- | --- | --- | --- |
| 内容聚合（文档聚类） | `SubmitDocClusterTask` | `GetDocClusterTask` | `aimiaobi:` |
| 选题热点视角分析 | `SubmitTopicSelectionPerspectiveAnalysisTask` | `GetTopicSelectionPerspectiveAnalysisTask` | `aimiaobi:` |
| 自定义热点选题视角分析 | `SubmitCustomTopicSelectionPerspectiveAnalysisTask` | `GetCustomTopicSelectionPerspectiveAnalysisTask` | `aimiaobi:` |

授权说明：`Submit*` 访问级别为 `create`，`Get*` 为 `get`；全部接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 通用约定

### 公共请求参数

- `AgentKey`（string，必填）：业务空间唯一标识，所有接口都需要传。获取方式参见阿里云文档「获取 AccessKey、AppId 与 AgentKey」。示例值形如 `xxxxx_p_efm`。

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

判断调用是否成功应看 `Success` / `HttpStatusCode`，业务任务是否完成看 `Data.Status`，两者含义不同。

### 任务状态枚举

`Get*` 接口返回的 `Data.Status` 取值一致：

| 值 | 含义 |
| --- | --- |
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELED` | 取消 |

> **注意**：成功状态的拼写是 `SUCCESSED`（非标准英文 `SUCCEEDED`），代码中做字符串比较时请按原文拼写，不要"纠正"。

失败或异常时，错误详情在 `Data.ErrorMessage`，而非外层 `Message`。

## 一、内容聚合任务

用于把一批文档按主题聚类，并为每个聚类生成标题与摘要。

### 提交：SubmitDocClusterTask

详见 [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间标识 |
| `Documents` | array\<object\> | 是 | 文档列表 |
| `Documents[].Content` | string | 是 | 文档内容 |
| `Documents[].DocId` | string | 否 | 文档 ID，用于在聚类结果中标识文章 |
| `Documents[].Title` | string | 否 | 文档标题 |
| `TopicCount` | integer | 否 | 最大聚合总数（示例 15） |
| `TitleLength` | integer | 否 | 生成聚类标题的字数限制（示例 69） |
| `SummaryLength` | integer | 否 | 生成聚类摘要的字数限制（示例 49） |

**DocId 的关键约束**：要么全部文档都不传（此时用数组索引作为 ID），要么全部都传。**部分传会直接报错**。

返回 `Data.TaskId`，用于后续查询。

### 查询：GetDocClusterTask

请求参数：`AgentKey`（必填）、`TaskId`（必填）。

返回 `Data` 结构：

- `Status`：任务状态
- `ErrorMessage`：错误信息
- `Topics[]`：聚类主题列表
  - `Title`：聚类主题名
  - `Summary`：聚类主题摘要
  - `DocIds[]`：该主题下的文档 ID 列表（对应提交时的 `DocId` 或数组索引）

## 二、选题热点视角分析

对给定主题或文档集合，从多个预设视角生成选题建议（观点 + 视角 + 大纲）。

### 提交：SubmitTopicSelectionPerspectiveAnalysisTask

详见 [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)。

核心入参：

- `Documents`（array\<object\>）与 `Topic`（string）**二者至少传一个**。
- `Documents[]` 字段：`Content`（必填）、`Title`、`Author`、`Source`、`Summary`、`Url`、`PubTime`（格式 `YYYY-MM-dd HH:mm:ss`）、`Comments[]`（含 `Text`、`Username`，用于网评视角分析）。
- `PerspectiveTypes`（array\<string\>）：指定要分析的视角，**留空表示分析全部视角**。

可选视角枚举：

| 值 | 含义 | 对应结果字段 |
| --- | --- | --- |
| `TopicSummary` | 主题事件摘要 | `TopicSummaryResult` |
| `HotViewPoints` | 热门视角选题 | `HotViewPointsResult` |
| `TimedViewPoints` | 时效视角选题 | `TimedViewPointsResult` |
| `WebReviewPoints` | 网评视角选题 | `WebReviewPointsResult` |
| `FreshViewPoints` | 新颖视角选题 | `FreshViewPointsResult` |

返回 `Data.TaskId` 与 `Data.TaskName`。

### 查询：GetTopicSelectionPerspectiveAnalysisTask

请求参数：`AgentKey`（必填）、`TaskId`。

返回 `Data` 顶层含 `Status`、`ErrorMessage`、`Topic`（热点主题事件），以及上表五个结果对象。各结果的通用结构：

```
XxxViewPointsResult
└── Attitudes[]                 观点列表
    ├── Attitude                当前观点
    ├── AttitudeType            观点类型
    ├── Ratio                   当前观点占比（string）
    └── ViewPoints[]            选题视角列表
        ├── Point               生成的视角
        ├── Summary             视角摘要
        └── Outlines[]          大纲
            ├── Outline         大纲条目
            └── Summary         大纲摘要
```

各视角的差异点：

- `HotViewPointsResult.Attitudes[].News[]`：附带相关新闻，字段包括 `Title`、`Content`、`Summary`、`Source`、`Url`、`Topic`、`Tags[]`、`ImageUrls[]`、`DocId`、`DocUuid`、`CreateTime`、`PubTime`。
- `TimedViewPointsResult.Attitudes[]`：观点对象上直接挂 `Title`、`Source`、`Url`、`PubTime`（`Title` 等价于新闻标题）。
- `WebReviewPointsResult.Attitudes[].Comments[]`：网友评论，含 `Text`、`Username`、`Source`、`Title`、`Url`。
- `FreshViewPointsResult`：仅通用的 Attitudes / ViewPoints / Outlines 结构。
- `TopicSummaryResult.Summaries[]`：`Title`、`Summary` 及引用文章列表 `DocList[]`（`Title`、`Source`、`Url`）。

完整字段与返回示例见 [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)。

## 三、自定义热点选题视角分析

当预设的五种视角不满足需求时，用自然语言 `Prompt` 描述你想要的观点维度。

### 提交：SubmitCustomTopicSelectionPerspectiveAnalysisTask

详见 [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)。

与标准版差异：

- 新增 `Prompt`（string，**必填**）：自定义观点的输入 Prompt。
- **没有** `PerspectiveTypes` 参数，视角由 Prompt 决定。
- `Documents[]` 字段较标准版少了 `Comments`，其余（`Content` 必填、`Title`、`Author`、`Source`、`Summary`、`Url`、`PubTime`）一致。
- `Topic` 标注为非必填，但示例值文案仍写着「documents 与 topic 二者至少传一个」，建议按此约束传参。

返回 `Data.TaskId`。

### 查询：GetCustomTopicSelectionPerspectiveAnalysisTask

请求参数：`AgentKey`（必填）、`TaskId`（必填）。

返回 `Data`：

- `Status`、`ErrorMessage`
- `CustomViewPointsResult`
  - `Topic`：热点主题事件
  - `Attitudes[]`：自定义观点列表，**默认根据 Prompt 生成一个观点**；内部结构与标准版一致（`Attitude` / `AttitudeType` / `Ratio` / `ViewPoints[].Point` / `Summary` / `Outlines[]`）

## 使用方式

### 调试与 SDK

每个接口都可在 OpenAPI Explorer 中直接运行，免去手工计算签名，并可自动生成 SDK 代码示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ActionName>`

例如 `.../SubmitDocClusterTask`、`.../GetTopicSelectionPerspectiveAnalysisTask`。

### 典型调用流程

1. 准备 `AgentKey`，配置 RAM 权限（至少授予对应的 `aimiaobi:Submit*` 与 `aimiaobi:Get*` Action）。
2. 调用 `Submit*` 提交任务，保存返回的 `Data.TaskId`。
3. 以固定间隔轮询对应 `Get*` 接口，读取 `Data.Status`：
   - `PENDING` / `RUNNING`：继续等待；
   - `SUCCESSED`：解析结果对象；
   - `FAILED` / `CANCELED` / `SUSPENDED`：读取 `Data.ErrorMessage` 并终止或重试。
4. 建议设置最大轮询时长与退避策略，避免高频空转。

### 选型建议

- 只需把大量稿件归并成若干主题 → 内容聚合（`DocClusterTask`）。
- 需要现成的热门/时效/网评/新颖等多维选题建议 → 标准视角分析。
- 有特定的分析角度（如"从监管合规角度看"）→ 自定义视角分析 + Prompt。

## 限制与注意事项

- **异步无回调**：文档未提供回调/推送机制，结果只能主动轮询获取。
- **DocId 全有或全无**：`SubmitDocClusterTask` 中部分文档传 `DocId`、部分不传会报错。
- **互斥必填**：标准视角分析的 `Documents` 与 `Topic` 至少传一个；自定义视角分析额外强制要求 `Prompt`。
- **时间格式**：入参 `PubTime` 要求 `YYYY-MM-dd HH:mm:ss`。
- **数值型字段用 string 承载**：`Ratio`（观点占比）为 string 类型，需自行转换后参与计算。
- **字数限制参数无明确取值范围**：`TopicCount` / `TitleLength` / `SummaryLength` 文档仅给出示例值（15 / 69 / 49），未标注上下限，实际边界需实测或咨询支持。
- **错误码**：统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：`TaskId` 的必填性在各文档间不一致——[GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) 与 `GetCustomTopicSelectionPerspectiveAnalysisTask` 标为**必填**，而 `GetTopicSelectionPerspectiveAnalysisTask` 标为**非必填**。实践中查询结果必须依赖 Submit 返回的 TaskId，请一律显式传入。

> **注意**：三个 `Get*` 接口对 `TaskId` 的说明均沿用了「TaskId 默认无需填写，系统将自动生成。当后续任务填写的 TaskId 相同时，表示这些任务属于同一组对话」这段文案。该描述属于对话类接口的模板残留，与本组「提交—查询」语义不符，不要据此认为可以省略 TaskId 或用相同 TaskId 串联多次分析任务。

> **注意**：`GetTopicSelectionPerspectiveAnalysisTask` 的参数表将 `DocUuid` 定义为 string（示例 `"123456"`），但 JSON 示例中输出为数字 `123456`；同时 `Tags` 在表中为一维字符串数组，示例里却是嵌套数组 `"标签1","标签2"`。反序列化时建议对这些字段做宽松处理（如 `JsonElement` / `any`），避免因类型不符导致解析失败。

## 来源文档

- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)



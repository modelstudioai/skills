# agent development api aimiaobi 2023 08 01 dir tips openapi

本页汇总 AiMiaoBi（妙策）`2023-08-01` 版本下「选题/内容聚合」相关的 6 个 OpenAPI 接口，覆盖内容聚类、热点选题视角分析与自定义 Prompt 视角分析三类能力。所有接口均为**异步任务模式**：先调用 `Submit*` 提交任务拿到 `TaskId`，再轮询对应的 `Get*` 接口获取结果。接口清单见 [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md)。

## 接口总览

| 能力 | 提交接口 | 查询接口 |
| --- | --- | --- |
| 内容聚合（文档聚类） | `SubmitDocClusterTask` | `GetDocClusterTask` |
| 选题热点视角分析 | `SubmitTopicSelectionPerspectiveAnalysisTask` | `GetTopicSelectionPerspectiveAnalysisTask` |
| 自定义热点选题视角分析 | `SubmitCustomTopicSelectionPerspectiveAnalysisTask` | `GetCustomTopicSelectionPerspectiveAnalysisTask` |

- 产品命名空间：`AiMiaoBi`，版本 `2023-08-01`。
- 所有接口均**不支持资源级授权**，RAM 策略中资源为 `*`（全部资源），无条件关键字、无关联操作。
- RAM Action 与接口同名，前缀 `aimiaobi:`，例如 `aimiaobi:SubmitDocClusterTask`、`aimiaobi:GetDocClusterTask`。

> **注意**：各接口文档的「访问级别」列填写的是 `create` / `get`，与同页说明中定义的取值（Write / Read / List）不一致。编写 RAM 策略时以 Action 名称为准，不要直接把 `create`/`get` 当作访问级别枚举使用。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `AgentKey` | string | 必填。业务空间唯一标识，形如 `xxxxx_p_efm`，所有 6 个接口都需要传 |
| `TaskId` | string | 查询接口的任务 ID，由对应 `Submit*` 接口返回 |

### 内容聚合：SubmitDocClusterTask

详见 [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `Documents` | array\<object\> | 是 | 待聚类文档列表 |
| `Documents[].Content` | string | 是 | 文档正文 |
| `Documents[].DocId` | string | 否 | 自定义文档 ID，用于在聚类结果中回溯文章 |
| `Documents[].Title` | string | 否 | 文档标题 |
| `TopicCount` | integer | 否 | 最大聚合主题数（示例 15） |
| `TitleLength` | integer | 否 | 生成聚类标题的字数上限 |
| `SummaryLength` | integer | 否 | 生成聚类摘要的字数上限 |

**`DocId` 的传值约束**：要么全部文档都传，要么全部都不传（此时用数组索引作为 ID）；**部分传会直接报错**。

返回 `Data.TaskId`；查询结果 `Data.Topics[]` 中每项包含 `Title`（主题名）、`Summary`（主题摘要）、`DocIds[]`（该主题下的文档 ID 列表）。

### 选题热点视角分析：SubmitTopicSelectionPerspectiveAnalysisTask

详见 [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)。

- `Documents` 与 `Topic` **二者至少传一个**：传 `Documents` 表示基于给定语料分析，传 `Topic` 表示基于主题名分析。
- `Documents[]` 字段：`Content`（必填）、`Title`、`Summary`、`Author`、`Source`、`Url`、`PubTime`（格式 `YYYY-MM-dd HH:mm:ss`）、`Comments[]`（`Text` + `Username`，用于网评视角）。
- `PerspectiveTypes[]`：指定要跑的视角子任务，**留空表示全部执行**。可选值：

| 取值 | 含义 | 结果字段 |
| --- | --- | --- |
| `TopicSummary` | 主题事件摘要 | `TopicSummaryResult` |
| `HotViewPoints` | 热门视角选题 | `HotViewPointsResult` |
| `TimedViewPoints` | 时效视角选题 | `TimedViewPointsResult` |
| `WebReviewPoints` | 网评视角选题 | `WebReviewPointsResult` |
| `FreshViewPoints` | 新颖视角选题 | `FreshViewPointsResult` |

返回 `Data.TaskId` 与 `Data.TaskName`。查询结果的通用结构为：`XxxResult.Attitudes[]` → 每个观点含 `Attitude`、`AttitudeType`、`Ratio`（占比，string）与 `ViewPoints[]`；每个 `ViewPoint` 含 `Point`（视角）、`Summary`（摘要）和 `Outlines[]`（`Outline` + `Summary`，即写作大纲）。各视角的差异在于证据字段：

- `HotViewPointsResult`：附带 `News[]`（`Title`/`Content`/`Summary`/`Source`/`Url`/`Topic`/`Tags`/`ImageUrls`/`DocId`/`DocUuid`/`CreateTime`/`PubTime`）。
- `TimedViewPointsResult`：观点上直接挂 `Title`/`Url`/`Source`/`PubTime`。
- `WebReviewPointsResult`：附带 `Comments[]`（`Username`/`Text`/`Title`/`Source`/`Url`）。
- `FreshViewPointsResult`：仅观点与视角，无额外证据列表。
- `TopicSummaryResult`：`Summaries[]`（`Title`/`Summary`/`DocList[]`，`DocList` 内为 `Source`/`Title`/`Url`）。

完整字段与返回示例见 [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)。

### 自定义视角分析：SubmitCustomTopicSelectionPerspectiveAnalysisTask

详见 [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)。

- `Prompt`（string，**必填**）：自定义观点的输入 Prompt，决定生成何种观点。
- `Documents[]`：字段同上，但**不含 `Comments`**；`Content` 必填。
- `Topic`：待分析主题名。
- 返回仅 `Data.TaskId`（无 `TaskName`）。
- 查询结果 `Data.CustomViewPointsResult`：`Topic` + `Attitudes[]`，**默认按 Prompt 生成一个观点**，观点/视角/大纲结构与前述一致。参见 [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md)。

## 使用方式

### 调用流程

1. 准备 `AgentKey`（业务空间标识）。
2. 调用 `Submit*` 接口，校验 `Success == true`，取出 `Data.TaskId` 持久化。
3. 以固定间隔轮询对应 `Get*` 接口，读取 `Data.Status`：

| Status | 含义 | 建议处理 |
| --- | --- | --- |
| `PENDING` | 待执行 | 继续轮询 |
| `RUNNING` | 执行中 | 继续轮询 |
| `SUCCESSED` | 成功 | 读取结果字段 |
| `SUSPENDED` | 暂停 | 视为非终态，按业务策略重试或告警 |
| `FAILED` | 失败 | 读取 `Data.ErrorMessage` |
| `CANCELED` | 取消 | 结束轮询 |

4. 成功后按视角类型解析对应 `*Result` 字段；未指定的 `PerspectiveTypes` 之外的结果字段可能为空。

### 调试与 SDK

每个接口都可在 OpenAPI Explorer 中直接运行，免去签名计算，并可自动生成 SDK 示例代码，例如：
`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitDocClusterTask`（把末段替换为其他接口名即可）。

### 返回结构约定

所有接口返回统一的 `PlainResult` 包装：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`、`Data`。

```json
{
  "Code": "NoData",
  "Data": { "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21" },
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

> **注意**：官方示例中 `Code` 为 `NoData` 却同时 `Success: true`、`Message: success`，二者语义不自洽。判断调用是否成功请以 `Success` / `HttpStatusCode` 为准，不要用 `Code == "NoData"` 推断无数据；任务是否完成以 `Data.Status` 为准。

## 限制和注意事项

- **异步、无回调**：文档未提供 Webhook/回调机制，只能轮询 `Get*` 接口；建议设置最大轮询时长与退避策略，避免高频空转。
- **`DocId` 全有或全无**：`SubmitDocClusterTask` 中部分文档传 `DocId`、部分不传会报错。
- **输入互斥约束**：热点视角分析要求 `Documents` 与 `Topic` 至少传一个；自定义接口额外强制 `Prompt`。
- **时间格式**：`PubTime` 入参要求 `YYYY-MM-dd HH:mm:ss`，但返回示例中出现 `2024-01-22 10:29`（缺秒）等不一致格式，解析时应做容错。
- **数值以 string 返回**：`Ratio`（观点占比）为 string 类型，参与计算前需自行转换。
- **字数限制无明确取值范围**：`TopicCount` / `TitleLength` / `SummaryLength` 仅给出示例值（15 / 69 / 49），文档未标注上下限，建议保守取值并做异常兜底。
- **错误码**：统一查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：`TaskId` 的必填性在各查询接口中标注不一致——`GetDocClusterTask` 与 `GetCustomTopicSelectionPerspectiveAnalysisTask` 标为「是」，而 `GetTopicSelectionPerspectiveAnalysisTask` 标为「否」。同时三者都沿用了「TaskId 默认无需填写，系统将自动生成；相同 TaskId 表示同一组对话」这段**属于提交接口的说明**，对查询接口不适用。实践中查询接口必须传入 `Submit*` 返回的 `TaskId`，否则无法定位任务。

> **注意**：`GetTopicSelectionPerspectiveAnalysisTask` 的返回示例与字段表存在类型偏差：`DocUuid` 表中为 string（示例 `"123456"`），JSON 示例中却是数字 `123456`；`Tags` 声明为 `array<string>`，示例中却是嵌套数组 `"标签1","标签2"`。反序列化时建议对这两个字段做宽松处理（如 `JsonNode`/`any`），避免强类型 SDK 报错。

> **注意**：状态枚举拼写为 `SUCCESSED`（非 `SUCCEEDED`），请勿按常规英文拼写硬编码判断。

## 来源文档

- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)



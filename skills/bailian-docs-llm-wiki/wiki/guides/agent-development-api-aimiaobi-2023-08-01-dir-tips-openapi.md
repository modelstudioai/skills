# agent development api aimiaobi 2023 08 01 dir tips openapi

妙策（AiMiaoBi）OpenAPI `2023-08-01` 版本下的「选题/热点」接口组，提供内容聚合、选题视角分析、自定义视角分析三类能力。所有接口均采用**异步任务模式**：先调用 `Submit*` 提交任务拿到 `TaskId`，再轮询对应的 `Get*` 接口获取结果。本页汇总各接口的参数、返回结构与调用注意事项，便于开发者快速集成。

## 接口总览

根据 [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) 目录，本组共 6 个接口，按功能成对出现：

| 功能 | 提交接口（create） | 查询接口（get） |
| --- | --- | --- |
| 内容聚合 | `SubmitDocClusterTask` | `GetDocClusterTask` |
| 选题热点视角分析 | `SubmitTopicSelectionPerspectiveAnalysisTask` | `GetTopicSelectionPerspectiveAnalysisTask` |
| 自定义热点选题视角分析 | `SubmitCustomTopicSelectionPerspectiveAnalysisTask` | `GetCustomTopicSelectionPerspectiveAnalysisTask` |

产品名 `AiMiaoBi`，API 版本 `2023-08-01`。RAM 授权 Action 形如 `aimiaobi:<接口名>`，资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。

## 通用约定

### 公共请求参数

- `AgentKey`（string，必填）：业务空间唯一标识，所有接口都需要传入。获取方式参见阿里云文档「获取 AccessKey、AppId 和 AgentKey」。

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

判断调用是否成功应以 `Success` / `HttpStatusCode` 为准；示例中的 `Code: "NoData"` 只是占位示例值，不代表失败。

### 任务状态机

三个 `Get*` 接口的 `Data.Status` 取值一致：

| 状态 | 含义 |
| --- | --- |
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELED` | 取消 |

> **注意**：成功状态的枚举拼写是 `SUCCESSED`（非标准英文 `SUCCEEDED`），代码中做字符串比较时请按原文拼写，避免匹配不到终态导致无限轮询。

失败或异常时，错误详情在 `Data.ErrorMessage` 中返回，与外层 `Message` 不是同一字段。

## 内容聚合

用于把一批文档聚合成若干主题，并为每个主题生成标题与摘要。

**提交**：[SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `Documents` | array\<object\> | 是 | 文档列表 |
| `Documents[].Content` | string | 是 | 文档内容 |
| `Documents[].DocId` | string | 否 | 文档 ID，用于在聚类结果中标识文章 |
| `Documents[].Title` | string | 否 | 文档标题 |
| `TopicCount` | integer | 否 | 最大聚合主题数（示例 15） |
| `TitleLength` | integer | 否 | 生成聚类标题的字数限制 |
| `SummaryLength` | integer | 否 | 生成聚类摘要的字数限制 |

> **注意**：`DocId` 必须「全传」或「全不传」。全部不传时系统用数组索引作为 ID；只给部分文档传 `DocId` 会直接报错。

返回 `Data.TaskId`，随后调用 [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) 查询：

```json
{
  "Data": {
    "Status": "SUCCESSED",
    "Topics": [
      { "DocIds": ["doc-1", "doc-7"], "Title": "聚类主题名", "Summary": "聚类主题摘要" }
    ]
  }
}
```

`Topics[].DocIds` 与提交时的 `DocId`（或数组索引）对应，可据此回溯原始文档。

## 选题热点视角分析

对给定主题或文档集合，从多个预设视角产出观点、选题视角与写作大纲。

**提交**：[SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)

关键参数：

- `Documents`（array\<object\>）与 `Topic`（string）：**二者至少传一个**。
- `Documents[]` 字段：`Content`（必填）、`Title`、`Summary`、`Author`、`Source`、`Url`、`PubTime`（格式 `YYYY-MM-dd HH:mm:ss`）、`Comments[]`（含 `Text`、`Username`，用于网评视角）。
- `PerspectiveTypes`（array\<string\>）：指定要分析的视角，留空表示全部分析。

| PerspectiveType | 含义 | 对应结果字段 |
| --- | --- | --- |
| `TopicSummary` | 主题事件摘要 | `TopicSummaryResult` |
| `HotViewPoints` | 热门视角选题 | `HotViewPointsResult` |
| `TimedViewPoints` | 时效视角选题 | `TimedViewPointsResult` |
| `WebReviewPoints` | 网评视角选题 | `WebReviewPointsResult` |
| `FreshViewPoints` | 新颖视角选题 | `FreshViewPointsResult` |

返回 `Data.TaskId` 与 `Data.TaskName`。

**查询**：[GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)

结果结构要点：

- 顶层：`Status`、`Topic`（热点主题事件）、`ErrorMessage`，以及上表五个 `*Result` 对象（仅返回本次请求分析过的视角）。
- 各 `*Result` 下统一为 `Attitudes[]` 观点列表，元素含 `Attitude`（观点文本）、`AttitudeType`、`Ratio`（占比，string 类型）。
- 每个观点下挂 `ViewPoints[]`，元素含 `Point`（生成的视角）、`Summary`、`Outlines[]`（`Outline` + `Summary`，可直接用作写作提纲）。
- 证据数据因视角而异：
  - `HotViewPointsResult.Attitudes[].News[]`：新闻正文、`DocId`/`DocUuid`、`ImageUrls`、`Tags`、`Source`、`CreateTime`、`PubTime`、`Url` 等。
  - `TimedViewPointsResult.Attitudes[]`：直接带 `Title`、`Source`、`PubTime`、`Url`。
  - `WebReviewPointsResult.Attitudes[].Comments[]`：`Username`、`Text`、`Source`、`Title`、`Url`。
  - `TopicSummaryResult.Summaries[]`：`Title`、`Summary` 及引用文章 `DocList[]`（`Source`/`Title`/`Url`）。

> **注意**：`Ratio` 为 string 而非数值，参与计算前需自行转换；`PubTime` 在不同结构中格式不完全一致（请求侧要求 `YYYY-MM-dd HH:mm:ss`，返回示例中出现 `2024-01-22 10:29`），解析时间时建议做容错。

## 自定义热点选题视角分析

当预设视角不满足需求时，用自然语言 `Prompt` 指定分析角度。

**提交**：[SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)

- `Prompt`（string，**必填**）：自定义观点的输入提示词。
- `Documents`（array\<object\>）：字段与标准版基本一致（`Content` 必填，另有 `Title`/`Summary`/`Author`/`Source`/`Url`/`PubTime`），但**不含 `Comments`**。
- `Topic`（string）：待分析主题名。

> **注意**：标准版明确写了「documents 与 topic 二者至少传一个」，自定义版的参数表中两者均标为非必填，仅在 `Topic` 的示例值里保留了同样的约束描述。实际调用建议仍保证 `Documents` 与 `Topic` 至少提供其一，否则可能因缺少分析素材而失败。

**查询**：[GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md)

返回 `Data.CustomViewPointsResult`，结构为 `Topic` + `Attitudes[]`（`Attitude`/`AttitudeType`/`Ratio`/`ViewPoints[]` → `Point`/`Summary`/`Outlines[]`），与标准版单个视角的结果结构一致。默认会根据 `Prompt` 生成一个观点。

## 使用方式

典型调用流程：

1. 准备 `AgentKey`，配置阿里云 AK/SK 与 RAM 权限（`aimiaobi:Submit*`、`aimiaobi:Get*`）。
2. 调用 `Submit*` 提交任务，保存返回的 `Data.TaskId`。
3. 以固定间隔轮询对应 `Get*` 接口，直到 `Status` 进入 `SUCCESSED` / `FAILED` / `CANCELED` 等终态；`SUSPENDED` 需按业务策略处理。
4. 成功后读取 `Topics` 或各 `*Result`，失败时读取 `Data.ErrorMessage` 定位原因。

调试建议直接使用 OpenAPI Explorer（免签名、可自动生成 SDK 示例），例如：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitDocClusterTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetTopicSelectionPerspectiveAnalysisTask`

其余接口把路径末段替换为对应接口名即可。错误码统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制与注意事项

- **异步无回调**：文档未提供回调/推送机制，需客户端自行轮询并设置超时与重试上限。
- **TaskId 语义**：多个 `Get*` 接口的参数说明写着「TaskId 默认无需填写，系统将自动生成；后续任务填写相同 TaskId 表示属于同一组对话」，这段描述来自对话类接口的模板。

> **注意**：`TaskId` 的必填性在各文档中不一致——`GetDocClusterTask` 与 `GetCustomTopicSelectionPerspectiveAnalysisTask` 标为**必填**，而 `GetTopicSelectionPerspectiveAnalysisTask` 标为**非必填**。查询场景下 `TaskId` 应始终传入 `Submit*` 返回的值，不要依赖「自动生成」的说法。

- **字数与数量参数**：`TopicCount`、`TitleLength`、`SummaryLength` 均为可选整数，文档未给出取值上下限，建议从小值试跑并结合实际返回校验。
- **视角裁剪**：`PerspectiveTypes` 留空会触发全部五类分析，耗时与成本更高；只需部分视角时应显式指定。
- **权限粒度**：所有接口不支持资源级授权，RAM 策略中 `Resource` 只能写 `*`，无法按业务空间隔离，需在应用层用 `AgentKey` 做租户隔离。

## 来源文档

- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)



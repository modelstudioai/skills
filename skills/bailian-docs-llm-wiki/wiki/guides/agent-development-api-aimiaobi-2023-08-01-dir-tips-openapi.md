# agent development api aimiaobi 2023 08 01 dir tips openapi

本页汇总 AiMiaoBi（妙策）`2023-08-01` 版本下「妙策-openapi」目录的 6 个接口，覆盖**内容聚合**与**选题视角分析**两类能力。所有接口均为「提交任务 + 轮询结果」的异步模式，通过 `AgentKey` 定位业务空间，通过 `TaskId` 关联提交与查询。完整接口清单见 [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md)。

## 接口清单

| 能力 | 提交接口 | 查询接口 |
| --- | --- | --- |
| 内容聚合（文档聚类） | `SubmitDocClusterTask` | `GetDocClusterTask` |
| 选题热点/视角分析 | `SubmitTopicSelectionPerspectiveAnalysisTask` | `GetTopicSelectionPerspectiveAnalysisTask` |
| 自定义热点选题视角分析 | `SubmitCustomTopicSelectionPerspectiveAnalysisTask` | `GetCustomTopicSelectionPerspectiveAnalysisTask` |

产品名 `AiMiaoBi`，API 版本 `2023-08-01`。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitDocClusterTask`。

### 支持的选题视角类型

`SubmitTopicSelectionPerspectiveAnalysisTask` 的 `PerspectiveTypes` 可指定要执行的子任务，留空表示全部执行：

| 取值 | 含义 | 结果字段 |
| --- | --- | --- |
| `TopicSummary` | 主题事件摘要 | `TopicSummaryResult` |
| `HotViewPoints` | 热门视角选题 | `HotViewPointsResult` |
| `TimedViewPoints` | 时效视角选题 | `TimedViewPointsResult` |
| `WebReviewPoints` | 网评视角选题 | `WebReviewPointsResult` |
| `FreshViewPoints` | 新颖视角选题 | `FreshViewPointsResult` |

自定义接口的结果统一放在 `CustomViewPointsResult`，默认按 `Prompt` 生成一个观点（`Attitudes`）。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，所有接口都需要。
- `TaskId`（string）：提交接口返回，查询接口传入。

### 内容聚合：SubmitDocClusterTask

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `Documents` | array\<object\> | 是 | 文档列表 |
| `Documents[].Content` | string | 是 | 文档内容 |
| `Documents[].DocId` | string | 否 | 文档 ID，用于在聚类结果中标识文章 |
| `Documents[].Title` | string | 否 | 文档标题 |
| `TopicCount` | integer | 否 | 最大聚合总数（示例 15） |
| `TitleLength` | integer | 否 | 聚类标题字数限制 |
| `SummaryLength` | integer | 否 | 聚类摘要字数限制 |

`DocId` 的传参规则：**要么全部不传（用数组索引作为 ID），要么全部传；部分传会报错**。详见 [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)。

查询结果 `Data.Topics[]` 包含 `Title`（聚类主题名）、`Summary`（主题摘要）、`DocIds`（该主题下的文档 ID 列表）。

### 选题视角分析：SubmitTopicSelectionPerspectiveAnalysisTask

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `Documents` | array\<object\> | 否 | 待分析文档列表，与 `Topic` 至少传一个 |
| `Documents[].Content` | string | 是 | 文档内容（传 Documents 时必填） |
| `Documents[].Title` / `Author` / `Source` / `Summary` / `Url` | string | 否 | 文档元信息 |
| `Documents[].PubTime` | string | 否 | 发布时间，格式 `YYYY-MM-dd HH:mm:ss` |
| `Documents[].Comments` | array\<object\> | 否 | 评论列表，元素含 `Text`、`Username`，用于网评视角 |
| `Topic` | string | 否 | 待分析主题名，与 `Documents` 至少传一个 |
| `PerspectiveTypes` | array\<string\> | 否 | 子任务类型，空表示全部 |

返回 `Data.TaskId` 与 `Data.TaskName`。参数细节见 [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)。

### 自定义视角分析：SubmitCustomTopicSelectionPerspectiveAnalysisTask

与上一接口结构类似，差异在于：

- `Prompt`（string，**必填**）：自定义观点的输入 Prompt。
- `Documents[].Content` 必填；不支持 `Comments`。
- `Documents` 与 `Topic` 至少传一个。
- 返回仅含 `Data.TaskId`（无 `TaskName`）。

详见 [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)。

### 视角结果的通用结构

各 `*ViewPointsResult` 结构一致：

```
Attitudes[]                 观点列表
  ├─ Attitude               观点文本
  ├─ AttitudeType           观点类型
  ├─ Ratio                  观点占比（string）
  ├─ News[] / Comments[]    佐证素材（热门视角为 News，网评视角为 Comments）
  └─ ViewPoints[]           选题视角
       ├─ Point             生成的视角
       ├─ Summary           视角摘要
       └─ Outlines[]        大纲：{ Outline, Summary }
```

`News[]` 字段较全：`Title`、`Content`、`Summary`、`Source`、`Url`、`Topic`、`Tags`、`ImageUrls`、`DocId`、`DocUuid`、`CreateTime`、`PubTime`。完整字段与示例见 [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)。

## 使用方式

典型调用链（以内容聚合为例）：

1. 调用 `SubmitDocClusterTask`，传入 `AgentKey` + `Documents`，拿到 `Data.TaskId`。
2. 以固定间隔轮询 `GetDocClusterTask`（`AgentKey` + `TaskId`）。
3. 读取 `Data.Status`：`PENDING` / `RUNNING` 继续轮询；`SUCCESSED` 时消费 `Data.Topics`；`FAILED` / `CANCELED` 时读取 `Data.ErrorMessage`。

选题视角分析流程相同，只是查询接口和结果字段不同：

- `SubmitTopicSelectionPerspectiveAnalysisTask` → `GetTopicSelectionPerspectiveAnalysisTask`
- `SubmitCustomTopicSelectionPerspectiveAnalysisTask` → `GetCustomTopicSelectionPerspectiveAnalysisTask`

### 任务状态枚举

`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELED`（取消）。

> **注意**：成功状态拼写为 `SUCCESSED`（非 `SUCCEEDED`），判断时请按原文拼写匹配。`SUSPENDED` 属于非终态，轮询逻辑需设置超时上限，避免无限等待。

### 统一响应外层

所有接口返回同一外层结构：`Code`、`Data`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。

> **注意**：官方示例中 `Code` 为 `"NoData"`、`Message` 为 `"success"` 而 `Success` 为 `true`，示例值不自洽。业务判断请以 `Success` + `Data.Status` 为准，不要依赖 `Code == "NoData"` 判断失败。

### RAM 授权

每个接口对应一个 Action，资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作：

- `aimiaobi:SubmitDocClusterTask`、`aimiaobi:GetDocClusterTask`
- `aimiaobi:SubmitTopicSelectionPerspectiveAnalysisTask`、`aimiaobi:GetTopicSelectionPerspectiveAnalysisTask`
- `aimiaobi:SubmitCustomTopicSelectionPerspectiveAnalysisTask`、`aimiaobi:GetCustomTopicSelectionPerspectiveAnalysisTask`

> **注意**：授权表中「访问级别」列填的是 `create` / `get`，与文档正文声明的取值范围（Write / Read / List）不一致，属于文档表述过时。编写策略时按 Submit=写、Get=读理解即可。

## 限制和注意事项

- **异步接口**：提交接口只返回 `TaskId`，不返回分析内容，必须轮询查询接口。
- **`DocId` 全有或全无**：内容聚合的文档列表中 `DocId` 部分传值会直接报错。
- **`Documents` 与 `Topic` 二选一**：两个选题分析提交接口都要求至少提供其中之一；提供 `Documents` 时其 `Content` 必填。
- **`Prompt` 仅自定义接口必填**：普通选题分析接口没有该参数，自定义视角必须提供。
- **时间格式固定**：`PubTime` 使用 `YYYY-MM-dd HH:mm:ss`。
- **`Ratio` 为 string 类型**：占比不是数值型，做数值比较前需自行转换。
- **错误码**：统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：三个 Get 接口的 `TaskId` 必填标注不一致——[GetDocClusterTask](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) 与 [GetCustomTopicSelectionPerspectiveAnalysisTask](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) 标为「是」，而 `GetTopicSelectionPerspectiveAnalysisTask` 标为「否」。三者又都保留了「TaskId 默认无需填写，系统将自动生成」这段显然复制自提交接口的说明。实践中查询接口必须传入提交返回的 `TaskId`，请一律按必填处理。

> **注意**：`News[].DocUuid` 在参数表中标为 string（示例 `"123456"`），但 JSON 示例中为数字 `123456`；`Tags` 标为字符串数组，示例却是嵌套数组 `"标签1","标签2"`。反序列化时建议做宽松兼容处理。

## 来源文档

- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)



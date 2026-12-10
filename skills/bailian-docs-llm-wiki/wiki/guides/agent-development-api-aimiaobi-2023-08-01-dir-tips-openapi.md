# agent development api aimiaobi 2023 08 01 dir tips openapi

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本下「妙策」模块的 OpenAPI，共 6 个接口，覆盖内容聚合、选题热点视角分析、自定义选题视角分析三类能力。所有接口均采用「提交任务 + 轮询结果」的异步模式：Submit 类接口返回 `TaskId`，Get 类接口凭 `TaskId` 查询任务状态与业务结果。完整接口清单见 [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md)。

## 接口总览

| 能力 | 提交接口 | 结果查询接口 | RAM Action 访问级别 |
| --- | --- | --- | --- |
| 内容聚合（文档聚类） | `SubmitDocClusterTask` | `GetDocClusterTask` | create / get |
| 选题热点视角分析 | `SubmitTopicSelectionPerspectiveAnalysisTask` | `GetTopicSelectionPerspectiveAnalysisTask` | create / get |
| 自定义选题视角分析 | `SubmitCustomTopicSelectionPerspectiveAnalysisTask` | `GetCustomTopicSelectionPerspectiveAnalysisTask` | create / get |

六个接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字、无关联操作。RAM 策略中的 `Action` 形如 `aimiaobi:SubmitDocClusterTask`。

## 通用约定

### 公共请求参数

- `AgentKey`（string，**必填**）：业务空间唯一标识，示例 `xxxxx_p_efm`。获取方式参见官方文档 [AgentKey](https://help.aliyun.com/zh/model-studio/get-accesskey-appid-and-agentkey)。
- `TaskId`（string）：仅 Get 类接口使用，来自对应 Submit 接口的返回值。

### 公共返回结构（PlainResult）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Code` | string | 状态码，示例值 `NoData` |
| `HttpStatusCode` | integer | HTTP 状态码 |
| `Message` | string | 错误说明 |
| `RequestId` | string | 请求唯一标识 |
| `Success` | boolean | 调用是否成功 |
| `Data` | object | 业务数据，各接口不同 |

> **注意**：`Success=true` 只代表 API 调用成功，不代表任务执行成功。任务是否完成需读取 `Data.Status`；失败原因在 `Data.ErrorMessage` 中。另外示例中 `Code` 恒为 `NoData` 而 `Message` 为 `success`，不要把 `Code` 当作成功判据。

### 任务状态机

`Data.Status` 取值（三个 Get 接口一致）：

- `PENDING`：待执行
- `RUNNING`：执行中
- `SUCCESSED`：成功（注意拼写为 `SUCCESSED`，非 `SUCCEEDED`）
- `SUSPENDED`：暂停
- `FAILED`：失败
- `CANCELED`：取消

建议轮询直到进入 `SUCCESSED` / `FAILED` / `CANCELED` 终态，并对 `SUSPENDED` 设置超时兜底。

## 内容聚合

### SubmitDocClusterTask

将一批文档按主题聚类，并为每个聚类生成标题与摘要。详见 [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间标识 |
| `Documents` | array\<object\> | 是 | 文档列表 |
| `Documents[].Content` | string | 是 | 文档内容 |
| `Documents[].DocId` | string | 否 | 文档 ID，用于在结果中标识文章 |
| `Documents[].Title` | string | 否 | 文档标题 |
| `TopicCount` | integer | 否 | 最大聚合总数（示例 15） |
| `TitleLength` | integer | 否 | 聚类标题字数限制（示例 69） |
| `SummaryLength` | integer | 否 | 聚类摘要字数限制（示例 49） |

**DocId 约束（易踩坑）**：要么全部文档都不传 `DocId`（此时系统用数组索引作为 ID），要么全部都传；**部分传会直接报错**。

返回 `Data.TaskId`。

### GetDocClusterTask

请求参数：`AgentKey`（必填）、`TaskId`（必填）。

`Data` 结构：

- `Status`、`ErrorMessage`
- `Topics[]`：聚类主题列表
  - `Title`：聚类主题名
  - `Summary`：聚类主题摘要
  - `DocIds[]`：该主题下的文档 ID 列表，与提交时的 `DocId`（或数组索引）对应

字段定义见 [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md)。

## 选题热点视角分析

### SubmitTopicSelectionPerspectiveAnalysisTask

对给定主题或文档集合做多视角选题分析。详见 [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)。

关键参数：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间标识 |
| `Documents` | array\<object\> | 否 | 待分析文档列表 |
| `Topic` | string | 否 | 待分析主题名 |
| `PerspectiveTypes` | array\<string\> | 否 | 指定要分析的视角，空表示全部 |

**输入约束**：`Documents` 与 `Topic` **至少传一个**。

`Documents[]` 元素字段：`Content`（必填）、`Title`、`Summary`、`Author`、`Source`、`Url`、`PubTime`（格式 `YYYY-MM-dd HH:mm:ss`）、`Comments[]`（含 `Text`、`Username`，用于网评视角分析）。

`PerspectiveTypes` 可选值：

| 取值 | 含义 | 对应结果字段 |
| --- | --- | --- |
| `TopicSummary` | 主题事件摘要 | `TopicSummaryResult` |
| `HotViewPoints` | 热门视角选题 | `HotViewPointsResult` |
| `TimedViewPoints` | 时效视角选题 | `TimedViewPointsResult` |
| `WebReviewPoints` | 网评视角选题 | `WebReviewPointsResult` |
| `FreshViewPoints` | 新颖视角选题 | `FreshViewPointsResult` |

返回 `Data.TaskId`、`Data.TaskName`。

### GetTopicSelectionPerspectiveAnalysisTask

请求参数：`AgentKey`（必填）、`TaskId`。

`Data` 顶层包含 `Status`、`ErrorMessage`、`Topic`（热点主题事件）以及五个视角结果对象。除 `TopicSummaryResult` 外，其余四个结果共享同一套「观点 → 视角 → 大纲」结构：

```
XxxViewPointsResult
└── Attitudes[]
    ├── Attitude        当前观点
    ├── AttitudeType    观点类型
    ├── Ratio           当前观点占比
    └── ViewPoints[]
        ├── Point       生成的视角
        ├── Summary     视角摘要
        └── Outlines[]
            ├── Outline 大纲
            └── Summary 大纲摘要
```

各视角的差异在于 `Attitudes[]` 上附带的证据数据：

- `HotViewPointsResult`：附带 `News[]`（`Title`、`Content`、`Summary`、`Source`、`Url`、`Topic`、`Tags[]`、`ImageUrls[]`、`DocId`、`DocUuid`、`CreateTime`、`PubTime`）
- `TimedViewPointsResult`：附带 `Title`、`Source`、`Url`、`PubTime`（时效性证据）
- `WebReviewPointsResult`：附带 `Comments[]`（`Text`、`Username`、`Source`、`Title`、`Url`）
- `FreshViewPointsResult`：仅观点与视角，无额外证据字段

`TopicSummaryResult.Summaries[]` 结构不同：`Title`、`Summary` 加 `DocList[]`（引用文章的 `Title`、`Source`、`Url`）。

完整字段与返回示例见 [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)。

## 自定义选题视角分析

### SubmitCustomTopicSelectionPerspectiveAnalysisTask

用自定义 `Prompt` 指定分析观点，而非使用内置的五种视角。详见 [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间标识 |
| `Prompt` | string | **是** | 自定义观点的输入 Prompt |
| `Documents` | array\<object\> | 否 | 待分析文档列表，字段同上但**不含 `Comments`** |
| `Topic` | string | 否 | 待分析主题名 |

返回 `Data.TaskId`（无 `TaskName`）。

> **注意**：本接口的 `Topic` 描述文字仍写着「documents 与 topic 二者至少传一个」，但参数表中 `Documents` 与 `Topic` 均标为非必填，且 `Prompt` 为必填。该约束描述疑似从 `SubmitTopicSelectionPerspectiveAnalysisTask` 复制而来，实际校验规则请以接口返回的错误信息为准；保险做法是同时提供 `Prompt` 与 `Documents`/`Topic` 之一。

### GetCustomTopicSelectionPerspectiveAnalysisTask

请求参数：`AgentKey`（必填）、`TaskId`（必填）。

`Data` 结构：`Status`、`ErrorMessage`、`CustomViewPointsResult`。后者含 `Topic` 与 `Attitudes[]`，结构与前述通用「观点 → 视角 → 大纲」一致；默认会根据 `Prompt` 生成一个观点。字段定义见 [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md)。

## 使用方式

典型调用流程：

1. 准备 `AgentKey`，配置 RAM 权限（对应的 `aimiaobi:*` Action）。
2. 调用 Submit 接口提交任务，取回 `Data.TaskId`。
3. 用 `TaskId` 轮询对应的 Get 接口，直到 `Data.Status` 进入终态。
4. `SUCCESSED` 时解析业务结果；否则读取 `Data.ErrorMessage`。

调试建议直接在 OpenAPI Explorer 中运行，免去签名计算，并可自动生成 SDK 代码示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitDocClusterTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetDocClusterTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitTopicSelectionPerspectiveAnalysisTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetTopicSelectionPerspectiveAnalysisTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitCustomTopicSelectionPerspectiveAnalysisTask`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetCustomTopicSelectionPerspectiveAnalysisTask`

错误码统一查阅[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 限制与注意事项

- **异步语义**：Submit 只返回 `TaskId`，不返回分析内容；不要期望同步拿到结果。
- **DocId 全有或全无**：`SubmitDocClusterTask` 中部分文档传 `DocId`、部分不传会报错。
- **输入互斥约束**：两个选题分析 Submit 接口都要求 `Documents` 与 `Topic` 至少提供其一（自定义接口的标注存在歧义，见上文注意）。
- **时间格式**：入参 `PubTime` 要求 `YYYY-MM-dd HH:mm:ss`。
- **视角裁剪**：`PerspectiveTypes` 留空会跑全部五种视角，耗时与成本更高；只需部分视角时务必显式指定。
- **字数参数**：`TitleLength` / `SummaryLength` / `TopicCount` 均为可选，未传时使用服务端默认值（文档未给出默认值与取值上限）。

> **注意**：三个 Get 接口对 `TaskId` 的必填标注不一致——`GetDocClusterTask` 与 `GetCustomTopicSelectionPerspectiveAnalysisTask` 标为「是」，`GetTopicSelectionPerspectiveAnalysisTask` 标为「否」。同时三者都保留了「TaskId 默认无需填写，系统将自动生成；相同 TaskId 表示同一组对话」这段说明，该说明明显来自 Submit 类接口，对查询接口不适用。实践中请始终传入 Submit 返回的 `TaskId`。

> **注意**：`GetTopicSelectionPerspectiveAnalysisTask` 的返回示例存在类型不一致：`DocUuid` 字段定义为 string（示例 `"123456"`）但 JSON 示例中为数字 `123456`；`Tags` 定义为 string 数组，JSON 示例中却是嵌套数组。反序列化时建议做宽松处理。此外 `TimedViewPointsResult.Attitudes[].PubTime` 示例为 `2024-01-22 10:29`（缺少秒），与入参要求的 `YYYY-MM-dd HH:mm:ss` 不一致。

## 来源文档

- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)



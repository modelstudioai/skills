# agent development api aimiaobi 2023 08 01 dir tips openapi

妙策（AiMiaoBi）OpenAPI `2023-08-01` 版本下的「选题与内容聚合」接口组，提供文档聚类、热点选题视角分析、自定义选题视角分析三类能力。所有接口均采用**异步任务模式**：先调用 `Submit*` 提交任务拿到 `TaskId`，再轮询对应的 `Get*` 接口获取结果。完整接口清单见 [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md)。

## 接口总览

| 功能 | 提交接口 | 查询接口 |
| --- | --- | --- |
| 内容聚合（文档聚类） | `SubmitDocClusterTask` | `GetDocClusterTask` |
| 选题热点视角分析 | `SubmitTopicSelectionPerspectiveAnalysisTask` | `GetTopicSelectionPerspectiveAnalysisTask` |
| 自定义选题视角分析 | `SubmitCustomTopicSelectionPerspectiveAnalysisTask` | `GetCustomTopicSelectionPerspectiveAnalysisTask` |

产品名 `AiMiaoBi`，API 版本 `2023-08-01`。RAM Action 形如 `aimiaobi:SubmitDocClusterTask`（写）/ `aimiaobi:GetDocClusterTask`（读），资源类型为「全部资源」，不支持资源级授权，无条件关键字与关联操作。

## 通用约定

### 公共请求参数

- `AgentKey`（string，必填）：业务空间唯一标识，所有 6 个接口都需要传。获取方式参考官方 AgentKey 说明文档。

### 公共返回结构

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

判断成功需同时看 `Success` 与 `HttpStatusCode`；业务失败原因在 `Data.ErrorMessage` 中，而非外层 `Message`。

### 任务状态机

`Get*` 接口的 `Data.Status` 取值：

| 值 | 含义 |
| --- | --- |
| `PENDING` | 待执行 |
| `RUNNING` | 执行中 |
| `SUCCESSED` | 成功 |
| `SUSPENDED` | 暂停 |
| `FAILED` | 失败 |
| `CANCELED` | 取消 |

> **注意**：成功状态的枚举字面量是 `SUCCESSED`（非标准拼写 `SUCCESS`/`SUCCEEDED`），代码中做字符串比较时不要写成常见拼法，否则永远匹配不上。

## 内容聚合

### SubmitDocClusterTask

将一批文档按语义聚成若干主题，并为每个主题生成标题与摘要。详见 [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间标识 |
| `Documents` | array\<object\> | 是 | 文档列表 |
| `Documents[].Content` | string | 是 | 文档正文 |
| `Documents[].DocId` | string | 否 | 自定义文档 ID，用于回查聚类归属 |
| `Documents[].Title` | string | 否 | 文档标题 |
| `TopicCount` | integer | 否 | 最大聚合主题数（示例 15） |
| `TitleLength` | integer | 否 | 生成标题字数上限（示例 69） |
| `SummaryLength` | integer | 否 | 生成摘要字数上限（示例 49） |

`DocId` 的传参规则是硬约束：**要么全部不传（系统用数组下标作为 ID），要么全部传；只传一部分会直接报错。**

返回 `Data.TaskId`。

### GetDocClusterTask

请求参数：`AgentKey`（必填）、`TaskId`（必填）。

`Data` 结构：

- `Status`：任务状态
- `ErrorMessage`：错误信息
- `Topics[]`：聚类主题列表
  - `Title`：主题名
  - `Summary`：主题摘要
  - `DocIds[]`：归属该主题的文档 ID 列表

字段定义见 [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md)。

## 选题热点视角分析

### SubmitTopicSelectionPerspectiveAnalysisTask

对给定主题或文档集合做多维度选题视角挖掘。关键参数（[原文](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间标识 |
| `Documents` | array\<object\> | 否 | 待分析文档列表 |
| `Topic` | string | 否 | 待分析主题名 |
| `PerspectiveTypes` | array\<string\> | 否 | 指定要跑的分析维度，空表示全跑 |

**`Documents` 与 `Topic` 至少传一个**，两者都不传无法确定分析对象。

`Documents[]` 元素字段：`Content`（必填，正文）、`Title`、`Summary`、`Author`、`Source`、`Url`、`PubTime`（格式 `YYYY-MM-dd HH:mm:ss`）、`Comments[]`（评论列表，含 `Text`、`Username`）。传入 `Comments` 是网评视角分析的数据来源。

`PerspectiveTypes` 可选值：

| 值 | 含义 | 对应结果字段 |
| --- | --- | --- |
| `TopicSummary` | 主题事件摘要 | `TopicSummaryResult` |
| `HotViewPoints` | 热门视角选题 | `HotViewPointsResult` |
| `TimedViewPoints` | 时效视角选题 | `TimedViewPointsResult` |
| `WebReviewPoints` | 网评视角选题 | `WebReviewPointsResult` |
| `FreshViewPoints` | 新颖视角选题 | `FreshViewPointsResult` |

返回 `Data.TaskId` 与 `Data.TaskName`。

### GetTopicSelectionPerspectiveAnalysisTask

请求参数：`AgentKey`（必填）、`TaskId`。

`Data` 顶层包含 `Status`、`ErrorMessage`、`Topic`（热点主题事件）以及五个维度的结果对象。各维度共享同一套「观点 → 视角 → 大纲」三层结构：

```
XxxViewPointsResult
└── Attitudes[]                 观点列表
    ├── Attitude                观点文本
    ├── AttitudeType            观点类型
    ├── Ratio                   该观点占比
    └── ViewPoints[]            选题视角列表
        ├── Point               生成的视角
        ├── Summary             视角摘要
        └── Outlines[]          大纲
            ├── Outline         大纲条目
            └── Summary         大纲摘要
```

各维度的差异化字段：

- `HotViewPointsResult.Attitudes[].News[]`：支撑新闻，含 `Content`、`Title`、`Summary`、`Source`、`Url`、`Topic`、`DocId`、`DocUuid`、`ImageUrls[]`、`Tags[]`、`CreateTime`、`PubTime`。
- `TimedViewPointsResult.Attitudes[]`：观点层直接挂 `Title`、`Source`、`Url`、`PubTime`（观点等价于一条新闻标题）。
- `WebReviewPointsResult.Attitudes[].Comments[]`：网友评论，含 `Text`、`Username`、`Title`、`Source`、`Url`。
- `FreshViewPointsResult`：仅基础三层结构，无额外素材字段。
- `TopicSummaryResult.Summaries[]`：`Title` + `Summary` + `DocList[]`（引用文章，含 `Source`、`Title`、`Url`）。

完整字段表与返回示例见 [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)。

> **注意**：该接口的 `TaskId` 在原文中标注为「否」（非必填），而 `GetDocClusterTask`、`GetCustomTopicSelectionPerspectiveAnalysisTask` 均标注为「是」。查询任务结果在语义上必须依赖 `TaskId`，建议一律按必填处理。

> **注意**：原文示例 JSON 中 `DocUuid` 写作数字 `123456`，但字段类型声明为 string；`Tags` 声明为 `array<string>`，示例却嵌套成了二维数组。反序列化时建议对这两个字段做宽松兼容。

## 自定义选题视角分析

### SubmitCustomTopicSelectionPerspectiveAnalysisTask

用自然语言 `Prompt` 指定想要的观点方向，替代内置的五种视角维度。参数见 [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间标识 |
| `Prompt` | string | 是 | 自定义观点输入 Prompt |
| `Documents` | array\<object\> | 否 | 待分析文档列表 |
| `Topic` | string | 否 | 待分析主题名 |

`Documents[]` 字段与热点分析基本一致（`Content` 必填，另有 `Title`、`Summary`、`Author`、`Source`、`Url`、`PubTime`），但**不支持 `Comments`**——自定义视角不做网评分析。

返回 `Data.TaskId`（无 `TaskName`）。

> **注意**：本接口 `Topic` 的示例值文案写着「documents 与 topic 二者至少传一个」，但参数表中两者均为非必填，且未像热点分析接口那样在描述里明确该约束。实际接入时建议同样保证二者至少传一个。

### GetCustomTopicSelectionPerspectiveAnalysisTask

请求参数：`AgentKey`（必填）、`TaskId`（必填）。

`Data` 结构：

- `Status` / `ErrorMessage`
- `CustomViewPointsResult`
  - `Topic`：热点主题事件
  - `Attitudes[]`：自定义观点列表，**默认根据 Prompt 生成一个观点**，内部结构与前述「观点 → 视角 → 大纲」完全一致（`Attitude`、`AttitudeType`、`Ratio`、`ViewPoints[].Point/Summary/Outlines[]`）

详见 [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md)。

## 典型调用流程

以内容聚合为例：

1. 调用 `SubmitDocClusterTask`，传入 `AgentKey` + `Documents`（统一传或统一不传 `DocId`），可选设置 `TopicCount` / `TitleLength` / `SummaryLength`。
2. 从响应 `Data.TaskId` 取任务 ID 并持久化。
3. 轮询 `GetDocClusterTask(AgentKey, TaskId)`，直到 `Data.Status` 进入终态（`SUCCESSED` / `FAILED` / `CANCELED`）。
4. `SUCCESSED` 时读取 `Data.Topics[]`，用 `DocIds` 回关联原始文档；非成功态读 `Data.ErrorMessage`。

选题分析流程相同，只是第 4 步按 `PerspectiveTypes` 请求的维度分别读取对应的 `*Result` 对象；未请求的维度字段可能为空，解析时需做空值保护。

## 限制与注意事项

- **异步接口，无同步返回结果**：`Submit*` 只返回 `TaskId`，必须轮询。原文未给出推荐轮询间隔与任务超时时长，建议自行实现退避轮询 + 最大等待时间兜底。
- **`SUSPENDED` 不是终态**：暂停状态需要继续轮询或按业务策略处理，不要误判为失败。
- **`DocId` 部分传值会报错**（仅 `SubmitDocClusterTask`），这是最容易踩的参数校验坑。
- **字数与主题数参数为「上限」语义**：`TitleLength` / `SummaryLength` / `TopicCount` 是限制值而非精确值，实际输出可能少于设定。
- **权限粒度粗**：所有 Action 均为「全部资源」，无法按业务空间做资源级隔离，多租户场景需在应用层用 `AgentKey` 自行管控。
- **调试与 SDK**：可在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<ActionName>`）直接试跑并自动生成 SDK 示例，免去手工签名。
- **错误码**：统一查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **`TaskId` 复用说明**：多个 `Get*` 接口原文都附带「TaskId 默认无需填写，系统自动生成；后续任务填写相同 TaskId 表示属于同一组对话」的说明。该描述更像是 `Submit*` 侧的语义残留，查询接口不应据此省略 `TaskId`。

## 来源文档

- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)



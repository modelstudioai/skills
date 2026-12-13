# agent development api aimiaobi 2023 08 01 dir tips openapi

本页汇总百炼「妙策（AiMiaoBi）」产品 `2023-08-01` 版本下 **dir-tips（选题/内容聚合）** 目录的 OpenAPI 接口，共 6 个，覆盖内容聚合、选题热点视角分析、自定义选题视角分析三类能力。所有能力均为**异步任务模式**：先调用 `Submit*` 提交任务拿到 `TaskId`，再轮询对应的 `Get*` 接口获取结果。接口清单见 [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md)。

## 接口总览

| 能力 | 提交接口 | 查询接口 |
| --- | --- | --- |
| 内容聚合（文档聚类） | `SubmitDocClusterTask` | `GetDocClusterTask` |
| 选题热点视角分析（内置 5 类视角） | `SubmitTopicSelectionPerspectiveAnalysisTask` | `GetTopicSelectionPerspectiveAnalysisTask` |
| 自定义选题视角分析（Prompt 驱动） | `SubmitCustomTopicSelectionPerspectiveAnalysisTask` | `GetCustomTopicSelectionPerspectiveAnalysisTask` |

产品名 `AiMiaoBi`，API 版本 `2023-08-01`。每个接口都可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitDocClusterTask`。

## 通用约定

### 公共请求参数

- `AgentKey`（string，**所有接口必填**）：业务空间唯一标识，形如 `xxxxx_p_efm`，获取方式参见官方「获取 AccessKey、AppId 与 AgentKey」文档。
- `TaskId`（string）：`Get*` 接口用于定位任务，取值来自对应 `Submit*` 返回的 `Data.TaskId`。

### 公共返回结构（PlainResult）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Code` | string | 状态码，示例值 `NoData` |
| `HttpStatusCode` | integer | HTTP 状态码，如 `200` |
| `Message` | string | 错误说明，成功时为 `success` |
| `RequestId` | string | 请求唯一标识，排查问题时提供 |
| `Success` | boolean | 调用是否成功 |
| `Data` | object | 业务数据；`Submit*` 返回 `TaskId`，`Get*` 返回 `Status` + 结果体 |

### 任务状态（`Data.Status`）

`PENDING`（待执行）、`RUNNING`（执行中）、`SUCCESSED`（成功）、`SUSPENDED`（暂停）、`FAILED`（失败）、`CANCELED`（取消）。失败原因见 `Data.ErrorMessage`。

> **注意**：成功状态的枚举字面量是 `SUCCESSED`（非标准拼写 `SUCCESS`/`SUCCEEDED`），代码中做状态判断时必须按原文拼写匹配。

### RAM 授权

每个接口对应一个 Action，命名规则为 `aimiaobi:<接口名>`，例如 `aimiaobi:SubmitDocClusterTask`、`aimiaobi:GetDocClusterTask`。所有接口均**不支持资源级授权**，资源类型只能写 `*`（全部资源），无条件关键字、无关联操作。

> **注意**：授权表中的「访问级别」实际取值为 `create`（Submit 类）与 `get`（Get 类），与文档正文对访问级别的解释（Write / Read / List）不一致。编写权限策略时以 Action 名为准，不要按字面推断读写语义。

## 内容聚合

### SubmitDocClusterTask

详见 [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间标识 |
| `Documents` | array\<object\> | 是 | 待聚类文档列表 |
| `Documents[].Content` | string | 是 | 文档正文 |
| `Documents[].DocId` | string | 否 | 自定义文档 ID，用于结果回指 |
| `Documents[].Title` | string | 否 | 文档标题 |
| `TopicCount` | integer | 否 | 最大聚合主题数，示例 `15` |
| `TitleLength` | integer | 否 | 聚类标题字数上限，示例 `69` |
| `SummaryLength` | integer | 否 | 聚类摘要字数上限，示例 `49` |

**DocId 规则（易踩坑）**：要么全部文档都传 `DocId`，要么全部不传（此时用数组索引作为 ID）；**部分传会直接报错**。

返回：`Data.TaskId`。

### GetDocClusterTask

详见 [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md)。请求参数为 `AgentKey` + `TaskId`（均必填）。

结果结构：

```json
{
  "Data": {
    "Status": "SUCCESSED",
    "ErrorMessage": "",
    "Topics": [
      { "Title": "聚类主题名", "Summary": "聚类主题摘要", "DocIds": ["doc-1", "doc-7"] }
    ]
  }
}
```

`Topics[].DocIds` 与提交时的 `DocId`（或数组索引）对应，可据此把聚类结果映射回原始文档。

## 选题热点视角分析

### SubmitTopicSelectionPerspectiveAnalysisTask

详见 [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md)。

输入二选一（至少传一个）：

- `Documents`：待分析文档列表；
- `Topic`：待分析的主题名（由服务端检索相关素材）。

`Documents[]` 字段：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `Content` | string | 是 | 文章正文 |
| `Title` / `Summary` / `Author` / `Source` / `Url` | string | 否 | 标题、摘要、作者、来源、原文链接 |
| `PubTime` | string | 否 | 发布时间，格式 `YYYY-MM-dd HH:mm:ss` |
| `Comments` | array\<object\> | 否 | 评论列表，元素含 `Text`、`Username`；**网评视角依赖该字段** |

`PerspectiveTypes`（array\<string\>）指定要跑的视角，**留空表示全部分析**：

| 取值 | 含义 | 结果字段 |
| --- | --- | --- |
| `TopicSummary` | 主题事件摘要 | `TopicSummaryResult` |
| `HotViewPoints` | 热门视角选题 | `HotViewPointsResult` |
| `TimedViewPoints` | 时效视角选题 | `TimedViewPointsResult` |
| `WebReviewPoints` | 网评视角选题 | `WebReviewPointsResult` |
| `FreshViewPoints` | 新颖视角选题 | `FreshViewPointsResult` |

返回：`Data.TaskId`、`Data.TaskName`。

### GetTopicSelectionPerspectiveAnalysisTask

详见 [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md)。

`Data` 顶层包含 `Status`、`ErrorMessage`、`Topic`（热点主题事件）以及上表中的各视角结果对象。除 `TopicSummaryResult` 外，其余视角结果结构高度一致：

```text
<XXX>Result
└── Attitudes[]                 观点聚类
    ├── Attitude                当前观点文本
    ├── AttitudeType            观点类型
    ├── Ratio                   观点占比（string）
    ├── ViewPoints[]            选题视角
    │   ├── Point               生成的视角
    │   ├── Summary             视角摘要
    │   └── Outlines[]          大纲：{ Outline, Summary }
    └── <素材字段>              随视角不同：News / Comments / PubTime+Source+Title+Url
```

各视角的素材字段差异：

- `HotViewPointsResult.Attitudes[].News[]`：新闻对象，含 `Content`、`DocId`、`DocUuid`、`ImageUrls`、`Source`、`Summary`、`Tags`、`Title`、`Topic`、`Url`、`CreateTime`、`PubTime`。
- `WebReviewPointsResult.Attitudes[].Comments[]`：网友评论，含 `Text`、`Username`、`Source`、`Title`、`Url`。
- `TimedViewPointsResult.Attitudes[]`：直接带 `PubTime`、`Source`、`Title`（等价于新闻标题）、`Url`。
- `FreshViewPointsResult.Attitudes[]`：仅观点 + 视角，无素材列表。
- `TopicSummaryResult.Summaries[]`：`Title`、`Summary` 及引用文章 `DocList[]`（`Source`、`Title`、`Url`）。

> **注意**：返回示例中 `DocUuid` 为数字 `123456`，而参数表声明为 string；`Tags` 在示例中被写成嵌套数组 `"标签1","标签2"`，与「array\<string\>」的声明不符。反序列化时建议对这两个字段做宽松处理（兼容 string/number、扁平/嵌套数组）。

## 自定义选题视角分析

### SubmitCustomTopicSelectionPerspectiveAnalysisTask

详见 [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md)。

与内置视角接口的差异：

- 新增 **`Prompt`（string，必填）**：自定义观点的输入 Prompt，决定生成何种观点/视角。
- 无 `PerspectiveTypes`，也不支持 `Documents[].Comments`（因此不具备网评视角所需的评论输入）。
- `Documents[]` 其余字段与内置接口一致：`Content` 必填，`Title`、`Summary`、`Author`、`Source`、`Url`、`PubTime`（`YYYY-MM-dd HH:mm:ss`）可选。

返回：`Data.TaskId`。

> **注意**：该接口参数表把 `Documents` 与 `Topic` 都标为「否」，但 `Topic` 的示例值仍写着「documents 与 topic 二者至少传一个」。实际调用请保证二者至少提供其一，否则会因缺少分析素材而失败。

### GetCustomTopicSelectionPerspectiveAnalysisTask

详见 [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md)。请求参数 `AgentKey` + `TaskId`（均必填）。

```json
{
  "Data": {
    "Status": "SUCCESSED",
    "ErrorMessage": "",
    "CustomViewPointsResult": {
      "Topic": "热点主题事件",
      "Attitudes": [
        {
          "Attitude": "当前观点",
          "AttitudeType": "观点类型",
          "Ratio": "当前观点占比",
          "ViewPoints": [
            { "Point": "视角", "Summary": "摘要",
              "Outlines": [ { "Outline": "大纲", "Summary": "大纲摘要" } ] }
          ]
        }
      ]
    }
  }
}
```

默认会根据 `Prompt` 生成**一个**观点（`Attitudes` 通常只有一个元素），其下挂多个 `ViewPoints` 与大纲。

## 使用方式

典型调用流程（以内容聚合为例，其他两组接口同构）：

1. 准备 `AgentKey`，配置阿里云 AK/SK 或 STS 凭证，为 RAM 用户授予 `aimiaobi:SubmitDocClusterTask` 与 `aimiaobi:GetDocClusterTask`（资源 `*`）。
2. 调用 `SubmitDocClusterTask`，传入 `Documents` 及 `TopicCount` / `TitleLength` / `SummaryLength`，记录返回的 `Data.TaskId`。
3. 以固定间隔轮询 `GetDocClusterTask(AgentKey, TaskId)`：
   - `Status` 为 `PENDING` / `RUNNING` → 继续等待；
   - `SUCCESSED` → 读取 `Data.Topics`（或对应视角结果）；
   - `FAILED` / `CANCELED` / `SUSPENDED` → 读取 `Data.ErrorMessage` 并终止或人工介入。
4. 记录每次响应的 `RequestId`，便于工单排查。

伪代码：

```python
task_id = submit_doc_cluster_task(AgentKey=key, Documents=docs, TopicCount=15)["Data"]["TaskId"]
while True:
    data = get_doc_cluster_task(AgentKey=key, TaskId=task_id)["Data"]
    if data["Status"] == "SUCCESSED":
        handle(data["Topics"]); break
    if data["Status"] in ("FAILED", "CANCELED", "SUSPENDED"):
        raise RuntimeError(data.get("ErrorMessage")); break
    time.sleep(5)
```

调试建议：先在 OpenAPI Explorer（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`）中免签名试跑，确认参数与返回结构后再生成 SDK 代码。错误码统一查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制与注意事项

- **异步、无回调**：文档未提供回调/推送机制，只能轮询 `Get*`；请自行设置退避策略与超时上限，避免高频空转。
- **`Success` 不等于任务成功**：`Success=true` 仅表示 API 调用成功，任务是否完成必须看 `Data.Status`。返回示例中出现过 `Success=true` 且 `Status=FAILED`/`SUSPENDED` 的组合。
- **`Code` 示例值为 `NoData`**：不要把 `Code` 当作唯一成功判据，优先使用 `Success` + `Status`。
- **`DocId` 全有或全无**：内容聚合中部分文档传 `DocId` 会报错。
- **视角裁剪省算力**：`PerspectiveTypes` 留空会跑全部 5 类视角，耗时与成本更高；只需部分结果时显式指定。
- **网评视角需要评论数据**：`WebReviewPoints` 依赖 `Documents[].Comments`，自定义视角接口不接受该字段。
- **时间格式固定**：`PubTime` 必须为 `YYYY-MM-dd HH:mm:ss`；返回结果中的时间示例存在 `2024-01-22 10:29`（缺秒）等不规范写法，解析时需容错。
- **`Ratio` 为 string**：占比字段是字符串而非数值，参与计算前需自行转换并约定百分号/小数语义。
- **授权粒度粗**：全部接口只支持「全部资源」，无法按业务空间做资源级隔离，需在应用层通过 `AgentKey` 自行控制。

> **注意**：`TaskId` 的必填性在文档间不一致——`GetDocClusterTask` 与 `GetCustomTopicSelectionPerspectiveAnalysisTask` 标为「是」，而 `GetTopicSelectionPerspectiveAnalysisTask` 标为「否」。查询已有任务时一律显式传入 `TaskId`。

> **注意**：三个 `Get*` 接口的 `TaskId` 说明均沿用了提交类接口的措辞「默认无需填写，系统将自动生成；相同 TaskId 表示同一组对话」，这与查询语义矛盾，属于文档复制残留，查询场景请忽略该说明。

## 来源文档

- [妙策-openapi](../../raw/_short/api-aimiaobi-2023-08-01-dir-tips-openapi-590ed30ea4fff28a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-tips-openapi)
- [SubmitDocClusterTask - 提交内容聚合任务](../../raw/_short/api-aimiaobi-2023-08-01-submitdocclustertask-54ca4a8668e488bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitdocclustertask)
- [GetDocClusterTask - 获取内容聚合任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getdocclustertask-8b6e25a105e3999f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdocclustertask)
- [SubmitTopicSelectionPerspectiveAnalysisTask - 提交选题热点分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submittopicselectionpers-122ab8b66568eb05.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submittopicselectionperspectiveanalysistask)
- [SubmitCustomTopicSelectionPerspectiveAnalysisTask - 提交自定义热点选题视角分析任务](../../raw/_short/api-aimiaobi-2023-08-01-submitcustomtopicselecti-e062bab5658516ce.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitcustomtopicselectionperspectiveanalysistask)
- [GetTopicSelectionPerspectiveAnalysisTask - 获取选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-gettopicselectionperspec-ef7ec32a61ba11fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-gettopicselectionperspectiveanalysistask)
- [GetCustomTopicSelectionPerspectiveAnalysisTask - 获取自定义选题视角分析任务结果](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtopicselectionp-9fc38ab6a2f293a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtopicselectionperspectiveanalysistask)



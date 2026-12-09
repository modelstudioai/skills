# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

妙读-抽取类是 AiMiaoBi（2023-08-01）API 下的一个接口分组，用于从指定文章中抽取结构化信息。当前该分组仅包含 `RunHotword`（抽取关键词）一个接口，输入文章正文或已上传文档的 DocId，输出以逗号分隔的关键词列表。接口采用流式返回（路径含 `/stream/`），响应中携带事件类型与 Token 用量统计。

## 支持的接口与模型

根据 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 的目录定义，本分组下目前只有：

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunHotword | 基于指定文章抽取关键词 | `POST /miaodu/stream/runHotword` |

这里的"关键词"指特定领域或行业中具有代表性和识别度的专业术语、概念、重要人物、关键事件或技术名词，而非通用分词结果。

模型通过 `ModelName` 参数指定，[RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 给出的示例值为 `quanmiao-max`、`quanmiao-plus`。该参数非必填，不传时由服务端选择默认模型。

## 关键参数

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识，如 `llm-baw8as25ll3wnzjr` |
| SessionId | string | 否 | 会话 ID，用于关联同一会话的多次调用 |
| DocId | string | 否 | 文档 ID，指向已存在于业务空间的文档 |
| Prompt | string | 否 | 自定义提示词 |
| ReferenceContent | string | 否 | 待抽取的文章正文。**不为空时按该内容抽取；为空时回退到 DocId** |
| ModelName | string | 否 | 模型名称，如 `quanmiao-max`、`quanmiao-plus` |

内容来源的优先级是本接口最容易踩坑的地方：`ReferenceContent` 与 `DocId` 同时传入时，以 `ReferenceContent` 为准。若两者都为空，则没有可抽取的内容源。

### 返回结构

响应分为 `Header`（元信息）与 `Payload`（业务数据）两部分：

- `Header.Event`：事件类型，正常结束时为 `finished`
- `Header.ErrorCode` / `ErrorMessage`：业务级状态，成功为 `200` / `success`
- `Header.SessionId` / `TaskId` / `TraceId`：会话、任务与全链路追踪标识
- `Payload.Output.Content`：关键词字符串，逗号分隔，例如 `全球影响,文化交流,孙悟空,动画改编`
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`

> **注意**：`Header.ErrorCode` 在参数表中声明为 `string`，但官方 JSON 示例里是不带引号的数字 `200`。反序列化时建议按宽松类型处理（或统一转字符串比较），避免严格类型校验导致解析失败。

## 使用方式

### 授权

RAM 权限策略中对应的 Action 为 `aimiaobi:RunHotword`，资源类型为全部资源（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：原文授权表中该操作的访问级别标注为 `get`，而文字说明中定义的取值为写入（Write）、读取（Read）、列出（List）。二者不一致，配置策略时以 Action 名称 `aimiaobi:RunHotword` 为准即可，无需依赖访问级别字段。

### 调用与调试

可在 OpenAPI Explorer 中直接调试 `AiMiaoBi/2023-08-01/RunHotword`，免去手工计算签名，运行成功后可自动生成 SDK 代码示例。生产调用建议使用对应语言的阿里云 SDK，并传入正确的 `WorkspaceId`。

典型集成流程：

1. 获取业务空间 ID（Workspace ID）。
2. 准备内容源——直接传 `ReferenceContent`，或先上传文档拿到 `DocId`。
3. 按需指定 `ModelName` 与 `Prompt`。
4. 发起 POST 请求，按流式事件读取响应，直到 `Event` 为 `finished`。
5. 解析 `Payload.Output.Content`，按逗号切分得到关键词数组。

### 返回示例

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Header": {
    "ErrorCode": 200,
    "ErrorMessage": "success",
    "Event": "finished",
    "SessionId": "92e16ccb-92b6-4894-abbf-fc6e2929a0df",
    "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21",
    "TraceId": "0abb7e3217356108993888059ee72b"
  },
  "Payload": {
    "Output": { "Content": "全球影响,文化交流,孙悟空,动画改编" },
    "Usage": { "InputTokens": 100, "OutputTokens": 1, "TotalTokens": 101 }
  }
}
```

## 限制和注意事项

- **权限错误**：HTTP 403 / `NoPermission`（`You are not authorized to perform this action.`）通常由 `WorkspaceId` 赋值错误或 RAM 用户未授权引起，优先核对业务空间 ID。完整错误码见 AiMiaoBi 2023-08-01 错误中心。
- **输出格式非结构化**：`Content` 是单个逗号分隔字符串而非数组，关键词本身若含逗号会造成切分歧义，下游需做容错。
- **流式语义**：路径位于 `/miaodu/stream/` 下且响应带 `Event` 字段，客户端应按事件流处理并以 `finished` 作为终止条件，不要假设单次同步返回。
- **计费与长度**：`Usage` 中的 Token 数直接反映输入文章长度，长文本会显著抬高 `InputTokens`，建议在调用前对 `ReferenceContent` 做长度控制。
- **模型可用性**：`quanmiao-max` / `quanmiao-plus` 为文档给出的示例值，实际可用模型以业务空间开通情况为准。

更多接口细节与参数原始定义参见 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md)。

## 来源文档

- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)
- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)



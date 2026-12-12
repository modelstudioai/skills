# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

本页汇总阿里云百炼（AiMiaoBi 2023-08-01）「妙读-抽取类」API 目录的能力与调用方式。该目录当前仅包含一个接口 `RunHotword`，用于从指定文章或传入文本中抽取具有行业代表性的关键词（热词），适用于内容标签化、摘要前置处理、检索索引构建等场景。接口以 HTTP POST 方式调用，返回结构化的热词字符串与 Token 用量。

## 目录与支持的接口

根据 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md)，该目录下目前只有一个 API：

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunHotword | 基于指定文章抽取关键词 | `POST /miaodu/stream/runHotword` |

关键词的定义为：在特定领域或行业中具有代表性和识别度的专业术语或概念，可精准描述行业核心内容、重要人物、关键事件或技术名词。输出示例形如 `全球影响,文化交流,孙悟空,动画改编`（英文逗号分隔的字符串，非数组）。

## 支持的模型

`ModelName` 为可选参数，用于指定自定义模型名称，[RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 中给出的示例值为：

- `quanmiao-max`
- `quanmiao-plus`

不传时由服务端选择默认模型。原文未列出完整的模型枚举与默认值，集成前建议以线上 OpenAPI 元数据为准。

## 关键参数

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识，如 `llm-baw8as25ll3wnzjr` |
| SessionId | string | 否 | 会话 ID，用于串联同一会话的多次调用 |
| DocId | string | 否 | 文档 ID，指向已入库的文档 |
| Prompt | string | 否 | 提示词，可干预抽取倾向 |
| ReferenceContent | string | 否 | 待抽取的文档正文 |
| ModelName | string | 否 | 自定义模型名称 |

**内容来源优先级**：`ReferenceContent` 不为空时按该内容抽取；为空时回退按 `DocId` 抽取。因此两者至少需提供一个，否则无有效输入。

### 返回参数

响应分为 `Header`（元信息）与 `Payload`（业务结果）两部分：

- `RequestId`：请求 ID。
- `Header`：`ErrorCode`、`ErrorMessage`、`Event`（如 `finished`）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`。
- `Payload.Output.Content`：热词内容字符串。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`。

正常返回示例：

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Header": {
    "ErrorCode": 200,
    "ErrorMessage": "success",
    "Event": "finished",
    "EventInfo": "模型生成事件",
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

## 使用方式

1. **准备 WorkspaceId**：从百炼控制台获取业务空间 ID，作为必填参数传入。
2. **选择输入方式**：直接传 `ReferenceContent`（适合临时文本），或先在妙读中入库文档再传 `DocId`（适合长文档、复用场景）。
3. **发起调用**：`POST /miaodu/stream/runHotword`，可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunHotword) 在线调试并自动生成 SDK 示例代码，免去手工签名。
4. **解析结果**：读取 `Payload.Output.Content`，按英文逗号切分得到关键词列表；同时记录 `Payload.Usage` 用于成本统计。
5. **配置 RAM 权限**：权限点为 `aimiaobi:RunHotword`，资源类型为「全部资源」（`*`），无条件关键字与关联操作。

## 限制和注意事项

- **权限错误**：HTTP 403 / `NoPermission`（`You are not authorized to perform this action.`）通常由 `WorkspaceId` 赋值错误或 RAM 未授权导致，优先核对业务空间 ID。更多错误码见[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **输出为字符串**：`Content` 是逗号分隔文本而非结构化数组，需自行切分与去重；关键词本身若含逗号会影响切分，建议做容错。
- **不支持资源级授权**：该操作只能授权到「全部资源」，无法按业务空间做细粒度资源隔离，需通过业务侧逻辑控制。

> **注意**：[RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 的授权信息表中，「访问级别」标注为 `get`，与同页说明的取值范围（Write / Read / List）不一致。编写 RAM 策略时以 `Action: aimiaobi:RunHotword` 为准，不要依赖该访问级别字段。

> **注意**：请求路径含 `/stream/`，且返回体带有 `Event`、`EventInfo`、`TaskId` 等流式事件字段，但文档仅给出单个完整 JSON 的「正常返回示例」，未说明 SSE 分片格式与结束判定。实际接入时请以线上响应为准，做好「一次性返回」与「流式分片」两种解析路径的兼容。

> **注意**：返回参数表将 `Header.ErrorCode` 定义为 string（示例值 `200`），而 JSON 示例中为数字 `200`。反序列化时建议按宽松类型处理，避免类型不匹配导致解析失败。

> **注意**：[妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 目录页仅列出 RunHotword 一个接口，未提供 QPS、文本长度上限、计费单价等约束信息。生产接入前需另行确认限流与长文本截断策略。

## 来源文档

- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)
- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)



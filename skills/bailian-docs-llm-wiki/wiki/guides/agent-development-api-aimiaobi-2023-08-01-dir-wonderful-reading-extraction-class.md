# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

本页汇总百炼「妙读-抽取类」API 目录（AiMiaoBi 2023-08-01 版本）的能力与调用方式。该目录当前仅包含一个接口 `RunHotword`，用于从指定文章中抽取具有行业代表性的关键词（热词），适用于内容标签化、检索索引构建、行业情报摘要等场景。接口以流式路径提供，返回结构中包含热词文本与 Token 用量统计。

## 功能与支持的模型

根据 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 目录页，抽取类目前对外暴露的接口只有：

| 接口 | 说明 |
| --- | --- |
| RunHotword | 基于指定文章抽取关键词（专业术语、核心概念、重要人物、关键事件、技术名词等） |

模型通过 `ModelName` 参数指定，文档给出的可选值为 `quanmiao-max`、`quanmiao-plus`；该参数为选填，不传时由服务端使用默认模型。

## 关键参数

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识，如 `llm-baw8as25ll3wnzjr` |
| SessionId | string | 否 | 会话 ID，用于串联同一会话的多次调用 |
| DocId | string | 否 | 文档 ID，按已入库文档抽取热词 |
| ReferenceContent | string | 否 | 直接传入待抽取的正文内容 |
| Prompt | string | 否 | 自定义提示词，用于干预抽取风格/侧重 |
| ModelName | string | 否 | 自定义模型名称：`quanmiao-max`、`quanmiao-plus` |

内容来源优先级：`ReferenceContent` 非空时按该内容抽取；为空时回退按 `DocId` 抽取。

> **注意**：`DocId` 与 `ReferenceContent` 在参数表中均标注为「否」，但两者同时为空时接口没有可用的输入文本。实际集成时应保证至少提供其中一个，否则请求无意义。

### 返回结构

顶层为 `RequestId`、`Header`、`Payload` 三部分：

- `Header`：`ErrorCode`、`ErrorMessage`、`Event`（如 `finished`）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`。
- `Payload.Output.Content`：热词内容，示例为逗号分隔字符串 `全球影响,文化交流,孙悟空,动画改编`。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`。

> **注意**：[RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 的参数表将 `Header.ErrorCode` 定义为 string，而返回示例中为数字 `200`。解析时建议做兼容处理（按字符串读取或宽松反序列化），不要强绑定类型。

## 使用方式

### 请求语法

```text
POST /miaodu/stream/runHotword HTTP/1.1
```

### 调试与 SDK

可在 OpenAPI Explorer 中直接调试，免去手工签名，并自动生成 SDK 示例：
`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunHotword`

### 返回示例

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

> **注意**：请求路径含 `/stream/`，且返回体带有 `Event`/`EventInfo` 事件字段，暗示为流式（分片）输出；但文档仅给出 `Event=finished` 的单条 JSON 示例，未说明分片协议与增量拼接规则。接入前建议以实际响应为准验证是否需要按 SSE/多段 JSON 解析。

### 权限配置

RAM 权限策略中需授予 `aimiaobi:RunHotword`，资源类型为「全部资源」（`*`），无条件关键字与关联操作。

> **注意**：授权信息表中「访问级别」填写为 `get`，与文档正文声明的取值范围（Write / Read / List）不一致，疑为原始文档笔误。配置策略时以 `Action = aimiaobi:RunHotword`、`Resource = *` 为准。

## 限制与注意事项

- **业务空间必填**：`WorkspaceId` 缺失或错误会返回 HTTP 403 `NoPermission`（`You are not authorized to perform this action.`），排查时优先检查该值与 RAM 授权。
- **输出格式非结构化**：`Content` 为逗号分隔的纯文本，不是 JSON 数组；如需结构化标签，需自行按分隔符切分并做去重/清洗。
- **Token 计费可观测**：通过 `Payload.Usage` 获取输入/输出/总 Token 数，长文本抽取建议先做长度控制。
- **可追溯字段**：保留 `RequestId`、`TaskId`、`TraceId`，便于工单排查与全链路定位。
- **目录范围有限**：抽取类目录当前只有 `RunHotword` 一个接口，其他抽取能力（如摘要、实体等）不在本目录内，不要按命名推测未文档化的接口。
- 更多错误码参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 来源文档

- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)
- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)



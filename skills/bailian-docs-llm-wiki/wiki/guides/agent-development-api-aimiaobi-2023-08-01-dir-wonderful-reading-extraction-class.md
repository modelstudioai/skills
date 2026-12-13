# agent development api aimiaobi 2023 08 01 dir wonderful reading extraction class

本页整理百炼「妙读-抽取类」API 目录（AiMiaoBi 2023-08-01 版本）的能力与调用方式。该目录当前仅包含一个接口 `RunHotword`，用于从指定文章或文本中抽取行业关键词/热词。内容基于 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) 目录页与 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) 接口文档汇总。

## 能力概述

- **抽取关键词（热词）**：从文章中识别具有领域代表性的专业术语、核心概念、重要人物、关键事件或技术名词。
- **输入来源二选一**：直接传入文本内容（`ReferenceContent`），或传入已入库的文档 ID（`DocId`）。
- **可定制**：支持自定义 `Prompt` 与 `ModelName`，并可通过 `SessionId` 关联会话上下文。

目录结构见 [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md)，目前该分类下只列出 `RunHotword` 一个 API。

## 支持的模型

| ModelName | 说明 |
| --- | --- |
| `quanmiao-max` | 全妙 max 模型 |
| `quanmiao-plus` | 全妙 plus 模型 |

`ModelName` 为选填参数，文档将其描述为「用户自定义模型名称」，示例值即上述两个取值。

## 关键参数

### 请求

`POST /miaodu/stream/runHotword`

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识，如 `llm-baw8as25ll3wnzjr` |
| SessionId | string | 否 | 会话 ID |
| DocId | string | 否 | 文档 ID |
| Prompt | string | 否 | 提示词 |
| ReferenceContent | string | 否 | 待抽取热词的文档内容；非空时优先使用该内容，为空时回退到 `DocId` |
| ModelName | string | 否 | 模型名称，`quanmiao-max` / `quanmiao-plus` |

> **注意**：`ReferenceContent` 与 `DocId` 均标注为「否」，但实际调用必须至少提供其中之一，否则无内容可抽取。二者同时传入时以 `ReferenceContent` 为准。

### 返回

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| RequestId | string | 请求 ID |
| Header.ErrorCode | string | 错误码，成功为 `200` |
| Header.ErrorMessage | string | 错误信息，成功为 `success` |
| Header.Event | string | 事件类型，如 `finished` |
| Header.EventInfo | string | 事件描述 |
| Header.SessionId / TaskId / TraceId | string | 会话 ID、任务 ID、全链路 ID |
| Payload.Output.Content | string | 热词内容，英文逗号分隔，如 `全球影响,文化交流,孙悟空,动画改编` |
| Payload.Usage.InputTokens / OutputTokens / TotalTokens | long | Token 用量统计 |

> **注意**：参数表中 `Header.ErrorCode` 声明为 `string`，而返回示例中为数字 `200`。解析时建议做兼容处理（按字符串或数字均可读取）。

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台获取业务空间 ID，作为必填参数传入。
2. **准备输入**：上传文档后使用 `DocId`，或直接把正文放入 `ReferenceContent`。
3. **调试**：可在 OpenAPI Explorer 中直接运行，免去签名计算，并自动生成 SDK 示例代码：
   `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunHotword`
4. **解析结果**：读取 `Payload.Output.Content`，按英文逗号切分得到关键词列表；用 `Payload.Usage` 做用量核算。

返回示例（摘自 [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md)）：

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

> **注意**：请求路径含 `/stream/`，且返回体带有 `Event`、`EventInfo` 等流式事件字段，但文档仅给出单次完整 JSON 示例，未说明 SSE 分片格式。集成前建议先通过 OpenAPI Explorer 实测响应形态（是否为流式分块），再决定解析逻辑。

## 权限与错误码

- RAM 授权 Action：`aimiaobi:RunHotword`，资源类型为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。
- 常见错误：

| HTTP 状态码 | 错误码 | 错误信息 | 排查建议 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action. | 检查 `WorkspaceId` 取值是否正确，以及 RAM 用户/角色是否被授予 `aimiaobi:RunHotword` |

完整错误码参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`

> **注意**：授权表中该操作的访问级别标为 `get`，与文档正文定义的取值（Write / Read / List）不一致，疑为文档遗留写法；配置策略时以 Action 名称 `aimiaobi:RunHotword` 为准。

## 限制与注意事项

- 该分类目前只有 `RunHotword` 一个接口，其他抽取能力需查阅妙读其他 API 目录。
- 输出为逗号分隔的纯文本字符串，非结构化数组；关键词数量、长度上限文档未给出，需自行做截断与去重。
- `Prompt` 可影响抽取倾向，但文档未提供模板与长度限制，建议保持简短并做 A/B 验证。
- `SessionId` 在请求与响应中均出现，示例中两者取值不同；如需串联多轮上下文，应以响应返回的 `SessionId` 为准继续传入。
- Token 用量随输入文本长度增长，长文档建议先分段再抽取，避免超出模型上下文。

## 来源文档

- [妙读-抽取类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ex-a9c6ba8e6cf813e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-extraction-class)
- [RunHotword - 抽取关键词](../../raw/_short/api-aimiaobi-2023-08-01-runhotword-027ef76322241544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runhotword)



# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本下「妙读-问答类」目录的 API，包含 `RunGenerateQuestions`（猜你想问）与 `RunDocQa`（文档问答/多模态文件问答）两个接口。两者均为流式 POST 接口，用于在指定文档、文档库或互联网范围内生成推荐问题与带溯源的答案。详细目录见 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md)。

## 接口一览

| 接口 | 路径 | 用途 |
| --- | --- | --- |
| RunGenerateQuestions | `POST /miaodu/stream/runGenerateQuestions` | 输入一个 query，返回若干相关 query（猜你想问） |
| RunDocQa | `POST /miaodu/stream/runDocQA` | 针对自然语言 query，在指定文章/多模态文件范围内给出文字答案，附图片、视频片段与溯源信息 |

> **注意**：两个接口的路径大小写不一致（`runGenerateQuestions` 为小驼峰，`runDocQA` 中 `QA` 为大写），拼接 URL 时不要统一处理。

## 支持的模型

两个接口的 `ModelName` 参数取值一致，均为可选：

- `quanmiao-max`
- `quanmiao-plus`

不传时使用服务默认模型。

## 关键参数

### RunGenerateQuestions

参见 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID，如 `llm-w335gauzlbba2vze` |
| SessionId | string | 否 | 对话 ID |
| DocId | string | 否 | 文档 ID |
| ReferenceContent | string | 否 | 提取问题的文档内容；非空时以此文本为准，为空则以 `DocId` 为准 |
| ModelName | string | 否 | `quanmiao-max` / `quanmiao-plus` |

### RunDocQa

参见 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| SearchSource | string | 是 | 搜索源，枚举见下表 |
| Query | string | 是 | 用户问题 |
| SessionId | string | 是 | 对话 ID |
| DocIds | array\<string\> | 否 | 多个文档 ID |
| ReferenceContent | string | 否 | 提问者主动提供的关联内容 |
| ConversationContexts | array\<object\> | 否 | 历史上下文，元素含 `Content`、`Role`（如 `user`） |
| CategoryIds | array\<string\> | 否 | 过滤目录 ID，仅 `SearchSource=fromIndexLib` 时有效 |
| ModelName | string | 否 | `quanmiao-max` / `quanmiao-plus` |

`SearchSource` 枚举值：

| 取值 | 含义 | 配套参数 |
| --- | --- | --- |
| `fromIndexLib` | 基于整个文档库问答 | `CategoryIds` 可做目录过滤 |
| `fromWeb` | 基于互联网搜索问答 | — |
| `fromRefContent` | 基于 `ReferenceContent` 字段问答 | `ReferenceContent` |
| `fromDoc` | 基于给定文档 ID 问答 | `DocIds` |

> **注意**：`SessionId` 在 `RunGenerateQuestions` 中为**非必填**，在 `RunDocQa` 中为**必填**。复用同一套请求构造逻辑时需区分处理。

## 使用方式

### 调试与 SDK

可在 OpenAPI Explorer 中直接运行接口，免去签名计算，并自动生成 SDK 代码示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunGenerateQuestions`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocQa`

### RAM 授权

| 接口 | Action | 资源类型 |
| --- | --- | --- |
| RunGenerateQuestions | `aimiaobi:RunGenerateQuestions` | 全部资源（`*`） |
| RunDocQa | `aimiaobi:RunDocQa` | 全部资源（`*`） |

两者均不支持资源级授权，无条件关键字与关联操作。

> **注意**：原始文档将访问级别标注为 `get`，但请求语法为 `POST` 且属于写入类调用。配置 RAM 策略时以 Action 名称为准，不要按「读取」级别推断权限范围。

### 响应结构

两个接口返回结构一致，均为 `Header` + `Payload` + `RequestId`：

- `Header`：`ErrorCode`、`ErrorMessage`、`Event`、`EventInfo`、`SessionId`、`TaskId`、`TraceId`
- `Payload.Output`：输出内容
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`

`RunGenerateQuestions` 的 `Output.Content` 为换行分隔的问题列表：

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Header": {
    "ErrorCode": "RateLimit",
    "ErrorMessage": "success",
    "Event": "finished",
    "SessionId": "3cd10828-0e42-471c-8f1a-931cde20b035",
    "TaskId": "d3be9981-ca2d-4e17-bf31-1c0a628e9f99"
  },
  "Payload": {
    "Output": { "Content": "问题1\n问题2\n问题3\n" },
    "Usage": { "InputTokens": 100, "OutputTokens": 100, "TotalTokens": 200 }
  }
}
```

`RunDocQa` 的 `Output` 额外包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Content | string | 回答内容 |
| InterveneContent | string | 干预后的回答内容 |
| IsReject | boolean | 是否拒识 |
| MediaUrlList | array\<object\> | 多模态资源，含 `FileUrl`、`MediaType`（如 `video`）、`ClipInfos`（`From`/`To` 秒数） |
| Recommends | array\<object\> | 推荐内容，含 `Title`、`Url` |
| References | array\<object\> | 溯源信息，含 `PubTime`、`Source`、`SourceDocId`、`Title`、`Url` |

> **注意**：`References.SourceDocId` 在参数表中定义为 `string`，但正常返回示例中为数字 `123456`。反序列化时建议按宽松类型（字符串或数字）兼容处理。

## 限制和注意事项

- **流式接口**：路径均位于 `/miaodu/stream/` 下，通过 `Header.Event` 标识事件阶段（如 `task-started`、`finished`），客户端需按事件流消费而非一次性读取完整 JSON。
- **内容来源优先级**：`RunGenerateQuestions` 中 `ReferenceContent` 优先于 `DocId`；`RunDocQa` 中来源由 `SearchSource` 显式决定，需保证对应的 `DocIds` / `ReferenceContent` 已填充。
- **目录过滤生效条件**：`CategoryIds` 仅在 `SearchSource=fromIndexLib` 时生效，其他取值下传入不会报错但不起作用。
- **拒识与干预**：`RunDocQa` 返回 `IsReject=true` 时表示模型拒答；若存在 `InterveneContent`，应优先展示干预后内容。
- **错误码**：两接口均定义了 `403 / NoPermission`（`You are not authorized to perform this action.`），排查方向为 `WorkspaceId` 赋值是否正确。更多错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：`RunGenerateQuestions` 的「正常返回示例」中 `Header.ErrorCode` 取值为 `RateLimit`，与 `ErrorMessage: success` 语义冲突，疑为文档示例错误。判断调用是否成功应以 HTTP 状态码及实际 `ErrorCode` 为准，不要照抄该示例值。

## 来源文档

- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)



# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

本页面汇总百炼 AiMiaoBi（2023-08-01 版本）「妙读-问答类」目录下的两个 OpenAPI 接口：`RunGenerateQuestions`（猜你想问）与 `RunDocQa`（文档问答 / 多模态文件问答）。两者均以流式（`/miaodu/stream/...`）方式返回结果，共享 `Header` + `Payload` 的响应结构和 Token 用量统计，适用于文档阅读、检索增强问答与推荐问题生成场景。目录索引见 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md)。

## 接口一览

| 接口 | 能力 | 请求路径（POST） | RAM Action |
| --- | --- | --- | --- |
| RunGenerateQuestions | 输入一个 query，返回若干相关 query（猜你想问） | `/miaodu/stream/runGenerateQuestions` | `aimiaobi:RunGenerateQuestions` |
| RunDocQa | 在指定文章 / 多模态文件范围内回答问题，返回文字答案、图片/视频片段与溯源信息 | `/miaodu/stream/runDocQA` | `aimiaobi:RunDocQa` |

两个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。

## 支持的模型

两个接口的 `ModelName` 参数均为可选，用于指定用户自定义模型名称，文档给出的示例取值为：

- `quanmiao-max`
- `quanmiao-plus`

不传时由服务端使用默认模型。

## 关键参数

### RunGenerateQuestions

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID，如 `llm-w335gauzlbba2vze` |
| SessionId | string | 否 | 对话 ID |
| DocId | string | 否 | 文档 ID |
| ReferenceContent | string | 否 | 待提取问题的文档内容；**非空时以此文本为准，为空时以 DocId 为准** |
| ModelName | string | 否 | 自定义模型名称 |

详见 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md)。

> **注意**：接口简介描述为「输入一个 query，返回几个相关 query」，但请求参数表中并没有 `Query` 字段，输入实际通过 `ReferenceContent` / `DocId` 提供。集成前建议先在 OpenAPI Explorer 中验证实际入参。

### RunDocQa

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| Query | string | 是 | 自然语言问题 |
| SearchSource | string | 是 | 搜索源，枚举见下 |
| SessionId | string | 是 | 对话 ID |
| DocIds | array\<string\> | 否 | 文档 ID 数组 |
| ReferenceContent | string | 否 | 调用方主动提供的关联内容 |
| ConversationContexts | array\<object\> | 否 | 历史上下文，元素含 `Content`、`Role`（如 `user`） |
| CategoryIds | array\<string\> | 否 | 目录过滤，**仅在 `SearchSource=fromIndexLib` 时生效** |
| ModelName | string | 否 | 自定义模型名称 |

`SearchSource` 枚举：

- `fromIndexLib`：基于整个文档库问答（可配合 `CategoryIds` 过滤目录）
- `fromWeb`：基于互联网搜索问答
- `fromRefContent`：基于 `ReferenceContent` 字段问答
- `fromDoc`：基于给定文档 ID 问答

详见 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md)。

> **注意**：`SessionId` 在 RunDocQa 中标注为**必填**，而在 RunGenerateQuestions 中标注为**可选**。若要在同一会话中串联「问答 + 猜你想问」，建议统一自行生成并透传同一个 `SessionId`。

## 返回结构

两个接口共用 `RequestId` + `Header` + `Payload` 结构。

**Header（事件与链路信息）**：`ErrorCode`、`ErrorMessage`、`Event`（如 `task-started`、`finished`）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`。

**Payload.Usage**：`InputTokens`、`OutputTokens`、`TotalTokens`（long）。

**Payload.Output**：

- RunGenerateQuestions：仅 `Content`，多个问题以 `\n` 分隔，例如 `"问题1\n问题2\n问题3\n"`，需自行按行切分。
- RunDocQa：
  - `Content`：回答正文；`InterveneContent`：干预后的回答内容
  - `IsReject`（boolean）：是否拒识，为 `true` 时应做兜底展示
  - `MediaUrlList[]`：`FileUrl`、`MediaType`（如 `video`）、`ClipInfos[]`（`From` / `To`，视频片段起止秒数）
  - `Recommends[]`：`Title`、`Url`
  - `References[]`：`Title`、`Url`、`Source`、`SourceDocId`、`PubTime`，用于展示溯源

RunDocQa 返回示例（节选）：

```json
{
  "Header": { "ErrorCode": "success", "Event": "task-started", "SessionId": "...", "TaskId": "..." },
  "Payload": {
    "Output": {
      "Content": "回答内容",
      "IsReject": false,
      "MediaUrlList": [
        { "FileUrl": "https://.../xxx.jpg", "MediaType": "video", "ClipInfos": [ { "From": 0, "To": 30 } ] }
      ],
      "References": [
        { "Title": "标题内容", "Url": "http://xxxxx", "Source": "新浪新闻", "SourceDocId": 123456, "PubTime": "2024-10-08 18:00" }
      ]
    },
    "Usage": { "InputTokens": 100, "OutputTokens": 100, "TotalTokens": 200 }
  },
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5"
}
```

> **注意**：`References.SourceDocId` 在参数表中定义为 `string`，但示例 JSON 中为数字 `123456`；解析时建议按字符串兼容处理。另外 RunGenerateQuestions 的示例中 `ErrorCode` 为 `RateLimit` 却同时 `ErrorMessage: "success"`、`Event: "finished"`，该示例仅用于字段占位，**不要以 `ErrorMessage` 判断成功与否，应以 `ErrorCode` 为准**。

## 使用方式

1. 获取业务空间 ID（WorkspaceId），并为 RAM 用户/角色授予 `aimiaobi:RunGenerateQuestions`、`aimiaobi:RunDocQa` 权限。
2. 在 OpenAPI Explorer 中直接调试，免去签名计算，并可自动生成 SDK 示例代码：
   - [RunGenerateQuestions 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunGenerateQuestions)
   - [RunDocQa 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocQa)
3. 典型编排：先调用 `RunDocQa` 获取答案与 `References`，再基于同一 `DocId` / `ReferenceContent` 调用 `RunGenerateQuestions` 生成推荐追问；多轮场景通过 `SessionId` 与 `ConversationContexts` 传递上下文。
4. 按 `Header.Event` 处理流式事件（如 `task-started` → 生成中 → `finished`），结束后读取 `Payload.Usage` 做用量统计。

## 限制与注意事项

- **路径大小写**：RunDocQa 的实际请求路径为 `/miaodu/stream/runDocQA`（结尾 `QA` 大写），与 API 名称 `RunDocQa` 不一致，手写 HTTP 请求时需注意。
- **参数生效条件**：`CategoryIds` 仅在 `fromIndexLib` 下生效；RunGenerateQuestions 中 `ReferenceContent` 优先级高于 `DocId`。
- **权限错误**：两个接口均可能返回 HTTP 403 / `NoPermission`（`You are not authorized to perform this action.`），排查方向为 `WorkspaceId` 取值与 RAM 授权。完整错误码见[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **访问级别标注**：授权表中访问级别写作 `get`，与文档前文定义的 Write/Read/List 取值体系不一致，属于文档表述差异，实际按只读类操作授权即可。
- **拒识与干预**：RunDocQa 可能返回 `IsReject=true` 或 `InterveneContent`，业务侧需决定展示原文还是干预后内容，避免直接透出空答案。
- 更多接口目录与上下文参见 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md)。

## 来源文档

- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)
- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)



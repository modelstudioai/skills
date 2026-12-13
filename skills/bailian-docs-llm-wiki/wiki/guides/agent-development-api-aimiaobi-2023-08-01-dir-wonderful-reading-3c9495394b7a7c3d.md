# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本下「妙读-问答类」目录的 API，包含 `RunGenerateQuestions`（猜你想问）与 `RunDocQa`（文档问答 / 多模态文件问答）两个接口。两者均为流式（stream）POST 接口，返回结构统一为 `Header` + `Payload`（含 `Output` 与 `Usage`），适用于文档问答、推荐追问、带溯源与多模态素材的答案生成场景。目录索引见 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md)。

## 接口概览

| 接口 | 能力 | 请求路径 | RAM Action |
| --- | --- | --- | --- |
| RunGenerateQuestions | 输入一个 query，返回若干相关 query（猜你想问） | `POST /miaodu/stream/runGenerateQuestions` | `aimiaobi:RunGenerateQuestions` |
| RunDocQa | 在指定文章 / 多模态文件范围内回答问题，返回文字答案、图片/视频片段与溯源信息 | `POST /miaodu/stream/runDocQA` | `aimiaobi:RunDocQa` |

两个接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 支持的模型

两个接口均通过可选参数 `ModelName` 指定模型，文档给出的取值为：

- `quanmiao-max`
- `quanmiao-plus`

不传时由服务端选择默认模型。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 必填。百炼业务空间 ID，如 `llm-w335gauzlbba2vze` |
| SessionId | string | 对话 ID，用于串联同一会话 |
| ModelName | string | 可选，自定义模型名称 |
| ReferenceContent | string | 可选，调用方主动提供的关联文本内容 |

> **注意**：`SessionId` 在两个接口中的必填性不一致——[RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) 标注为「否」，而 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) 标注为「是」。跨接口复用同一套请求构造逻辑时，建议始终传入 `SessionId`。

### RunGenerateQuestions 专有参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| DocId | string | 否 | 文档 ID |
| ReferenceContent | string | 否 | 要从中提取问题的文档内容；**非空时以此文本为准，为空时以 `DocId` 为准** |

> **注意**：接口描述为「输入一个 query，返回几个相关 query」，但请求参数表中并未列出 `Query` 字段，问题来源实际由 `ReferenceContent` / `DocId` 决定。以参数表为准，不要按描述臆造 `Query` 入参。

### RunDocQa 专有参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Query | string | 是 | 自然语言问题 |
| SearchSource | string | 是 | 搜索源，枚举见下表 |
| DocIds | array&lt;string&gt; | 否 | 文档 ID 数组 |
| ReferenceContent | string | 否 | 提问者主动提供的关联内容 |
| ConversationContexts | array&lt;object&gt; | 否 | 历史上下文，元素含 `Content`（问答内容）、`Role`（如 `user`） |
| CategoryIds | array&lt;string&gt; | 否 | 过滤目录 ID 数组，**仅在 `SearchSource=fromIndexLib` 时有效**，示例值 `default` |

`SearchSource` 枚举：

| 取值 | 含义 | 配合参数 |
| --- | --- | --- |
| `fromIndexLib` | 基于整个文档库问答 | `CategoryIds` 可做目录过滤 |
| `fromWeb` | 基于互联网搜索问答 | — |
| `fromRefContent` | 基于 `ReferenceContent` 字段问答 | `ReferenceContent` |
| `fromDoc` | 基于给定文档 ID 问答 | `DocIds` |

## 返回结构

统一为 `RequestId` + `Header` + `Payload`：

- `Header`：`ErrorCode`、`ErrorMessage`、`Event`（如 `task-started`、`finished`）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`（long）。
- `Payload.Output`：随接口不同。

### RunGenerateQuestions 的 Output

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Content | string | 问题内容，多个问题以 `\n` 分隔，如 `问题1\n问题2\n问题3\n` |

客户端需按换行符切分后展示为推荐追问列表。

### RunDocQa 的 Output

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Content | string | 回答内容 |
| InterveneContent | string | 干预后的回答内容 |
| IsReject | boolean | 是否拒识 |
| MediaUrlList | array&lt;object&gt; | 多模态资源列表：`FileUrl`、`MediaType`（如 `video`）、`ClipInfos`（`From`/`To`，double，视频片段起止秒） |
| Recommends | array&lt;object&gt; | 推荐内容：`Title`、`Url` |
| References | array&lt;object&gt; | 溯源信息：`Title`、`Url`、`Source`（如「新浪新闻」）、`PubTime`、`SourceDocId` |

渲染建议：优先判断 `IsReject`；若 `InterveneContent` 非空则以其为最终展示文案；视频类素材需结合 `ClipInfos` 定位片段播放；答案下方展示 `References` 溯源链接。

> **注意**：`References.SourceDocId` 在参数表中标注为 `string`（示例 `123456`），但返回示例 JSON 中为数字 `123456`。反序列化时建议按宽松类型（字符串/数字兼容）处理，避免强类型 SDK 解析失败。

## 使用方式

1. **获取 WorkspaceId**：从百炼控制台业务空间获取，两个接口均必填。
2. **配置 RAM 权限**：为 RAM 用户/角色授予 `aimiaobi:RunGenerateQuestions`、`aimiaobi:RunDocQa`（资源 `*`）。
3. **在线调试**：在 OpenAPI Explorer 中直接运行，免去签名计算，并可自动生成 SDK 示例代码：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunGenerateQuestions`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocQa`
4. **典型组合流程**：先用 `RunDocQa`（`SearchSource=fromDoc` + `DocIds`）得到答案与溯源，再用 `RunGenerateQuestions`（同一 `DocId` 或答案文本作为 `ReferenceContent`）生成推荐追问；追问再次调用 `RunDocQa` 时携带相同 `SessionId` 与 `ConversationContexts`。

## 限制与注意事项

- **流式接口**：路径均位于 `/miaodu/stream/` 下，返回体带 `Event`（`task-started`、`finished` 等）事件标识，需按流式分片消费，以 `finished` 作为结束信号，不要按单次 JSON 响应处理。
- **参数互斥优先级**：`RunGenerateQuestions` 中 `ReferenceContent` 优先于 `DocId`；`RunDocQa` 中检索范围完全由 `SearchSource` 决定，`DocIds`、`ReferenceContent`、`CategoryIds` 需与之匹配，否则不生效。
- **`CategoryIds` 仅在 `fromIndexLib` 下有效**，其他搜索源下传入会被忽略。
- **多模态能力仅在 `RunDocQa` 提供**，`RunGenerateQuestions` 只返回纯文本问题列表。
- **Token 计量**：以 `Payload.Usage` 为准做用量统计与成本核算。

> **注意**：两篇接口文档的「授权信息」表中访问级别均写作 `get`，但请求语法为 `POST`，且授权说明中定义的合法取值只有 Write/Read/List。该处为文档表述不一致，实际调用请使用 POST。

> **注意**：`RunGenerateQuestions` 返回示例中 `Header.ErrorCode` 为 `RateLimit` 而 `ErrorMessage` 为 `success`，属于示例值拼凑，不代表成功响应的真实取值；判断成功请以 `ErrorCode=success`（参见 `RunDocQa` 示例）及 HTTP 状态码为准。

## 错误码

| HTTP status code | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action. | 检查 `WorkspaceId` 赋值是否正确，以及 RAM 是否授予对应 Action |

更多错误码参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。完整参数与示例以 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) 和 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) 原文为准。

## 来源文档

- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)



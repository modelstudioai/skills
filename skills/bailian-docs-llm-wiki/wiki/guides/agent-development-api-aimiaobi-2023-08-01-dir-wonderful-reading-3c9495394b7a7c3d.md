# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

本页汇总百炼「妙读（AiMiaoBi 2023-08-01）」问答类 API 的接口能力、参数与调用要点。该目录当前包含两个接口：`RunGenerateQuestions`（猜你想问，根据 query 或文档生成相关问题）与 `RunDocQa`（文档问答，支持文章问答与多模态文件问答，返回答案、媒资与溯源信息）。两者均为 POST 流式接口，共用业务空间（WorkspaceId）与自定义模型（ModelName）等参数体系。

## 接口清单

| 接口 | 请求路径 | 能力 |
| --- | --- | --- |
| RunGenerateQuestions | `POST /miaodu/stream/runGenerateQuestions` | 输入一个 query（或文档），返回若干相关 query |
| RunDocQa | `POST /miaodu/stream/runDocQA` | 在指定范围内回答问题，返回文字答案 + 图片/视频片段 + 溯源信息 |

接口目录见 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md)。

## 支持的模型

两个接口的 `ModelName` 均为可选参数，用于指定用户自定义模型名称，文档给出的取值为：

- `quanmiao-max`
- `quanmiao-plus`

不传时由服务端选择默认模型。

## RunGenerateQuestions（猜你想问）

详见 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md)。

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID，如 `llm-w335gauzlbba2vze` |
| SessionId | string | 否 | 对话 ID |
| DocId | string | 否 | 文档 ID |
| ReferenceContent | string | 否 | 提取问题所依据的文档内容；**非空时以此文本为准，为空时以 DocId 为准** |
| ModelName | string | 否 | 自定义模型名称 |

### 返回结构

- `RequestId`
- `Header`：`ErrorCode`、`ErrorMessage`、`Event`（如 `finished`）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`
- `Payload.Output.Content`：生成的问题文本，多个问题以 `\n` 分隔，例如 `"问题1\n问题2\n问题3\n"`
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`

> **注意**：官方示例中 `Header.ErrorCode` 为 `RateLimit` 而 `ErrorMessage` 为 `success`，二者语义不一致，属于文档示例笔误。实际集成时应以 `ErrorCode` 是否为成功标识来判断，不要依赖 `ErrorMessage` 文本。

## RunDocQa（文档问答 / 多模态文件问答）

详见 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md)。

- **文章问答**：针对自然语言 query，在指定文章范围内给出文字答案（有图则配图），并返回溯源信息。
- **多模态文件问答**：在指定多模态文件范围内给出文字答案，并附带相关图片、视频片段或文字，同样返回溯源信息。

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| SearchSource | string | 是 | 搜索源，枚举见下表 |
| Query | string | 是 | 问题 |
| SessionId | string | 是 | 对话 ID |
| DocIds | array\<string\> | 否 | 文档 ID 数组 |
| ReferenceContent | string | 否 | 提问者主动提供的关联内容 |
| ConversationContexts | array\<object\> | 否 | 历史上下文，元素含 `Content`、`Role`（如 `user`） |
| CategoryIds | array\<string\> | 否 | 过滤目录 ID 数组，**仅在 `SearchSource=fromIndexLib` 时有效** |
| ModelName | string | 否 | 自定义模型名称 |

### SearchSource 枚举

| 取值 | 检索范围 | 配套参数 |
| --- | --- | --- |
| `fromIndexLib` | 整个文档库 | 可配合 `CategoryIds` 过滤目录 |
| `fromWeb` | 互联网搜索 | — |
| `fromRefContent` | `ReferenceContent` 字段内容 | 必须提供 `ReferenceContent` |
| `fromDoc` | 指定文档 ID | 必须提供 `DocIds` |

> **注意**：`SessionId` 在 `RunDocQa` 中为**必填**，而在 `RunGenerateQuestions` 中为**可选**。若在同一会话链路中先调用猜你想问、再调用文档问答，建议首次调用即自行生成并透传 `SessionId`，避免上下文断裂。

### 返回结构

`Header` 字段与 `RunGenerateQuestions` 一致（`Event` 示例为 `task-started`）。`Payload.Output` 包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Content | string | 回答内容 |
| InterveneContent | string | 干预后的回答内容 |
| IsReject | boolean | 是否拒识 |
| MediaUrlList | array\<object\> | 多模态资源列表：`FileUrl`、`MediaType`（如 `video`）、`ClipInfos`（`From`/`To`，视频片段起止时间，单位秒） |
| Recommends | array\<object\> | 推荐内容：`Title`、`Url` |
| References | array\<object\> | 溯源信息：`Title`、`Url`、`Source`、`SourceDocId`、`PubTime` |

`Payload.Usage` 同样返回 `InputTokens` / `OutputTokens` / `TotalTokens`；`RequestId` 位于响应根层级。

> **注意**：`References.SourceDocId` 在参数表中标注为 `string`，但返回示例中为数字 `123456`。反序列化时建议按宽松类型（字符串或数字）处理，避免强类型 SDK 解析失败。

## 使用方式

1. **获取 WorkspaceId**：参见百炼「获取业务空间 ID（Workspace ID）」文档，两个接口均以此定位业务空间。
2. **配置 RAM 权限**：在权限策略 `Action` 中授予对应权限点，资源类型为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

   | 接口 | Action | 访问级别 |
   | --- | --- | --- |
   | RunGenerateQuestions | `aimiaobi:RunGenerateQuestions` | get |
   | RunDocQa | `aimiaobi:RunDocQa` | get |

3. **在线调试**：可在 OpenAPI Explorer 中直接运行，免去签名计算，并自动生成 SDK 示例代码。
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunGenerateQuestions`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocQa`
4. **典型组合**：先用 `RunGenerateQuestions` 基于 `DocId` 或 `ReferenceContent` 生成候选问题，用户点击后以同一 `SessionId` 调用 `RunDocQa`（`SearchSource=fromDoc` + `DocIds`）获取带溯源的答案。

## 限制与注意事项

- **流式语义**：请求路径均位于 `/miaodu/stream/` 下，返回体以 `Header.Event`（`task-started`、`finished` 等）标识事件阶段，但文档仅给出单帧 JSON 示例，未描述分帧协议与增量拼接规则。集成时需按流式响应处理，并以 `finished` 事件作为结束标志。
- **参数优先级**：`RunGenerateQuestions` 中 `ReferenceContent` 优先于 `DocId`；`RunDocQa` 中检索范围完全由 `SearchSource` 决定，传入与该枚举不匹配的参数（如 `fromWeb` 时传 `CategoryIds`）不会生效。
- **多模态片段**：`ClipInfos.From` / `To` 为 `double` 类型的时间点，需结合 `MediaType` 判断是否为视频片段；图片类资源通常无 `ClipInfos`。
- **拒识与干预**：`IsReject=true` 表示模型拒识，此时应优先展示兜底文案；若存在 `InterveneContent`，说明内容经过干预，展示时应以其为准。
- **错误码**：两接口均列出 `403 / NoPermission / You are not authorized to perform this action.`，排查方向为 `WorkspaceId` 赋值是否正确以及 RAM 授权是否到位。更多错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **计量**：`Usage` 中的 Token 用量可用于成本统计，`TraceId` 用于全链路问题排查，建议落库保存。

## 来源文档

- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)



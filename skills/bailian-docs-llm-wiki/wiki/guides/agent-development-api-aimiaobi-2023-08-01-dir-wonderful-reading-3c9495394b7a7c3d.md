# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

妙读问答类 API（AiMiaoBi `2023-08-01`）提供两个流式接口：`RunGenerateQuestions`（猜你想问，根据输入生成相关问题）和 `RunDocQa`（文档问答，支持文章问答与多模态文件问答）。两者均通过 POST 请求调用，返回带溯源信息的结构化响应，适用于构建基于文档的智能问答应用。完整接口目录见 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md)。

## 支持的模型

两个接口均支持通过 `ModelName` 参数指定模型，可选值：

| 模型名称 | 说明 |
|---|---|
| `quanmiao-max` | 全妙 Max 模型 |
| `quanmiao-plus` | 全妙 Plus 模型 |

`ModelName` 为可选参数，不传时使用默认模型。

## 接口概览

### RunGenerateQuestions — 猜你想问

输入一个 query 或文档内容，返回若干相关问题。适用于引导用户提问、推荐关联问题等场景。

- **请求路径**：`POST /miaodu/stream/runGenerateQuestions`
- **RAM Action**：`aimiaobi:RunGenerateQuestions`
- **详细文档**：[RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md)

#### 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `SessionId` | string | 否 | 对话 ID |
| `DocId` | string | 否 | 文档 ID |
| `ReferenceContent` | string | 否 | 直接传入的文档文本；非空时优先使用此内容，为空则回退到 `DocId` |
| `ModelName` | string | 否 | 模型名称 |

#### 返回结构要点

- `Payload.Output.Content`：生成的问题列表，以 `\n` 分隔（如 `"问题1\n问题2\n问题3\n"`）。
- `Payload.Usage`：包含 `InputTokens`、`OutputTokens`、`TotalTokens`。
- `Header.Event`：事件状态，完成时为 `finished`。

### RunDocQa — 文档问答

针对自然语言 query，在指定范围内给出文字答案，支持配图、视频片段及溯源信息。

- **请求路径**：`POST /miaodu/stream/runDocQA`
- **RAM Action**：`aimiaobi:RunDocQa`
- **详细文档**：[RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md)

#### 关键请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `WorkspaceId` | string | 是 | 百炼业务空间 ID |
| `Query` | string | 是 | 用户问题 |
| `SearchSource` | string | 是 | 搜索源，枚举值见下表 |
| `SessionId` | string | 是 | 对话 ID |
| `DocIds` | array\<string\> | 否 | 文档 ID 数组，`SearchSource=fromDoc` 时使用 |
| `ReferenceContent` | string | 否 | 直接提供的关联内容，`SearchSource=fromRefContent` 时使用 |
| `CategoryIds` | array\<string\> | 否 | 过滤目录 ID，仅 `SearchSource=fromIndexLib` 时有效 |
| `ConversationContexts` | array\<object\> | 否 | 历史上下文，每项含 `Content`（内容）和 `Role`（角色，如 `user`） |
| `ModelName` | string | 否 | 模型名称 |

#### SearchSource 枚举值

| 值 | 含义 |
|---|---|
| `fromIndexLib` | 基于整个文档库问答 |
| `fromWeb` | 基于互联网搜索问答 |
| `fromRefContent` | 基于 `ReferenceContent` 字段内容问答 |
| `fromDoc` | 基于指定 `DocIds` 进行文档问答 |

#### 返回结构要点

- `Payload.Output.Content`：回答正文。
- `Payload.Output.InterveneContent`：干预后的回答内容（如有安全干预）。
- `Payload.Output.IsReject`：是否拒识（boolean）。
- `Payload.Output.MediaUrlList`：多模态资源列表，每项含 `FileUrl`、`MediaType`（如 `video`）、`ClipInfos`（视频片段的 `From`/`To` 时间戳）。
- `Payload.Output.References`：溯源信息数组，含 `Title`、`Url`、`Source`、`PubTime`、`SourceDocId`。
- `Payload.Output.Recommends`：推荐内容数组，含 `Title`、`Url`。
- `Payload.Usage`：Token 用量统计。

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台获取业务空间 ID。
2. **鉴权**：通过阿里云 OpenAPI 签名机制认证，需为 RAM 用户授予对应 Action 权限（`aimiaobi:RunGenerateQuestions` 或 `aimiaobi:RunDocQa`），资源类型为全部资源。
3. **调试**：可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocQa) 中直接调试，自动生成 SDK 代码示例。
4. **流式响应**：两个接口路径均包含 `/stream/`，返回为流式事件格式，通过 `Header.Event` 判断事件阶段（如 `task-started`、`finished`）。

### 典型调用流程

```
1. 调用 RunGenerateQuestions，传入 DocId 或 ReferenceContent → 获取推荐问题列表
2. 用户选择或输入问题
3. 调用 RunDocQa，传入 Query + SearchSource + SessionId → 获取带溯源的回答
4. 后续追问时，将前轮问答填入 ConversationContexts 保持上下文
```

## 限制和注意事项

- **权限错误**：HTTP 403 / `NoPermission` 通常由 `WorkspaceId` 赋值错误或 RAM 权限不足导致，请优先检查这两项。
- **ReferenceContent 优先级**：在 `RunGenerateQuestions` 中，`ReferenceContent` 非空时优先于 `DocId`；在 `RunDocQa` 中需配合 `SearchSource=fromRefContent` 使用。
- **CategoryIds 作用域**：仅在 `SearchSource=fromIndexLib` 时生效，其他模式下传入无效。
- **多模态支持**：`RunDocQa` 的 `MediaUrlList` 可返回图片和视频片段，视频通过 `ClipInfos` 标注相关时间段（单位秒）。

> **注意**：`RunGenerateQuestions` 的 `SessionId` 为可选参数，而 `RunDocQa` 的 `SessionId` 为必填参数。集成时需注意区分，避免遗漏导致调用失败。

> **注意**：`RunGenerateQuestions` 返回示例中 `Header.ErrorCode` 值为 `RateLimit`，但 `ErrorMessage` 为 `success`，这是文档示例的不一致之处。实际开发中应以 `ErrorCode` 是否为 `success` 来判断请求是否成功，不要依赖 `ErrorMessage` 字段。

## 来源文档

- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)



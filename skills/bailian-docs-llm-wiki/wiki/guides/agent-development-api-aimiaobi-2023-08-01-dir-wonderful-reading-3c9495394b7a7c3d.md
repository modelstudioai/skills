# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

妙读问答类 API 是百炼平台 AiMiaoBi（2023-08-01）产品下的文档智能问答接口集合，提供"猜你想问"和"文档问答"两大核心能力。开发者可通过这些接口实现基于文档内容的自动问题生成与多模态问答，支持文章、图片、视频等多种内容源的检索与回答。

## 支持的接口与功能

根据 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) 目录，当前包含以下两个接口：

| 接口 | 路径 | 功能说明 |
|------|------|----------|
| RunGenerateQuestions | `POST /miaodu/stream/runGenerateQuestions` | 输入一个 query，返回若干相关问题（猜你想问） |
| RunDocQa | `POST /miaodu/stream/runDocQA` | 针对自然语言 query，在指定文档/多模态文件范围内给出答案并附带溯源信息 |

### 支持的模型

两个接口均支持通过 `ModelName` 参数指定模型，可选值：
- `quanmiao-max`
- `quanmiao-plus`

该参数为可选，不传时使用默认模型。

## 关键参数

### RunGenerateQuestions 请求参数

详见 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md)。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| SessionId | string | 否 | 对话 ID |
| DocId | string | 否 | 文档 ID |
| ReferenceContent | string | 否 | 直接提供的文档内容；非空时优先使用此文本，为空则以 DocId 为准 |
| ModelName | string | 否 | 自定义模型名称 |

**返回结构要点：**
- `Payload.Output.Content`：生成的问题列表，以 `\n` 分隔
- `Payload.Usage`：Token 用量统计（InputTokens / OutputTokens / TotalTokens）

### RunDocQa 请求参数

详见 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md)。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| SearchSource | string | 是 | 搜索源，枚举值见下方 |
| Query | string | 是 | 用户问题 |
| SessionId | string | 是 | 对话 ID |
| DocIds | array\<string\> | 否 | 文档 ID 数组 |
| ReferenceContent | string | 否 | 主动提供的关联内容 |
| ConversationContexts | array\<object\> | 否 | 历史上下文（含 Content 和 Role 字段） |
| CategoryIds | array\<string\> | 否 | 过滤目录 ID，仅 SearchSource=fromIndexLib 时有效 |
| ModelName | string | 否 | 自定义模型名称 |

**SearchSource 枚举值：**

| 值 | 含义 |
|----|------|
| `fromIndexLib` | 基于整个文档库问答 |
| `fromWeb` | 基于互联网搜索问答 |
| `fromRefContent` | 基于 ReferenceContent 字段问答 |
| `fromDoc` | 基于指定文档 ID 问答 |

**返回结构要点：**
- `Payload.Output.Content`：回答正文
- `Payload.Output.InterveneContent`：干预后的回答内容
- `Payload.Output.IsReject`：是否拒识（boolean）
- `Payload.Output.MediaUrlList`：多模态资源列表，含 FileUrl、MediaType、ClipInfos（视频片段时间 From/To）
- `Payload.Output.References`：溯源信息数组（Source、Title、Url、PubTime、SourceDocId）
- `Payload.Output.Recommends`：推荐内容数组

## 使用方式

两个接口均为流式（stream）POST 请求，响应通过 SSE 事件推送。典型调用流程：

1. **获取 WorkspaceId**：在百炼控制台获取业务空间 ID。
2. **构造请求**：设置必填参数，按需选择 SearchSource 和文档范围。
3. **处理流式响应**：监听 Header.Event 字段判断事件状态（如 `task-started`、`finished`）。
4. **解析结果**：从 Payload.Output 中提取回答内容、媒体资源和溯源信息。

可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocQa) 中直接调试，自动生成 SDK 代码示例。

### RAM 授权

两个接口对应的权限 Action：
- `aimiaobi:RunGenerateQuestions`
- `aimiaobi:RunDocQa`

访问级别均为 `get`，资源类型为全部资源（`*`），无额外条件关键字或关联操作要求。

## 限制和注意事项

- **WorkspaceId 必须正确**：错误码 `403 NoPermission` 通常由 WorkspaceId 赋值错误导致，请确认业务空间 ID 有效且已授权。
- **ReferenceContent 优先级**：在 RunGenerateQuestions 中，ReferenceContent 非空时会覆盖 DocId 指定的文档内容。
- **CategoryIds 作用域有限**：仅在 RunDocQa 的 SearchSource 为 `fromIndexLib` 时生效，其他模式下传入无效。
- **SessionId 必填差异**：RunGenerateQuestions 中 SessionId 为可选，而 RunDocQa 中为必填，集成时注意区分。

> **注意**：RunGenerateQuestions 的返回示例中 Header.ErrorCode 值为 `RateLimit`，而 RunDocQa 示例中为 `success`。实际开发中应以 ErrorCode 是否为 `success` 判断请求是否正常，`RateLimit` 表示触发限流，需做重试或降速处理。

## 来源文档

- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)



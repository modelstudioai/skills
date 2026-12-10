# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

妙读问答类 API 是百炼平台 AiMiaoBi（2023-08-01）服务下的文档智能问答接口集合，提供"猜你想问"和"文档问答"两大核心能力。开发者可通过这些接口实现基于文档内容的自动问题生成与多模态问答，支持文章、图片、视频等多种内容源。

## 支持的接口与功能

妙读问答类包含以下两个 API：

| 接口 | 功能说明 |
|------|----------|
| **RunGenerateQuestions** | 输入一个 query，返回若干相关问题（猜你想问） |
| **RunDocQa** | 针对自然语言 query，在指定文档/多模态文件范围内给出答案，附带溯源信息 |

其中 [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) 支持四种搜索源模式：

- `fromIndexLib`：基于整个文档库问答
- `fromWeb`：基于互联网搜索问答
- `fromRefContent`：基于调用方提供的 ReferenceContent 字段问答
- `fromDoc`：基于指定文档 ID 进行问答

## 关键参数

### RunGenerateQuestions

请求方式：`POST /miaodu/stream/runGenerateQuestions`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| SessionId | string | 否 | 对话 ID |
| DocId | string | 否 | 文档 ID |
| ReferenceContent | string | 否 | 提取问题的文档内容；非空时优先使用此文本，为空则以 DocId 为准 |
| ModelName | string | 否 | 模型名称，可选 `quanmiao-max`、`quanmiao-plus` |

返回的 `Payload.Output.Content` 为换行分隔的问题列表，同时返回 Token 用量统计。详见 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md)。

### RunDocQa

请求方式：`POST /miaodu/stream/runDocQA`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| SearchSource | string | 是 | 搜索源枚举值（见上文四种模式） |
| Query | string | 是 | 用户问题 |
| SessionId | string | 是 | 对话 ID |
| DocIds | array\<string\> | 否 | 文档 ID 数组 |
| ReferenceContent | string | 否 | 主动提供的关联内容 |
| ConversationContexts | array\<object\> | 否 | 历史上下文（含 Content 和 Role 字段） |
| CategoryIds | array\<string\> | 否 | 过滤目录 ID，仅 `fromIndexLib` 模式有效 |
| ModelName | string | 否 | 模型名称，可选 `quanmiao-max`、`quanmiao-plus` |

返回结构包含：
- `Output.Content`：回答正文
- `Output.InterveneContent`：干预后的回答内容
- `Output.IsReject`：是否拒识
- `Output.MediaUrlList`：多模态资源（图片/视频片段及时间区间）
- `Output.References`：溯源信息（来源、标题、URL、发布时间）
- `Output.Recommends`：推荐内容

## 使用方式

两个接口均为流式（stream）POST 请求，响应通过事件机制返回（Header 中包含 Event 字段如 `task-started`、`finished`）。

**授权要求：**
- RAM Action：`aimiaobi:RunGenerateQuestions` / `aimiaobi:RunDocQa`
- 访问级别：get
- 资源类型：全部资源（不支持资源级授权）

可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocQa) 中直接调试，自动生成 SDK 代码示例。

## 限制和注意事项

> **注意**：RunGenerateQuestions 中 `SessionId` 为非必填，而 RunDocQa 中 `SessionId` 为必填参数。集成时需注意区分，避免遗漏。

- 错误码 `403 NoPermission` 通常由 WorkspaceId 赋值错误导致，请确认业务空间 ID 正确。
- `CategoryIds` 过滤仅在 `SearchSource=fromIndexLib` 时生效，其他模式下传入无效。
- `ReferenceContent` 与 `DocId`/`DocIds` 存在优先级关系：RunGenerateQuestions 中 ReferenceContent 非空时覆盖 DocId；RunDocQa 中需配合 `SearchSource=fromRefContent` 使用。
- 两个接口共享相同的模型选项（`quanmiao-max`、`quanmiao-plus`），具体模型能力差异请参考 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) 目录页获取最新信息。

## 来源文档

- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)



# agent development api aimiaobi 2023 08 01 dir wonderful reading 3c9495394b7a7c3d

妙读问答类 API（AiMiaoBi 2023-08-01）提供两个核心接口：**RunGenerateQuestions**（猜你想问）和 **RunDocQa**（文档问答），分别用于根据输入内容生成相关问题推荐，以及基于指定文档/互联网/自定义内容进行智能问答。两个接口均支持流式响应，适用于构建文档阅读辅助、知识问答等场景。

## 支持的模型与功能

| 接口 | 功能说明 | 可选模型 |
|------|----------|----------|
| RunGenerateQuestions | 输入 query 或文档内容，返回多个相关问题 | `quanmiao-max`、`quanmiao-plus` |
| RunDocQa | 针对自然语言问题，在指定范围内给出文字答案并附带溯源信息；支持多模态文件（图片、视频片段） | `quanmiao-max`、`quanmiao-plus` |

RunDocQa 支持四种搜索源模式：
- `fromIndexLib`：基于整个文档库问答
- `fromWeb`：基于互联网搜索问答
- `fromRefContent`：基于 ReferenceContent 字段内容问答
- `fromDoc`：基于指定文档 ID 进行问答

详细接口定义参见 [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md)。

## 关键参数

### RunGenerateQuestions

请求方式：`POST /miaodu/stream/runGenerateQuestions`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| SessionId | string | 否 | 对话 ID |
| DocId | string | 否 | 文档 ID |
| ReferenceContent | string | 否 | 直接提供的文档内容（非空时优先于 DocId） |
| ModelName | string | 否 | 模型名称 |

返回的 `Payload.Output.Content` 为生成的问题列表，以 `\n` 分隔。完整参数及返回结构见 [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md)。

### RunDocQa

请求方式：`POST /miaodu/stream/runDocQA`

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| SearchSource | string | 是 | 搜索源枚举值 |
| Query | string | 是 | 用户问题 |
| SessionId | string | 是 | 对话 ID |
| DocIds | array\<string\> | 否 | 文档 ID 数组（SearchSource 为 fromDoc 时使用） |
| ReferenceContent | string | 否 | 主动提供的关联内容 |
| ConversationContexts | array\<object\> | 否 | 历史上下文（含 Content 和 Role 字段） |
| CategoryIds | array\<string\> | 否 | 目录过滤（仅 fromIndexLib 有效） |
| ModelName | string | 否 | 模型名称 |

返回结构包含回答内容（`Content`）、干预内容（`InterveneContent`）、拒识标记（`IsReject`）、多模态资源列表（`MediaUrlList`，含视频片段时间信息）、推荐内容和溯源引用（`References`）。完整定义见 [RunDocQa - 文档问答](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md)。

## 使用方式

1. **获取 WorkspaceId**：通过百炼控制台获取业务空间 ID。
2. **RAM 授权**：为调用账号授予 `aimiaobi:RunGenerateQuestions` 或 `aimiaobi:RunDocQa` 权限（访问级别为 get，资源类型为全部资源）。
3. **调试**：可在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocQa) 中直接调试，自动生成 SDK 代码示例。
4. **流式处理**：两个接口均为流式接口（路径含 `/stream/`），响应通过事件机制返回，关注 `Header.Event` 字段判断状态（如 `task-started`、`finished`）。

## 限制和注意事项

- **WorkspaceId 必须正确**：错误的 WorkspaceId 会返回 HTTP 403（`NoPermission`），请确认赋值无误。
- **ReferenceContent 优先级**：RunGenerateQuestions 中，若 ReferenceContent 非空则以其为准，忽略 DocId。
- **SessionId 要求不同**：RunGenerateQuestions 中 SessionId 为可选，而 RunDocQa 中为必填。
- **Token 计量**：两个接口均返回 Usage 对象（InputTokens / OutputTokens / TotalTokens），可用于用量监控。
- **多模态支持**：RunDocQa 的 MediaUrlList 可返回图片和视频片段（含 ClipInfos 时间区间），开发者需自行处理媒体资源的展示逻辑。

> **注意**：RunGenerateQuestions 的示例中 `Header.ErrorCode` 值为 `"RateLimit"` 而 `ErrorMessage` 为 `"success"`，这属于示例数据不一致，实际正常响应时 ErrorCode 应为 `"success"`（参考 RunDocQa 示例）。开发时应以 ErrorCode 是否为 `"success"` 判断请求是否成功。

## 来源文档

- [妙读-问答类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-qu-5a0fe2aea1cf7b7f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-question-and-answer-class)
- [RunGenerateQuestions - 猜你想问](../../raw/_short/api-aimiaobi-2023-08-01-rungeneratequestions-7cf400348adb2544.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rungeneratequestions)
- [RunDocQa - 文档问答（文章问答/多模态文件问答）](../../raw/_short/api-aimiaobi-2023-08-01-rundocqa-45115fa76b5c8329.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocqa)



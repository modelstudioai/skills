# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本页汇总百炼平台「全妙」解决方案中**妙读-其他**分类下的 API 接口（AiMiaoBi，版本 `2023-08-01`），包括文档翻译、文档智能卡片和书籍智能卡片三个能力。这些接口均基于已上传的文档或划选文本，通过流式调用返回结构化结果，适用于阅读辅助、笔记生成和多语言翻译等场景。

## 接口总览

根据 [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) 目录，本分类包含以下三个接口：

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunDocTranslation | 多语言文档翻译 | `POST /miaodu/stream/runDocTranslation` |
| RunDocSmartCard | 针对划选文字或指定 chat 自动打标并生成卡片笔记 | `POST /miaodu/stream/runDocSmartCard` |
| RunBookSmartCard | 书籍智能卡片生成 | `POST /miaodu/stream/runBookSmartCard` |

所有接口均为 `POST` 请求，路径位于 `/miaodu/stream/` 下，采用流式响应。可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码示例。

## 支持的模型

RunDocTranslation 和 RunDocSmartCard 支持通过 `ModelName` 参数指定模型，可选值：

- `quanmiao-max`
- `quanmiao-plus`

> **注意**：[RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) 的请求参数中未列出 `ModelName` 和 `Prompt`，即该接口不支持自定义模型与提示词，与另外两个接口存在差异，接入时请勿直接复用参数模板。

## 关键参数

### 公共必填参数

三个接口共同要求：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 百炼业务空间唯一标识（如 `llm-xxx`） |
| SessionId | string | 对话 ID |

`DocId`（文档 ID）在两个智能卡片接口中为**必填**；而在 [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 中为**可选**——翻译接口可通过 `RecommendContent` 直接传入待翻译文本，无需依赖已上传文档。

### RunDocTranslation 专有参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| DocId | string | 否 | 文档 ID |
| TransType | string | 否 | 目标语言：`toChinese`、`toEnglish`、`toJapenese`、`toRussian`、`toFrench`、`toGerman`、`toItalian`、`toKorean`、`toSpanish`、`toPortuguese` |
| RecommendContent | string | 否 | 要翻译的内容 |
| CleanCache | boolean | 否 | 是否清除当前缓存 |
| ModelName | string | 否 | 自定义模型名称 |

> **注意**：原文档中日语枚举值拼写为 `toJapenese`（疑似 `toJapanese` 的笔误）。请以线上 OpenAPI 定义为准，建议先在 OpenAPI Explorer 中验证实际取值，避免传参失败。另外接口简介写作"中英文互译"，但 `TransType` 实际支持 10 种语言，简介描述已过时。

### RunDocSmartCard 专有参数

参见 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md)：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Prompt | string | 否 | 自定义提示词 |
| ModelName | string | 否 | 自定义模型名称 |

## 返回结构

三个接口的响应结构基本一致，分为三部分：

- **Header**：`ErrorCode`、`ErrorMessage`、`Event`（事件类型，如 `task-started`、`finished`）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`
- **Payload.Output**：
  - 翻译接口：`Content`（翻译内容）
  - 智能卡片接口：`Content`（卡片标题）+ `Tags`（标签数组）
- **Payload.Usage**：`InputTokens`、`OutputTokens`、`TotalTokens`

顶层还包含 `RequestId`。智能卡片返回示例：

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Header": {
    "ErrorCode": "success",
    "Event": "finished",
    "SessionId": "07181f55-2311-48af-8048-132a77dee020",
    "TaskId": "8d55b429d7c6d321fcff54823e8d317b"
  },
  "Payload": {
    "Output": {
      "Content": "标题内容",
      "Tags": ["标签内容"]
    },
    "Usage": { "InputTokens": 1, "OutputTokens": 100, "TotalTokens": 101 }
  }
}
```

## 使用方式

1. **获取 WorkspaceId**：从百炼控制台获取业务空间 ID。
2. **准备文档与会话**：智能卡片接口需先有 `DocId` 和 `SessionId`；翻译接口可直接传 `RecommendContent`。
3. **发起调用**：向对应 `/miaodu/stream/...` 路径发送 POST 请求，按流式事件处理响应（关注 `Header.Event` 判断任务状态）。
4. **调试**：使用 OpenAPI Explorer 在线运行，免去签名计算，并可生成 SDK 示例代码。

## 权限与错误处理

三个接口对应的 RAM 授权 Action 分别为：

- `aimiaobi:RunDocTranslation`
- `aimiaobi:RunDocSmartCard`
- `aimiaobi:RunBookSmartCard`

均不支持资源级授权（资源类型为全部资源 `*`），无条件关键字和关联操作。

常见错误码：

| HTTP 状态码 | 错误码 | 处理建议 |
| --- | --- | --- |
| 403 | NoPermission | 检查 `WorkspaceId` 赋值是否正确，以及 RAM 用户/角色是否具备对应 Action 权限 |

更多错误码见 AiMiaoBi 2023-08-01 错误中心。

## 限制和注意事项

- 智能卡片接口强依赖 `DocId` + `SessionId`，需保证文档已在对应会话上下文中。
- `CleanCache=true` 会清除翻译缓存，重复翻译相同内容时慎用，以免增加 Token 消耗。
- 计费按 `Usage.TotalTokens` 统计，建议在客户端记录每次调用的 Token 用量。
- 各接口能力边界不同（模型自定义、提示词、必填参数），集成前请逐一核对对应原始文档，不要假设参数完全通用。

## 来源文档

- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)
- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)



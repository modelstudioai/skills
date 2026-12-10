# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本页汇总百炼平台 AiMiaoBi（妙笔）`2023-08-01` 版本下「妙读-其他」目录的 API，包括文档翻译、文档智能卡片和书籍智能卡片三个接口。这些接口均属于全妙解决方案产品体系，通过流式 POST 请求调用，支持对已上传文档进行多语言翻译、自动打标生成卡片笔记等能力。开发者可通过 OpenAPI Explorer 在线调试并自动生成 SDK 代码示例。

## 接口总览

根据 [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) 目录，本组包含以下三个接口：

| 接口名称 | 路径 | 功能说明 |
|---|---|---|
| RunDocTranslation | `POST /miaodu/stream/runDocTranslation` | 多语言文档翻译 |
| RunDocSmartCard | `POST /miaodu/stream/runDocSmartCard` | 针对划选文字或指定 chat，自动打标并生成卡片笔记 |
| RunBookSmartCard | `POST /miaodu/stream/runBookSmartCard` | 基于书籍文档生成智能卡片（标题 + 标签） |

## 支持的模型与功能

### 可选模型

RunDocTranslation 和 RunDocSmartCard 均支持通过 `ModelName` 参数指定模型，可选值为：

- **quanmiao-max** — 全妙旗舰模型
- **quanmiao-plus** — 全妙增强模型

RunBookSmartCard 不提供 `ModelName` 参数，使用系统默认模型。

### 翻译语种

[RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 的 `TransType` 参数支持以下翻译方向：

`toChinese` · `toEnglish` · `toJapenese` · `toRussian` · `toFrench` · `toGerman` · `toItalian` · `toKorean` · `toSpanish` · `toPortuguese`

> **注意**：原始文档中日语翻译方向的枚举值拼写为 `toJapenese`（疑似 typo，正确英文应为 Japanese），请以实际 API 行为为准。

## 关键参数对比

### 公共必填参数

三个接口共享以下必填参数：

| 参数 | 类型 | 说明 |
|---|---|---|
| WorkspaceId | string | 百炼业务空间 ID，格式如 `llm-xxx` |
| SessionId | string | 对话会话 ID |

### 各接口差异参数

| 参数 | RunDocTranslation | RunDocSmartCard | RunBookSmartCard |
|---|---|---|---|
| DocId | 可选 | **必填** | **必填** |
| TransType | 可选（翻译方向） | — | — |
| RecommendContent | 可选（待翻译文本） | — | — |
| CleanCache | 可选（清除缓存） | — | — |
| Prompt | — | 可选（自定义提示词） | — |
| ModelName | 可选 | 可选 | — |

> **注意**：RunDocTranslation 的 `DocId` 为可选，意味着可以仅传入 `RecommendContent` 进行纯文本翻译而不关联已有文档；而两个 SmartCard 接口的 `DocId` 均为必填，必须基于已上传的文档生成卡片。

## 返回结构

三个接口的响应结构一致，均采用 `Header` + `Payload` 模式：

```json
{
  "RequestId": "...",
  "Header": {
    "ErrorCode": "success",
    "ErrorMessage": "success",
    "Event": "finished",
    "SessionId": "...",
    "TaskId": "...",
    "TraceId": "..."
  },
  "Payload": {
    "Output": { ... },
    "Usage": {
      "InputTokens": 100,
      "OutputTokens": 100,
      "TotalTokens": 200
    }
  }
}
```

**Output 字段差异：**

- **RunDocTranslation**：`Output.Content` 为翻译后的文本内容。
- **RunDocSmartCard / RunBookSmartCard**：`Output.Content` 为卡片标题，`Output.Tags` 为标签数组（string[]）。

详细返回参数定义参见 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) 和 [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md)。

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台获取业务空间 ID。
2. **准备文档**：对于 SmartCard 类接口，需先上传文档并获取 `DocId`。
3. **发起请求**：向对应路径发送 POST 请求，所有接口均为流式（stream）接口。
4. **在线调试**：可直接在 OpenAPI Explorer 中运行，免去签名计算：
   - [RunDocTranslation 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocTranslation)
   - [RunDocSmartCard 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocSmartCard)
   - [RunBookSmartCard 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunBookSmartCard)

## RAM 授权

三个接口的 RAM Action 分别为：

- `aimiaobi:RunDocTranslation`
- `aimiaobi:RunDocSmartCard`
- `aimiaobi:RunBookSmartCard`

访问级别均为 `get`，资源类型为全部资源（`*`），无条件关键字和关联操作依赖。

## 限制和注意事项

- **权限错误**：三个接口均可能返回 HTTP 403 `NoPermission`，通常由 `WorkspaceId` 赋值错误或 RAM 权限不足导致。
- **流式响应**：所有接口路径包含 `/stream/`，返回为流式事件。`Header.Event` 标识事件阶段（如 `task-started`、`finished`），客户端需按流式协议处理。
- **Token 计量**：响应中的 `Usage` 对象提供 `InputTokens`、`OutputTokens`、`TotalTokens`，可用于用量监控和成本核算。
- **缓存控制**：仅 RunDocTranslation 提供 `CleanCache` 参数，设为 `true` 可清除当前会话缓存以获取全新翻译结果。

## 来源文档

- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)



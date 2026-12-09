# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本页面汇总百炼平台 AiMiaoBi（2023-08-01）API 中「妙读-其他」目录下的三个接口：文档翻译、文档智能卡片和书籍智能卡片。这些接口均属于全妙解决方案产品体系，通过流式 POST 请求调用，支持对文档内容进行多语言翻译或自动生成带标签的卡片笔记。开发者可通过 OpenAPI Explorer 在线调试并生成 SDK 代码示例。

## 接口总览

根据 [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) 目录页，该分组包含以下三个接口：

| 接口名称 | 路径 | 功能说明 |
|---|---|---|
| RunDocTranslation | `POST /miaodu/stream/runDocTranslation` | 中英文及多语种互译 |
| RunDocSmartCard | `POST /miaodu/stream/runDocSmartCard` | 针对划选文字或指定 chat，自动打标并生成卡片笔记 |
| RunBookSmartCard | `POST /miaodu/stream/runBookSmartCard` | 基于书籍文档生成智能卡片 |

## 支持的模型

RunDocTranslation 和 RunDocSmartCard 均支持通过 `ModelName` 参数指定模型，可选值为：

- **quanmiao-max** — 全妙旗舰模型
- **quanmiao-plus** — 全妙增强模型

> **注意**：[RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) 的请求参数中未列出 `ModelName` 字段，不支持用户自定义模型选择，与另外两个接口存在差异。

## 关键参数

### 公共必填参数

所有接口均需传入以下参数：

| 参数 | 类型 | 说明 |
|---|---|---|
| `WorkspaceId` | string | 百炼业务空间唯一标识，格式如 `llm-xxx` |
| `SessionId` | string | 对话 ID，用于关联会话上下文 |

### RunDocTranslation 特有参数

详见 [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md)。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `DocId` | string | 否 | 文档 ID |
| `TransType` | string | 否 | 翻译目标语言，可选值：`toChinese`、`toEnglish`、`toJapenese`、`toRussian`、`toFrench`、`toGerman`、`toItalian`、`toKorean`、`toSpanish`、`toPortuguese` |
| `RecommendContent` | string | 否 | 要翻译的文本内容 |
| `CleanCache` | boolean | 否 | 是否清除当前缓存 |
| `ModelName` | string | 否 | 自定义模型名称 |

> **注意**：`TransType` 中日语的枚举值为 `toJapenese`（原文拼写），并非标准英文 `toJapanese`，调用时请以实际 API 定义为准。

### RunDocSmartCard 特有参数

详见 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md)。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `DocId` | string | 是 | 文档 ID |
| `Prompt` | string | 否 | 自定义提示词，可引导卡片生成方向 |
| `ModelName` | string | 否 | 自定义模型名称 |

### RunBookSmartCard 特有参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `DocId` | string | 是 | 文档 ID |

该接口参数最为精简，仅需 `WorkspaceId`、`SessionId` 和 `DocId` 三个必填字段。

## 返回结构

三个接口共享统一的响应结构：

```json
{
  "RequestId": "...",
  "Header": {
    "ErrorCode": "success",
    "ErrorMessage": "success",
    "Event": "finished",
    "EventInfo": "模型生成事件",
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
- **RunDocSmartCard / RunBookSmartCard**：`Output.Content` 为卡片标题，`Output.Tags` 为字符串数组，包含自动生成的标签。

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台获取业务空间 ID。
2. **构造请求**：向对应路径发送 `POST` 请求，传入必填参数及所需的可选参数。
3. **处理流式响应**：接口路径均以 `/miaodu/stream/` 开头，返回为流式事件。通过 `Header.Event` 判断事件阶段（如 `task-started`、`finished`）。
4. **在线调试**：可直接在 OpenAPI Explorer 中运行接口，免去签名计算，并自动生成 SDK 代码示例。

## RAM 授权

三个接口的 RAM Action 分别为：

- `aimiaobi:RunDocTranslation`
- `aimiaobi:RunDocSmartCard`
- `aimiaobi:RunBookSmartCard`

访问级别均为 `get`，资源类型为全部资源（`*`），无条件关键字和关联操作依赖。

## 限制和注意事项

- **权限错误**：三个接口均可能返回 HTTP 403 错误码 `NoPermission`，提示信息为"请检查 workspaceId 的赋值"。确保 RAM 策略已正确授权且 WorkspaceId 有效。
- **DocId 必填性差异**：RunDocTranslation 中 `DocId` 为可选（可通过 `RecommendContent` 直接传入待翻译文本），而 RunDocSmartCard 和 RunBookSmartCard 中 `DocId` 为必填。
- **流式接口**：所有接口均为流式（stream）调用，客户端需支持流式响应解析。
- **Token 计量**：响应中的 `Usage` 对象提供输入/输出/总计 Token 数，可用于用量监控和成本核算。

## 来源文档

- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)
- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)



# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本页汇总百炼平台 AiMiaoBi（API 版本 `2023-08-01`）中「妙读-其他」目录下的三个接口：文档翻译、文档智能卡片和书籍智能卡片。这些接口均属于全妙解决方案产品的妙读能力，通过流式 POST 请求调用，适用于文档阅读场景中的翻译与笔记生成需求。接口清单见 [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md)。

## 接口概览

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunDocTranslation | 多语言文档翻译（中英文互译为主） | `POST /miaodu/stream/runDocTranslation` |
| RunDocSmartCard | 针对划选文字或指定 chat 自动打标，生成卡片笔记 | `POST /miaodu/stream/runDocSmartCard` |
| RunBookSmartCard | 生成书籍智能卡片 | `POST /miaodu/stream/runBookSmartCard` |

三个接口均为流式（stream）接口，响应中包含事件类型（如 `task-started`、`finished`）、任务 ID 和 Token 用量统计。

## 支持的模型

RunDocTranslation 和 RunDocSmartCard 支持通过 `ModelName` 参数自定义模型，可选值：

- `quanmiao-max`
- `quanmiao-plus`

RunBookSmartCard 未提供 `ModelName` 参数，使用系统默认模型。

> **注意**：[RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 的接口描述为"中英文互译接口"，但 `TransType` 参数实际支持日语、俄语、法语、德语、意大利语、韩语、西班牙语、葡萄牙语等更多目标语言。以参数枚举值为准。

## 关键参数

### 公共必填参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 百炼业务空间唯一标识（如 `llm-xxx`），需先获取业务空间 ID |
| SessionId | string | 对话 ID |

`DocId`（文档 ID）在 RunDocSmartCard 和 RunBookSmartCard 中为**必填**，在 RunDocTranslation 中为**可选**。

### RunDocTranslation 特有参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| TransType | string | 否 | 翻译目标语言：`toChinese`、`toEnglish`、`toJapenese`、`toRussian`、`toFrench`、`toGerman`、`toItalian`、`toKorean`、`toSpanish`、`toPortuguese` |
| RecommendContent | string | 否 | 要翻译的内容（直接传文本时使用） |
| CleanCache | boolean | 否 | 是否清除当前缓存 |
| ModelName | string | 否 | 自定义模型名称 |

> **注意**：`TransType` 中日语的枚举值原文拼写为 `toJapenese`（疑似官方拼写错误，正确英文应为 Japanese）。调用时请以文档给出的字面值 `toJapenese` 为准，避免自行"纠正"导致参数无效。

### RunDocSmartCard 特有参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Prompt | string | 否 | 自定义提示词 |
| ModelName | string | 否 | 自定义模型名称 |

详细参数定义参见 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md)。

## 返回结构

三个接口的响应结构基本一致，分为 `Header`、`Payload`、`RequestId` 三部分：

- **Header**：`ErrorCode`、`ErrorMessage`、`Event`（事件类型）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`
- **Payload.Output**：
  - RunDocTranslation：`Content`（翻译内容）
  - RunDocSmartCard / RunBookSmartCard：`Content`（卡片标题）+ `Tags`（标签数组）
- **Payload.Usage**：`InputTokens`、`OutputTokens`、`TotalTokens`

智能卡片接口返回示例（JSON）：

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
    "Usage": {
      "InputTokens": 1,
      "OutputTokens": 100,
      "TotalTokens": 101
    }
  }
}
```

书籍智能卡片的完整字段说明见 [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md)。

## 使用方式

1. **调试**：可在 OpenAPI Explorer 中直接运行接口，免去签名计算，并自动生成 SDK 代码示例：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocTranslation`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocSmartCard`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunBookSmartCard`
2. **授权**：需在 RAM 权限策略的 `Action` 元素中授予对应权限点：
   - `aimiaobi:RunDocTranslation`
   - `aimiaobi:RunDocSmartCard`
   - `aimiaobi:RunBookSmartCard`

   三者访问级别均为 `get`，资源类型为全部资源（`*`），无条件关键字和关联操作。
3. **调用流程**：先获取 WorkspaceId，准备好 DocId（智能卡片必需）和 SessionId，再发起流式 POST 请求，按事件流解析 Header 与 Payload。

## 限制和注意事项

- **权限错误**：三个接口共同的已知错误码为 HTTP 403 / `NoPermission`（"You are not authorized to perform this action."），通常由 `WorkspaceId` 赋值错误或 RAM 授权缺失导致，请优先检查 WorkspaceId。更多错误码见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **流式响应**：请求路径均位于 `/miaodu/stream/` 下，客户端需按流式方式处理响应事件，而非等待单次完整返回。
- **参数差异**：不要将 RunDocTranslation 的参数习惯套用到智能卡片接口——后者 `DocId` 必填，且 RunBookSmartCard 不支持 `Prompt` 和 `ModelName`。
- **Token 计费**：每次调用的 `Usage` 字段返回输入/输出/总 Token 数，可用于用量监控。

## 来源文档

- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)



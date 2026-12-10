# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本页汇总百炼「妙读」产品线中 **其他类** 的 AiMiaoBi 2023-08-01 版 API，包括文档翻译（RunDocTranslation）、文档智能卡片（RunDocSmartCard）和书籍智能卡片（RunBookSmartCard）。三个接口均为 `POST /miaodu/stream/*` 形式的流式接口，共享 `WorkspaceId` + `SessionId` 的会话上下文模型和统一的 `Header` / `Payload` 响应结构。接口清单见 [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md)。

## 接口一览

| 接口 | 路径 | 用途 | RAM Action |
| --- | --- | --- | --- |
| RunDocTranslation | `POST /miaodu/stream/runDocTranslation` | 文本/文档内容翻译 | `aimiaobi:RunDocTranslation` |
| RunDocSmartCard | `POST /miaodu/stream/runDocSmartCard` | 对划选文字或指定 chat 自动打标并生成卡片笔记 | `aimiaobi:RunDocSmartCard` |
| RunBookSmartCard | `POST /miaodu/stream/runBookSmartCard` | 生成书籍智能卡片 | `aimiaobi:RunBookSmartCard` |

三者授权资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 支持的模型

- `ModelName`（可选）：用户自定义模型名称，取值示例 `quanmiao-max`、`quanmiao-plus`。
- 仅 **RunDocTranslation** 与 **RunDocSmartCard** 暴露该参数；[RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) 的请求参数中没有 `ModelName` 和 `Prompt`，模型由服务端决定。

## 关键参数

### 公共参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识，形如 `llm-xxx` |
| SessionId | string | 是 | 对话 ID，用于关联同一会话上下文 |
| DocId | string | 见下 | 文档 ID |

> **注意**：`DocId` 的必填性不一致——[RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 中为「否」（可直接翻译 `RecommendContent` 传入的文本），而 RunDocSmartCard 与 RunBookSmartCard 中为「是」。

### RunDocTranslation 专有参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| TransType | string | 否 | 目标语言：`toChinese`、`toEnglish`、`toJapenese`、`toRussian`、`toFrench`、`toGerman`、`toItalian`、`toKorean`、`toSpanish`、`toPortuguese` |
| RecommendContent | string | 否 | 要翻译的内容（直接传文本，不依赖 DocId） |
| CleanCache | boolean | 否 | 是否清除当前缓存，重试或强制重新生成时置 `true` |
| ModelName | string | 否 | `quanmiao-max` / `quanmiao-plus` |

> **注意**：文档正文将 RunDocTranslation 描述为「中英文互译接口」，但 `TransType` 枚举实际覆盖日、俄、法、德、意、韩、西、葡等 10 种目标语言，描述已过时，以参数枚举为准。另注意日语枚举值原文拼写为 `toJapenese`（非 `toJapanese`），调用时须按原文拼写传值。

### RunDocSmartCard 专有参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Prompt | string | 否 | 自定义提示词，影响卡片标题与标签生成 |
| ModelName | string | 否 | `quanmiao-max` / `quanmiao-plus` |

详见 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md)。

## 响应结构

三个接口返回结构一致，均为 `RequestId` + `Header` + `Payload`：

- `Header`：`ErrorCode`、`ErrorMessage`（成功时为 `success`）、`Event`（事件类型）、`EventInfo`、`SessionId`、`TaskId`、`TraceId`（全链路排查用）。
- `Payload.Output`：
  - RunDocTranslation：`Content`（翻译结果文本）。
  - RunDocSmartCard / RunBookSmartCard：`Content`（卡片标题）+ `Tags`（字符串数组，卡片标签）。
- `Payload.Usage`：`InputTokens`、`OutputTokens`、`TotalTokens`，用于计费与用量统计。

智能卡片返回示例：

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Header": {
    "ErrorCode": "success",
    "ErrorMessage": "success",
    "Event": "finished",
    "SessionId": "07181f55-2311-48af-8048-132a77dee020",
    "TaskId": "8d55b429d7c6d321fcff54823e8d317b",
    "TraceId": "0abb781c17337107444473701ed7c3"
  },
  "Payload": {
    "Output": { "Content": "标题内容", "Tags": ["标签内容"] },
    "Usage": { "InputTokens": 1, "OutputTokens": 100, "TotalTokens": 101 }
  }
}
```

> **注意**：`Event` 示例值在不同文档中不一致（RunDocTranslation 为 `task-started`，两个卡片接口为 `finished`）。由于路径为 `/miaodu/stream/*` 流式接口，客户端应按事件流处理，依据 `Event` 判断任务开始/结束，不要假设单次响应即为最终结果。

## 使用方式

1. 获取业务空间 ID（WorkspaceId），并确保 RAM 用户/角色具备对应 `aimiaobi:Run*` 权限。
2. 准备 `SessionId`（对话 ID）；卡片类接口还需先有 `DocId`（文档已入库）。
3. 可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例，免去手工签名：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocTranslation`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocSmartCard`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunBookSmartCard`
4. 生产调用建议使用官方 SDK，按流式方式读取 `Header.Event` 与 `Payload.Output.Content` 增量。

## 限制与注意事项

- **权限错误**：三个接口均可能返回 HTTP 403 / `NoPermission`（`You are not authorized to perform this action.`），排查方向为 `WorkspaceId` 赋值是否正确、RAM 策略是否授予对应 Action。更多错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **不支持资源级授权**：权限策略中资源需写 `*`，无法按文档或会话粒度收敛权限。
- **缓存行为**：仅 RunDocTranslation 提供 `CleanCache`；卡片接口无缓存控制参数，重复调用可能命中服务端缓存。
- **提示词能力差异**：只有 RunDocSmartCard 支持 `Prompt` 自定义；RunBookSmartCard 无任何生成控制参数，输出不可通过参数干预。
- **Token 计量**：`Usage.TotalTokens` 为本次调用总量，流式场景下需以最终事件的用量为准，避免重复累加。

## 来源文档

- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)



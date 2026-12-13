# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本页汇总百炼「妙读」产品下 **其他类** API（AiMiaoBi 2023-08-01 版本）的接口清单与调用要点，包括文档翻译、文档智能卡片、书籍智能卡片三个接口。三者均为 `POST /miaodu/stream/...` 形式的流式接口，共享 `WorkspaceId` / `SessionId` / `DocId` 上下文参数与统一的 `Header` + `Payload` 响应结构。目录索引见 [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md)。

## 接口一览

| 接口 | 路径 | 功能 | 关键输出 |
| --- | --- | --- | --- |
| RunDocTranslation | `POST /miaodu/stream/runDocTranslation` | 对文档内容或指定文本做翻译 | `Payload.Output.Content`（译文） |
| RunDocSmartCard | `POST /miaodu/stream/runDocSmartCard` | 针对划选文字或指定 chat 自动打标，生成卡片笔记 | `Content`（卡片标题）+ `Tags`（标签数组） |
| RunBookSmartCard | `POST /miaodu/stream/runBookSmartCard` | 生成书籍智能卡片 | `Content`（卡片标题）+ `Tags`（标签数组） |

## 支持的模型

- `RunDocTranslation` 与 `RunDocSmartCard` 支持通过 `ModelName` 指定模型，文档给出的取值为 `quanmiao-max`、`quanmiao-plus`（参数为可选，不传时由服务端选择默认模型）。
- `RunBookSmartCard` 的请求参数中**未提供** `ModelName`，也不支持自定义提示词，详见 [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md)。

## 关键参数

### 公共参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是（三个接口均必填） | 百炼业务空间 ID，形如 `llm-xxx` |
| SessionId | string | 是（三个接口均必填） | 对话/会话 ID，用于串联同一会话上下文 |
| DocId | string | 翻译接口可选；两个卡片接口必填 | 文档 ID |

### RunDocTranslation 专有参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| TransType | string | 否 | 目标语言：`toChinese`、`toEnglish`、`toJapenese`、`toRussian`、`toFrench`、`toGerman`、`toItalian`、`toKorean`、`toSpanish`、`toPortuguese` |
| RecommendContent | string | 否 | 直接传入待翻译文本（与 `DocId` 配合使用，用于翻译划选内容） |
| CleanCache | boolean | 否 | 是否清除当前缓存，如 `true` |
| ModelName | string | 否 | `quanmiao-max` / `quanmiao-plus` |

> **注意**：[RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 的接口简介写的是「中英文互译接口」，但 `TransType` 枚举实际覆盖日、俄、法、德、意、韩、西、葡等 10 种目标语言，简介描述已滞后于参数定义，请以 `TransType` 枚举为准。另注意日语枚举原文拼写为 `toJapenese`（非 `toJapanese`），传参时须按原文拼写。

### RunDocSmartCard 专有参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Prompt | string | 否 | 自定义提示词，影响卡片标题与标签生成 |
| ModelName | string | 否 | `quanmiao-max` / `quanmiao-plus` |

完整参数与返回示例见 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md)。

## 响应结构

三个接口的响应结构一致：

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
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

- `Header.Event`：事件类型，示例中出现 `task-started`（翻译接口）与 `finished`（卡片接口），流式消费时据此判断任务开始与结束。
- `Header.ErrorCode` / `ErrorMessage`：成功时为 `success`；业务错误优先看这两个字段，而非仅看 HTTP 状态码。
- `Header.TraceId`：全链路 ID，排查问题时提供给支持人员。
- `Payload.Output.Content`：翻译接口为译文；卡片接口为卡片标题。`Tags` 仅卡片接口返回。
- `Payload.Usage`：`InputTokens` / `OutputTokens` / `TotalTokens`，用于计费与用量统计。

> **注意**：`RunDocTranslation` 的返回参数表未列出 `Tags`，且其示例中 `RequestId` 位于 JSON 末尾、`Header.Event` 为 `task-started`；两个卡片接口示例中 `Event` 为 `finished`。这些差异来自单次流式事件片段，不代表接口只返回一种事件，客户端应按流式逐事件解析。

## 使用方式

1. **获取 WorkspaceId**：从百炼控制台业务空间获取，形如 `llm-2setzb9x4ewsd`。
2. **准备 DocId / SessionId**：卡片类接口必须传入已存在的 `DocId`；`SessionId` 用于关联同一轮对话，建议由客户端生成 UUID 并在会话内复用。
3. **调试**：可在 OpenAPI Explorer 中直接运行，免去签名计算，并自动生成 SDK 示例：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocTranslation`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocSmartCard`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunBookSmartCard`
4. **RAM 授权**：在权限策略 `Action` 中分别配置 `aimiaobi:RunDocTranslation`、`aimiaobi:RunDocSmartCard`、`aimiaobi:RunBookSmartCard`；三者均为「全部资源」，不支持资源级授权，无关联操作。

## 限制与注意事项

- **权限错误**：三个接口均定义了 `403 / NoPermission / You are not authorized to perform this action.`，文档提示优先检查 `WorkspaceId` 的赋值是否正确（业务空间与 AK 归属是否匹配）。更多错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **流式接口**：路径统一位于 `/miaodu/stream/` 下，需按流式方式读取事件；文档中的 JSON 示例为单个事件片段，不能当作一次性完整响应处理。
- **缓存行为**：仅 `RunDocTranslation` 提供 `CleanCache`。重复翻译同一内容时若命中缓存，可能不产生新的模型生成，调试阶段建议置 `true`。
- **能力差异**：书籍卡片接口不支持 `Prompt` 与 `ModelName`，需要自定义提示词或指定模型时改用文档卡片接口。

> **注意**：三篇接口文档的授权表中「访问级别」列均填写为 `get`，与同页说明的取值范围（Write / Read / List）不一致，疑为文档生成遗留值。编写 RAM 策略时只需使用 `Action` 名称，不必依赖该列。

## 来源文档

- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)



# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本页汇总百炼「妙读」产品下 **其他类** API（AiMiaoBi 2023-08-01 版本），包含文档翻译、文档智能卡片、书籍智能卡片三个接口。三个接口均为 `POST /miaodu/stream/*` 形式的流式接口，共享 `WorkspaceId` + `SessionId` 的会话上下文模型，返回结构统一为 `Header` / `Payload` / `RequestId`。接口清单见 [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md)。

## 接口一览

| 接口 | 请求路径 | 功能 | 输出主体 |
| --- | --- | --- | --- |
| RunDocTranslation | `POST /miaodu/stream/runDocTranslation` | 文档/文本多语种翻译 | `Payload.Output.Content`（译文） |
| RunDocSmartCard | `POST /miaodu/stream/runDocSmartCard` | 对划选文字或指定 chat 自动打标，生成卡片笔记 | `Content`（卡片标题）+ `Tags`（标签数组） |
| RunBookSmartCard | `POST /miaodu/stream/runBookSmartCard` | 生成书籍智能卡片 | `Content`（卡片标题）+ `Tags`（标签数组） |

## 支持的模型

`RunDocTranslation` 与 `RunDocSmartCard` 支持通过 `ModelName` 指定模型，文档给出的取值为：

- `quanmiao-max`
- `quanmiao-plus`

`RunBookSmartCard` 未开放 `ModelName` 参数，模型由服务端决定。

> **注意**：[RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 的接口简介写的是「中英文互译接口」，但 `TransType` 枚举实际覆盖日、俄、法、德、意、韩、西、葡等语种。以参数枚举为准，简介描述已过时。

## 关键参数

### 公共参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间 ID，形如 `llm-xxx` |
| SessionId | string | 是 | 对话 ID，用于串联同一会话的上下文 |
| DocId | string | 视接口而定 | 文档 ID；两个卡片接口必填，翻译接口选填 |

### RunDocTranslation 专有参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| TransType | string | 否 | 目标语种：`toChinese`、`toEnglish`、`toJapenese`、`toRussian`、`toFrench`、`toGerman`、`toItalian`、`toKorean`、`toSpanish`、`toPortuguese` |
| RecommendContent | string | 否 | 待翻译的文本内容（与 `DocId` 二选一或配合使用） |
| CleanCache | boolean | 否 | 是否清除当前缓存，`true` 表示强制重新生成 |
| ModelName | string | 否 | `quanmiao-max` / `quanmiao-plus` |

> **注意**：日语枚举值原文拼写为 `toJapenese`（非 `toJapanese`）。调用时请按文档原样传值，不要自行"纠正"拼写，否则可能被判定为非法取值。

### RunDocSmartCard 专有参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| Prompt | string | 否 | 自定义提示词，用于干预打标与标题生成 |
| ModelName | string | 否 | `quanmiao-max` / `quanmiao-plus` |

`RunBookSmartCard` 仅有 `WorkspaceId`、`DocId`、`SessionId` 三个必填参数，无可选参数，详见 [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md)。

## 返回结构

三个接口返回体同构：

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

- `Header.Event`：事件类型，用于流式消费时判断阶段（如 `task-started`、`finished`）。
- `Header.ErrorCode` / `ErrorMessage`：业务级错误信息，成功时为 `success`，需与 HTTP 状态码分别判断。
- `Payload.Output.Content`：翻译接口为译文；卡片接口为卡片标题。
- `Payload.Output.Tags`：仅卡片类接口返回，字符串数组。
- `Payload.Usage`：Token 用量，可用于计费核对。

> **注意**：`RunDocTranslation` 的返回示例中 `Event` 为 `task-started`，而两个卡片接口示例为 `finished`。这只是示例截取的流式片段不同，不代表翻译接口不返回结束事件；客户端应循环读取直到收到结束事件，不要以示例中的单一事件值作为终止条件。

## 使用方式

1. **获取 WorkspaceId**：从百炼控制台获取业务空间 ID，作为所有请求的必填项。
2. **准备 DocId**：卡片类接口必须先有已入库的文档/书籍 ID；翻译接口可直接传 `RecommendContent` 翻译裸文本。
3. **调试**：在 OpenAPI Explorer 中直接运行，免签名计算，并可自动生成 SDK 示例代码：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocTranslation`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocSmartCard`
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunBookSmartCard`
4. **授权**：在 RAM 策略的 `Action` 中授予对应权限点，资源类型为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作：
   - `aimiaobi:RunDocTranslation`
   - `aimiaobi:RunDocSmartCard`
   - `aimiaobi:RunBookSmartCard`

## 限制与注意事项

- **流式接口**：路径均含 `/stream/`，需按流式方式消费响应，不能按普通一次性 JSON 响应处理。
- **权限错误**：三个接口共同的错误码为 HTTP `403` / `NoPermission`（`You are not authorized to perform this action.`），排查方向是 `WorkspaceId` 取值是否正确、RAM 是否已授权。完整错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **缓存**：仅翻译接口提供 `CleanCache`。调试译文效果时若发现结果不变，可置 `true` 强制重算。
- **提示词定制**：仅 `RunDocSmartCard` 支持 `Prompt`；书籍卡片不可定制，输出风格固定。

> **注意**：三个接口的授权表中「访问级别」均标为 `get`，但请求语法为 `POST` 且会消耗 Token 产生计费。编写 RAM 策略或做审计分类时，不要依据 `get` 就按只读操作处理，以实际请求方法与计费行为为准。

> **注意**：`DocId` 在 `RunDocTranslation` 中标为「否」，在 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) 与书籍卡片中标为「是」。跨接口复用同一套请求参数构造逻辑时，需按接口区分必填校验，避免卡片接口漏传 `DocId`。

## 来源文档

- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)



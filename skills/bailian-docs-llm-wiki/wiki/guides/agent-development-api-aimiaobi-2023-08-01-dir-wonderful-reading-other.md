# agent development api aimiaobi 2023 08 01 dir wonderful reading other

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 API 中「妙读-其他」目录下的三个接口：文档翻译、文档智能卡片、书籍智能卡片。三者均为 `POST /miaodu/stream/*` 形式的流式接口，共享同一套响应结构（`Header` + `Payload.Output` + `Payload.Usage`），适用于在百炼业务空间内对已上传文档做二次加工。完整接口清单见 [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md)。

## 接口一览

| 接口 | 路径 | 用途 | RAM Action |
| --- | --- | --- | --- |
| RunDocTranslation | `POST /miaodu/stream/runDocTranslation` | 多语种互译（以中英为主） | `aimiaobi:RunDocTranslation` |
| RunDocSmartCard | `POST /miaodu/stream/runDocSmartCard` | 针对划选文字或指定 chat 自动打标，生成卡片笔记 | `aimiaobi:RunDocSmartCard` |
| RunBookSmartCard | `POST /miaodu/stream/runBookSmartCard` | 书籍维度的智能卡片生成 | `aimiaobi:RunBookSmartCard` |

三个接口的访问级别均为 `get`，资源类型为「全部资源」（不支持资源级授权），无条件关键字与关联操作。

## 支持的模型

`ModelName` 为可选参数，用于指定自定义模型，文档给出的取值为：

- `quanmiao-max`
- `quanmiao-plus`

> **注意**：仅 [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) 与 [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) 声明了 `ModelName`；[RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) 的请求参数表中没有该字段，也没有 `Prompt`。不要假设三个接口参数完全对齐。

## 关键参数

### 公共必填参数

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| WorkspaceId | string | 百炼业务空间唯一标识，形如 `llm-xxx` |
| SessionId | string | 对话 ID，三个接口均必填 |

### RunDocTranslation

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| DocId | string | 否 | 文档 ID |
| TransType | string | 否 | 目标语言：`toChinese`、`toEnglish`、`toJapenese`、`toRussian`、`toFrench`、`toGerman`、`toItalian`、`toKorean`、`toSpanish`、`toPortuguese` |
| RecommendContent | string | 否 | 直接传入待翻译文本 |
| CleanCache | boolean | 否 | 是否清除当前缓存 |
| ModelName | string | 否 | 自定义模型名称 |

两种输入方式：传 `DocId` 翻译整篇文档，或传 `RecommendContent` 翻译指定片段。

> **注意**：原文枚举值写作 `toJapenese`（疑似拼写错误，正确英文应为 Japanese）。集成时请以服务端实际接受的枚举为准，建议先通过 OpenAPI Explorer 验证，不要自行"纠正"为 `toJapanese`。

### RunDocSmartCard

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| DocId | string | 是 | 文档 ID |
| Prompt | string | 否 | 自定义提示词 |
| ModelName | string | 否 | 自定义模型名称 |

### RunBookSmartCard

仅需 `WorkspaceId`、`DocId`、`SessionId` 三个必填参数，无可选参数。

## 返回结构

统一为三段式：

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
    "Output": { "Content": "标题内容", "Tags": ["标签内容"] },
    "Usage": { "InputTokens": 1, "OutputTokens": 100, "TotalTokens": 101 }
  }
}
```

- `Header.Event`：事件类型，用于流式分帧处理。智能卡片示例为 `finished`，翻译示例为 `task-started`。
- `Payload.Output.Content`：智能卡片场景为卡片标题；翻译场景为译文。
- `Payload.Output.Tags`：字符串数组，**仅两个 SmartCard 接口返回**，翻译接口无此字段。
- `Payload.Usage`：`InputTokens` / `OutputTokens` / `TotalTokens`，用于计费与用量统计。

> **注意**：`RequestId` 的位置在不同文档中不一致——两个 SmartCard 接口将其列在响应顶层首位，而 RunDocTranslation 的参数表把它排在最后。示例 JSON 中三者均在顶层，解析时按顶层字段读取即可。此外 RunDocTranslation 的返回参数表未列出 `RequestId` 之外的顶层约束差异，字段顺序不应作为解析依据。

## 使用方式

1. 获取业务空间 ID（Workspace ID），并确保调用者具备对应 RAM Action 权限。
2. 准备 `DocId` 与 `SessionId`（会话需已存在）。
3. 通过 OpenAPI Explorer 调试并生成 SDK 代码，免去手工签名：
   - [RunDocTranslation 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocTranslation)
   - [RunDocSmartCard 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunDocSmartCard)
   - [RunBookSmartCard 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/RunBookSmartCard)
4. 按流式响应逐帧消费，依据 `Header.Event` 判断任务开始/结束，累积 `Payload.Output.Content`。

## 限制与注意事项

- **权限**：三个接口共用同一类错误——HTTP `403` / `NoPermission`（`You are not authorized to perform this action.`），排查方向为 `WorkspaceId` 赋值是否正确。更多错误码见[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **授权粒度**：不支持资源级授权，RAM 策略中资源需写 `*`，无法按单个文档或空间做细粒度隔离。
- **流式语义**：路径含 `/stream/`，客户端需支持增量读取；不要按单次同步 JSON 响应实现。
- **缓存**：仅翻译接口提供 `CleanCache`。重复翻译同一内容时若结果未更新，可置为 `true` 强制刷新。
- **卡片输出形态**：SmartCard 返回的是标题 + 标签，而非完整正文笔记，前端渲染需自行组合。
- **文档覆盖度**：原始文档未给出 QPS/并发上限、文档大小上限、超时时间与会话生命周期说明，生产接入前需另行确认。

## 来源文档

- [妙读-其他](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ot-d7e0b4044ca76ee3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-other)
- [RunDocSmartCard - 文档智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-rundocsmartcard-0237f0e317daae40.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsmartcard)
- [RunBookSmartCard - 书籍智能卡片](../../raw/_short/api-aimiaobi-2023-08-01-runbooksmartcard-35cbe00c12792058.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbooksmartcard)
- [RunDocTranslation - 文档翻译](../../raw/_short/api-aimiaobi-2023-08-01-rundoctranslation-31e4461fd87a5ffb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundoctranslation)



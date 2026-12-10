# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本页汇总百炼「全妙轻应用」系列中 **QuanMiaoLightApp 2024-08-01** 版本下「影视互娱剧本创作」目录的 4 个 API：剧本策划、交互式创作、剧本续写、剧本整理。这些接口均为 `POST /{workspaceId}/quanmiao/lightapp/<action>` 形式的流式生成接口，面向剧本创作场景的应用集成，返回统一的 `header` + `payload.output` + `payload.usage` 结构。

## 接口一览与适用场景

| 接口 | 用途 | 必填业务参数 | 详细文档 |
| --- | --- | --- | --- |
| RunScriptPlanning | 由简短故事说明生成剧本梗概与分镜描述，快速搭框架 | `scriptSummary` | [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) |
| RunScriptChat | 长剧本的交互式创作，按自然语言指令逐步推进（如"创建角色：林晓晓"） | `prompt` | [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) |
| RunScriptContinue | 基于用户提供的上文续写下文 | `userProvidedContent` | [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) |
| RunScriptRefine | 对剧本对话内容做结构化整理（梗概、大纲、分幕正文） | 仅 `workspaceId` | [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) |

目录索引见 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md)。

> **注意**：原始文档未列出各接口所使用的底层模型名称，也未提供模型选择参数。如需确认模型与计费口径，请以控制台/产品文档为准，不要假设可自定义模型。

## 关键参数

### 公共参数

- `workspaceId`（string，必填，路径参数）：百炼业务空间唯一标识，形如 `llm-zna577pdximvztk5`。取值错误会直接返回 403 `NoPermission`。
- `taskId`（string，可选，仅 RunScriptChat / RunScriptRefine 列出）：任务唯一标识。不填由系统自动生成；**后续请求传入相同 `taskId` 即视为同一组对话**，用于关联上下文。多轮创作建议由客户端生成并固定一个 UUID。

### RunScriptPlanning 专有参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `scriptName` | string | 否 | 剧本名称，如"都市战神" |
| `scriptTypeKeyword` | string | 否 | 类型关键词，如"现代，都市，爱情，玄幻" |
| `scriptSummary` | string | 是 | 剧本梗概（简短故事说明） |
| `scriptShotCount` | integer | 否 | 分镜数量，取值范围 **1~10** |
| `dialogueInScene` | boolean | 否 | 是否生成分镜对白，默认 `false` |
| `plotConflict` | boolean | 否 | 是否加入剧情冲突/反转情节 |
| `additionalNote` | string | 否 | 自然语言补充调整要求 |

### RunScriptContinue 专有参数

- `userProvidedContent`（string，必填）：待续写的上文原文，可包含场面描述与对白。
- `scriptTypeKeyword`（string，可选）、`scriptSummary`（string，**可选**）：用于约束续写风格与故事背景。

> **注意**：`scriptSummary` 在 RunScriptPlanning 中为必填，在 RunScriptContinue 中为可选，二者语义相同但约束不同，封装统一 SDK 时不要复用同一份校验规则。

### RunScriptChat 专有参数

- `prompt`（string，必填）：自然语言剧本指令。上下文靠 `taskId` 串联，接口本身不接收历史消息数组。

## 使用方式

### 请求

```http
POST /{workspaceId}/quanmiao/lightapp/runScriptPlanning HTTP/1.1
```

其余 action 路径分别为 `runScriptChat`、`runScriptContinue`、`runScriptRefine`。可在 OpenAPI Explorer（`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/<Action>`）直接调试并生成 SDK 示例代码，免去手工签名。

### RAM 授权

每个接口对应独立权限点，资源类型为「全部资源」，不支持资源级授权，无关联操作：

- `quanmiaolightapp:RunScriptPlanning`
- `quanmiaolightapp:RunScriptChat`
- `quanmiaolightapp:RunScriptContinue`
- `quanmiaolightapp:RunScriptRefine`

### 典型编排

1. `RunScriptPlanning` 产出梗概 + 分镜框架；
2. `RunScriptChat` 固定同一 `taskId`，逐步细化角色、场次、对白；
3. `RunScriptContinue` 对某一段落做局部续写；
4. `RunScriptRefine` 将该 `taskId` 下的对话内容整理为 `summary` / `outline` / `content`（分幕）。

### 返回结构

流式返回，每帧包含：

- `end`（boolean）：`true` 表示输出结束，可作为流终止判据。
- `header`：`event`（如 `result-generated`）、`eventInfo`、`requestId`、`sessionId`、`taskId`、`traceId`，以及异常时的 `errorCode` / `errorMessage`。
- `payload.output.text`：文本输出（Planning / Chat / Continue 仅有此字段）。
- `payload.usage`：`inputTokens`、`outputTokens`、`totalTokens`。

RunScriptRefine 的 `payload.output` 额外包含 `role`（角色身份）、`summary`（梗概）、`outline`（大纲）、`content`（分幕正文数组）、`scene`（**保留字段，暂无赋值**）。

```json
{
  "end": true,
  "header": { "event": "result-generated", "requestId": "...", "taskId": "..." },
  "payload": {
    "output": { "text": "这是测试输出" },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

## 限制与注意事项

- **分镜数量上限**：`scriptShotCount` 仅支持 1~10，超出范围的行为文档未定义，客户端应自行校验。
- **上下文机制有限**：只有 Chat / Refine 显式支持 `taskId` 关联上下文；Planning / Continue 未列出该参数，应视为单次无状态调用。
- **错误处理**：已知错误码为 HTTP 403 `NoPermission`（`Please check the assignment of the workspaceId`）。更多错误码见 [错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。建议同时记录 `requestId` 与 `traceId` 便于排障。
- **流式解析**：需按帧解析并以 `end=true` 结束；`header.errorCode` 非空时应中断并上报，不要继续拼接 `text`。

> **注意**：4 篇接口文档的「正常返回示例」中均带有 `errorCode: 403` 与 `errorMessage: "Pop sign mismatch..."`，这是文档示例的模板残留，并非正常响应内容。实际实现应以 `errorCode` 是否为空判断成败。

> **注意**：RunScriptRefine 的请求参数表只列出了 `workspaceId` 与 `taskId`，未给出待整理剧本内容的入参，推测其依赖同一 `taskId` 下的历史对话；集成前请通过 OpenAPI Explorer 实测确认，勿直接按表格实现。

> **注意**：RunScriptRefine 的 `content` 字段在参数表中描述为 `array<object>` 且元素为字符串，而示例 JSON 中为 `[{"key": {"第一幕": "..."}}]`，两处结构不一致；`sessionId` 在不同文档中也分别呈现 UUID 与 `147648697127_914847410985_1730600302167` 两种格式。解析时请做宽松兼容处理，不要强校验格式。

## 来源文档

- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)



# agent development api quanmiaolightapp 2024 08 01 dir media ret dcd87af419f202e6

本页整理百炼「妙笔轻应用系列」中 **传媒/零售文章风格与格式学习** 目录下的 API 能力，对应 API 版本 `QuanMiaoLightApp 2024-08-01`。该目录当前仅包含一个接口 `RunStyleWriting`：输入若干范文样本，模型先归纳文体特征，再按该特征围绕指定主题创作新文章。内容以原始文档 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 与 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) 为准。

## 功能概述

- **风格学习**：从 `learningSamples` 给出的文章集合中提炼标题形式、开篇方式、论证结构、价值观导向等文体特征。
- **风格化创作**：依据学到的特征（或调用方直接指定的 `styleFeature`）围绕 `writingTheme` 生成文章。
- **素材增强**：可传入 `referenceMaterials` 作为内容素材，也可开启 `useSearch` 让服务自动检索互联网补充素材。
- **分阶段调用**：通过 `processStage` 只做特征分析、只做创作，或一次完成两者。

目录页本身不含参数说明，仅作为接口索引，详见 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md)。

## 接口与授权

| 项目 | 值 |
| --- | --- |
| 请求语法 | `POST /{workspaceId}/quanmiao/lightapp/runStyleWriting` |
| 路径参数 | `workspaceId`（string，必填），业务空间 ID，如 `llm-2setzb9xb8mx` |
| RAM Action | `quanmiaolightapp:RunStyleWriting` |
| 资源类型 | 全部资源（`*`），不支持资源级授权 |
| 条件关键字 / 关联操作 | 无 |

可在 OpenAPI Explorer 中直接调试该接口，免去自行计算签名，并可自动生成 SDK 示例代码。

## 关键请求参数

以下参数整理自 [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md)，文档中均标注为「非必填」。

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| `learningSamples` | array&lt;string&gt; | 作为学习样本的文章集合，每个元素为一篇完整文章文本 |
| `writingTheme` | string | 写作主题，可自定义调整以影响生成效果，如「帮我写一篇关于妙笔产品的文案」 |
| `styleFeature` | string | 文体特征标识符/描述文本；指定后接口按该特征写作，可跳过从样本归纳的过程 |
| `referenceMaterials` | array&lt;string&gt; | 供大模型生成时使用的内容素材集合 |
| `processStage` | string | 处理阶段：`full`（分析+创作）、`analysisStage`（仅特点分析）、`creationStage`（仅创作） |
| `useSearch` | boolean | 是否自动检索互联网补充素材 |

### 参数组合建议

- **一次成文**：`learningSamples` + `writingTheme`，`processStage=full`。
- **先审风格再创作**：先 `processStage=analysisStage` 拿到特征文本，人工修订后作为 `styleFeature` 传入，再以 `processStage=creationStage` 生成，风格更可控。
- **已有风格规范**：直接提供 `styleFeature` + `writingTheme`，无需 `learningSamples`。
- **事实性内容**：配合 `referenceMaterials`，必要时开启 `useSearch`。

## 返回结构

响应为流式事件结构（含 `header` 与 `payload`），主要字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `end` | boolean | 输出是否完成，`true` 表示结束 |
| `header.event` | string | 事件类型，如 `task-progress-start-generating` |
| `header.eventInfo` | string | 事件描述，如「模型生成事件」 |
| `header.requestId` / `sessionId` / `taskId` / `traceId` | string | 请求、会话、生成任务与链路标识，排查问题时需提供 |
| `header.errorCode` / `errorMessage` | string | 异常错误码与信息 |
| `payload.output.text` | string | 生成的文本内容（分析结果或文章正文，随事件而定） |
| `payload.usage` | object | `inputTokens`、`outputTokens`、`totalTokens` |

`payload` 为 JSON 结构，**不同 `event` 下结构不同**，客户端应按 `event` 分支解析，并以 `end=true` 作为流结束条件。返回示例：

```json
{
  "end": true,
  "header": {
    "event": "task-progress-start-generating",
    "eventInfo": "模型生成事件",
    "requestId": "0EB27AE3-CA53-5FAE-83C6-EE66CA4DF5DF",
    "sessionId": "3cd10828-0e42-471c-8f1a-931cde20b035",
    "taskId": "d3be9981-ca2d-4e17-bf31-1c0a628e9f99",
    "traceId": "2150451a17191950923411783e2927"
  },
  "payload": {
    "output": { "text": "这是测试输出" },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

## 错误码

| HTTP status code | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action, Please check the assignment of the workspaceId. | 检查 `workspaceId` 是否正确、RAM 用户/角色是否被授予 `quanmiaolightapp:RunStyleWriting` |

更多错误码参见 QuanMiaoLightApp 2024-08-01 的错误中心。

## 限制与注意事项

- **权限粒度**：该 Action 不支持资源级授权，只能对「全部资源」授权；权限隔离需依赖业务空间与上层策略设计。
- **样本质量决定风格还原度**：`learningSamples` 建议选取风格一致、结构完整的文章；风格混杂会导致归纳出的特征相互冲突。
- **联网检索**：`useSearch=true` 会引入外部内容，对事实性与合规性敏感的场景应人工复核生成结果。
- **Token 成本**：长样本与多素材会显著抬高 `inputTokens`，可通过 `usage` 字段做用量监控。
- **流式解析**：必须按 `event` 处理不同 `payload` 结构，不要假设每次事件都含 `output.text`。

> **注意**：原始文档的「正常返回示例」中同时包含 `errorCode: "403"` 与 `errorMessage: "Pop sign mismatch, please check log."`，这是文档示例拼装遗留，并非成功响应的真实内容；实际实现请以 `header.errorCode` 是否存在来判断异常。

> **注意**：返回参数表把 `errorCode`、`event`、`sessionId` 等字段与 `header` 平级列出，而示例中它们均嵌套在 `header` 内。以示例的嵌套结构为准。

> **注意**：请求参数表中所有字段（含 `learningSamples`、`writingTheme`）均标注为「否」（非必填），但接口语义上至少需要 `learningSamples` 或 `styleFeature` 之一，以及创作阶段所需的 `writingTheme`；文档未给出参数间的依赖约束与默认 `processStage` 取值，建议联调时显式传参验证。

> **注意**：授权信息表中「访问级别」为 `none`（未归类为 Write/Read/List），与生成类接口的实际语义不符；同时目录页 [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) 当前仅列出 `RunStyleWriting` 一个接口，后续如新增接口需以最新官方目录为准。

## 来源文档

- [传媒/零售文章风格与格式学习](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-media-retail-03eba1e31f15a043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-media-retail-article-style-and-format-learning)
- [RunStyleWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runstylewriting-c816c28217aa66e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runstylewriting)



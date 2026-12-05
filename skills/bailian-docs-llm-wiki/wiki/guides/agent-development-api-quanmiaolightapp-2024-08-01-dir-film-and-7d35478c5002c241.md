# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本页汇总百炼平台 QuanMiaoLightApp（全妙轻应用）`2024-08-01` 版本下「影视互娱剧本创作」目录的 API，覆盖剧本策划、交互式创作、剧本续写和剧本整理四个接口。这些接口面向影视/短剧编剧场景，均以流式方式返回生成结果，并通过 `taskId` 关联同一组对话上下文。完整接口清单见 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md)。

## 支持的接口与功能

| 接口 | 功能定位 | 典型用途 |
| --- | --- | --- |
| RunScriptPlanning | 剧本策划 | 根据简短故事说明生成剧本梗概及分镜头描述，快速搭建剧本框架 |
| RunScriptChat | 交互式创作 | 长剧本的多轮对话式创作，如创建角色、逐步推进剧情 |
| RunScriptContinue | 剧本续写 | 基于用户提供的上文内容自动生成下文 |
| RunScriptRefine | 剧本整理 | 对剧本对话内容进行结构化整理，输出梗概、大纲和分幕正文 |

四个接口的请求语法统一为：

```text
POST /{workspaceId}/quanmiao/lightapp/{接口名小驼峰} HTTP/1.1
```

例如 `runScriptPlanning`、`runScriptChat`、`runScriptContinue`、`runScriptRefine`。均可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码示例。

## 关键参数

### 公共参数

- **workspaceId**（string，必填，路径参数）：百炼业务空间唯一标识，形如 `llm-xxxx`。
- **taskId**（string，可选）：任务唯一标识。默认由系统自动生成；后续请求传入相同 `taskId` 表示属于同一组对话。**建议手动赋值以关联上下文**。目前仅 RunScriptChat 和 RunScriptRefine 文档中列出该参数。

### RunScriptPlanning 专属参数

详见 [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md)：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| scriptSummary | string | 是 | 剧本梗概，简短的故事说明 |
| scriptName | string | 否 | 剧本名称，如「都市战神」 |
| scriptTypeKeyword | string | 否 | 类型关键词，如历史架空、科幻、爱情、玄幻 |
| scriptShotCount | integer | 否 | 分镜数量，取值范围 **1~10** |
| dialogueInScene | boolean | 否 | 是否生成具体分镜对白，默认 `false` |
| plotConflict | boolean | 否 | 是否增加剧情冲突、反转情节 |
| additionalNote | string | 否 | 自然语言开放性补充要求 |

### RunScriptChat 专属参数

- **prompt**（string，必填）：用户输入的剧本指令，如「创建角色：林晓晓」。

### RunScriptContinue 专属参数

- **userProvidedContent**（string，必填）：需要续写的上文内容。
- **scriptTypeKeyword**、**scriptSummary**（均为可选）：辅助控制续写风格与故事背景。

> **注意**：`scriptSummary` 在 RunScriptPlanning 中为**必填**，而在 RunScriptContinue 中为**可选**，集成时不要复用同一套参数校验逻辑。

### RunScriptRefine

仅需 `workspaceId` 和可选 `taskId`，无其他业务入参，用于整理已有对话中的剧本内容。

## 返回结构

所有接口采用统一的流式响应结构：

- **end**（boolean）：`true` 表示输出完成。
- **header**：通用信息，含 `event`（如 `result-generated`）、`requestId`、`sessionId`、`taskId`、`traceId`，以及异常时的 `errorCode` / `errorMessage`。
- **payload.output.text**：生成的文本内容。
- **payload.usage**：Token 用量（`inputTokens` / `outputTokens` / `totalTokens`）。

其中 [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) 的 `output` 额外包含结构化字段：

- `role`：角色信息
- `summary`：故事梗概
- `outline`：剧本大纲
- `content`：分幕正文数组，如 `{"第一幕": "幕次: 第一幕\n\n场面描述..."}`
- `scene`：保留字段，暂无赋值，请勿依赖

## 使用方式

1. 获取业务空间 ID（Workspace ID），确保 RAM 账号具备对应权限点（如 `quanmiaolightapp:RunScriptPlanning`），资源类型为全部资源，无条件关键字和关联操作。
2. 典型工作流：先用 RunScriptPlanning 生成梗概与分镜 → 用 [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) 多轮迭代（保持同一 `taskId`）→ 需要延伸剧情时调用 RunScriptContinue → 最后用 RunScriptRefine 整理成结构化剧本。
3. 客户端按流式消费响应，以 `end=true` 判断结束，通过 `usage` 统计 Token 消耗。

## 限制和注意事项

- **权限错误**：HTTP 403 / `NoPermission` 通常由 `workspaceId` 赋值错误或未授权导致，请优先检查该参数。更多错误码见官方错误中心。
- **分镜上限**：`scriptShotCount` 最大为 10，超出范围的取值行为未在文档中定义。
- **上下文关联**：不传 `taskId` 时每次请求独立生成，多轮创作务必显式复用 `taskId`。

> **注意**：各接口文档的「正常返回示例」中 `header.errorCode` 均为 `403`、`errorMessage` 为签名错误信息，这与正常响应的语义矛盾，应为文档示例笔误。实际开发中请以 `errorCode` 是否为空/是否存在来判断异常，而非照搬示例值。

## 来源文档

- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)



# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本页汇总百炼平台「全妙轻应用」系列中**影视互娱剧本创作**方向的 API（产品代号 `QuanMiaoLightApp`，版本 `2024-08-01`）。该方向提供四个接口，覆盖剧本策划、交互式创作、续写和整理四类场景，均采用 POST + 流式返回的统一调用模式。开发者可通过组合这些接口构建从构思到成稿的剧本创作工作流。

## 接口总览

根据 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) 目录文档，本方向包含以下四个 API：

| 接口 | 功能 | 典型用途 |
| --- | --- | --- |
| `RunScriptPlanning` | 剧本策划 | 输入简短故事说明，生成剧本梗概及分镜头描述，快速搭建剧本框架 |
| `RunScriptChat` | 交互式创作 | 通过自然语言指令进行长剧本的多轮对话式创作（如"创建角色：林晓晓"） |
| `RunScriptContinue` | 剧本续写 | 基于用户提供的上文内容自动生成下文，扩展续写思路 |
| `RunScriptRefine` | 剧本整理 | 对剧本对话内容进行结构化整理，输出梗概、大纲和分幕正文 |

## 使用方式

### 请求语法

四个接口均为 HTTP POST，路径格式统一为：

```text
POST /{workspaceId}/quanmiao/lightapp/{接口名} HTTP/1.1
```

例如剧本策划接口：

```text
POST /{workspaceId}/quanmiao/lightapp/runScriptPlanning HTTP/1.1
```

所有接口均可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码示例，免去手动计算签名。

### 授权信息

每个接口对应独立的 RAM 权限点，格式为 `quanmiaolightapp:{接口名}`（如 `quanmiaolightapp:RunScriptPlanning`），资源类型为全部资源（`*`），无条件关键字和关联操作。需在 RAM 权限策略的 `Action` 元素中授予对应权限。

## 关键参数

### 公共参数

- **workspaceId**（string，必填）：百炼业务空间唯一标识，作为 URL 路径参数传入，形如 `llm-e9zzbkg0aj2mlXX`。
- **taskId**（string，选填）：任务唯一标识。默认由系统自动生成；**后续请求填写相同 taskId 表示属于同一组对话**。建议手动赋值以关联上下文（`RunScriptRefine` 和 `RunScriptChat` 支持）。

### RunScriptPlanning（剧本策划）

详见 [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| scriptSummary | string | 是 | 剧本梗概，简短的故事说明 |
| scriptName | string | 否 | 剧本名称，如"都市战神" |
| scriptTypeKeyword | string | 否 | 类型关键词，如"现代，都市，爱情，玄幻" |
| scriptShotCount | integer | 否 | 分镜数量，取值范围 **1~10** |
| dialogueInScene | boolean | 否 | 是否生成具体分镜对白，默认 `false` |
| plotConflict | boolean | 否 | 是否增加剧情冲突、反转情节 |
| additionalNote | string | 否 | 自然语言开放性调整，如"增加紧张刺激时刻的描述" |

### RunScriptChat（交互式创作）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| prompt | string | 是 | 用户输入的剧本指令 |
| taskId | string | 否 | 用于多轮对话上下文关联 |

### RunScriptContinue（剧本续写）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| userProvidedContent | string | 是 | 上文补充描述，作为续写依据 |
| scriptTypeKeyword | string | 否 | 剧本类型关键词，如"悬疑，都市，惊悚" |
| scriptSummary | string | 否 | 剧本梗概（此接口中为选填） |

> **注意**：`scriptSummary` 在 `RunScriptPlanning` 中为**必填**，而在 `RunScriptContinue` 中为**选填**，集成时请勿混淆两个接口的参数约束。

### RunScriptRefine（剧本整理）

仅需 `workspaceId` 和可选的 `taskId`，无内容输入参数——它整理的是同一 `taskId` 下已产生的对话内容，因此**必须先通过相同 taskId 完成创作对话后再调用**。

## 返回结构

四个接口返回结构一致，采用流式输出：

- **end**（boolean）：输出是否完成，`true` 表示结束。
- **header**：通用信息，含 `event`（事件类型，如 `result-generated`）、`requestId`、`sessionId`、`taskId`、`traceId`，以及异常时的 `errorCode` / `errorMessage`。
- **payload.output.text**：生成的文本内容。
- **payload.usage**：Token 用量（`inputTokens` / `outputTokens` / `totalTokens`），可用于计费统计。

`RunScriptRefine` 的输出结构更为丰富，除 `text` 外还包含结构化字段：

| 字段 | 说明 |
| --- | --- |
| role | 角色身份 |
| summary | 故事梗概 |
| outline | 剧本大纲 |
| content | array\<object\>，分幕正文，如 `{"第一幕": "幕次: 第一幕\n\n场面描述"}` |
| scene | 故事场面，**保留字段，暂无赋值** |

完整字段定义参见 [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md)。

> **注意**：各接口文档的"正常返回示例"中 `header.errorCode` 均为 `403`、`errorMessage` 为签名错误信息，这与正常响应的语义矛盾，疑为文档示例笔误。实际开发中应以 `errorCode` 是否存在及 HTTP 状态码判断请求是否成功，勿照搬示例值。

## 限制和注意事项

1. **权限校验**：所有接口在 workspaceId 赋值错误或未授权时返回 HTTP 403 / `NoPermission`（"You are not authorized to perform this action, Please check the assignment of the workspaceId."）。调用前请确认 RAM 授权和业务空间 ID 正确。更多错误码见[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
2. **上下文管理**：多轮创作（`RunScriptChat` → `RunScriptRefine`）依赖相同的 `taskId` 串联，建议在会话开始时生成 UUID 并全程复用。
3. **分镜数量上限**：`scriptShotCount` 仅支持 1~10，超出范围的取值行为未在文档中说明，请在客户端做参数校验。
4. **流式消费**：返回为流式结构，客户端需持续读取直到 `end=true`，并处理中途可能出现的 `errorCode`。
5. **保留字段**：`RunScriptRefine` 返回中的 `scene` 字段当前无赋值，不要依赖该字段做业务逻辑。

## 来源文档

- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)



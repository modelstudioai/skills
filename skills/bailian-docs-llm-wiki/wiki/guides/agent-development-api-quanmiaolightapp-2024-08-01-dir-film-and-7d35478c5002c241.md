# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本页汇总百炼平台全妙轻应用（QuanMiaoLightApp）`2024-08-01` 版本中「影视互娱剧本创作」目录下的全部 API，包括剧本策划、交互式创作、剧本续写和剧本整理四个接口。这些接口覆盖了从剧本构思到内容生成的完整工作流，均通过 POST 请求调用，支持流式输出，并通过 `taskId` 实现多轮对话上下文关联。

## 接口总览

根据 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) 目录文档，该模块包含以下四个接口：

| 接口 | 功能 | 典型场景 |
|------|------|----------|
| **RunScriptPlanning** | 剧本策划 | 输入简要故事描述，生成剧本梗概及分镜头描述 |
| **RunScriptChat** | 交互式创作 | 通过自然语言指令进行长剧本的多轮对话创作 |
| **RunScriptContinue** | 剧本续写 | 提供上文内容，自动生成下文 |
| **RunScriptRefine** | 剧本整理 | 对已有剧本对话内容进行结构化整理 |

## 请求语法与公共参数

所有接口共享相同的请求模式：

```
POST /{workspaceId}/quanmiao/lightapp/{action} HTTP/1.1
```

其中 `{action}` 对应各接口的驼峰命名（如 `runScriptPlanning`、`runScriptChat` 等）。

### 公共必填参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `workspaceId` | string | 百炼业务空间唯一标识，作为路径参数传入 |

### 公共可选参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `taskId` | string | 任务唯一标识。不填时系统自动生成；多次请求使用相同 `taskId` 可关联为同一组对话上下文。**建议手动赋值以便管理会话。** |

> **注意**：`taskId` 仅在 RunScriptChat 和 RunScriptRefine 的请求参数中明确列出。RunScriptPlanning 和 RunScriptContinue 的文档未包含此参数，但返回结构中均有 `taskId` 字段。如需在这两个接口中使用上下文关联，请以实际调试结果为准。

## 各接口专属参数

### RunScriptPlanning — 剧本策划

根据 [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md)，用户输入简要故事描述即可获得剧本梗概及分镜头描述。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `scriptSummary` | string | **是** | 剧本梗概，简短的故事说明 |
| `scriptName` | string | 否 | 剧本名称 |
| `scriptTypeKeyword` | string | 否 | 类型关键词，如"历史架空、科幻、爱情、玄幻" |
| `scriptShotCount` | integer | 否 | 分镜数量，取值范围 **1~10** |
| `dialogueInScene` | boolean | 否 | 是否生成分镜对白，默认 `false` |
| `plotConflict` | boolean | 否 | 是否增加剧情冲突/反转情节 |
| `additionalNote` | string | 否 | 补充说明，自然语言描述开放性调整需求 |

### RunScriptChat — 交互式创作

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `prompt` | string | **是** | 用户输入的剧本指令，如"创建角色：林晓晓" |
| `taskId` | string | 否 | 用于关联多轮对话上下文 |

### RunScriptContinue — 剧本续写

根据 [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md)，用户提供上文内容即可快速生成下文。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `userProvidedContent` | string | **是** | 上文内容，作为续写的起点 |
| `scriptTypeKeyword` | string | 否 | 类型关键词 |
| `scriptSummary` | string | 否 | 剧本梗概（此处为可选，区别于 Planning 中的必填） |

### RunScriptRefine — 剧本整理

根据 [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md)，该接口对剧本对话内容进行结构化整理。请求参数仅需 `workspaceId` 和可选的 `taskId`，无额外业务参数。

> **注意**：RunScriptRefine 的返回结构与其他三个接口不同，其 `payload.output` 包含丰富的结构化字段（见下文），而非仅有 `text`。这暗示该接口可能依赖先前通过相同 `taskId` 积累的对话内容来执行整理操作。

## 返回结构

所有接口均采用流式输出，返回结构分为三层：

### header — 通用信息

| 字段 | 类型 | 说明 |
|------|------|------|
| `event` | string | 事件类型，如 `result-generated` |
| `requestId` | string | 请求 ID |
| `sessionId` | string | 会话 ID |
| `taskId` | string | 任务 ID |
| `errorCode` | string | 异常错误码（正常时无值） |
| `errorMessage` | string | 异常错误信息 |
| `traceId` | string | 链路追踪 ID |

### payload.output — 输出内容

**RunScriptChat / RunScriptPlanning / RunScriptContinue** 的输出结构较简单：

```json
{
  "output": {
    "text": "生成的文本内容"
  }
}
```

**RunScriptRefine** 的输出包含结构化剧本数据：

| 字段 | 类型 | 说明 |
|------|------|------|
| `text` | string | 输出文本 |
| `role` | string | 角色信息 |
| `summary` | string | 故事梗概 |
| `outline` | string | 剧本大纲 |
| `content` | array\<object\> | 正文，按幕组织的剧幕内容 |
| `scene` | string | 保留字段，暂无赋值 |

### payload.usage — Token 用量

| 字段 | 类型 | 说明 |
|------|------|------|
| `inputTokens` | long | 输入 Token 数 |
| `outputTokens` | long | 输出 Token 数 |
| `totalTokens` | long | 总 Token 数 |

顶层 `end` 字段（boolean）标识输出是否完成，`true` 表示流式传输结束。

## 授权与权限

所有接口的 RAM 授权格式为 `quanmiaolightapp:{ActionName}`，资源类型为全部资源（不支持资源级授权）。示例：

- `quanmiaolightapp:RunScriptPlanning`
- `quanmiaolightapp:RunScriptChat`
- `quanmiaolightapp:RunScriptContinue`
- `quanmiaolightapp:RunScriptRefine`

## 错误处理

四个接口共享相同的已知错误码：

| HTTP 状态码 | 错误码 | 说明 |
|-------------|--------|------|
| 403 | `NoPermission` | 无权执行操作，请检查 `workspaceId` 是否正确 |

更多错误码参见 [错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

## 调试与 SDK

所有接口均可在 OpenAPI Explorer 中直接调试运行，无需手动计算签名，运行成功后可自动生成 SDK 代码示例：

- [RunScriptPlanning 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptPlanning)
- [RunScriptChat 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptChat)
- [RunScriptContinue 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptContinue)
- [RunScriptRefine 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptRefine)

## 典型工作流建议

1. **策划阶段**：调用 `RunScriptPlanning`，传入 `scriptSummary` 和类型关键词，获取剧本梗概与分镜框架。
2. **创作阶段**：调用 `RunScriptChat`，使用固定 `taskId` 进行多轮交互，逐步完善角色、情节等内容。
3. **续写阶段**：调用 `RunScriptContinue`，将已有段落作为 `userProvidedContent` 传入，扩展后续剧情。
4. **整理阶段**：调用 `RunScriptRefine`，使用相同 `taskId` 关联之前的创作对话，获取结构化的剧本输出（含梗概、大纲、分幕正文）。

## 来源文档

- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)



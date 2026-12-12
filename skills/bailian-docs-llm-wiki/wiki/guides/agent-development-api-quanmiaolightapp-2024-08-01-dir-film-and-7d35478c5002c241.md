# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本页汇总百炼「全妙轻应用」系列中 **影视互娱剧本创作** 方向（产品代码 `QuanMiaoLightApp`，API 版本 `2024-08-01`）的 4 个 OpenAPI 接口：剧本策划、交互式创作、剧本续写、剧本整理。四个接口均为 `POST /{workspaceId}/quanmiao/lightapp/<action>` 形式，采用流式返回（`header` + `payload` + `end` 标志），面向剧本编辑类应用的集成开发。接口清单见 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md)。

## 接口总览

| 接口 | 请求路径 | RAM Action | 用途 |
| --- | --- | --- | --- |
| RunScriptPlanning | `POST /{workspaceId}/quanmiao/lightapp/runScriptPlanning` | `quanmiaolightapp:RunScriptPlanning` | 由简短故事输入生成剧本梗概与分镜头简要描述，快速搭建剧本框架 |
| RunScriptChat | `POST /{workspaceId}/quanmiao/lightapp/runScriptChat` | `quanmiaolightapp:RunScriptChat` | 长剧本的交互式创作，按自然语言指令逐步生成（如「创建角色：林晓晓」） |
| RunScriptContinue | `POST /{workspaceId}/quanmiao/lightapp/runScriptContinue` | `quanmiaolightapp:RunScriptContinue` | 基于用户提供的上文续写下文 |
| RunScriptRefine | `POST /{workspaceId}/quanmiao/lightapp/runScriptRefine` | `quanmiaolightapp:RunScriptRefine` | 对剧本对话内容做结构化整理，输出梗概、大纲、剧幕正文 |

四个接口的授权资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 通用调用约定

- **workspaceId**（string，必填，路径参数）：百炼业务空间唯一标识，形如 `llm-zna577pdximvztk5`。取值方式参见各接口文档中链接的「业务空间 ID（Workspace ID）」说明。
- **taskId**（string，可选）：任务唯一标识。不传时系统自动生成；**后续请求传入相同 taskId 表示属于同一组对话**，官方建议手动赋值以关联上下文。目前仅 RunScriptChat 与 RunScriptRefine 显式声明该参数。
- **调试**：可在 OpenAPI Explorer 直接运行（免签名），并自动生成 SDK 示例，例如 `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptChat`。

### 通用返回结构

```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "eventInfo": "模型生成事件",
    "requestId": "F8A35034-EDCF-5C50-95A5-1044316F36E3",
    "sessionId": "...",
    "taskId": "...",
    "traceId": "...",
    "errorCode": "...",
    "errorMessage": "..."
  },
  "payload": {
    "output": { "text": "..." },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

- `end`：布尔值，`true` 表示本次流式输出结束，客户端应以此作为收流判据。
- `header.event` / `eventInfo`：事件类型与描述（示例值 `result-generated`）；`errorCode` / `errorMessage` 为异常信息字段。
- `payload.output.text`：模型输出的文本内容，四个接口共有。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`（long），用于计费与用量统计。

## 各接口关键参数

### RunScriptPlanning（剧本策划）

详见 [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| scriptSummary | string | 是 | 剧本梗概，简短故事说明 |
| scriptName | string | 否 | 剧本名称，如「都市战神」 |
| scriptTypeKeyword | string | 否 | 类型关键词，如「现代，都市，爱情，玄幻」 |
| scriptShotCount | integer | 否 | 分镜数量，**取值范围 1~10** |
| dialogueInScene | boolean | 否 | 是否生成分镜对白，默认 `false` |
| plotConflict | boolean | 否 | 是否加入剧情冲突/反转情节 |
| additionalNote | string | 否 | 自然语言开放性补充要求 |

### RunScriptChat（交互式创作）

详见 [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md)。

- `prompt`（string，必填）：用户输入的剧本指令。
- `taskId`（string，可选）：多轮创作请复用同一 taskId 以维持上下文。
- 返回仅含 `payload.output.text`，无结构化剧本字段。

### RunScriptContinue（剧本续写）

详见 [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md)。

- `userProvidedContent`（string，必填）：待续写的上文原文（可含换行 `\n` 的剧本对白/场景描写）。
- `scriptSummary`（string，**可选**）：故事梗概，用于约束续写方向。
- `scriptTypeKeyword`（string，可选）：类型关键词，如「悬疑，都市，惊悚」。

### RunScriptRefine（剧本整理）

详见 [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md)。

请求参数仅 `workspaceId`（必填）与 `taskId`（可选），返回的 `payload.output` 为结构化剧本对象：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| text | string | 输出文本 |
| role | string | 角色身份/用户角色信息 |
| scene | string | 故事场面，**保留字段，暂无赋值** |
| summary | string | 故事梗概 |
| outline | string | 剧本大纲 |
| content | array&lt;object&gt; | 正文，按剧幕组织，示例形如 `{"第一幕": "幕次: 第一幕\n\n场面描述"}` |

> **注意**：RunScriptRefine 未定义任何剧本内容入参，待整理的对话内容只能通过 `taskId` 关联的历史会话获得。因此实际调用时**必须显式传入前序创作任务使用的 taskId**，否则系统会自动生成新 taskId，无法定位待整理内容。

## 使用方式

1. **准备 workspaceId**：在百炼控制台获取业务空间 ID，并确认调用身份属于该空间。
2. **配置 RAM 权限**：在权限策略 `Action` 中授予对应的 `quanmiaolightapp:RunScript*` 权限（资源为 `*`）。
3. **调试与生成代码**：先用 OpenAPI Explorer 验证参数与返回，再导出 SDK 代码集成。
4. **典型编排流程**：
   - `RunScriptPlanning` 生成梗概 + 分镜框架 →
   - `RunScriptChat` 复用同一 `taskId` 做多轮细化（人物、场景、对白）→
   - `RunScriptContinue` 针对具体段落续写 →
   - `RunScriptRefine` 传入同一 `taskId`，整理出 `summary` / `outline` / `content` 结构化剧本。
5. **流式消费**：按事件读取 `header.event`，累积 `payload.output.text`，直到 `end=true`；结束后读取 `usage` 记账。

## 限制与注意事项

- `scriptShotCount` 仅支持 1~10；超出范围的行为文档未定义，建议在客户端做校验。
- `dialogueInScene` 默认 `false`，需要分镜对白时必须显式置 `true`。
- `RunScriptRefine.output.scene` 为保留字段，不要依赖其内容做业务逻辑。
- 常见错误：HTTP 403 / `NoPermission` —「You are not authorized to perform this action, Please check the assignment of the workspaceId.」，优先排查 workspaceId 是否写错或调用身份无该空间权限。更多错误码见错误中心 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
- 原始文档未给出底层模型名称、并发/QPS 配额、单次输入长度上限与超时时间，集成前需通过实测或工单确认。

> **注意**：`scriptSummary` 在 RunScriptPlanning 中为**必填**，在 RunScriptContinue 中为**可选**，跨接口复用同一套参数构造逻辑时需区分处理。

> **注意**：返回参数表将 `header.errorCode` 声明为 `string`，但各接口「正常返回示例」中却写成数字 `403` 且带有 `errorMessage`。示例中的错误字段属于文档示例遗留，反序列化时应按字符串兼容处理，并以 `end` 与实际业务字段判断成功与否，不要以示例中的 `errorCode` 为准。

> **注意**：`sessionId` 示例格式在不同接口间不一致（RunScriptChat 为 `147648697127_914847410985_1730600302167`，其余为 UUID）。该字段应视为不透明字符串，仅用于日志追踪，不要解析其结构；上下文关联请统一使用 `taskId`。

## 来源文档

- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)



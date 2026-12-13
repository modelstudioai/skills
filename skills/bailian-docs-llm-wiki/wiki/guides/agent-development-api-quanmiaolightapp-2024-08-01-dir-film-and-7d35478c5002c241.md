# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本页汇总百炼「轻应用系列」中 **QuanMiaoLightApp 2024-08-01** 版本下「影视互娱剧本创作」目录的四个 API：剧本策划（RunScriptPlanning）、交互式创作（RunScriptChat）、剧本续写（RunScriptContinue）、剧本整理（RunScriptRefine）。四个接口均为 `POST /{workspaceId}/quanmiao/lightapp/<action>` 形式的流式生成接口，返回统一的 `header` + `payload` 结构，可组合成"策划 → 交互创作 → 续写 → 整理"的完整剧本生产链路。目录索引见 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md)。

## 接口一览

| 接口 | 用途 | 请求路径 | RAM Action |
| --- | --- | --- | --- |
| RunScriptPlanning | 由简短前要生成剧本梗概与分镜描述，快速搭框架 | `POST /{workspaceId}/quanmiao/lightapp/runScriptPlanning` | `quanmiaolightapp:RunScriptPlanning` |
| RunScriptChat | 长剧本的交互式创作（按指令创建角色、推进剧情等） | `POST /{workspaceId}/quanmiao/lightapp/runScriptChat` | `quanmiaolightapp:RunScriptChat` |
| RunScriptContinue | 依据上文内容续写下文 | `POST /{workspaceId}/quanmiao/lightapp/runScriptContinue` | `quanmiaolightapp:RunScriptContinue` |
| RunScriptRefine | 对剧本对话内容做结构化整理（梗概/大纲/幕次正文） | `POST /{workspaceId}/quanmiao/lightapp/runScriptRefine` | `quanmiaolightapp:RunScriptRefine` |

四个接口的访问级别均标注为 `none`，资源类型为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 通用调用约定

### 公共请求参数

- `workspaceId`（string，必填，路径参数）：百炼业务空间唯一标识，形如 `llm-zna577pdximvztk5`。四个接口共用，赋值错误会直接返回 403 `NoPermission`。
- `taskId`（string，选填）：任务唯一标识。不传时系统自动生成；**后续请求传入相同 `taskId` 表示属于同一组对话**，用于关联上下文。多轮创作场景建议由业务侧自行生成并复用同一个 `taskId`。

> **注意**：`taskId` 仅在 [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) 与 [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) 的请求参数表中列出；Planning 与 Continue 的文档未列出该参数。若需要在这两个接口上做多轮上下文关联，请以 OpenAPI Explorer 中的实际元数据为准。

### 公共返回结构

```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "eventInfo": "模型生成事件",
    "requestId": "F8A35034-EDCF-5C50-95A5-1044316F36E3",
    "sessionId": "17dc8bcd-f34a-46d1-a7a3-0fa3d1ce3824",
    "taskId": "14356391-6c6c-40d5-b80a-8ecd03b69d72",
    "traceId": "2150432017236011824686132ecdbc",
    "errorCode": "...",
    "errorMessage": "..."
  },
  "payload": {
    "output": { "text": "..." },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

关键字段：

- `end`（boolean）：流式输出是否结束，`true` 表示本次生成完成，可作为读流终止条件。
- `header.event` / `eventInfo`：事件类型与描述，生成事件为 `result-generated`。
- `header.errorCode` / `errorMessage`：流内异常信息（与 HTTP 层错误码区分处理）。
- `header.sessionId` / `taskId` / `traceId`：会话、任务与链路标识，排障时一并提供。
- `payload.output.text`：文本输出，四个接口都有。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`，用于计费与用量统计。

> **注意**：返回参数表将 `header.errorCode` 声明为 `string`，但示例值与 JSON 示例中写作数字 `403`；同时 `errorMessage` 在 Planning/Continue 中为 `Pop sign mismatch, please check.`，在 Chat/Refine 中为 `Pop sign mismatch, please check log.`。解析时请对 `errorCode` 做宽松类型处理，不要按错误文案做精确匹配。

## 各接口关键参数

### RunScriptPlanning（剧本策划）

详见 [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `scriptSummary` | string | 是 | 剧本梗概，简短故事说明 |
| `scriptName` | string | 否 | 剧本名称，如「都市战神」 |
| `scriptTypeKeyword` | string | 否 | 类型关键词，如「现代，都市，爱情，玄幻」 |
| `scriptShotCount` | integer | 否 | 分镜数量，取值 **1~10** |
| `dialogueInScene` | boolean | 否 | 是否生成分镜对白，默认 `false` |
| `plotConflict` | boolean | 否 | 是否加入剧情冲突/反转情节 |
| `additionalNote` | string | 否 | 自然语言补充调整，如「故事尽可能狗血」 |

输出为 `payload.output.text`（梗概 + 分镜简要描述）。

### RunScriptChat（交互式创作）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `prompt` | string | 是 | 剧本指令，如「创建角色：林晓晓」 |
| `taskId` | string | 否 | 同一 `taskId` 串联多轮对话 |

输出为 `payload.output.text`。这是长剧本创作的主入口，适合逐条指令迭代角色、场景与情节。

### RunScriptContinue（剧本续写）

详见 [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `userProvidedContent` | string | 是 | 上文内容，续写的直接依据 |
| `scriptSummary` | string | 否 | 剧本梗概，提供全局背景 |
| `scriptTypeKeyword` | string | 否 | 类型关键词，如「悬疑，都市，惊悚」 |

输出为 `payload.output.text`。

> **注意**：`scriptSummary` 在 RunScriptPlanning 中为**必填**，在 RunScriptContinue 中为**选填**；两接口同名字段的约束不同，封装统一 SDK 时不要复用同一份校验规则。

### RunScriptRefine（剧本整理）

请求参数仅有 `workspaceId` 与 `taskId`——它整理的是**同一 `taskId` 下已积累的对话内容**，因此调用前必须先通过 RunScriptChat 等接口写入上下文，且强烈建议显式传入 `taskId`。

`payload.output` 比其他接口更丰富：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `text` | string | 输出内容 |
| `role` | string | 角色身份/用户角色信息 |
| `summary` | string | 故事梗概 |
| `outline` | string | 剧本大纲 |
| `content` | array&lt;object&gt; | 正文，按剧幕组织 |
| `scene` | string | **保留字段，暂无赋值**，不要依赖 |

> **注意**：`content` 的结构在文档中不自洽——参数表描述为 `array<object>` 且元素示例为 `{"第一幕": "幕次: 第一幕\n\n 场面描述"}`，而 JSON 示例中却是 `[{"key": {"第一幕": "..."}}]`（多了一层 `key`）。建议按实际响应做兼容解析，勿硬编码层级。

## 使用方式

1. **准备 workspaceId**：在百炼控制台获取业务空间 ID，并确认调用身份（RAM 用户/角色）已被授予对应 `quanmiaolightapp:RunScript*` 权限。
2. **调试与生成 SDK**：在 OpenAPI Explorer 中直接运行接口（免签名计算），成功后可自动生成 SDK 示例代码：
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptPlanning`
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptChat`
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptContinue`
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptRefine`
3. **典型编排**：
   - 用 RunScriptPlanning 传入 `scriptSummary` + `scriptShotCount` 拿到梗概与分镜框架；
   - 自行生成一个 `taskId`，用 RunScriptChat 按分镜逐段下发 `prompt`，复用同一 `taskId` 累积上下文；
   - 需要延长某段正文时，把已有文本作为 `userProvidedContent` 调 RunScriptContinue；
   - 全部创作完成后，用同一 `taskId` 调 RunScriptRefine，取回 `summary` / `outline` / `content` 作为结构化成稿。
4. **流式读取**：按事件流消费，遇到 `header.event = result-generated` 累积 `payload.output.text`，`end = true` 时结束；同时检查 `header.errorCode` 是否为空以捕获流内异常。

## 限制与注意事项

- **分镜数量上限**：`scriptShotCount` 仅支持 1~10，超出范围需自行分批策划。
- **上下文靠 taskId 维系**：不传 `taskId` 时每次调用都是独立任务，RunScriptRefine 将无法整理到期望的对话内容。
- **权限与 403**：四个接口的唯一文档化错误码均为 HTTP 403 `NoPermission`（`You are not authorized to perform this action , Please check the assignment of the workspaceId.`），优先排查 `workspaceId` 与 RAM 授权。完整错误码见 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
- **不支持资源级授权**：授权资源为「全部资源」，无法按业务空间做细粒度资源隔离，需在业务侧自行约束。
- **保留字段**：RunScriptRefine 的 `scene` 目前无赋值，不要纳入业务逻辑。
- **模型信息未公开**：文档未指定底层模型与版本，仅通过 `usage` 暴露 Token 用量；不要假设可切换模型或依赖特定模型行为。
- **文档示例为占位值**：如 `text: "xx"`、`"这是测试输出"`、Token 数固定 100/100/200，均为示例而非真实输出规格。

## 来源文档

- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)



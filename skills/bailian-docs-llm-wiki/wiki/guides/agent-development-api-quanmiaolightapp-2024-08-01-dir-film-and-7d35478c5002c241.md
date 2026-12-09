# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本页汇总百炼全妙轻应用（QuanMiaoLightApp）`2024-08-01` 版本下「影视互娱剧本创作」目录的四个 API：剧本策划、交互式创作、剧本续写、剧本整理。四者共用同一套请求前缀 `/{workspaceId}/quanmiao/lightapp/...` 与流式返回结构，可组合成"先策划框架 → 多轮交互扩写 → 局部续写 → 结构化整理"的创作链路。完整接口清单见 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md)。

## 接口总览

| 接口 | 用途 | 路径（POST） | RAM Action |
| --- | --- | --- | --- |
| RunScriptPlanning | 由简短故事说明生成梗概 + 分镜描述，快速搭框架 | `/{workspaceId}/quanmiao/lightapp/runScriptPlanning` | `quanmiaolightapp:RunScriptPlanning` |
| RunScriptChat | 长剧本的多轮交互式创作（如创建角色、推进剧情） | `/{workspaceId}/quanmiao/lightapp/runScriptChat` | `quanmiaolightapp:RunScriptChat` |
| RunScriptContinue | 基于用户提供的上文续写下文 | `/{workspaceId}/quanmiao/lightapp/runScriptContinue` | `quanmiaolightapp:RunScriptContinue` |
| RunScriptRefine | 对剧本对话内容做结构化整理（梗概/大纲/分幕正文） | `/{workspaceId}/quanmiao/lightapp/runScriptRefine` | `quanmiaolightapp:RunScriptRefine` |

四个接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。

> **注意**：原始文档未列出各接口底层调用的具体模型名称，也未给出 QPS/并发配额。若需按模型计费或做容量规划，请以控制台与错误中心信息为准，不要假设某个固定模型。

## 关键参数

### 公共参数

- `workspaceId`（string，必填，路径参数）：百炼业务空间唯一标识，形如 `llm-zna577pdximvztk5`。取值方式参见业务空间 ID 获取文档；赋值错误会直接返回 403。
- `taskId`（string，选填）：任务唯一标识。**仅 RunScriptChat 与 RunScriptRefine 提供该参数**。不填时系统自动生成；后续请求填入相同 `taskId` 表示属于同一组对话，因此做多轮上下文关联时建议手动赋值。

### RunScriptPlanning 专有参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `scriptSummary` | string | 是 | 剧本梗概，简短故事说明 |
| `scriptName` | string | 否 | 剧本名称，自然语言输入 |
| `scriptTypeKeyword` | string | 否 | 类型关键词，如「现代，都市，爱情，玄幻」 |
| `scriptShotCount` | integer | 否 | 分镜数量，取值范围 **1~10** |
| `dialogueInScene` | boolean | 否 | 是否生成分镜对白，默认 `false` |
| `plotConflict` | boolean | 否 | 是否自动加入剧情冲突/反转情节 |
| `additionalNote` | string | 否 | 开放性补充要求，如「增加紧张刺激时刻的描述」 |

详见 [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md)。

### RunScriptChat 专有参数

- `prompt`（string，必填）：用户输入的剧本指令，例如「创建角色：林晓晓」。
- 配合 `taskId` 维持多轮上下文，适合长剧本的分步创作。参考 [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md)。

### RunScriptContinue 专有参数

- `userProvidedContent`（string，必填）：需要续写的上文正文，可包含场面描述与对白。
- `scriptSummary`（string，选填）、`scriptTypeKeyword`（string，选填）：用于约束续写方向。

> **注意**：`scriptSummary` 在 RunScriptPlanning 中为**必填**，在 RunScriptContinue 中为**选填**；同时 RunScriptContinue 未提供 `taskId`，无法像 Chat 那样靠 `taskId` 串联上下文，跨轮衔接需自行把上文回填到 `userProvidedContent`。参数差异见 [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md)。

### RunScriptRefine

请求侧仅有 `workspaceId` 与 `taskId`，没有独立的文本入参——它整理的是同一 `taskId` 下已积累的剧本对话内容。因此调用前必须先通过 RunScriptChat 等接口在同一 `taskId` 下产生内容。

## 返回结构

四个接口返回同一外层结构（流式输出）：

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
    "errorCode": null,
    "errorMessage": null
  },
  "payload": {
    "output": { "text": "..." },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

- `end`：`true` 表示本次输出结束，客户端应以此为流终止条件。
- `header.event` / `eventInfo`：事件类型与描述；`errorCode` / `errorMessage` 承载异常信息。
- `header.sessionId` / `taskId` / `traceId`：会话、任务与链路标识，排障时一并提供。
- `payload.usage`：Token 用量，可用于成本统计。

**RunScriptRefine 的 output 更丰富**，除 `text` 外还包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `role` | string | 角色身份/用户角色信息 |
| `summary` | string | 故事梗概 |
| `outline` | string | 剧本大纲 |
| `content` | array&lt;object&gt; | 正文，按剧幕组织，如 `{"第一幕": "幕次: 第一幕\n\n场面描述..."}` |
| `scene` | string | 故事场面，**保留字段，暂无赋值** |

其余三个接口的 `payload.output` 只有 `text`。

> **注意**：RunScriptRefine 文档的参数表把 `content` 元素描述为 string，而示例 JSON 中实际是 `{"key": {"第一幕": "..."}}` 形式的嵌套对象。解析时建议按示例做兼容处理（先取对象再遍历键值），不要严格按表格当作纯字符串数组。另外多篇文档把 `totalTokens` 误写为「总 oken 数量」，属笔误，字段名仍为 `totalTokens`。

## 使用方式

1. **调试**：直接在 OpenAPI Explorer 运行，免手工签名，并可自动生成 SDK 示例代码：
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptPlanning`
   - `.../RunScriptChat`、`.../RunScriptContinue`、`.../RunScriptRefine`
2. **鉴权**：为 RAM 用户/角色授予对应 `quanmiaolightapp:RunScript*` Action；由于不支持资源级授权，策略中资源需写 `*`。
3. **典型编排**：
   - `RunScriptPlanning`（`scriptSummary` + `scriptShotCount` + `plotConflict`）拿到梗概与分镜；
   - 自生成一个 UUID 作为 `taskId`，用 `RunScriptChat` 多轮细化人物与情节；
   - 需要延长某段正文时调 `RunScriptContinue`，把已有正文放入 `userProvidedContent`；
   - 最后用同一 `taskId` 调 `RunScriptRefine`，取 `summary` / `outline` / `content` 落库。
4. **流式消费**：逐条读取事件，累积 `payload.output.text`，直到 `end=true`；同时记录 `usage` 与 `requestId`。

## 限制与注意事项

- `scriptShotCount` 上限为 10，超出范围的取值行为文档未定义，建议在客户端做校验。
- `dialogueInScene`、`plotConflict` 默认关闭（`dialogueInScene` 明确 default=false），需要对白或冲突反转时必须显式传 `true`。
- `scene` 为保留字段，不要依赖其内容做业务逻辑。
- 已知错误码：HTTP 403 / `NoPermission` —「You are not authorized to perform this action, Please check the assignment of the workspaceId.」，优先排查 `workspaceId` 是否正确、RAM 授权是否到位。更多错误码见 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
- 文档未说明单次输入长度上限、超时时间与流式协议细节（SSE/chunked），长文本续写场景建议自行分段并做重试与幂等控制。

## 来源文档

- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)



# agent development api quanmiaolightapp 2024 08 01 dir film and 7d35478c5002c241

本页汇总百炼平台 QuanMiaoLightApp（全妙轻应用）`2024-08-01` 版本下「影视互娱剧本创作」目录的 API，覆盖剧本策划、交互式创作、续写与整理四个环节。所有接口均为 `POST /{workspaceId}/quanmiao/lightapp/<action>` 形式，采用流式输出并返回统一的 `header` + `payload` 结构，适合串联成一条从构思到成稿的剧本生产链路。完整接口清单见 [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md)。

## 接口一览

| 接口 | 用途 | 请求路径 | RAM Action |
| --- | --- | --- | --- |
| RunScriptPlanning | 剧本策划：由简要输入生成梗概与分镜描述 | `/{workspaceId}/quanmiao/lightapp/runScriptPlanning` | `quanmiaolightapp:RunScriptPlanning` |
| RunScriptChat | 交互式创作：长剧本的多轮对话式创作 | `/{workspaceId}/quanmiao/lightapp/runScriptChat` | `quanmiaolightapp:RunScriptChat` |
| RunScriptContinue | 剧本续写：根据上文生成下文 | `/{workspaceId}/quanmiao/lightapp/runScriptContinue` | `quanmiaolightapp:RunScriptContinue` |
| RunScriptRefine | 剧本整理：对剧本对话内容做结构化整理 | `/{workspaceId}/quanmiao/lightapp/runScriptRefine` | `quanmiaolightapp:RunScriptRefine` |

四个接口的授权资源类型均为「全部资源」（不支持资源级授权），无条件关键字与关联操作。底层模型未在文档中显式暴露，调用方无需指定模型参数。

## 关键参数

### 公共参数

- `workspaceId`（string，必填，路径参数）：百炼业务空间唯一标识，形如 `llm-zna577pdximvztk5`。
- `taskId`（string，选填）：任务唯一标识。不填时系统自动生成；**后续请求传入相同 `taskId` 表示属于同一组对话**，建议手动赋值以关联上下文。

> **注意**：`taskId` 仅在 [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) 与 RunScriptChat 的请求参数表中列出；RunScriptPlanning、RunScriptContinue 的请求参数表未包含该字段，但返回体中仍会返回 `taskId`。跨接口复用上下文前请以实际调试结果为准。

### RunScriptPlanning（剧本策划）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `scriptSummary` | string | 是 | 剧本梗概，简短故事说明 |
| `scriptName` | string | 否 | 剧本名称，自然语言输入 |
| `scriptTypeKeyword` | string | 否 | 类型关键词，如「现代，都市，爱情，玄幻」 |
| `scriptShotCount` | integer | 否 | 分镜数量，取值范围 **1~10** |
| `dialogueInScene` | boolean | 否 | 是否生成具体分镜对白，默认 `false` |
| `plotConflict` | boolean | 否 | 是否自动加入剧情冲突、反转情节 |
| `additionalNote` | string | 否 | 开放性补充要求，如「增加紧张刺激时刻的描述」 |

详见 [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md)。

### RunScriptChat（交互式创作）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `prompt` | string | 是 | 用户输入的剧本指令，如「创建角色：林晓晓」 |
| `taskId` | string | 否 | 用于串联多轮创作上下文 |

### RunScriptContinue（剧本续写）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `userProvidedContent` | string | 是 | 上文补充描述，作为续写依据 |
| `scriptSummary` | string | 否 | 剧本梗概 |
| `scriptTypeKeyword` | string | 否 | 类型关键词，如「悬疑，都市，惊悚」 |

注意此处 `scriptSummary` 为**选填**，而在 RunScriptPlanning 中为必填，两者语义相同但约束不同。参数细节见 [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md)。

### RunScriptRefine（剧本整理）

请求参数仅有 `workspaceId` 与 `taskId`，没有正文入参——整理对象来自同一 `taskId` 下的历史对话内容。因此调用前必须先通过 RunScriptChat 等接口在同一 `taskId` 下产生剧本内容。

## 返回结构

所有接口共用一套流式响应结构：

```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "eventInfo": "模型生成事件",
    "requestId": "F8A35034-EDCF-5C50-95A5-1044316F36E3",
    "sessionId": "17dc8bcd-f34a-46d1-a7a3-0fa3d1ce3824",
    "taskId": "14356391-6c6c-40d5-b80a-8ecd03b69d72",
    "traceId": "2150432017236011824686132ecdbc"
  },
  "payload": {
    "output": { "text": "..." },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

- `end`：`true` 表示本次输出结束，客户端据此终止读取流。
- `header.event` / `eventInfo`：事件类型与描述，正常生成时为 `result-generated`。
- `header.errorCode` / `errorMessage`：异常信息，正常返回时为空。
- `payload.usage`：Token 用量，可用于成本统计。

**RunScriptRefine 的 `output` 结构更丰富**，除 `text` 外还包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `role` | string | 角色身份 |
| `summary` | string | 故事梗概 |
| `outline` | string | 剧本大纲 |
| `content` | array&lt;object&gt; | 正文，按剧幕组织，如 `{"第一幕": "幕次: 第一幕\n\n场面描述"}` |
| `scene` | string | 故事场面，**保留字段，暂无赋值** |

其余三个接口的 `output` 仅含 `text`。

> **注意**：各接口文档的「正常返回示例」中均带有 `"errorCode": 403` 与 `"errorMessage": "Pop sign mismatch..."`，这是文档示例的占位写法，并非成功响应的真实内容；判断成功应以 `header.errorCode` 为空且 `end=true` 为准。另外 `errorCode` 在参数表中标注为 string，示例中却写成数字 `403`，解析时建议做兼容处理。

## 使用方式

1. 获取业务空间 ID（Workspace ID），确认 RAM 用户/角色已被授予对应的 `quanmiaolightapp:RunScript*` 权限。
2. 在 OpenAPI Explorer 中直接调试，免去签名计算，并可自动生成 SDK 示例代码：
   - [RunScriptPlanning 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptPlanning)
   - [RunScriptChat 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptChat)
   - [RunScriptContinue 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptContinue)
   - [RunScriptRefine 调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunScriptRefine)
3. 典型编排：`RunScriptPlanning`（定框架/分镜）→ `RunScriptChat`（固定 `taskId`，多轮细化角色与情节）→ `RunScriptContinue`（补写片段）→ `RunScriptRefine`（沿用同一 `taskId` 输出梗概、大纲与分幕正文）。
4. 客户端按流式读取，累积 `payload.output.text`，直到 `end=true`；记录 `requestId` / `traceId` 便于排障。

## 限制与注意事项

- **分镜数量上限**：`scriptShotCount` 仅支持 1~10，超出范围需自行拆分为多次策划请求。
- **上下文靠 taskId 维系**：不传 `taskId` 时每次调用都是独立任务，RunScriptRefine 将无内容可整理。
- **保留字段**：`output.scene` 当前不返回值，不要依赖该字段做业务逻辑。
- **权限错误**：HTTP 403 / `NoPermission`（`You are not authorized to perform this action, Please check the assignment of the workspaceId.`）通常源于 `workspaceId` 填写错误或未授权，优先核对业务空间归属。更多错误码见[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
- **计费口径**：以 `payload.usage.totalTokens` 为准，长剧本多轮创作会持续累积输入 Token，注意控制上下文长度。

## 来源文档

- [影视互娱剧本创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-9ed8940029769efb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-mutual-entertainment-script-creation)
- [RunScriptRefine - 影视互娱剧本创作-剧本整理](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptrefine-2bcaf5edb82fc2e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptrefine)
- [RunScriptChat - 影视互娱剧本创作-交互式创作](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptchat-08c23f0d1dcb38e4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptchat)
- [RunScriptContinue - 影视互娱剧本创作-剧本续写](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptcontinu-2e882b11cbbd9cad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptcontinue)
- [RunScriptPlanning - 影视互娱剧本创作-剧本策划](../../raw/_short/api-quanmiaolightapp-2024-08-01-runscriptplannin-16efbb04d90231f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runscriptplanning)



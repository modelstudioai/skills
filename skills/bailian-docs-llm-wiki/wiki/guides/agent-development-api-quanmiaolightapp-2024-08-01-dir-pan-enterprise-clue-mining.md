# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

泛企业线索挖掘是百炼平台轻应用（QuanMiaoLightApp）系列中面向企业场景的标签挖掘能力，通过 API 版本 `2024-08-01` 对外提供。开发者可先调用接口生成标准化的输出格式示例，再基于自定义标签体系对文本进行结构化打标分析，适用于客户画像提取、商机线索识别等场景。本文汇总该目录下两个核心接口的参数定义、调用方式与注意事项。

## 功能概览

根据 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) 目录文档，当前包含两个接口：

| 接口 | 用途 | RAM Action |
| --- | --- | --- |
| GenerateOutputFormat | 根据标签体系生成 JSON 输出格式示例 | `quanmiaolightapp:GenerateOutputFormat` |
| RunTagMiningAnalysis | 按标签体系对待分析文本执行打标分析 | `quanmiaolightapp:RunTagMiningAnalysis` |

典型工作流：先用 `GenerateOutputFormat` 获取输出格式模板，将其作为 `outputFormat` 参数传入 `RunTagMiningAnalysis`，保证模型输出结构可控。

## 关键参数

### GenerateOutputFormat - 获取输出格式示例

请求语法（详见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)）：

```text
POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 业务空间唯一标识，如 `llm-xxxxxxx` |
| tags | array\<object\> | 是 | 标签体系列表，每项含 `tagName`（标签名称）、`tagDefinePrompt`（标签定义提示词） |
| businessType | string | 否 | 业务类型，示例值 `clueMining` |
| taskDescription | string | 否 | 任务描述 |
| content | string | 否 | 待分析文本 |
| extraInfo | string | 否 | 额外信息 |

返回体中 `data.outputFormat` 为生成的格式模板字符串，例如要求模型直接输出包含"是否近期买房""客户买房预算""用户核心需求"等字段的 JSON。同时返回 `code`、`httpStatusCode`、`success`、`requestId` 等状态字段。

### RunTagMiningAnalysis - 标签挖掘分析

请求语法（详见 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)）：

```text
POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis HTTP/1.1
```

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 业务空间 ID，如 `w-08a4a3ba7104917c` |
| content | string | 是 | 待分析文本 |
| modelId | string | 否 | 模型 ID，示例值 `qwen-max` |
| tags | array\<object\> | 否 | 标签体系列表，结构同上 |
| outputFormat | string | 否 | 输出格式约束，如 `请返回如下JSON格式，{"key1":"","key2":""}` |
| businessType | string | 否 | 业务类型，示例值 `clueMining` |
| taskDescription | string | 否 | 任务描述 |
| apiKey | string | 否 | 集成接入的 API 密钥 |
| extraInfo | string | 否 | 额外信息 |

返回结构分为 `header` 与 `payload` 两部分：

- `header`：`event`（如 `task-finished`）、`sessionId`、`taskId`、`traceId`、`errorCode`、`errorMessage`
- `payload.output.text`：模型输出的打标结果文本
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`，用于计量 token 消耗

> **注意**：两个接口的必填项定义不一致——`GenerateOutputFormat` 中 `tags` 必填而 `content` 可选；`RunTagMiningAnalysis` 中 `content` 必填而 `tags` 可选。此外两文档中 `workspaceId` 示例值格式不同（`llm-xxxxxxx` vs `w-08a4a3ba7104917c`），请以控制台实际获取的业务空间 ID 为准。

## 使用方式

1. **调试**：两个接口均可在 OpenAPI Explorer 中直接运行，免去手动计算签名，并可自动生成 SDK 代码示例：
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/GenerateOutputFormat`
   - `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunTagMiningAnalysis`
2. **授权**：在 RAM 权限策略的 `Action` 元素中配置对应操作（见上表）。两者均为全部资源级授权，无关联操作和条件关键字。
3. **推荐调用顺序**：定义标签体系 → 调用 `GenerateOutputFormat` 获取 `outputFormat` → 携带 `content`、`tags`、`outputFormat` 调用 `RunTagMiningAnalysis` → 解析 `payload.output.text` 中的 JSON 结果。

## 限制和注意事项

- **错误码**：两接口均可能返回 HTTP 403 / `NoPermission`（"You are not authorized to perform this action, Please check the assignment of the workspaceId."），需检查 `workspaceId` 赋值及 RAM 授权。更多错误码参见 QuanMiaoLightApp 2024-08-01 错误中心。
- **访问级别差异**：`GenerateOutputFormat` 的访问级别标注为 `none`，`RunTagMiningAnalysis` 为 `create`，配置最小权限策略时需注意区分。
- **输出解析**：`RunTagMiningAnalysis` 的结果位于 `payload.output.text`，为字符串形式的 JSON，需自行反序列化；建议传入 `outputFormat` 约束以降低解析失败风险。
- **计费参考**：响应中的 `usage` 字段给出输入/输出 token 数，可用于成本核算。

> **注意**：`RunTagMiningAnalysis` 文档的"正常返回示例"中 `header.errorCode` 为 `AccessForbidden`，与正常成功语义矛盾，疑为示例数据笔误。实际开发中应以 `event` 是否为 `task-finished` 及 `errorCode` 是否为空来判断任务状态，不要照搬示例值。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)



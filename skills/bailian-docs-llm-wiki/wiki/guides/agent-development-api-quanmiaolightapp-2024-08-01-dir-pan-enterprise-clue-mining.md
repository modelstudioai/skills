# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

泛企业线索挖掘是百炼平台 QuanMiaoLightApp（全妙轻应用）2024-08-01 版本下的一组 API，用于对非结构化文本按自定义标签体系进行结构化信息提取。该模块提供两个接口：`GenerateOutputFormat` 用于根据标签体系生成输出格式模板，`RunTagMiningAnalysis` 用于执行实际的标签挖掘分析任务。典型使用流程是先调用前者获取 JSON 输出格式示例，再将其传入后者完成文本打标。

## 接口总览

| 接口 | 用途 | 请求路径 |
|------|------|----------|
| GenerateOutputFormat | 根据标签体系生成输出格式示例 | `POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat` |
| RunTagMiningAnalysis | 对文本执行标签挖掘分析 | `POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis` |

详细接口定义参见 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md)。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `workspaceId` | string（必填） | 业务空间唯一标识，路径参数 |
| `businessType` | string（可选） | 业务类型，固定值 `clueMining` |
| `taskDescription` | string（可选） | 任务描述，指导模型理解打标意图 |
| `tags` | array\<object\> | 标签体系列表，每个对象包含 `tagName`（标签名称）、`tagDefinePrompt`（标签定义提示词）、`extraInfo`（额外信息） |

### GenerateOutputFormat 特有参数

- `content`（string，可选）：待分析文本样本，用于辅助生成更贴合的输出格式。
- `tags`（**必填**）：必须提供完整的标签体系，接口据此生成 JSON 输出模板。

返回的 `data.outputFormat` 字段为一段包含 JSON schema 示例的提示词文本，可直接用于下游调用。完整参数与返回结构见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)。

### RunTagMiningAnalysis 特有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `content` | string | **是** | 待分析文本 |
| `modelId` | string | 否 | 指定推理模型，如 `qwen-max` |
| `outputFormat` | string | 否 | 输出格式约束，通常传入 GenerateOutputFormat 的返回值 |
| `apiKey` | string | 否 | 集成接入的 API 密钥 |
| `tags` | array\<object\> | 否 | 标签体系（此接口中为可选） |

返回结构采用 header/payload 分层设计：`header.event` 标识任务状态（如 `task-finished`），`payload.output.text` 为模型输出的打标结果文本，`payload.usage` 包含 token 消耗统计。完整定义见 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)。

## 典型使用流程

```text
1. 定义标签体系 tags（tagName + tagDefinePrompt）
2. 调用 GenerateOutputFormat，传入 tags → 获取 outputFormat
3. 调用 RunTagMiningAnalysis，传入 content + tags + outputFormat → 获取结构化打标结果
```

两个接口均支持通过 [OpenAPI Explorer](https://api.aliyun.com/) 在线调试，可自动生成 SDK 代码示例。

## 权限与鉴权

- RAM Action 分别为 `quanmiaolightapp:GenerateOutputFormat` 和 `quanmiaolightapp:RunTagMiningAnalysis`。
- 资源类型为全部资源（`*`），不支持资源级授权。
- `workspaceId` 赋值错误会返回 HTTP 403 / `NoPermission`。

## 限制与注意事项

> **注意**：`tags` 参数在 GenerateOutputFormat 中为**必填**，而在 RunTagMiningAnalysis 中为**可选**。如果 RunTagMiningAnalysis 不传 tags，需确保 `outputFormat` 或 `taskDescription` 中包含足够的标签定义信息，否则模型可能无法正确打标。

- `modelId` 仅在 RunTagMiningAnalysis 中可指定，GenerateOutputFormat 不支持选择模型。
- RunTagMiningAnalysis 返回的 `header.errorCode` 在正常响应示例中仍显示为 `AccessForbidden`，这是文档示例的占位值，实际成功时应为空或不返回该字段，开发时请以 `header.event == "task-finished"` 且无 errorCode 作为成功判断依据。
- 输出结果为自然语言文本（`payload.output.text`），即使指定了 JSON 格式的 outputFormat，仍需自行解析和校验返回的 JSON 合法性。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)



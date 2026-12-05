# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

泛企业线索挖掘是百炼平台全妙轻应用系列提供的 API 能力，用于从非结构化文本中按自定义标签体系提取结构化信息（如客户画像、需求意向等）。该模块包含两个接口：`GenerateOutputFormat`（生成输出格式模板）和 `RunTagMiningAnalysis`（执行标签挖掘分析），典型工作流为先获取格式模板，再将其传入分析接口完成打标。

## 接口概览

| 接口 | 用途 | 请求路径 |
|------|------|----------|
| GenerateOutputFormat | 根据标签体系生成 JSON 输出格式示例 | `POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat` |
| RunTagMiningAnalysis | 对文本执行标签挖掘，返回结构化结果及 token 用量 | `POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis` |

详细参数定义见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) 和 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)。

## 关键参数说明

### 公共参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| workspaceId | string | 是 | 业务空间 ID，路径参数 |
| businessType | string | 否 | 业务类型，线索挖掘场景填 `clueMining` |
| taskDescription | string | 否 | 任务描述 prompt，引导模型理解打标意图 |
| tags | array\<object\> | 视接口而定 | 标签体系列表，每项含 `tagName`、`tagDefinePrompt`、`extraInfo` |

### GenerateOutputFormat 特有

- **tags**：必填。需完整定义标签名称和提示词，接口据此生成对应的 JSON schema 示例。
- **content**：选填。可传入样本文本辅助格式生成。

### RunTagMiningAnalysis 特有

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| content | string | 是 | 待分析的原始文本 |
| modelId | string | 否 | 指定推理模型，如 `qwen-max` |
| outputFormat | string | 否 | 期望的输出 JSON 格式字符串（可由 GenerateOutputFormat 获得） |
| apiKey | string | 否 | 集成接入的 API Key |
| tags | array\<object\> | 否 | 标签体系（此接口中选填） |

> **注意**：`tags` 在 GenerateOutputFormat 中为**必填**，而在 RunTagMiningAnalysis 中为**选填**。若 RunTagMiningAnalysis 不传 tags，则需通过 `outputFormat` 或 `taskDescription` 隐式传达标签结构，否则模型可能无法产出预期格式。

## 使用方式

### 推荐调用流程

```text
1. 调用 GenerateOutputFormat，传入 tags 定义 → 获取 data.outputFormat
2. 将 outputFormat 作为参数传入 RunTagMiningAnalysis，同时传入 content
3. 解析返回的 payload.output.text（JSON 字符串）得到结构化标签结果
```

### 返回结构差异

- **GenerateOutputFormat** 返回扁平结构：`code` / `data.outputFormat` / `success` / `requestId`。
- **RunTagMiningAnalysis** 返回事件驱动结构：`header.event`（如 `task-finished`）、`payload.output.text`、`payload.usage`（含 inputTokens / outputTokens / totalTokens）。

> **注意**：RunTagMiningAnalysis 的响应示例中 `header.errorCode` 值为 `AccessForbidden`，这是文档占位示例而非正常返回值。实际成功调用时应关注 `header.event == "task-finished"` 且无 errorCode。

### RAM 授权

两个接口均需在 RAM 策略中授予对应 Action：

- `quanmiaolightapp:GenerateOutputFormat`
- `quanmiaolightapp:RunTagMiningAnalysis`

资源类型为全部资源（`*`），无条件关键字限制。详见 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) 目录页。

## 限制与注意事项

1. **workspaceId 必须正确赋值**：两个接口共同的 403 错误码 `NoPermission` 均指向 workspaceId 校验失败，请确认使用的是当前账号下有效的业务空间 ID。
2. **模型选择**：RunTagMiningAnalysis 支持通过 `modelId` 指定模型（示例为 `qwen-max`），未指定时使用平台默认模型。GenerateOutputFormat 无 modelId 参数，模型由服务端决定。
3. **输出格式约束**：GenerateOutputFormat 生成的模板会要求模型"直接以 JSON 格式输出，不要输出其他内容"，下游解析时建议做 JSON parse 容错处理。
4. **Token 计费**：RunTagMiningAnalysis 返回 usage 字段，可据此监控成本；GenerateOutputFormat 不返回 token 用量信息。
5. **调试工具**：两个接口均可通过 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/) 在线调试并自动生成 SDK 代码。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)



# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise clue mining

泛企业线索挖掘是百炼「轻应用（QuanMiaoLightApp）」下的标签挖掘能力，API 版本为 `2024-08-01`，用于按自定义标签体系对文本（如客户沟通记录、线索描述）做结构化打标与信息抽取。该目录包含两个接口：`GenerateOutputFormat`（根据标签体系生成输出格式示例）和 `RunTagMiningAnalysis`（执行标签挖掘分析），典型用法是先生成输出格式，再将其作为参数传入分析接口以约束模型输出。接口清单见 [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md)。

## 接口与能力概览

| 接口 | 作用 | 请求路径 | RAM Action |
| --- | --- | --- | --- |
| GenerateOutputFormat | 由标签体系生成 JSON 输出格式提示串 | `POST /{workspaceId}/quanmiao/lightapp/generateOutputFormat` | `quanmiaolightapp:GenerateOutputFormat` |
| RunTagMiningAnalysis | 对文本执行标签挖掘，返回打标文本与 token 用量 | `POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis` | `quanmiaolightapp:RunTagMiningAnalysis` |

- 产品命名空间：`QuanMiaoLightApp`，版本 `2024-08-01`。
- 业务类型 `businessType` 取 `clueMining`（线索挖掘）。
- 模型：`RunTagMiningAnalysis` 支持通过 `modelId` 指定模型，文档示例为 `qwen-max`；`GenerateOutputFormat` 无模型参数。
- 两个接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 路径参数，业务空间 ID，必填 |
| `businessType` | string | 业务类型，线索挖掘场景填 `clueMining` |
| `taskDescription` | string | 任务描述，例如「给你一条待分析文本数据，请你按照标签体系来对数据进行打标。」 |
| `content` | string | 待分析文本 |
| `tags` | array\<object\> | 标签体系列表，元素含 `tagName`（标签名称）、`tagDefinePrompt`（标签定义提示词）、`extraInfo`（额外信息） |

### GenerateOutputFormat 专有

- 必填：`workspaceId`、`tags`（标签体系是生成输出格式的依据）。
- 可选：`businessType`、`taskDescription`、`content`。
- 返回 `data.outputFormat`：一段可直接拼入 Prompt 的字符串，形如「请直接以如下 JSON 格式输出，不要输出其他内容：{...}」，其中 key 来自标签名。详见 [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md)。

### RunTagMiningAnalysis 专有

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `content` | string | 是 | 待分析文本 |
| `tags` | array\<object\> | 否 | 标签体系列表 |
| `modelId` | string | 否 | 模型 ID，如 `qwen-max` |
| `outputFormat` | string | 否 | 输出格式约束，可直接使用 `GenerateOutputFormat` 的返回值 |
| `apiKey` | string | 否 | 集成接入的 API-KEY |

> **注意**：`tags` 在 `GenerateOutputFormat` 中标注为必填，在 `RunTagMiningAnalysis` 中标注为可选；`content` 则相反（前者可选、后者必填）。实际集成时建议两个接口都显式传入 `tags`，并保证标签体系一致，否则生成的 `outputFormat` 与打标结果可能不匹配。

## 使用方式

推荐调用链：

1. 定义标签体系 `tags`（`tagName` + `tagDefinePrompt`）。
2. 调用 `GenerateOutputFormat` 获取 `data.outputFormat`。
3. 调用 `RunTagMiningAnalysis`，传入 `content`、`tags`、`outputFormat`（可选 `modelId`、`taskDescription`）。
4. 解析 `payload.output.text`，按 `outputFormat` 约定的 JSON 结构反序列化。

请求示例（RunTagMiningAnalysis，参数语义参考 [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md)）：

```http
POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis HTTP/1.1
```

```json
{
  "businessType": "clueMining",
  "modelId": "qwen-max",
  "taskDescription": "给你一条待分析文本数据，请你按照标签体系来对数据进行打标。",
  "content": "待分析文本",
  "tags": [
    { "tagName": "是否近期买房", "tagDefinePrompt": "判断客户是否有近期购房意向", "extraInfo": "" }
  ],
  "outputFormat": "请返回如下JSON格式，{\"key1\":\"\",\"key2\":\"\"}"
}
```

### 返回结构差异

- `GenerateOutputFormat`：扁平结构，`code` / `data.outputFormat` / `httpStatusCode` / `message` / `requestId` / `success`。
- `RunTagMiningAnalysis`：消息式结构，`header`（`event`、`errorCode`、`errorMessage`、`sessionId`、`taskId`、`traceId`）+ `payload.output.text` + `payload.usage`（`inputTokens` / `outputTokens` / `totalTokens`）+ `requestId`。`header.event` 示例值为 `task-finished`。

> **注意**：两个接口的响应包装不一致，不要复用同一套解析逻辑。`RunTagMiningAnalysis` 的「正常返回示例」中 `header.errorCode` 却为 `AccessForbidden`，属文档示例瑕疵；判断成功应以 `header.event == "task-finished"` 且 `errorCode` 为空为准，而非仅看 HTTP 200。

## 权限与错误码

- RAM 授权：两个接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。文档中 `GenerateOutputFormat` 的访问级别标为 `none`，`RunTagMiningAnalysis` 标为 `create`。
- 常见错误：HTTP `403` / `NoPermission` —「You are not authorized to perform this action, Please check the assignment of the workspaceId.」，优先排查 `workspaceId` 是否属于当前账号且已授权。
- 更多错误码见 OpenAPI 错误中心（`QuanMiaoLightApp/2024-08-01/errorCode`）。

## 限制与注意事项

- `workspaceId` 为路径参数且必填，两个接口文档给出的示例值格式不同（`llm-xxxxxxx` 与 `w-08a4a3ba7104917c`），请以控制台实际获取的业务空间 ID 为准。
- `outputFormat` 是自然语言 + JSON 骨架的提示串，不是强 Schema 校验；模型输出仍需在业务侧做 JSON 解析容错与字段兜底。
- 标签数量与文本长度直接影响 token 消耗，可通过 `payload.usage` 做成本监控；文档未给出 `content` 长度上限与 QPS 配额，需以控制台/限流文档为准。
- `apiKey` 仅在 `RunTagMiningAnalysis` 中出现且为可选，用于集成接入场景；不要将其硬编码在客户端代码中。
- 文档未描述流式（SSE）协议细节，但返回体含 `event`、`sessionId`、`taskId`，若使用流式调用需按事件流处理并以 `task-finished` 作为终止信号。

## 来源文档

- [泛企业线索挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-1d4755333e372755.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-clue-mining)
- [GenerateOutputFormat - 获取输出格式示例](../../raw/_short/api-quanmiaolightapp-2024-08-01-generateoutputfo-da3926d21e5589dd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-generateoutputformat)
- [RunTagMiningAnalysis - 标签挖掘分析](../../raw/_short/api-quanmiaolightapp-2024-08-01-runtagmininganal-7a257a2286fa396c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis)



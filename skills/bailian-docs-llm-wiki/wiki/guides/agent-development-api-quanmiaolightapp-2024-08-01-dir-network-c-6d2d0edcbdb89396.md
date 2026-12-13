# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本页面汇总百炼「全妙轻应用」（QuanMiaoLightApp）2024-08-01 版本 API 中「网络内容安全审核」目录下的接口能力。该目录当前仅包含一个接口 `RunNetworkContentAudit`，用于对输入文本按自定义标签体系进行内容安全审核与打标，并返回结构化文本结果与 token 消耗。以下内容面向集成开发者，聚焦请求方式、参数语义与调用约束。

## 接口概览

| 接口 | 说明 | 请求方法 |
| --- | --- | --- |
| RunNetworkContentAudit | 轻应用 - 网络内容审核，对文本按标签体系打标 | POST |

目录结构见 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md)，其中仅列出 `RunNetworkContentAudit` 一个子接口，无其他审核类接口。

## 支持的模型与能力

- **模型**：通过 `modelId` 指定，文档示例值为 `qwen-max`；该参数为可选，未显式说明默认模型。
- **能力形态**：不是单纯的「违规/合规」二分类，而是「任务描述 + 标签体系 + 输出格式」驱动的可配置文本分析：
  - `taskDescription` 描述审核任务；
  - `tags` 提供标签名与标签定义提示词，构成标签体系；
  - `outputFormat` 约束模型输出（如指定 JSON 结构）。
- **计量**：返回 `usage.inputTokens / outputTokens / totalTokens`，可用于成本核算。

完整参数与返回定义见 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md)。

## 使用方式

### 请求语法

```text
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

`workspaceId` 为路径参数，取百炼业务空间唯一标识（形如 `llm-xx`）。

### 关键请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 业务空间标识，路径参数 |
| content | string | 是 | 待分析文本 |
| modelId | string | 否 | 模型 ID，示例 `qwen-max` |
| businessType | string | 否 | 业务类型，示例 `clueMining` |
| taskDescription | string | 否 | 任务描述，如「按标签体系对数据进行打标」 |
| tags | array&lt;object&gt; | 否 | 标签体系列表 |
| tags[].tagName | string | 否 | 标签名称 |
| tags[].tagDefinePrompt | string | 否 | 标签定义提示词 |
| outputFormat | string | 否 | 输出格式约束，如 `请返回如下JSON格式，{"key1":"","key2":""}` |
| extraInfo | string | 否 | 额外信息 |
| apiKey | string | 否 | 集成接入的 API Key（`sk-...`） |

> **注意**：`businessType` 的示例值为 `clueMining`（线索挖掘），与「网络内容安全审核」的语义不一致，疑为轻应用系列接口共用的示例文案。实际取值请以业务侧约定或调试结果为准，不要直接照抄示例。

### 返回结构

```json
{
  "header": {
    "errorCode": "AccessForbidden",
    "errorMessage": "错误信息",
    "event": "task-finished",
    "sessionId": "xxxx",
    "taskId": "xxxx",
    "traceId": "xxxxx"
  },
  "payload": {
    "output": { "text": "xxxx" },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  },
  "requestId": "5D0E915E-655D-59A8-894F-93873F73AAE5"
}
```

- `header.event`：任务事件，结束态示例为 `task-finished`；结合 `sessionId`、`taskId`、`traceId` 可做链路追踪。
- `payload.output.text`：模型输出的审核/打标结果文本，需按 `outputFormat` 自行解析。
- `payload.usage`：token 消耗。

> **注意**：上述 JSON 在原文中标注为「正常返回示例」，但 `header.errorCode` 却填了 `AccessForbidden`、`errorMessage` 填了「错误信息」，属于示例占位值。集成时应以 `errorCode` 是否为空/成功值判断结果，不能因为字段存在就认定失败或成功。

### 调试

可在 OpenAPI Explorer 中直接运行该接口，免去签名计算，并自动生成 SDK 示例代码：
`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunNetworkContentAudit`

## 授权与错误码

RAM 权限点：

| 操作 | 访问级别 | 资源类型 | 条件关键字 | 关联操作 |
| --- | --- | --- | --- | --- |
| `quanmiaolightapp:RunNetworkContentAudit` | create | 全部资源（`*`，必选） | 无 | 无 |

> **注意**：原文对「访问级别」的说明取值为 Write / Read / List，而表格中实际填写的是 `create`，两处描述不一致。编写 RAM 策略时以 `Action` 名称 `quanmiaolightapp:RunNetworkContentAudit` 为准，资源使用 `*`（该操作不支持资源级授权）。

已知错误码：

| HTTP 状态码 | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action, Please check the assignment of the workspaceId. | 检查 `workspaceId` 是否正确、当前账号是否有该业务空间权限 |

更多错误码见错误中心：`https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。

## 限制与注意事项

1. **必填项只有两个**：`workspaceId` 与 `content`。但若不传 `taskDescription` / `tags` / `outputFormat`，输出结构不可控，生产环境建议显式指定 `outputFormat` 并在下游做 JSON 解析容错。
2. **不支持资源级授权**：RAM 策略中资源必须为 `*`，无法按业务空间做细粒度资源隔离，需通过 `workspaceId` 与业务侧校验共同控制。
3. **鉴权双通道**：既走阿里云 OpenAPI 签名/RAM 授权，也支持 `apiKey` 参数用于集成接入；两者适用场景不同，混用时以实际接入方式为准。
4. **文档未覆盖的内容**：原文未给出 QPS/并发限制、`content` 长度上限、超时时间、是否支持流式返回、`modelId` 可选模型清单及默认值。这些约束需通过调试或产品侧确认，不要在生产设计中做无依据假设。
5. **结果可靠性**：审核结论由大模型生成，属于概率性输出，建议对高风险场景保留人工复核或规则兜底。

参数与返回字段的权威定义以 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 为准；目录级接口清单以 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 为准。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)



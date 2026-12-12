# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本页面整理百炼「全妙轻应用」系列（QuanMiaoLightApp，API 版本 2024-08-01）中**网络内容安全审核**方向的 API 目录及其唯一接口 `RunNetworkContentAudit`。该接口以大模型为底座，对待分析文本按调用方给定的标签体系进行打标与审核，返回结构化文本结果与 token 消耗。目录本身仅作为索引，实际调用参数、返回结构与错误码均以接口文档为准，详见 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md)。

## 目录结构与接口清单

| 层级 | 内容 |
| --- | --- |
| API 目录 | 网络内容安全审核（2024-08-01） |
| 接口 | `RunNetworkContentAudit` — 轻应用-网络内容审核 |

目录下当前仅收录一个接口，参见 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md)。

## 模型与能力

- **模型选择**：通过 `modelId` 指定推理模型，文档示例值为 `qwen-max`；该参数为可选，不传时由服务端使用默认模型。
- **审核逻辑**：由 `taskDescription`（任务描述）+ `tags`（标签体系）+ `outputFormat`（输出格式）共同定义，属于「提示词驱动」的内容打标/审核，而非固定规则的敏感词匹配。
- **标签体系**：`tags` 为对象数组，每项包含 `tagName`（标签名称）与 `tagDefinePrompt`（标签定义提示词），用于向模型解释每个标签的判定标准。
- **输出控制**：`outputFormat` 可要求模型返回指定 JSON 结构，例如 `请返回如下JSON格式，{"key1":"","key2":""}`，便于下游程序解析。

> **注意**：原始文档未给出 `modelId` 的可选值清单与默认值，也未说明各模型对该轻应用的支持情况。上线前建议以实际调用验证为准，不要假定任意百炼模型均可用。

## 关键参数

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 百炼业务空间唯一标识（路径参数），如 `llm-xx` |
| `content` | string | 是 | 待分析文本 |
| `modelId` | string | 否 | 模型 ID，示例 `qwen-max` |
| `businessType` | string | 否 | 业务类型，示例 `clueMining` |
| `taskDescription` | string | 否 | 任务描述，如「按照标签体系对数据进行打标」 |
| `tags` | array&lt;object&gt; | 否 | 标签体系列表 |
| `tags[].tagName` | string | 否 | 标签名称 |
| `tags[].tagDefinePrompt` | string | 否 | 标签定义提示词 |
| `outputFormat` | string | 否 | 输出格式约束（可要求 JSON） |
| `extraInfo` | string | 否 | 额外信息 |
| `apiKey` | string | 否 | 集成接入的 API 密钥，形如 `sk-xxxx` |

### 返回参数

响应为 `header` + `payload` + `requestId` 三段结构：

- `header`：`event`（事件，如 `task-finished`）、`sessionId`、`taskId`、`traceId`、`errorCode`、`errorMessage`。
- `payload.output.text`：输出摘要/审核结果文本。
- `payload.usage`：`inputTokens`、`outputTokens`、`totalTokens`（long）。
- `requestId`：请求唯一标识，排障时提供给支持人员。

完整字段定义见 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md)。

## 使用方式

### 请求语法

```text
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

`workspaceId` 为路径参数，其余参数随请求传入。

### 调试

可在 OpenAPI Explorer 中直接运行，免去自行计算签名，并可自动生成 SDK 示例代码：

- 调试入口：`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunNetworkContentAudit`

### 返回示例（JSON）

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

> **注意**：上述「正常返回示例」中同时出现 `errorCode: AccessForbidden` 与 `event: task-finished`，属于文档占位值拼接，不代表真实成功响应。实现时应以 `errorCode`/`errorMessage` 是否为空作为成功判据，不要仅依赖 `event` 字段。

### RAM 授权

| 操作 | 访问级别 | 资源类型 | 条件关键字 | 关联操作 |
| --- | --- | --- | --- | --- |
| `quanmiaolightapp:RunNetworkContentAudit` | create | 全部资源（`*`，必选） | 无 | 无 |

在 RAM 权限策略的 `Action` 中写入上述操作即可授权；该接口不支持资源级授权。

> **注意**：授权表将访问级别标为 `create`，而同页说明中访问级别的取值定义为写入（Write）/读取（Read）/列出（List），二者表述不一致。以实际策略中的 `Action` 名称为准即可，无需纠结级别字面值。

## 限制与注意事项

1. **必填项**：`workspaceId` 与 `content` 必填，缺失将导致请求失败。
2. **权限错误**：HTTP 403 + `NoPermission`（`You are not authorized to perform this action, Please check the assignment of the workspaceId.`）通常意味着 `workspaceId` 传错或当前账号/RAM 用户未被授权该业务空间。更多错误码见错误中心 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。
3. **业务类型语义**：`businessType` 示例值为 `clueMining`（线索挖掘），与「网络内容安全审核」场景不完全对应，疑为同系列轻应用共用的参数示例。若无明确取值说明，建议不传该参数。
4. **输出稳定性**：`payload.output.text` 为模型生成文本，即使指定了 `outputFormat`，也应做 JSON 解析容错与字段校验。
5. **计费与配额**：`usage` 中的 token 数列为计费/用量依据；长文本 `content` 与冗长的 `tagDefinePrompt` 都会显著抬高 `inputTokens`。
6. **文档未覆盖项**：原始文档未说明文本长度上限、QPS/并发限制、是否支持流式返回（`header.event` 暗示存在事件机制，但目录页与接口页均未给出流式协议说明）。相关能力需通过实测或工单确认，参见 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md)。
7. **密钥安全**：`apiKey` 示例为明文 `sk-` 字符串，请勿硬编码进客户端或提交到代码仓库，统一走服务端配置或密钥管理服务。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)



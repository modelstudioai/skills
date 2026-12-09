# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本页面汇总百炼平台 QuanMiaoLightApp（全妙轻应用）2024-08-01 版本中「网络内容安全审核」目录下的 API 接口。该目录当前包含一个核心接口 `RunNetworkContentAudit`，用于对网络文本内容进行基于标签体系的安全审核与分类打标。开发者可通过该接口将内容审核能力集成到自有业务系统中。

## 支持的模型与功能

根据 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 文档，该接口支持以下能力：

- **自定义标签体系审核**：通过 `tags` 参数传入标签名称及定义提示词，实现灵活的内容分类打标。
- **模型可选**：通过 `modelId` 指定底层推理模型（如 `qwen-max`），不传时使用默认模型。
- **输出格式控制**：通过 `outputFormat` 指定期望的 JSON 输出结构，便于下游系统解析。
- **任务描述定制**：通过 `taskDescription` 自定义审核任务的 [prompt](prompt.md) 指令。

该接口归属于 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 目录，是全妙轻应用系列的一部分。

## 关键参数

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 百炼业务空间标识，路径参数 |
| `content` | string | 是 | 待审核的文本内容 |
| `modelId` | string | 否 | 推理模型 ID，例如 `qwen-max` |
| `businessType` | string | 否 | 业务类型，例如 `clueMining` |
| `taskDescription` | string | 否 | 任务描述 [prompt](prompt.md) |
| `tags` | array\<object\> | 否 | 标签体系列表，每项含 `tagName` 和 `tagDefinePrompt` |
| `outputFormat` | string | 否 | 期望的输出 JSON 格式模板 |
| `extraInfo` | string | 否 | 额外上下文信息 |
| `apiKey` | string | 否 | 集成接入的 API 密钥 |

### 返回结构

响应为 JSON 对象，核心字段：

- **`header.event`**：事件状态，完成时为 `task-finished`
- **`header.errorCode` / `errorMessage`**：错误信息（正常时为空）
- **`payload.output.text`**：审核结果文本
- **`payload.usage`**：token 消耗统计（`inputTokens`、`outputTokens`、`totalTokens`）
- **`requestId`**：请求唯一标识，用于问题排查

## 使用方式

### 请求语法

```http
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

### 调用示例

```json
{
  "content": "待审核的网络文本内容",
  "modelId": "qwen-max",
  "taskDescription": "请按照标签体系对数据进行安全审核打标。",
  "tags": [
    {
      "tagName": "违规广告",
      "tagDefinePrompt": "包含虚假宣传或违规推广内容"
    },
    {
      "tagName": "正常内容",
      "tagDefinePrompt": "不含任何违规信息的正常文本"
    }
  ],
  "outputFormat": "{\"label\":\"\",\"reason\":\"\"}"
}
```

### 调试与 SDK

可在 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunNetworkContentAudit) 中直接调试该接口，运行成功后自动生成 SDK 代码示例。详细参数说明参见 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md)。

## 权限与授权

调用该接口需要 RAM 权限策略中包含以下 Action：

```
quanmiaolightapp:RunNetworkContentAudit
```

访问级别为 `create`，资源类型为全部资源（不支持资源级授权）。

## 限制和注意事项

- **workspaceId 必须正确**：若 workspaceId 赋值错误，将返回 HTTP 403 错误码 `NoPermission`，需检查业务空间配置。
- **apiKey 非必填但建议传入**：集成场景下应通过 `apiKey` 参数传入有效密钥，确保鉴权通过。
- **标签体系为可选**：不传 `tags` 时，接口行为取决于 `taskDescription` 中的指令；建议明确传入标签以获得结构化输出。
- **输出格式需自行约束**：`outputFormat` 仅为提示性约束，模型输出可能不完全符合预期格式，下游解析时应做容错处理。
- **Token 计费**：每次调用会消耗 token，通过返回的 `usage` 字段可监控用量。

## 来源文档

- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)
- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)



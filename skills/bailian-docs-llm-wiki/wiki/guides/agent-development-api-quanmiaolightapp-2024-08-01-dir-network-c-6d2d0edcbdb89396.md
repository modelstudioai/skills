# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本页面汇总百炼平台全妙轻应用系列中「网络内容安全审核」API（`RunNetworkContentAudit`）的接口规范与使用方式。该接口属于 QuanMiaoLightApp 2024-08-01 版本，用于对文本内容进行基于标签体系的安全审核与分析，支持自定义模型、任务描述和输出格式。开发者可通过 REST API 或 OpenAPI Explorer 快速集成。

## 功能概述

[网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 目录提供单一接口 `RunNetworkContentAudit`，核心能力包括：

- **文本内容审核**：接收待分析文本，按指定标签体系进行分类打标。
- **自定义标签体系**：通过 `tags` 参数传入标签名称及定义提示词，灵活适配不同业务场景。
- **可配置输出格式**：通过 `outputFormat` 指定期望的 JSON 结构，便于下游系统解析。
- **模型可选**：默认使用平台内置模型，也可通过 `modelId` 指定（如 `qwen-max`）。

## 请求规范

### 请求语法

```
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

### 关键参数

根据 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 的定义，参数分为必填和可选两类：

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `workspaceId` | string | **是** | 百炼业务空间唯一标识，路径参数 |
| `content` | string | **是** | 待分析的文本内容 |
| `modelId` | string | 否 | 指定推理模型，如 `qwen-max` |
| `businessType` | string | 否 | 业务类型标识，如 `clueMining` |
| `taskDescription` | string | 否 | 任务描述，指导模型理解审核目标 |
| `tags` | array\<object\> | 否 | 标签体系列表，每项包含 `tagName`（标签名）和 `tagDefinePrompt`（标签定义提示词） |
| `outputFormat` | string | 否 | 期望的输出 JSON 格式模板 |
| `extraInfo` | string | 否 | 额外上下文信息 |
| `apiKey` | string | 否 | 集成接入的 API 密钥 |

### 返回结构

响应为 JSON 对象，主要字段：

```json
{
  "header": {
    "event": "task-finished",
    "sessionId": "...",
    "taskId": "...",
    "traceId": "...",
    "errorCode": "",
    "errorMessage": ""
  },
  "payload": {
    "output": {
      "text": "审核结果文本"
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  },
  "requestId": "..."
}
```

- `header.event` 为 `task-finished` 表示任务完成；出错时通过 `errorCode` / `errorMessage` 获取错误详情。
- `payload.usage` 记录本次调用的 token 消耗，可用于成本核算。

## 使用方式

1. **OpenAPI Explorer 在线调试**：访问 [调试入口](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunNetworkContentAudit)，无需手动计算签名即可测试接口，并自动生成 SDK 代码示例。
2. **SDK / REST 调用**：在 RAM 权限策略中授予 `quanmiaolightapp:RunNetworkContentAudit` 操作权限（访问级别为 create，资源范围为全部资源），然后通过标准阿里云 SDK 发起请求。
3. **获取 workspaceId**：参考百炼控制台的[业务空间管理](https://help.aliyun.com/zh/model-studio/use-workspace)获取对应标识。

## 限制与注意事项

- **权限要求**：调用前必须确保 RAM 用户/角色已被授予 `quanmiaolightapp:RunNetworkContentAudit` 权限，且 `workspaceId` 赋值正确，否则返回 HTTP 403（`NoPermission`）。
- **apiKey 非必填但建议配置**：虽然 `apiKey` 标记为可选，但在实际集成场景中建议显式传入以确保鉴权链路完整。
- **标签体系设计**：`tags` 中的 `tagDefinePrompt` 直接影响审核质量，建议编写清晰、无歧义的标签定义。

> **注意**：[RunNetworkContentAudit 接口文档](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 中正常返回示例的 `errorCode` 字段值为 `AccessForbidden`，这实际上是错误场景的示例值而非正常响应。正常调用成功时 `errorCode` 应为空或不返回，开发者应以 `header.event == "task-finished"` 且无错误码作为成功判断依据。

- **错误排查**：更多错误码可查阅 [QuanMiaoLightApp 错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)



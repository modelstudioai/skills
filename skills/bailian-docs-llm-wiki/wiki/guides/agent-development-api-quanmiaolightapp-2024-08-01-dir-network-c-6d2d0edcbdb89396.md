# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本页面汇总百炼平台轻应用系列中「网络内容安全审核」API（`RunNetworkContentAudit`）的接口规范与使用方式。该接口属于 QuanMiaoLightApp 2024-08-01 版本，用于对文本内容进行基于标签体系的安全审核与分析。开发者可通过此接口实现自定义的内容分类、合规检测等场景。

## 功能概述

[网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 目录下当前包含一个核心接口：

| 接口名称 | 说明 |
|---|---|
| `RunNetworkContentAudit` | 对输入文本执行基于标签体系的内容安全审核，返回分析结果及 token 消耗统计 |

该接口支持通过自定义标签（`tags`）和任务描述（`taskDescription`）灵活定义审核规则，适用于线索挖掘（`clueMining`）等多种业务类型。

## 请求规范

### 请求语法

```
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

### 关键参数

根据 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 的定义，请求参数如下：

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `workspaceId` | string | **是** | 百炼业务空间唯一标识，路径参数 |
| `content` | string | **是** | 待分析的文本内容 |
| `modelId` | string | 否 | 指定模型 ID，如 `qwen-max` |
| `businessType` | string | 否 | 业务类型，如 `clueMining` |
| `taskDescription` | string | 否 | 任务描述，用于指导模型按标签体系打标 |
| `tags` | array\<object\> | 否 | 标签体系列表，每项包含 `tagName`（标签名称）和 `tagDefinePrompt`（标签定义提示词） |
| `outputFormat` | string | 否 | 期望的输出格式，如 JSON 模板 |
| `extraInfo` | string | 否 | 额外补充信息 |
| `apiKey` | string | 否 | 集成接入的 API 密钥 |

### 返回结构

响应为 JSON 对象，主要字段：

- **header**：包含 `event`（事件类型，如 `task-finished`）、`sessionId`、`taskId`、`traceId`，以及错误时的 `errorCode` / `errorMessage`。
- **payload.output.text**：审核结果的输出文本。
- **payload.usage**：token 消耗统计（`inputTokens`、`outputTokens`、`totalTokens`）。
- **requestId**：请求唯一标识，用于问题排查。

## 使用方式

1. **获取 workspaceId**：在百炼控制台的业务空间中获取，参考[获取 workspaceId](https://help.aliyun.com/zh/model-studio/use-workspace)。
2. **在线调试**：可直接在 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunNetworkContentAudit) 中运行接口，自动生成 SDK 代码示例，免去手动计算签名。
3. **RAM 授权**：调用前需确保 RAM 用户/角色具备 `quanmiaolightapp:RunNetworkContentAudit` 权限（访问级别为 `create`，资源范围为全部资源）。

### 请求示例（伪代码）

```json
POST /llm-xx/quanmiao/lightapp/runNetworkContentAudit

{
  "content": "待审核的文本内容",
  "modelId": "qwen-max",
  "businessType": "clueMining",
  "taskDescription": "请按照标签体系对数据进行打标。",
  "tags": [
    { "tagName": "违规广告", "tagDefinePrompt": "包含未经授权的推广信息" },
    { "tagName": "正常内容", "tagDefinePrompt": "不含违规信息的正常文本" }
  ],
  "outputFormat": "{\"label\":\"\",\"reason\":\"\"}"
}
```

## 限制与注意事项

- **必填参数**：`workspaceId` 和 `content` 为必填项，缺少将导致请求失败。
- **权限校验**：HTTP 403 + 错误码 `NoPermission` 表示 workspaceId 赋值有误或权限不足，需检查 RAM 策略配置。更多错误码参见[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
- **模型选择**：`modelId` 为可选参数，未指定时使用默认模型；如需指定，请确认所选模型在轻应用场景下可用。
- **标签体系设计**：`tags` 中的 `tagDefinePrompt` 直接影响审核质量，建议提供清晰、无歧义的标签定义。

> **注意**：[RunNetworkContentAudit 接口文档](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 中返回示例的 `errorCode` 字段值为 `AccessForbidden`，但该值出现在"正常返回示例"中，实际正常响应时 `errorCode` 应为空或不返回。开发时请以 `header.event` 是否为 `task-finished` 且无错误码作为成功判断依据。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)



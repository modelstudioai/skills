# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本页面汇总百炼平台轻应用系列中「网络内容安全审核」API（QuanMiaoLightApp 2024-08-01）的接口说明。该 API 通过 `RunNetworkContentAudit` 接口对文本内容进行基于标签体系的安全审核与打标，适用于开发者将内容审核能力集成到自有应用中。

## 功能概述

[网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 目录下当前包含一个接口：

| 接口 | 说明 |
| --- | --- |
| RunNetworkContentAudit | 轻应用-网络内容审核，对输入文本按自定义标签体系进行分析打标 |

核心能力：
- **自定义标签体系**：通过 `tags` 传入标签名称和定义提示词，由模型按标签对文本打标。
- **任务描述驱动**：通过 `taskDescription` 指定分析任务的自然语言描述。
- **输出格式控制**：通过 `outputFormat` 指定期望的 JSON 输出结构。

## 关键参数

详细定义见 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md)。

### 请求语法

```text
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| workspaceId | string | 是 | 百炼业务空间唯一标识（路径参数），如 `llm-xx` |
| content | string | 是 | 待分析文本 |
| modelId | string | 否 | 模型 ID，示例值 `qwen-max` |
| businessType | string | 否 | 业务类型，示例值 `clueMining` |
| taskDescription | string | 否 | 任务描述，例如"按照标签体系对数据进行打标" |
| tags | array\<object\> | 否 | 标签体系列表，每项含 `tagName`（标签名称）和 `tagDefinePrompt`（标签定义提示词） |
| outputFormat | string | 否 | 输出格式要求，例如 `请返回如下JSON格式，{"key1":"","key2":""}` |
| extraInfo | string | 否 | 额外信息 |
| apiKey | string | 否 | 集成接入的 API 密钥（`sk-` 开头） |

### 返回参数

响应为 JSON 结构，主要字段：

- `header`：消息头，含 `errorCode`、`errorMessage`、`event`（如 `task-finished`）、`sessionId`、`taskId`、`traceId`
- `payload.output.text`：输出摘要文本（审核/打标结果）
- `payload.usage`：token 消耗统计（`inputTokens`、`outputTokens`、`totalTokens`）
- `requestId`：请求唯一标识

正常返回示例：

```json
{
  "header": {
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

> **注意**：官方文档的"正常返回示例"中包含了 `"errorCode": "AccessForbidden"` 和错误信息字段，这与正常响应的语义相矛盾，疑为示例编写疏漏。实际开发中应以 `header.event` 是否为 `task-finished` 及 `errorCode` 是否为空来判断调用是否成功。

## 使用方式

1. **获取 workspaceId**：在百炼控制台的业务空间管理中获取，作为 URL 路径参数传入。
2. **准备 API Key**：获取百炼 API-KEY，通过 `apiKey` 参数传入用于集成接入鉴权。
3. **构造请求**：至少提供 `content`；建议同时提供 `tags` 标签体系和 `taskDescription`，以获得可控的打标结果。
4. **在线调试**：可在 OpenAPI Explorer 中直接运行该接口，免去签名计算，并自动生成 SDK 代码示例：
   `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunNetworkContentAudit`

### RAM 授权

如需通过 RAM 用户或角色调用，需在权限策略中授予以下 Action：

| 操作 | 访问级别 | 资源类型 |
| --- | --- | --- |
| `quanmiaolightapp:RunNetworkContentAudit` | create | 全部资源（`*`，不支持资源级授权） |

无条件关键字和关联操作要求。

## 限制和注意事项

- **必填校验**：`workspaceId` 和 `content` 为必填项，缺失会导致调用失败。
- **权限错误**：HTTP 403 / `NoPermission` 表示无权执行该操作，需检查 `workspaceId` 的赋值是否正确、RAM 授权是否到位。更多错误码参见阿里云错误中心（QuanMiaoLightApp 2024-08-01）。
- **模型选择**：`modelId` 为可选参数，文档示例值为 `qwen-max`；未指定时的默认模型行为文档未明确说明，建议在集成时显式指定。
- **计费相关**：响应中的 `usage` 字段返回 token 消耗，可用于成本核算。
- **输出解析**：即使指定了 `outputFormat`，模型输出仍位于 `payload.output.text` 字符串中，需自行解析 JSON 并做容错处理。

完整的参数示例值和字段说明以 [RunNetworkContentAudit 接口原始文档](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 为准。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)



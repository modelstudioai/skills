# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本页面汇总百炼平台轻应用系列中「网络内容安全审核」API（`RunNetworkContentAudit`）的接口规范与使用方法。该 API 属于 QuanMiaoLightApp 2024-08-01 版本，用于对文本内容进行基于标签体系的安全审核与打标分析。开发者可通过此接口将内容审核能力集成到自有业务系统中。

## 功能概述

[网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 目录下包含一个核心接口：

| 接口名称 | 说明 |
|---|---|
| `RunNetworkContentAudit` | 对输入文本执行网络内容安全审核，支持自定义标签体系和输出格式 |

该接口支持通过指定模型（如 `qwen-max`）驱动审核逻辑，并可结合业务类型、任务描述和自定义标签进行灵活配置。详细参数定义参见 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md)。

## 请求方式

**HTTP 方法：** `POST`

**请求路径：**
```
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

可在 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunNetworkContentAudit) 中直接调试，自动生成 SDK 代码示例。

### RAM 授权

调用前需为 RAM 用户或角色授予以下权限：

| Action | 访问级别 | 资源类型 |
|---|---|---|
| `quanmiaolightapp:RunNetworkContentAudit` | create | 全部资源（必选） |

无条件关键字，无关联操作依赖。

## 关键参数

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `workspaceId` | string | **是** | 百炼业务空间唯一标识，路径参数 |
| `content` | string | **是** | 待审核的文本内容 |
| `modelId` | string | 否 | 驱动审核的模型 ID，例如 `qwen-max` |
| `businessType` | string | 否 | 业务类型，例如 `clueMining` |
| `taskDescription` | string | 否 | 任务描述，用于指导模型按标签体系打标 |
| `tags` | array\<object\> | 否 | 自定义标签体系列表，每项包含 `tagName`（标签名称）和 `tagDefinePrompt`（标签定义提示词） |
| `outputFormat` | string | 否 | 期望的输出格式，例如 `请返回如下JSON格式，{"key1":"","key2":""}` |
| `extraInfo` | string | 否 | 额外补充信息 |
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

- **`header.event`**：事件状态，正常完成时为 `task-finished`。
- **`payload.output.text`**：模型输出的审核结果摘要。
- **`payload.usage`**：本次调用的 token 消耗统计（输入/输出/总计）。
- **`header.errorCode` / `errorMessage`**：出错时返回错误码和描述。

## 使用方式

1. **获取 workspaceId**：在百炼控制台的业务空间设置中获取。
2. **准备 API Key**：参考百炼文档获取 API-KEY。
3. **构造请求**：将待审核文本填入 `content`，按需配置 `tags` 标签体系和 `taskDescription`。
4. **发送 POST 请求**：调用上述路径，解析返回的 `payload.output.text` 获取审核结果。
5. **监控用量**：通过 `payload.usage` 跟踪 token 消耗。

典型场景：传入一段用户生成内容（UGC），配合预定义的违规标签体系（如涉政、色情、广告等），由模型自动判定并输出分类结果。

## 限制与注意事项

- **必填参数**：`workspaceId` 和 `content` 为必填项，缺少将导致请求失败。
- **权限校验**：若返回 HTTP 403 / `NoPermission`，请检查 `workspaceId` 是否正确赋值以及 RAM 权限是否已配置。更多错误码可查阅 [错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
- **模型选择**：`modelId` 为可选参数，未指定时使用平台默认模型；建议根据审核精度需求选择合适的模型。
- **标签体系设计**：`tags` 中的 `tagDefinePrompt` 直接影响审核质量，建议提供清晰、无歧义的标签定义。

> **注意**：[网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 目录页仅列出接口索引，具体参数细节以 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 接口文档为准。如两处描述存在差异，请以接口详情页为权威来源。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)



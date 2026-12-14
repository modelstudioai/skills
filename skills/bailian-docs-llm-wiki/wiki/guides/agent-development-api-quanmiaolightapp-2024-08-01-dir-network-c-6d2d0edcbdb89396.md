# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本文档介绍了百炼平台轻应用系列中的网络内容安全审核 API（`RunNetworkContentAudit`）。该接口允许开发者通过指定模型和标签体系，对文本内容进行自动化分析与打标，适用于线索挖掘、内容合规等场景。

## 功能概述

网络内容安全审核是 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 目录下的核心能力之一。它基于大语言模型，根据用户定义的标签体系（Tag System）对输入文本进行语义分析和分类。开发者可以通过配置 `taskDescription` 和 `tags` 参数，灵活定义审核规则和业务逻辑。

## 关键参数说明

调用 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 接口时，需重点关注以下请求参数：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 百炼业务空间唯一标识，需确保当前账号有权限访问该空间。 |
| `content` | string | 是 | 待分析的目标文本内容。 |
| `modelId` | string | 否 | 指定使用的模型 ID（如 `qwen-max`），若不填则使用默认模型。 |
| `businessType` | string | 否 | 业务类型标识，例如 `clueMining`（线索挖掘）。 |
| `taskDescription` | string | 否 | 任务描述，指导模型如何执行打标操作。 |
| `tags` | array<object> | 否 | 标签体系列表，包含 `tagName`（标签名称）和 `tagDefinePrompt`（标签定义提示词）。 |
| `outputFormat` | string | 否 | 期望的输出格式，支持 JSON 结构定义。 |
| `apiKey` | string | 否 | 集成接入的 API 密钥。 |

## 使用方式与授权

### 1. 请求语法
接口采用 POST 方法，路径如下：
```text
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

### 2. RAM 授权信息
在阿里云 RAM 控制台中，需为子账号或角色授予以下权限才能调用此 API：
*   **Action**: `quanmiaolightapp:RunNetworkContentAudit`
*   **Resource**: `*` (全部资源)
*   **Access Level**: `create`

> **注意**：如果返回 `403 NoPermission` 错误，请检查 `workspaceId` 是否正确赋值，以及当前调用的 AK/SK 是否具备对应业务空间的访问权限。

### 3. 调试建议
推荐直接使用 OpenAPI Explorer 进行在线调试，它可以自动生成 SDK 代码示例并处理签名计算，降低开发门槛。

## 响应结构与限制

成功调用后，接口将返回包含审核结果的结构化数据。主要字段包括：
*   `payload.output.text`: 模型生成的摘要或打标结果文本。
*   `payload.usage`: Token 消耗统计（`inputTokens`, `outputTokens`, `totalTokens`）。
*   `header.event`: 事件状态，通常为 `task-finished`。

**注意事项：**
1.  **Token 计费**：每次调用均会产生 Token 消耗，请在生产环境中监控 `usage` 字段以控制成本。
2.  **标签定义准确性**：`tags` 中的 `tagDefinePrompt` 直接影响模型判断准确率，建议经过充分测试后再上线。
3.  **异步特性**：虽然文档未明确标注异步轮询机制，但涉及 LLM 推理的任务通常耗时较长，建议在客户端设置合理的超时时间。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)



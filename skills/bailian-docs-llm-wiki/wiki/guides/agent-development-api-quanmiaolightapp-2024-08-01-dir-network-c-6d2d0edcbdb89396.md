# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本文档介绍了百炼平台轻应用系列中的网络内容安全审核 API（`RunNetworkContentAudit`）。该接口允许开发者通过指定模型和标签体系，对文本内容进行自动化分析与打标，适用于线索挖掘等场景。开发者需配置业务空间 ID 及待分析内容，即可获取包含摘要文本及 Token 消耗信息的结构化结果。

## 核心功能与适用场景

该 API 主要提供基于大语言模型的内容审核与分类能力。根据 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 的目录结构，此功能是轻应用开发文档中独立的一个模块。它支持自定义标签体系，开发者可以通过传入 `tags` 参数定义具体的审核维度（如敏感词、情感倾向、类别标签等），并配合 `taskDescription` 明确任务目标。

## 关键请求参数

调用 `RunNetworkContentAudit` 接口时，需重点关注以下参数配置：

*   **workspaceId** (必填): 百炼业务空间的唯一标识。
*   **content** (必填): 需要进行审核或分析的原始文本内容。
*   **modelId** (可选): 指定使用的模型 ID，例如 `qwen-max`。若未指定，系统将使用默认模型。
*   **tags** (可选): 标签体系列表，每个标签对象包含 `tagName`（标签名称）和 `tagDefinePrompt`（标签定义提示词），用于指导模型如何识别特定特征。
*   **outputFormat** (可选): 指定输出格式，支持要求模型返回特定的 JSON 结构。
*   **apiKey** (可选): 集成接入所需的 API 密钥。

详细参数定义及示例值请参考 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md)。

## 使用方式与调试

### 请求语法
接口采用 POST 方法，路径为：
```text
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

### 授权信息
调用此 API 需要 RAM 用户或角色具备 `quanmiaolightapp:RunNetworkContentAudit` 权限。该操作属于写入级别（Write），针对全部资源生效。

### 在线调试
阿里云提供了 OpenAPI Explorer 工具，开发者可以直接在控制台运行该接口以验证签名逻辑并生成 SDK 代码示例，无需手动计算签名。具体调试入口可参见 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 中的“调试”章节链接。

## 响应结构与限制

### 返回数据
成功调用后，响应体包含 `header` 和 `payload` 两部分：
*   **header**: 包含事件状态（如 `task-finished`）、会话 ID (`sessionId`)、任务 ID (`taskId`) 以及错误码信息。
*   **payload.output.text**: 模型生成的审核结果或摘要文本。
*   **payload.usage**: 记录本次调用的 Token 消耗情况，包括输入、输出及总 Token 数。

### 常见错误
*   **403 NoPermission**: 通常由 `workspaceId` 赋值错误或当前账号缺乏对应业务空间的权限导致。请检查 RAM 策略及工作空间归属。

> **注意**：虽然文档标题提及“网络内容安全审核”，但参数中包含 `businessType`（如 `clueMining`）和灵活的 `tags` 定义，表明该接口不仅限于传统的安全合规过滤，更侧重于通用的文本分析与打标任务。开发者应根据实际业务需求合理设置提示词，避免将其仅作为单一的安全拦截工具使用。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)



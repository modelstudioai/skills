# security api guide

Security API 为阿里云百炼平台提供 Agent 安全防护数据的查询、统计与告警导出能力。该接口允许开发者通过 RESTful API 获取防护总览、资产分布、安全策略状态以及详细的安全告警日志，从而实现对 Agent 运行环境的实时监控与风险管理。

## 前提条件与认证

在调用 Security API 之前，需满足以下前提条件并完成鉴权配置：

1.  **开通服务**：已开通阿里云百炼服务。
2.  **获取凭证**：创建并获取有效的 API Key。
3.  **确定工作空间 ID**：从百炼控制台右上角下拉菜单中获取 `{workspace_id}`。

所有请求必须通过 HTTP Header 携带 API Key 进行身份验证：

```text
Authorization: Bearer <your-api-key>
```

> **注意**：API Key 具有账号级权限，请妥善保管，严禁在公开渠道分享或提交到代码仓库。更多认证细节请参考 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)。

## Endpoint 结构

API 基地址由工作空间 ID 和地域 ID 拼装而成，当前仅支持 `cn-beijing` 地域：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/security
```

## 核心功能接口

### 1. 查询防护总览

获取最近 24 小时内的防护能力开关状态及各模块的拦截统计。此接口无需入参，返回数据包括内容安全、文件扫描和技能扫描的命中数（hit）与检测总数（scanned）。

*   **接口路径**：`GET /overview`
*   **关键响应字段**：
    *   `capabilities`: 防护能力开关列表（如 `agent_identity`, `content_safety` 等）。
    *   `protection`: 各模块防护覆盖开关（如 `flow_agent`, `mcp` 等）。
    *   `content_safety` / `file_scan` / `skill_scan`: 具体统计对象。

详细字段定义及示例请参见 [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)。

### 2. 查询 Agent 资产

按业务空间统计 Agent 及其挂载资源（模型、工具、技能、知识库等）的数量。该接口以 Agent 为中心，返回去重后的资源计数。

*   **接口路径**：`GET /asset_summary`
*   **说明**：若某项资源取不到值，将返回 `null` 而非 `0`。部分资源（如 `skill` 仅 Managed Agent 支持，`knowledge_base` 仅 Agent 1.0/2.0 支持）可能因 Agent 类型不同而存在差异。

更多信息请参考 [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)。

### 3. 查询安全策略

获取当前工作空间下的安全策略列表。系统固定返回全量 11 条策略，不分页。

*   **接口路径**：`GET /policies`
*   **策略分类 (`risk_domain`)**：
    *   `model_interaction`: 模型交互安全（如内容安全、提示词攻击）。
    *   `runtime_tool`: 运行环境与工具安全（如工具调用、Skills 检测）。
    *   `knowledge_memory`: 知识与记忆安全（如 RAG 投毒、记忆窃取）。
    *   `identity_credential`: 身份与凭证安全。
    *   `config_component`: 配置与组件安全（如基线检查、漏洞检测，通常为免费能力）。

策略详情及取值范围见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。

### 4. 告警管理

#### 查询告警列表
支持游标分页和多维度筛选（风险等级、处置状态、资产类型等）。

*   **接口路径**：`GET /agent_logs`
*   **常用参数**：
    *   `current_page` / `page_size`: 分页控制。
    *   `risk_level`: 筛选 `high` / `medium` / `low`。
    *   `status`: 筛选处置状态（如 `unhandled`, `intercepted`）。
    *   `order_by` / `order`: 排序字段与方向。

#### 查询告警详情
根据 `alert_id` 获取单条告警的详细上下文，包括原始 Prompt、风险描述及处置建议。

*   **接口路径**：`GET /agent_logs/{alert_id}`

#### 导出告警
提交异步导出任务，生成 Excel 文件。流程分为两步：
1.  **提交任务**：`POST /export_agent_logs`，传入筛选条件的 JSON 字符串，获取 `export_id`。
2.  **查询状态**：`GET /export_status?export_id={id}`，轮询直到 `export_status` 为 `success` 且 `link` 非空时下载。

> **注意**：导出接口的 `params` 字段要求传入序列化后的 JSON 字符串，而非嵌套对象，需注意转义处理。

## 错误处理

调用出错时，服务返回包含 `request_id` 的错误结构。排查问题时可使用 `request_id` 定位具体请求。

| 错误码 | HTTP 状态码 | 说明 | 处理建议 |
| :--- | :--- | :--- | :--- |
| `InvalidApiKey` | 401 | API Key 无效或未携带 | 检查 Header 中的 Authorization 字段 |
| `Endpoint.AccessDenied` | 403 | 工作空间不存在或无权限 | 确认 workspace_id 正确且账号有权限 |
| `400` | 400 | 参数校验失败 | 检查 `message` 中的具体原因（如类型错误） |
| `12000093` | 503 | 云安全服务异常 | 稍后重试 |

完整的错误码列表及网关层与服务层错误的区别，请参考 [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)。

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)



# security api guide

Security API 为阿里云百炼平台提供 Agent 安全防护数据的查询、统计与告警导出能力。该接口基于 RESTful 风格，支持通过 HTTP Header 进行鉴权，主要涵盖资产概览、安全策略配置、防护状态监控及告警日志管理等功能模块。开发者可通过此 API 集成安全运营流程，实现对 Agent 运行环境的实时监控与风险处置。

## 前提条件与 Endpoint 配置

调用 Security API 前需满足以下前提：
1. 已开通阿里云百炼服务并创建有效的 [API Key](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)。
2. 获取工作空间 ID（`workspace_id`），可在百炼控制台右上角下拉菜单中查看。

API 基地址根据工作空间和地域拼装，当前仅支持 `cn-beijing` 地域：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/security
```

所有请求必须通过 HTTP Header 携带鉴权信息：

```text
Authorization: Bearer <your-api-key>
```

> **注意**：API Key 具有账号级权限，请妥善保管，严禁在公开渠道分享或提交至代码仓库。若遇到 `InvalidApiKey` (401) 或 `Endpoint.AccessDenied` (403) 错误，通常由网关层直接返回，需检查 Key 有效性及工作空间权限。

## 核心功能接口

### 1. 查询防护总览 (`GET /overview`)

用于获取最近 24 小时内的整体安全防护状态，包括防护能力开关、各模块覆盖情况及拦截统计。

*   **关键响应字段**：
    *   `capabilities`: 防护能力列表（如 `agent_identity`, `content_safety`, `supply_chain_scan` 等）。
    *   `protection`: 各模块防护覆盖开关（如 `flow_agent`, `managed_agent`, `mcp` 等）。
    *   `content_safety` / `file_scan` / `skill_scan`: 包含 `hit`（拦截次数）和 `scanned`（检测总数）的统计对象。

详细字段定义参见 [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)。

### 2. 查询 Agent 资产 (`GET /asset_summary`)

以 Agent 为中心统计挂载资源数量，数据去重处理。

*   **关键响应字段**：
    *   `agent_count`: Agent 总数。
    *   `model` / `tool` / `skill`: 挂载的模型、MCP 工具、技能数量。
    *   `knowledge_base` / `memory`: 知识库与记忆库数量（仅特定版本 Agent 支持）。
    *   `network`: 联网搜索种类数。

> **注意**：若某项资源未挂载或不可用，对应字段返回 `null` 而非 `0`。部分字段（如 `skill`, `knowledge_base`）仅适用于特定类型的 Agent（Managed Agent 或 Agent 1.0/2.0），详见 [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)。

### 3. 查询安全策略 (`GET /policies`)

返回固定的 11 条安全策略列表，不分页。

*   **策略分组 (`risk_domain`)**：
    *   `model_interaction`: 内容安全、提示词攻击、敏感数据外泄。
    *   `runtime_tool`: 工具调用安全、Skills 安全检测、网络防护。
    *   `knowledge_memory`: RAG 数据投毒、记忆窃取。
    *   `identity_credential`: 身份与凭证安全。
    *   `config_component`: 基线检查、漏洞检测（免费策略）。

每条策略包含 `policy_code`、`enabled`（是否启用）和 `free`（是否免费）字段。具体取值映射见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。

### 4. 告警管理与导出

#### 查询告警列表 (`GET /agent_logs`)
支持游标分页及多维度筛选。
*   **常用参数**：
    *   `current_page` / `page_size`: 分页控制。
    *   `risk_level`: 筛选等级 (`high` / `medium` / `low`)。
    *   `status`: 处置状态 (`unhandled` / `handling` / `intercepted`)。
    *   `asset_type`: 资产类型 (`agent` / `tool` / `skill` 等)。
*   **响应结构**：包含 `stats`（总体统计）和 `data`（告警列表）。列表项含 `alert_id`、`risk_name`、`check_time` 等关键字段。

#### 查询告警详情 (`GET /agent_logs/{alert_id}`)
通过 `alert_id` 获取单条告警的详细信息，包括原始 Prompt (`risk_detail`)、处置建议 (`risk_handle`) 及 Trace ID (`event_id`)。

#### 导出告警 (`POST /export_agent_logs`)
提交异步导出任务，返回 `export_id`。
*   **请求体**：`params` 字段需传入序列化为 JSON 字符串的查询参数（非嵌套对象）。

#### 查询导出状态 (`GET /export_status`)
轮询导出进度。
*   **关键字段**：`export_status` (`init` / `exporting` / `success`)、`progress` (0-100)、`link` (Excel 下载链接)。
*   **限制**：仅当 `export_status` 为 `success` 且 `link` 非空时方可下载。

## 错误处理与注意事项

调用出错时，服务返回标准 JSON 错误结构，包含 `request_id` 用于排查问题。

| 错误码 | HTTP 状态 | 说明 | 处理建议 |
| :--- | :--- | :--- | :--- |
| `405` | 405 | 请求方法不支持 | 检查 HTTP Method (GET/POST) |
| `400` | 400 | 参数校验失败 | 检查 `message` 中的具体原因（如类型错误） |
| `InvalidApiKey` | 401 | API Key 无效或未携带 | 重新生成或检查 Header 格式 |
| `Endpoint.AccessDenied` | 403 | 无权限或工作空间不存在 | 确认 `workspace_id` 正确且有访问权限 |
| `12000093` | 503 | 云安全服务异常 | 稍后重试 |
| `12000094` | 503 | 告警查询失败 | 稍后重试 |

> **注意**：鉴权与工作空间路由类错误由网关直接返回，响应结构可能为扁平化格式；业务逻辑错误由服务返回，遵循标准错误结构。排查问题时务必记录 `request_id`。

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)



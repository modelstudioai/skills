# security api guide

Security API 提供阿里云百炼平台 Agent 安全防护数据的查询与告警导出能力，涵盖防护总览、资产统计、安全策略、告警管理及批量导出等功能。所有接口基于 RESTful 风格，通过工作空间级 Endpoint 访问，使用百炼 API Key 鉴权。本文汇总各接口的使用方式、关键参数与注意事项，帮助开发者快速集成。

## 认证与 Endpoint

### 获取 API Key

在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)创建并复制 API Key。所有请求通过 HTTP Header 携带：

```text
Authorization: Bearer <your-api-key>
```

API Key 具有账号级权限，请妥善保管，不要在公开渠道分享或提交到代码仓库。详见[认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)。

### Endpoint 拼装

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `workspace_id`：在百炼控制台右上角下拉菜单获取。
- `region`：当前仅支持 `cn-beijing`。

完整说明见[概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)。

## 可用接口一览

| 分类 | 能力 | 方法 | 路径 |
|------|------|------|------|
| 防护概况 | 查询防护总览 | GET | `/overview` |
| 防护概况 | 查询 Agent 资产 | GET | `/asset_summary` |
| 策略与告警 | 查询安全策略 | GET | `/policies` |
| 策略与告警 | 查询告警列表 | GET | `/agent_logs` |
| 策略与告警 | 查询告警详情 | GET | `/agent_logs/{alert_id}` |
| 策略与告警 | 导出告警 | POST | `/export_agent_logs` |
| 策略与告警 | 查询导出状态 | GET | `/export_status` |

## 防护概况

### 查询防护总览

**GET** `/overview` — 固定查询最近 24 小时数据，无入参。

响应包含：
- `capabilities`：防护能力开关列表（`agent_identity`、`content_safety`、`supply_chain_scan`、`credential_isolation`、`session_lifecycle`）。
- `protection`：各模块防护覆盖开关（`flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`）。
- `content_safety` / `file_scan` / `skill_scan`：统计卡片，各含 `hit`（拦截次数）与 `scanned`（检测总次数）。

详见[查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)。

### 查询 Agent 资产

**GET** `/asset_summary` — 按业务空间统计 Agent 及其挂载资源数量，无入参。以 Agent 为中心，各项为去重后的资源数。

关键响应字段：`agent_count`、`model`、`tool`、`skill`、`knowledge_base`、`memory`、`channel`、`network`、`identity`。取不到的字段返回 `null`，不返回 0。

详见[查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)。

## 安全策略

**GET** `/policies` — 固定返回全量 11 条策略，不分页。

每条策略包含 `policy_code`、`risk_domain`、`enabled`、`free` 四个字段。策略按风险域分组：

| risk_domain | 含义 | 包含策略示例 |
|-------------|------|-------------|
| `model_interaction` | 模型交互安全 | content_safety、prompt_attack、sensitive_data_leak |
| `runtime_tool` | 运行环境与工具安全 | tool_invoke、skill_scan、network_protection |
| `knowledge_memory` | 知识与记忆安全 | rag_poisoning、memory_theft |
| `identity_credential` | 身份与凭证安全 | identity_credential |
| `config_component` | 配置与组件安全 | baseline_check（免费）、vulnerability_scan（免费） |

`free=true` 的策略未开通高级防护时仍生效。详见[查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。

## 告警管理

### 查询告警列表

**GET** `/agent_logs` — 游标分页，支持多维筛选。

关键查询参数：

| 参数 | 类型 | 说明 |
|------|------|------|
| `current_page` | integer | 页码，默认 1 |
| `page_size` | integer | 每页条数，默认 20 |
| `risk_level` | string | `high` / `medium` / `low` |
| `status` | string | 处置状态筛选 |
| `asset_type` | string | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `order_by` | string | 排序字段，默认 `check_time` |
| `order` | string | `asc` / `desc`，默认 `desc` |

响应中 `next_page` 为游标页码，末页返回 `null`；`stats` 包含按等级分组的计数。

### 查询告警详情

**GET** `/agent_logs/{alert_id}` — `alert_id` 取自告警列表，为纯数字字符串。

额外返回 `risk_detail`（Markdown 格式的事件摘要）、`risk_handle`（拦截话术或处置建议）、`event_id`（Trace ID）、`file_name`（仅 Skill 扫描类告警）。

> **注意**：告警详情中 `app_name` 字段实际含义为 Agent 名称，与告警列表中 `app_name`（应用名称）语义不同，开发时请注意区分。

### 导出告警

分两步完成：

1. **提交导出任务** — **POST** `/export_agent_logs`，请求体中 `params` 为列表查询参数序列化的 JSON **字符串**（非嵌套对象），返回 `export_id`。
2. **轮询导出状态** — **GET** `/export_status?export_id={id}`，当 `export_status` 为 `success` 且 `link` 非空时可下载 Excel 文件。

> **注意**：导出接口 `params` 内的字段名使用 PascalCase（如 `CurrentPage`、`RiskLevel`），而告警列表查询参数使用 snake_case（如 `current_page`、`risk_level`），两者命名风格不一致，集成时需做映射。

详见[导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md)和[查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md)。

## 错误处理

错误响应统一包含 `request_id`（与响应头 `x-request-id` 一致），可用于问题排查。

| 错误码 | HTTP 状态码 | 说明 |
|--------|------------|------|
| InvalidApiKey | 401 | API Key 缺失或无效 |
| Endpoint.AccessDenied | 403 | 工作空间不存在或无权限 |
| 400 | 400 | 参数校验失败 |
| 405 | 405 | 请求方法不支持 |
| 12000093 | 503 | 云安全服务异常，稍后重试 |
| 12000094 | 503 | 告警查询失败，稍后重试 |

网关层错误（鉴权/路由类）响应为扁平结构 `{"request_id", "code", "message"}`；业务错误嵌套在 `error` 对象中。详见[Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)。

## 限制与注意事项

- **地域限制**：当前仅支持 `cn-beijing`。
- **防护总览时间窗口**：固定最近 24 小时，不支持自定义时间范围。
- **策略列表**：固定 11 条全量返回，不分页。
- **资产统计空值**：取不到的字段返回 `null` 而非 0，前端展示需做空值处理。
- **导出参数序列化**：`params` 必须为 JSON 字符串，不能传嵌套对象，否则触发 400 错误。
- **API Key 安全**：账号级权限，切勿泄露至客户端代码或公开仓库。

## 来源文档

- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)



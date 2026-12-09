# security api guide

Security API 提供阿里云百炼 Agent 安全防护数据的查询与告警导出能力，覆盖防护总览、Agent 资产统计、安全策略、告警列表/详情及异步导出。所有接口均为只读查询或导出任务提交，统一使用 API Key 鉴权，路径前缀为 `/api/v1/agentstudio/security`。本文汇总各接口的调用方式、关键参数与限制，便于开发者快速集成。

## 前提条件与 Endpoint

调用前需完成以下准备（详见 [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)）：

1. 已开通阿里云百炼并创建 API Key。
2. 获取工作空间 ID（控制台右上角下拉菜单查看）。

API 基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

下文示例中 `$BASE_URL` 即上述完整基地址，`$BAILIAN_API_KEY` 为百炼 API Key。

## 认证

全部请求通过 HTTP Header 携带 API Key（详见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)）：

```text
Authorization: Bearer <your-api-key>
```

API Key 在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)的 **API Key** 页面创建。

> **注意**：API Key 具有账号级权限，请勿在公开渠道分享或提交到代码仓库。建议通过环境变量注入，不要硬编码。

## 可用接口一览

| 能力 | 方法 | 路径 | 分页 |
| --- | --- | --- | --- |
| 查询防护总览 | `GET` | `/overview` | 无（固定最近 24 小时） |
| 查询 Agent 资产 | `GET` | `/asset_summary` | 无入参 |
| 查询安全策略 | `GET` | `/policies` | 无（固定全量 11 条） |
| 查询告警列表 | `GET` | `/agent_logs` | 游标分页 |
| 查询告警详情 | `GET` | `/agent_logs/{alert_id}` | — |
| 导出告警 | `POST` | `/export_agent_logs` | — |
| 查询导出状态 | `GET` | `/export_status` | — |

### 防护概况

**`GET /overview`** —— 固定查询最近 24 小时的防护数据，返回：

- `capabilities`：防护能力开关列表（顺序固定），`key` 取值 `agent_identity`、`content_safety`、`supply_chain_scan`、`credential_isolation`、`session_lifecycle`。
- `protection`：各模块防护覆盖开关，`key` 取值 `flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`。
- `content_safety` / `file_scan` / `skill_scan`：统计卡片，各含 `hit`（拦截或异常次数）与 `scanned`（检测总次数）。顶部汇总扫描总数 = 各项 `scanned` 之和，风险数 = 各项 `hit` 之和。

**`GET /asset_summary`** —— 以 Agent 为中心统计挂载资源数（去重），无入参。字段包括 `agent_count`、`model`、`tool`、`skill`（仅 Managed Agent）、`knowledge_base` / `memory`（仅 Agent 1.0/2.0）、`channel`（排除已删除/已过期）、`network`（仅 `enable_web_search=true` 计入）、`identity`。取不到的字段返回 `null` 而非 `0`。

### 安全策略

**`GET /policies`** —— 固定返回全量 11 条策略，不分页。每条含 `policy_code`、`risk_domain`、`enabled`、`free`。免费策略（`baseline_check`、`vulnerability_scan`）在未开通高级防护时仍生效。

`risk_domain` 分组：`model_interaction`（模型交互）、`runtime_tool`（运行环境与工具）、`knowledge_memory`（知识与记忆）、`identity_credential`（身份与凭证）、`config_component`（配置与组件）。完整策略清单见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。

### 告警查询

**`GET /agent_logs`** —— 游标分页，常用查询参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `current_page` | integer | 页码，默认 1 |
| `page_size` | integer | 每页条数，默认 20 |
| `risk_level` | string | `high` / `medium` / `low` |
| `status` / `status_list` | string / array | 处置状态筛选（单值/多值） |
| `asset_type` | string | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `risk_name` / `app_name` / `vendor` | string | 名称/厂商筛选 |
| `order_by` / `order` | string | 排序字段（默认 `check_time`）与方向（默认 `desc`） |
| `lang` | string | `zh` / `en` |

响应含 `stats`（`total` 及按等级分组数量）、`data`（告警列表）、`next_page`（末页返回 `null`）。列表项关键字段：`alert_id`（纯数字，用于查详情）、`risk_level`、`status`（`unhandled` / `handling` / `intercepted` 等）、`source`（`aiguard` / `Agent-Runtime-Guard` / `cspm` 等）、`check_time` / `handle_time`（毫秒时间戳字符串）。

**`GET /agent_logs/{alert_id}`** —— 查询单条详情，`alert_id` 取自列表。相比列表额外返回 `risk_detail`（原始 Prompt 或 Markdown 格式的事件摘要与攻击模式分析）、`risk_handle`（拦截话术/处置建议）、`event_id`（Trace ID）、`file_name`（仅 Skill 静态扫描类告警返回）。MCP 类风险的 `asset_type` 统一归为 `tool`。

### 告警导出（异步）

导出为两步异步流程：

1. **`POST /export_agent_logs`** 提交任务，请求体：
   - `params`（必填，string）：列表查询参数序列化成的 **JSON 字符串**（非嵌套对象）。
   - `lang`（可选）：建议与列表查询一致。
   
   返回 `export_id`（integer）。
2. **`GET /export_status?export_id=...`** 轮询状态，返回 `export_status`（`init` / `exporting` / `success`）、`progress`（0–100）、`current_count` / `total_count`、`link`（Excel 下载链接）。**仅当 `export_status` 为 `success` 且 `link` 非空时可下载**，未完成或失败时 `link` 为 `null`。

```bash
# 1. 提交导出
curl -X POST "$BASE_URL/export_agent_logs" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"lang":"zh","params":"{\"CurrentPage\":1,\"PageSize\":20,\"RiskLevel\":\"high\",\"OrderBy\":\"CheckTime\",\"Order\":\"desc\"}"}'

# 2. 轮询状态
curl -X GET "$BASE_URL/export_status?export_id=131231" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

> **注意**：导出接口 `params` 内的参数名采用 **PascalCase**（如 `CurrentPage`、`RiskLevel`、`CheckTime`），而告警列表 `GET /agent_logs` 的查询参数采用 **snake_case**（如 `current_page`、`risk_level`、`check_time`）。两者命名风格不一致，序列化时需做映射转换，不能直接复用列表查询的 query string。

## 错误处理

出错时服务返回如下结构，`request_id` 与响应头 `x-request-id` 一致（详见 [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)）：

```json
{
  "type": "error",
  "error": { "code": "405", "message": "请求方法不支持" },
  "request_id": "82a2ff07-d30f-9905-b9d3-fa2d1c122e01"
}
```

常见错误码：

| code | HTTP | 说明 |
| --- | --- | --- |
| 405 | 405 | 请求方法不支持 |
| 400 | 400 | 参数校验失败，`message` 给出具体原因 |
| InvalidApiKey | 401 | 未携带或 API Key 无效（网关层） |
| Endpoint.AccessDenied | 403 | 工作空间不存在或无权限（网关层） |
| BadRequest.IllegalEndpoint | 400 | 工作空间路由无效（网关层） |
| 12000093 | 503 | 云安全服务异常，稍后重试 |
| 12000094 | 503 | 告警查询失败，稍后重试 |

> **注意**：鉴权与工作空间路由类错误由**网关**直接返回，响应结构为扁平的 `{"request_id", "code", "message"}`；业务错误由**服务**返回，错误码位于 `error.code`。客户端解析错误时需兼容这两种结构。排查问题时用 `request_id` 定位具体请求。

## 限制与注意事项

- **地域限制**：Endpoint 当前仅支持 `cn-beijing`。
- **时间窗口**：`/overview` 固定查询最近 24 小时，不可自定义时间范围。
- **策略数量**：`/policies` 固定返回 11 条全量策略，不分页。
- **空值语义**：`/asset_summary` 中取不到的字段返回 `null` 而非 `0`，统计时需区分「无数据」与「零」。
- **导出下载条件**：必须同时满足 `export_status == "success"` 且 `link` 非空，建议轮询直至满足条件再触发下载。
- **参数命名差异**：列表查询与导出任务的参数命名风格不同（见上文注意框），集成时务必转换。

## 来源文档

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
- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)



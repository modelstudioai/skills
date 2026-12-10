# security api guide

Security API 提供百炼 Agent 安全防护数据的查询与告警导出能力，覆盖防护总览、Agent 资产统计、安全策略、告警列表/详情及异步导出。所有接口均为工作空间级只读查询（导出为 POST 提交任务），统一使用百炼 API Key 鉴权，路径前缀为 `/api/v1/agentstudio/security`。本文汇总各接口的调用方式、关键参数与限制，便于快速集成。

## 前提条件与 Endpoint

调用前需完成以下准备（详见 [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)）：

1. 开通阿里云百炼并创建 API Key。
2. 获取工作空间 ID：在百炼控制台右上角下拉菜单查看。

Endpoint 按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

下文示例中 `$BASE_URL` 即上述完整基地址，`$BAILIAN_API_KEY` 为百炼 API Key。

## 认证

采用 API Key 鉴权，所有请求通过 HTTP Header 携带（详见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)）：

```text
Authorization: Bearer <your-api-key>
```

API Key 在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)的 **API Key** 页面创建。

> **注意**：API Key 具有账号级权限，不要提交到代码仓库或在公开渠道分享。建议通过环境变量注入。

## 接口一览

| 接口 | 方法 | 路径 | 说明 |
| --- | --- | --- | --- |
| 防护总览 | GET | `/overview` | 固定查询最近 24 小时 |
| Agent 资产 | GET | `/asset_summary` | 无入参，按工作空间统计 |
| 安全策略 | GET | `/policies` | 固定返回全量 11 条，不分页 |
| 告警列表 | GET | `/agent_logs` | 分页 + 多条件筛选 |
| 告警详情 | GET | `/agent_logs/{alert_id}` | 单条详情 |
| 导出告警 | POST | `/export_agent_logs` | 提交异步导出任务 |
| 导出状态 | GET | `/export_status` | 轮询进度与下载链接 |

### 防护总览

`GET /overview`，无入参，固定统计最近 24 小时。响应包含：

- `capabilities`：防护能力开关列表（顺序固定），`key` 取值：`agent_identity`、`content_safety`、`supply_chain_scan`、`credential_isolation`、`session_lifecycle`。
- `protection`：模块防护覆盖开关，`key` 取值：`flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`。
- `content_safety` / `file_scan` / `skill_scan`：统计卡片，各含 `hit`（拦截或异常次数）与 `scanned`（检测总次数）。顶部汇总扫描总数 = 各项 `scanned` 之和，风险数 = 各项 `hit` 之和。

```bash
curl -X GET "$BASE_URL/overview" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

### Agent 资产统计

`GET /asset_summary`，无入参。以 Agent 为中心统计挂载资源数（去重），字段包括 `agent_count`、`model`、`tool`、`skill`、`knowledge_base`、`memory`、`channel`、`network`、`identity`。注意适用范围差异：

- `skill` 仅 Managed Agent 支持；`knowledge_base`、`memory` 仅 Agent 1.0/2.0。
- `channel` 排除已删除、已过期渠道；`network` 仅计入 `enable_web_search=true` 的模型并按模型去重。
- **取不到的字段返回 `null`，不返回 0**，客户端需做空值处理。

完整字段定义见 [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)。

### 安全策略

`GET /policies`，固定返回全量 11 条策略，不分页。每条含 `policy_code`、`risk_domain`、`enabled`、`free`。**免费策略（`free=true`）在未开通高级防护时仍生效**。

| policy_code | risk_domain | 名称 |
| --- | --- | --- |
| content_safety | model_interaction | 内容安全 |
| prompt_attack | model_interaction | 提示词攻击 |
| sensitive_data_leak | model_interaction | 敏感数据外泄 |
| tool_invoke | runtime_tool | 工具调用安全 |
| skill_scan | runtime_tool | Skills 安全检测 |
| network_protection | runtime_tool | 网络防护 |
| rag_poisoning | knowledge_memory | RAG 数据投毒 |
| memory_theft | knowledge_memory | 记忆窃取 |
| identity_credential | identity_credential | 身份与凭证安全 |
| baseline_check | config_component | 基线检查（免费） |
| vulnerability_scan | config_component | 漏洞检测（免费） |

### 告警列表与详情

`GET /agent_logs` 支持分页与筛选，关键查询参数（详见 [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md)）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `current_page` | integer | 页码，默认 1 |
| `page_size` | integer | 每页条数，默认 20 |
| `risk_level` | string | `high` / `medium` / `low` |
| `status` / `status_list` | string / array | 处置状态单个或批量筛选 |
| `asset_type` | string | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `risk_name` / `app_name` / `vendor` | string | 名称/厂商筛选 |
| `order_by` / `order` | string | 默认 `check_time` / `desc` |
| `lang` | string | `zh` / `en` |

响应含 `stats`（`total` 及按等级分组数量）、`data`（告警数组）、`next_page`（游标页码，末页为 `null`）。翻页请以 `next_page` 为准。

拿到 `alert_id` 后调用 `GET /agent_logs/{alert_id}` 查询详情，额外返回 `risk_detail`（Markdown 格式的事件摘要与攻击模式分析）、`risk_handle`（拦截话术或处置建议）、`event_id`（Trace ID）、`file_name`（仅 Skill 静态扫描类告警返回）等字段。MCP 类风险的 `asset_type` 统一归为 `tool`。时间字段均为**毫秒时间戳字符串**。

```bash
curl -X GET "$BASE_URL/agent_logs?current_page=1&page_size=20&risk_level=high&order_by=check_time&order=desc&lang=zh" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"

curl -X GET "$BASE_URL/agent_logs/4289016" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

### 告警导出（异步两步）

**第一步**：`POST /export_agent_logs` 提交导出任务，导出当前筛选条件对应的全部记录。请求体：

- `params`（string，必填）：列表查询参数序列化后的 **JSON 字符串，不是嵌套对象**。
- `lang`（string，可选）：`zh` / `en`，建议与列表查询一致。

返回 `export_id`（integer）。

**第二步**：`GET /export_status?export_id={id}` 轮询状态。`export_status` 取值 `init` / `exporting` / `success`，配合 `progress`（0–100）、`current_count`、`total_count` 展示进度。**仅当 `export_status=success` 且 `link` 非空时才可下载 Excel**，未完成或失败时 `link` 为 `null`。

```bash
curl -X POST "$BASE_URL/export_agent_logs" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "lang": "zh",
    "params": "{\"CurrentPage\":1,\"PageSize\":20,\"RiskLevel\":\"high\",\"OrderBy\":\"CheckTime\",\"Order\":\"desc\"}"
  }'

curl -X GET "$BASE_URL/export_status?export_id=131231" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

> **注意**：文档间存在参数命名不一致——[查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md)的查询参数为 snake_case（`current_page`、`risk_level`），而 [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md)示例中 `params` 内使用 PascalCase（`CurrentPage`、`RiskLevel`）。集成时请按各接口文档示例分别处理，勿直接复用同一套参数名。

## 错误处理

业务错误响应结构如下，`request_id` 与响应头 `x-request-id` 一致，可用于问题定位：

```json
{
  "type": "error",
  "error": {"code": "405", "message": "请求方法不支持"},
  "request_id": "82a2ff07-d30f-9905-b9d3-fa2d1c122e01"
}
```

常见错误码（完整列表见 [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)）：

| code | HTTP | 说明 | 处理建议 |
| --- | --- | --- | --- |
| 400 | 400 | 参数校验失败，`message` 给出具体原因 | 修正参数 |
| 405 | 405 | 请求方法不支持 | 核对 GET/POST |
| InvalidApiKey | 401 | 未携带或 API Key 无效 | 检查 Header |
| Endpoint.AccessDenied | 403 | 工作空间不存在或无权限 | 核对 workspace_id 与权限 |
| BadRequest.IllegalEndpoint | 400 | 工作空间路由无效 | 核对 Endpoint 拼装 |
| 12000093 | 503 | 云安全服务异常 | 稍后重试 |
| 12000094 | 503 | 告警查询失败 | 稍后重试 |

> **注意**：网关层错误（鉴权、工作空间路由类）返回**扁平结构** `{"request_id", "code", "message"}`，与业务错误的嵌套 `error` 结构不同，客户端解析时需兼容两种格式。

## 限制与注意事项

- **地域限制**：当前仅支持 `cn-beijing`，其他地域不可用。
- **时间窗口**：`/overview` 固定查询最近 24 小时，不支持自定义时间范围。
- **策略接口**：固定 11 条全量返回，无分页参数；策略开关的变更不在本 API 范围内（只读查询）。
- **空值语义**：资产统计取不到的字段返回 `null` 而非 0；导出未完成时 `link` 为 `null`；告警列表末页 `next_page` 为 `null`。
- **导出参数格式**：`params` 必须是 JSON 字符串（双重序列化），传嵌套对象会导致 400 参数校验失败。
- **重试策略**：503 类服务级错误（12000093/12000094）为暂时性故障，建议指数退避重试；排查时保留 `request_id`。

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)



# security api guide

Security API 是阿里云百炼提供的 Agent 安全防护数据查询接口，用于获取防护总览、Agent 资产统计、安全策略状态以及告警的查询与导出。所有接口以工作空间为维度隔离，路径前缀统一为 `/api/v1/agentstudio/security`，采用 API Key 鉴权。本文汇总 Endpoint 拼装、可用接口、关键参数、错误码及调用注意事项。

## 前提条件与认证

调用前需完成以下准备（详见 [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)）：

1. 开通阿里云百炼并创建 API Key。
2. 在控制台右上角下拉菜单获取工作空间 ID（`workspace_id`）。

全部请求通过 HTTP Header 携带 API Key，参见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)：

```text
Authorization: Bearer <your-api-key>
```

API Key 具有账号级权限，请勿在公开渠道分享或提交到代码仓库。配置完成后建议从「查询 Agent 资产」开始验证连通性。

### Endpoint 拼装

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

下文示例中的 `BASE_URL` 均指上述基地址，`BAILIAN_API_KEY` 为百炼 API Key。

## 支持的防护能力与功能

Security API 本身不执行防护动作，而是查询防护配置与结果数据。涉及的防护能力包括：

- **防护能力开关**（`capabilities`）：`agent_identity`（Agent 身份签发）、`content_safety`（内容安全）、`supply_chain_scan`（供应链静态扫描）、`credential_isolation`（凭证隔离）、`session_lifecycle`（Session 生命周期治理）。
- **模块防护覆盖**（`protection`）：`flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`。
- **安全策略**：共 11 条，按 `risk_domain` 分为模型交互安全、运行环境与工具安全、知识与记忆安全、身份与凭证安全、配置与组件安全五组。其中 `baseline_check`（基线检查）与 `vulnerability_scan`（漏洞检测）为免费能力，未开通高级防护时仍生效。

### 可用接口一览

| 分类 | 能力 | 方法 | 路径 |
| --- | --- | --- | --- |
| 防护概况 | 查询防护总览 | GET | `/overview` |
| 防护概况 | 查询 Agent 资产 | GET | `/asset_summary` |
| 策略与告警 | 查询安全策略 | GET | `/policies` |
| 策略与告警 | 查询告警列表 | GET | `/agent_logs` |
| 策略与告警 | 查询告警详情 | GET | `/agent_logs/{alert_id}` |
| 策略与告警 | 导出告警 | POST | `/export_agent_logs` |
| 策略与告警 | 查询导出状态 | GET | `/export_status` |

## 使用方式

### 1. 查询防护总览

`GET /overview` 固定查询最近 24 小时数据，无入参。返回 `capabilities`、`protection` 两组开关列表，以及 `content_safety`、`file_scan`、`skill_scan` 三个统计卡片（各含 `hit` 拦截/异常次数与 `scanned` 检测总次数）。顶部汇总扫描总数为各项 `scanned` 之和，风险数为各项 `hit` 之和。

```bash
curl -X GET "$BASE_URL/overview" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

### 2. 查询 Agent 资产

`GET /asset_summary` 无入参，以 Agent 为中心统计挂载资源数（去重），字段包括 `agent_count`、`model`、`tool`、`skill`、`knowledge_base`、`memory`、`channel`、`network`、`identity`。注意资源适用范围差异：`skill` 仅 Managed Agent 支持，`knowledge_base` 与 `memory` 仅 Agent 1.0/2.0 支持；`network` 仅统计 `enable_web_search=true` 的联网搜索种类。取不到的字段返回 `null` 而非 0。

### 3. 查询安全策略

`GET /policies` 固定返回全量 11 条策略，不分页。每项含 `policy_code`、`risk_domain`、`enabled`、`free`。完整取值见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。

### 4. 查询告警列表

`GET /agent_logs` 采用游标分页，支持多条件筛选。关键查询参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `current_page` | integer | 当前页码，默认 1 |
| `page_size` | integer | 每页条数，默认 20 |
| `risk_level` | string | `high` / `medium` / `low` |
| `status` / `status_list` | string / array | 处置状态单值或批量筛选 |
| `asset_type` | string | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `risk_name` / `app_name` / `vendor` | string | 名称类筛选 |
| `order_by` | string | 排序字段，默认 `check_time` |
| `order` | string | `asc` / `desc`，默认 `desc` |
| `lang` | string | `zh` / `en` |

响应含 `stats`（`total` 及按等级分组数量）、`data`（告警列表）、`next_page`（游标页码，末页返回 `null`）。列表项的 `alert_id` 为纯数字字符串，用于查询详情；`check_time`、`handle_time` 为毫秒时间戳字符串。

```bash
curl -X GET "$BASE_URL/agent_logs?current_page=1&page_size=20&risk_level=high&order_by=check_time&order=desc&lang=zh" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

### 5. 查询告警详情

`GET /agent_logs/{alert_id}`，`alert_id` 取自列表。相比列表额外返回 `risk_detail`（原始 Prompt 或 Markdown 格式的事件摘要与攻击模式分析）、`risk_handle`（拦截话术或处置建议）、`event_id`（即 Trace ID）、`file_name`（仅 Skill 静态扫描类告警返回）。详见 [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md)。

> **注意**：告警详情的响应示例中 `asset_type` 取值为 `app`，而列表接口的 `asset_type` 枚举为 `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel`，两者不一致。文档另说明「MCP 统一归为 `tool`」。集成时应对 `asset_type` 做宽松解析，不要强校验为固定枚举。

### 6. 导出告警并轮询状态

导出为异步两步流程：

1. `POST /export_agent_logs` 提交任务，返回 `export_id`。请求体中 `params` 为**列表查询参数序列化后的 JSON 字符串**（非嵌套对象），`lang` 建议与列表查询一致。
2. `GET /export_status?export_id=...` 轮询状态。`export_status` 取值 `init` / `exporting` / `success`，配合 `progress`（0-100）、`current_count`、`total_count` 判断进度。**仅当 `export_status` 为 `success` 且 `link` 非空时**方可下载 Excel。

```bash
curl -X POST "$BASE_URL/export_agent_logs" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "lang": "zh",
    "params": "{\"CurrentPage\":1,\"PageSize\":20,\"RiskLevel\":\"high\",\"OrderBy\":\"CheckTime\",\"Order\":\"desc\"}"
  }'
```

> **注意**：导出接口 `params` 内的字段命名为大驼峰（如 `CurrentPage`、`RiskLevel`、`OrderBy`），而告警列表查询参数为下划线小写（如 `current_page`、`risk_level`、`order_by`）。两处命名风格不同，构造导出请求时不能直接复用列表的 query 参数键名，需按导出示例的大驼峰格式序列化。

## 错误码与处理

出错时业务服务返回如下结构，`request_id` 与响应头 `x-request-id` 一致：

```json
{
  "type": "error",
  "error": { "code": "405", "message": "请求方法不支持" },
  "request_id": "82a2ff07-d30f-9905-b9d3-fa2d1c122e01"
}
```

常见错误码（详见 [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)）：

| code | HTTP | 说明 |
| --- | --- | --- |
| 405 | 405 | 请求方法不支持 |
| 400 | 400 | 参数校验失败，`message` 给出具体原因 |
| InvalidApiKey | 401 | 未携带或 API Key 无效（网关层） |
| Endpoint.AccessDenied | 403 | 工作空间不存在或无权限（网关层） |
| BadRequest.IllegalEndpoint | 400 | 工作空间路由无效（网关层） |
| 12000093 | 503 | 云安全服务异常，稍后重试 |
| 12000094 | 503 | 告警查询失败，稍后重试 |

> **注意**：网关层错误（鉴权、工作空间路由）返回扁平结构 `{"request_id", "code", "message"}`，而业务错误返回嵌套的 `error.code` 结构。客户端解析错误时需兼容两种响应形态，不能假定统一结构。

排查问题时使用 `request_id` 定位具体请求；503 类服务级错误可稍后重试。

## 限制与注意事项

- **地域限制**：Endpoint 当前仅支持 `cn-beijing`，其他地域不可用。
- **时间窗口**：`/overview` 固定查询最近 24 小时，无法自定义时间范围。
- **分页差异**：`/policies` 与 `/asset_summary`、`/overview` 均无分页；`/agent_logs` 为游标分页，依赖 `next_page` 判断是否到达末页（`null` 表示末页）。
- **空值语义**：资产统计取不到的字段返回 `null` 而非 0；导出未完成或失败时 `link` 为 `null`，需先校验状态再下载。
- **导出参数序列化**：`params` 必须是 JSON 字符串而非对象，且键名为大驼峰，务必与列表查询的下划线命名区分。
- **权限与安全**：API Key 为账号级凭证，妥善保管；工作空间不存在或无权限会返回 403。

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)




# security api guide

Security API 提供百炼 Agent 安全防护数据的查询与告警导出能力，覆盖防护总览、Agent 资产统计、安全策略、告警列表/详情以及异步导出。所有接口位于 `/api/v1/agentstudio/security` 路径下，使用百炼 API Key 鉴权，当前仅支持 `cn-beijing` 地域。本文汇总各接口的调用方式、关键参数与常见错误处理，便于开发者快速集成。

## 前提条件与 Endpoint

调用前需完成以下准备（详见 [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)）：

1. 开通阿里云百炼并创建 API Key。
2. 在百炼控制台右上角下拉菜单获取工作空间 ID（`workspace_id`）。

API 基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

下文示例中的 `BASE_URL` 均指上述完整基地址，`BAILIAN_API_KEY` 为百炼 API Key。

## 认证

全部请求通过 HTTP Header 携带 API Key（详见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)）：

```text
Authorization: Bearer <your-api-key>
```

API Key 在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)的 **API Key** 页面创建并复制。

> **注意**：API Key 具有账号级权限，请妥善保管，不要在公开渠道分享或提交到代码仓库。配置完成后建议从「查询 Agent 资产」开始验证连通性。

## 接口一览

| 分组 | 能力 | 方法 | 路径 |
| --- | --- | --- | --- |
| 防护概况 | 查询防护总览 | `GET` | `/overview` |
| 防护概况 | 查询 Agent 资产 | `GET` | `/asset_summary` |
| 策略与告警 | 查询安全策略 | `GET` | `/policies` |
| 策略与告警 | 查询告警列表 | `GET` | `/agent_logs` |
| 策略与告警 | 查询告警详情 | `GET` | `/agent_logs/{alert_id}` |
| 策略与告警 | 导出告警 | `POST` | `/export_agent_logs` |
| 策略与告警 | 查询导出状态 | `GET` | `/export_status` |

## 防护概况

### 查询防护总览 `GET /overview`

固定查询**最近 24 小时**数据，无入参。返回防护能力开关、各模块防护覆盖开关与拦截统计（详见 [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)）。

```bash
curl -X GET "$BASE_URL/overview" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

响应字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `capabilities` | array | 防护能力开关列表，顺序固定，每项含 `key` 与 `enabled` |
| `protection` | array | 各模块防护覆盖开关列表，结构同 `capabilities` |
| `content_safety` | object | 内容安全统计，含 `hit`（拦截/异常次数）与 `scanned`（检测总次数） |
| `file_scan` | object | 文件扫描统计，含 `hit` 与 `scanned` |
| `skill_scan` | object | 技能扫描统计，含 `hit` 与 `scanned` |

- `capabilities.key` 取值：`agent_identity`（Agent 身份签发）、`content_safety`（内容安全）、`supply_chain_scan`（供应链静态扫描）、`credential_isolation`（凭证隔离）、`session_lifecycle`（Session 生命周期治理）。
- `protection.key` 取值：`flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`。
- 顶部汇总：扫描总数 = 各项 `scanned` 之和；风险数 = 各项 `hit` 之和。

### 查询 Agent 资产 `GET /asset_summary`

按业务空间统计 Agent 及其挂载资源数量，无入参。**以 Agent 为中心**，各项为挂载到 Agent 上的资源数（去重），详见 [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `agent_count` | integer | Agent 总数（Managed Agent 与 Agent 1.0/2.0 之和） |
| `model` | integer | 挂载模型数（去重） |
| `tool` | integer | 挂载 MCP 工具数（去重） |
| `skill` | integer | 挂载技能数（去重，仅 Managed Agent 支持） |
| `knowledge_base` | integer | 挂载知识库数（去重，仅 Agent 1.0/2.0） |
| `memory` | integer | 挂载记忆库数（去重，仅 Agent 1.0/2.0） |
| `channel` | integer | 发布渠道数（排除已删除、已过期） |
| `network` | integer | 联网搜索种类数（按模型去重，仅 `enable_web_search=true` 计入） |
| `identity` | integer | 人设种类数（按名称去重） |

> **注意**：取不到的字段返回 `null`，**不返回 0**。解析时需区分「无数据」与「计数为零」。

## 策略与告警

### 查询安全策略 `GET /policies`

固定返回全量 **11 条策略，不分页**（详见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)）。每条含 `policy_code`、`risk_domain`、`enabled`、`free`。`free=true` 的免费策略在未开通高级防护时仍生效。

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

`risk_domain` 分组含义：`model_interaction`（模型交互安全）、`runtime_tool`（运行环境与工具安全）、`knowledge_memory`（知识与记忆安全）、`identity_credential`（身份与凭证安全）、`config_component`（配置与组件安全）。

### 查询告警列表 `GET /agent_logs`

游标分页，支持按风险等级、处置状态、资产类型等筛选（详见 [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md)）。

查询参数（均可选）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `current_page` | integer | 当前页码，默认 1 |
| `page_size` | integer | 每页条数，默认 20 |
| `risk_level` | string | `high` / `medium` / `low` |
| `status` | string | 处置状态筛选 |
| `status_list` | array | 处置状态批量筛选（多值） |
| `risk_name` | string | 风险名称筛选 |
| `app_name` | string | 应用名称筛选 |
| `asset_type` | string | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `vendor` | string | 厂商筛选 |
| `order_by` | string | 排序字段，默认 `check_time` |
| `order` | string | `asc` / `desc`，默认 `desc` |
| `lang` | string | `zh` / `en` |

```bash
curl -X GET "$BASE_URL/agent_logs?current_page=1&page_size=20&risk_level=high&order_by=check_time&order=desc&lang=zh" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

响应结构：`stats`（`total` 及 `high`/`medium`/`low` 分组数量）、`data`（告警数组）、`next_page`（游标页码，末页返回 `null`）。列表项关键字段：`alert_id`（纯数字字符串，用于查详情）、`risk_level`、`risk_name`、`risk_desc`、`asset_type`、`asset_name`、`app_id`、`app_name`、`agent_name`、`status`（`unhandled`/`handling`/`intercepted` 等）、`source`（`aiguard`/`Agent-Runtime-Guard`/`cspm` 等）、`check_time`、`handle_time`（均为毫秒时间戳字符串）。

### 查询告警详情 `GET /agent_logs/{alert_id}`

入参 `alert_id` 取自告警列表（详见 [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md)）。相比列表，详情额外返回：

- `risk_detail`：原始 Prompt 或风险详情，Markdown 格式的事件摘要与攻击模式分析。
- `risk_handle`：拦截话术或处置建议。
- `event_id`：事件标识，即 Trace ID。
- `file_name`：Skill 文件名，仅 Skill 静态扫描类告警返回。

其中 `asset_type` 为风险节点类型，**MCP 统一归为 `tool`**。

> **注意**：告警详情文档中 `app_name` 字段释义为「Agent 名称」，而告警列表文档中 `app_name` 释义为「应用名称」，两处描述不一致；同时详情响应示例出现 `asset_type: "app"`，不在列表接口列出的 `asset_type` 枚举内。集成时建议以实际返回值为准，并对未知枚举做兼容处理。

### 导出告警 `POST /export_agent_logs`

提交异步导出任务，导出当前筛选条件对应的全部记录，返回 `export_id`（详见 [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md)）。

请求体：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `lang` | string | 可选 | `zh` / `en`，建议与列表查询一致 |
| `params` | string | 必填 | 列表查询参数序列化成的 **JSON 字符串**（非嵌套对象） |

```bash
curl -X POST "$BASE_URL/export_agent_logs" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "lang": "zh",
    "params": "{\"CurrentPage\":1,\"PageSize\":20,\"RiskLevel\":\"high\",\"OrderBy\":\"CheckTime\",\"Order\":\"desc\"}"
  }'
```

> **注意**：`params` 内的键名使用大驼峰（`CurrentPage`、`PageSize`、`RiskLevel`、`OrderBy`、`Order`），与 `GET /agent_logs` 查询参数的下划线命名（`current_page`、`page_size`、`risk_level`…）不同。构造导出请求时不能直接复用列表查询的参数键名，需按导出示例的大驼峰形式序列化。

### 查询导出状态 `GET /export_status`

入参 `export_id`（integer，必填），取自导出接口返回值（详见 [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md)）。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `export_status` | string | `init` / `exporting` / `success` |
| `progress` | integer | 进度百分比，0–100 |
| `current_count` | integer | 当前已导出条数 |
| `total_count` | integer | 任务记录总数 |
| `link` | string | Excel 下载链接，未完成或失败时为 `null` |
| `message` | string | 结果提示，成功时固定为 `success` |

**仅当 `export_status` 为 `success` 且 `link` 非空时可下载。** 典型流程：提交导出 → 轮询 `export_status` → 状态成功后取 `link` 下载 Excel。

## 错误码与排查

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
| 400 | 400 | 参数校验失败，`message` 给出具体原因（如 `参数类型错误: page_size`） |
| InvalidApiKey | 401 | 未携带或 API Key 无效（网关层） |
| Endpoint.AccessDenied | 403 | 工作空间不存在或无权限（网关层） |
| BadRequest.IllegalEndpoint | 400 | 工作空间路由无效（网关层） |

服务级错误码：

| 错误码 | HTTP | 说明 | 处理建议 |
| --- | --- | --- | --- |
| 12000093 | 503 | 云安全服务异常 | 对应能力暂时不可用，稍后重试 |
| 12000094 | 503 | 告警查询失败 | 稍后重试 |

> **注意**：鉴权与工作空间路由类错误由**网关**直接返回，响应结构为扁平的 `{"request_id", "code", "message"}`；业务错误由**服务**返回，错误码位于 `error.code`。两类响应结构不同，客户端解析时需分别处理。排查问题时可用 `request_id` 定位具体请求。

## 限制与注意事项小结

- **地域限制**：当前仅支持 `cn-beijing`，Endpoint 中的 `region` 不可替换为其他地域。
- **时间窗口**：`/overview` 固定查询最近 24 小时，不支持自定义时间范围。
- **分页差异**：`/policies` 固定全量 11 条不分页；`/agent_logs` 为游标分页，依据 `next_page` 判断是否末页（`null` 表示末页）。
- **空值语义**：资产统计取不到的字段返回 `null` 而非 0；导出 `link`、`handle_time` 等在未就绪时为 `null`。
- **命名一致性**：列表查询参数（下划线）与导出 `params`（大驼峰）命名风格不同，需分别构造。
- **下载条件**：导出文件仅在 `export_status=success` 且 `link` 非空时可下载，需轮询状态。

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)




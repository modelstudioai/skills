# security api guide

Security API 是百炼 Agent 安全防护的数据查询接口集合，提供防护总览、Agent 资产统计、安全策略、安全告警的查询以及告警导出能力。所有接口均为工作空间维度的只读查询（导出为异步任务提交），不涉及模型推理调用。本文汇总 Endpoint 拼装、鉴权、各接口参数与响应字段，以及调用中的限制与已知不一致点。

## 接口一览

路径前缀统一为 `/api/v1/agentstudio/security`，详见 [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)。

| 功能 | 方法 | 路径 | 分页 |
| --- | --- | --- | --- |
| 查询防护总览 | GET | `/overview` | 无（固定最近 24 小时） |
| 查询 Agent 资产 | GET | `/asset_summary` | 无入参 |
| 查询安全策略 | GET | `/policies` | 无（固定 11 条全量） |
| 查询告警列表 | GET | `/agent_logs` | 有 |
| 查询告警详情 | GET | `/agent_logs/{alert_id}` | 无 |
| 导出告警 | POST | `/export_agent_logs` | 异步任务 |
| 查询导出状态 | GET | `/export_status` | 无 |

## 前提条件与 Endpoint

1. 已开通阿里云百炼并创建 API Key。
2. 获取工作空间 ID：百炼控制台右上角下拉菜单查看。
3. 按工作空间与地域拼装基地址：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `workspace_id`：工作空间 ID。
- `region`：地域 ID，**当前仅支持 `cn-beijing`**。

下文示例中 `BASE_URL` 即上述基地址，`BAILIAN_API_KEY` 为百炼 API Key。

## 认证

采用 API Key 鉴权，所有请求通过 HTTP Header 携带（见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)）：

```text
Authorization: Bearer <your-api-key>
```

API Key 在百炼控制台的 **API Key** 页面创建。API Key 具有账号级权限，不要提交到代码仓库或公开分享，建议通过环境变量注入。

## 接口详解

### 查询防护总览 `GET /overview`

固定查询最近 24 小时，无入参。返回防护能力开关、模块覆盖开关与拦截统计（[查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)）。

```bash
curl -X GET "$BASE_URL/overview" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

响应 `data` 字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `capabilities` | array | 防护能力开关，顺序固定，每项含 `key`、`enabled` |
| `protection` | array | 各模块防护覆盖开关，结构同上 |
| `content_safety` | object | 内容安全统计，含 `hit`、`scanned` |
| `file_scan` | object | 文件扫描统计，含 `hit`、`scanned` |
| `skill_scan` | object | 技能扫描统计，含 `hit`、`scanned` |

- `capabilities.key`：`agent_identity`（Agent 身份签发）、`content_safety`（内容安全）、`supply_chain_scan`（供应链静态扫描）、`credential_isolation`（凭证隔离）、`session_lifecycle`（Session 生命周期治理）。
- `protection.key`：`flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`。
- 汇总口径：扫描总数 = 各项 `scanned` 之和；风险数 = 各项 `hit` 之和。

### 查询 Agent 资产 `GET /asset_summary`

按业务空间统计 Agent 及其挂载资源数量，无入参。统计以 Agent 为中心，各项为挂载到 Agent 上的资源数（去重）。

| 字段 | 说明 |
| --- | --- |
| `agent_count` | Agent 总数（Managed Agent 与 Agent 1.0/2.0 之和） |
| `model` | 挂载模型数（去重） |
| `tool` | 挂载 MCP 工具数（去重） |
| `skill` | 挂载技能数（去重，仅 Managed Agent） |
| `knowledge_base` | 挂载知识库数（去重，仅 Agent 1.0/2.0） |
| `memory` | 挂载记忆库数（去重，仅 Agent 1.0/2.0） |
| `channel` | 发布渠道数（排除已删除、已过期） |
| `network` | 联网搜索种类数（按模型去重，仅 `enable_web_search=true` 计入） |
| `identity` | 人设种类数（按名称去重） |

所有字段为 integer；**取不到的字段返回 `null`，不返回 0**，客户端做空值判断时不要直接用 `0` 兜底。

### 查询安全策略 `GET /policies`

固定返回全量 11 条策略，不分页（[查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)）。每项含 `policy_code`、`risk_domain`、`enabled`、`free`。`free=true` 的免费策略在未开通高级防护时仍然生效。

| policy_code | risk_domain | 名称 |
| --- | --- | --- |
| `content_safety` | `model_interaction` | 内容安全 |
| `prompt_attack` | `model_interaction` | 提示词攻击 |
| `sensitive_data_leak` | `model_interaction` | 敏感数据外泄 |
| `tool_invoke` | `runtime_tool` | 工具调用安全 |
| `skill_scan` | `runtime_tool` | Skills 安全检测 |
| `network_protection` | `runtime_tool` | 网络防护 |
| `rag_poisoning` | `knowledge_memory` | RAG 数据投毒 |
| `memory_theft` | `knowledge_memory` | 记忆窃取 |
| `identity_credential` | `identity_credential` | 身份与凭证安全 |
| `baseline_check` | `config_component` | 基线检查（免费） |
| `vulnerability_scan` | `config_component` | 漏洞检测（免费） |

`risk_domain` 语义：模型交互安全 / 运行环境与工具安全 / 知识与记忆安全 / 身份与凭证安全 / 配置与组件安全。

### 查询告警列表 `GET /agent_logs`

支持按风险等级、处置状态、资产类型等筛选（[查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md)）。

查询参数（均可选）：

| 参数 | 类型 | 默认 / 取值 |
| --- | --- | --- |
| `current_page` | integer | 当前页码，默认 1 |
| `page_size` | integer | 每页条数，默认 20 |
| `risk_level` | string | `high` / `medium` / `low` |
| `status` | string | 处置状态 |
| `status_list` | array | 处置状态批量筛选（多值） |
| `risk_name` | string | 风险名称 |
| `app_name` | string | 应用名称 |
| `asset_type` | string | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `vendor` | string | 厂商 |
| `order_by` | string | 排序字段，默认 `check_time` |
| `order` | string | `asc` / `desc`，默认 `desc` |
| `lang` | string | `zh` / `en` |

响应 `data` 包含：`stats`（`total` 与 `high`/`medium`/`low` 分组数量）、`data`（告警数组）、`next_page`（下一页页码，末页为 `null`）。

列表项关键字段：`alert_id`（纯数字字符串，用于查详情）、`risk_level`、`risk_name`、`risk_desc`、`asset_type`、`asset_name`、`app_id`、`app_name`、`agent_name`、`status`（`unhandled` / `handling` / `intercepted` 等）、`source`（`aiguard` / `Agent-Runtime-Guard` / `cspm` 等）、`check_time`、`handle_time`（均为毫秒时间戳字符串，可能为 `null`）。

```bash
curl -X GET "$BASE_URL/agent_logs?current_page=1&page_size=20&risk_level=high&order_by=check_time&order=desc&lang=zh" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

> **注意**：文档将该接口描述为"游标分页"，但入参实际是 `current_page` + `page_size` 的页码分页，`next_page` 返回的是下一页页码。实现时按页码分页处理，并以 `next_page` 是否为 `null` 判断终止，不要假设存在游标 token。

### 查询告警详情 `GET /agent_logs/{alert_id}`

路径参数 `alert_id` 必填，取自告警列表。相比列表项，详情额外返回：

- `risk_detail`：原始 Prompt 或风险详情，Markdown 格式的事件摘要与攻击模式分析。
- `risk_handle`：拦截话术或处置建议。
- `event_id`：事件标识，即 Trace ID，可用于链路排查。
- `file_name`：Skill 文件名，仅 Skill 静态扫描类告警返回，其余为 `null`。

```bash
curl -X GET "$BASE_URL/agent_logs/4289016" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

> **注意**：详情文档中 `asset_type` 的示例值为 `app`，而列表接口的 `asset_type` 枚举为 `agent`/`tool`/`skill`/`knowledge_base`/`memory`/`channel`（MCP 统一归为 `tool`）；同时详情把 `app_name` 释义为"Agent 名称"，列表释义为"应用名称"。字段语义以实际返回为准，展示层建议对未知 `asset_type` 做兜底分支，不要硬编码枚举校验。

### 导出告警 `POST /export_agent_logs`

提交异步导出任务，导出当前筛选条件对应的全部记录，返回 `export_id`（integer）用于查询进度（[导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md)）。

请求体：

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `lang` | string | 否 | `zh` / `en`，建议与列表查询一致 |
| `params` | string | 是 | 列表查询参数序列化后的 **JSON 字符串**，不是嵌套对象 |

```bash
curl -X POST "$BASE_URL/export_agent_logs" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "lang": "zh",
    "params": "{\"CurrentPage\":1,\"PageSize\":20,\"RiskLevel\":\"high\",\"OrderBy\":\"CheckTime\",\"Order\":\"desc\"}"
  }'
```

> **注意**：`params` 内的键名在示例中为大驼峰（`CurrentPage`、`PageSize`、`RiskLevel`、`OrderBy`、`Order`，排序字段值为 `CheckTime`），与 `/agent_logs` 查询参数的下划线命名（`current_page`、`page_size`、`risk_level`、`order_by=check_time`）不一致。直接把列表查询串转成 JSON 传入可能不生效，需按导出示例的命名构造，并在导出后核对记录总数是否与列表 `stats.total` 一致。

### 查询导出状态 `GET /export_status`

查询参数 `export_id`（integer，必填）。响应字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `export_status` | string | `init` / `exporting` / `success` |
| `progress` | integer | 进度百分比 0–100 |
| `current_count` | integer | 已导出条数 |
| `total_count` | integer | 任务记录总数 |
| `link` | string | Excel 下载链接，未完成或失败时为 `null` |
| `message` | string | 结果提示，成功时固定为 `success` |

**仅当 `export_status == "success"` 且 `link` 非空时才可下载**。建议轮询该接口直至终态，并对 `progress` 长时间不变的情况设置超时退出。

## 错误处理

业务错误响应结构如下，`request_id` 与响应头 `x-request-id` 一致（[Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)）：

```json
{
  "type": "error",
  "error": {"code": "405", "message": "请求方法不支持"},
  "request_id": "82a2ff07-d30f-9905-b9d3-fa2d1c122e01"
}
```

| code | HTTP | 说明 |
| --- | --- | --- |
| `405` | 405 | 请求方法不支持 |
| `400` | 400 | 参数校验失败，`message` 给出具体原因（如 `参数类型错误: page_size`） |
| `InvalidApiKey` | 401 | 未携带或 API Key 无效（网关层） |
| `Endpoint.AccessDenied` | 403 | 工作空间不存在或无权限（网关层） |
| `BadRequest.IllegalEndpoint` | 400 | 工作空间路由无效（网关层） |
| `12000093` | 503 | 云安全服务异常，能力暂时不可用，稍后重试 |
| `12000094` | 503 | 告警查询失败，稍后重试 |

> **注意**：鉴权与工作空间路由类错误由网关直接返回，结构是扁平的 `{"request_id", "code", "message"}`；业务错误由服务返回，错误码在 `error.code` 中。客户端解析错误时需兼容两种结构，不能只读 `error.code`。

排查问题时保留 `request_id` / `x-request-id` 用于定位；503 类错误建议指数退避重试。

## 限制与注意事项

- **地域限制**：Endpoint 的 `region` 当前仅支持 `cn-beijing`，其他地域拼装的域名会触发网关路由错误。
- **只读能力**：本组接口不提供策略开关、告警处置等写操作，`enabled`、`status` 等字段仅用于读取展示，配置变更需在控制台完成。
- **时间窗口固定**：`/overview` 固定统计最近 24 小时，不支持自定义时间范围；需要更长周期的数据请通过 `/agent_logs` 筛选并导出。
- **无分页接口**：`/policies` 固定返回 11 条、`/asset_summary` 无入参，传入分页参数无意义。
- **空值语义**：资产统计取不到的字段返回 `null` 而非 `0`；时间字段为毫秒时间戳字符串，`handle_time` 未处置时为 `null`。
- **导出为异步**：提交后必须轮询 `/export_status`，`link` 为 `null` 时不可下载；导出条件与列表条件的命名差异见上文注意项。
- **调用顺序建议**：完成鉴权与 Endpoint 配置后，先调用 `/asset_summary` 或 `/overview` 验证连通性与工作空间权限，再接入告警查询与导出链路。

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)



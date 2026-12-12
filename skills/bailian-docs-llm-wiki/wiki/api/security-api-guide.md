# security api guide

Security API 是百炼 Agent Studio 的安全防护数据查询接口集合，提供 Agent 资产统计、防护总览、安全策略状态、告警查询与告警导出能力。所有接口均为只读查询（导出为提交任务），统一使用百炼 API Key 鉴权，路径前缀为 `/api/v1/agentstudio/security`。本文汇总各接口的路径、参数、响应结构与调用注意事项，接口索引见 [Security API](../../raw/application-api-reference/security-api-guide.md)。

## 接口一览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/asset_summary` | Agent 及挂载资源数量统计，无入参 |
| GET | `/overview` | 防护总览，固定统计最近 24 小时 |
| GET | `/policies` | 安全策略列表，固定 11 条，不分页 |
| GET | `/agent_logs` | 告警列表，支持筛选与分页 |
| GET | `/agent_logs/{alert_id}` | 单条告警详情 |
| POST | `/export_agent_logs` | 提交告警导出任务 |
| GET | `/export_status` | 查询导出进度与下载链接 |

## 前提条件与 Endpoint

1. 已开通阿里云百炼并创建 API Key。
2. 在百炼控制台右上角下拉菜单获取工作空间 ID。

基地址按工作空间与地域拼装（详见 [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)）：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `region` 当前**仅支持 `cn-beijing`**。
- 下文示例中 `BASE_URL` 即上述基地址，`BAILIAN_API_KEY` 为百炼 API Key。

## 认证

所有请求通过 HTTP Header 携带 API Key（见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)）：

```text
Authorization: Bearer <your-api-key>
```

API Key 在百炼控制台 **API Key** 页面创建。API Key 具有账号级权限，不要提交到代码仓库或公开分享。

## 资产与防护状态

### 查询 Agent 资产

`GET /asset_summary`，无入参。以 Agent 为中心统计挂载资源数（去重），字段见 [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)。

| 字段 | 说明 |
| --- | --- |
| `agent_count` | Agent 总数（Managed Agent + Agent 1.0/2.0） |
| `model` / `tool` | 挂载模型数 / MCP 工具数（去重） |
| `skill` | 技能数，仅 Managed Agent |
| `knowledge_base` / `memory` | 知识库数 / 记忆库数，仅 Agent 1.0/2.0 |
| `channel` | 发布渠道数（排除已删除、已过期） |
| `network` | 联网搜索种类数，按模型去重，仅 `enable_web_search=true` 计入 |
| `identity` | 人设种类数，按名称去重 |

```bash
curl -X GET "$BASE_URL/asset_summary" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

> **注意**：取不到的字段返回 `null` 而非 `0`，客户端聚合时需做空值判断。

### 查询防护总览

`GET /overview`，**固定查询最近 24 小时，不支持自定义时间范围**。响应结构见 [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)：

- `capabilities`：防护能力开关数组，顺序固定，每项 `{key, enabled}`。`key` 取值：`agent_identity`、`content_safety`、`supply_chain_scan`、`credential_isolation`、`session_lifecycle`。
- `protection`：模块覆盖开关数组，结构同上。`key` 取值：`flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`。
- `content_safety` / `file_scan` / `skill_scan`：统计卡片，各含 `hit`（拦截或异常次数）与 `scanned`（检测总次数）。

顶部汇总口径：扫描总数 = 各项 `scanned` 之和，风险数 = 各项 `hit` 之和。

### 查询安全策略

`GET /policies`，固定返回全量 11 条，不分页。每项含 `policy_code`、`risk_domain`、`enabled`、`free`。完整取值见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。

| risk_domain | policy_code |
| --- | --- |
| `model_interaction` | `content_safety`、`prompt_attack`、`sensitive_data_leak` |
| `runtime_tool` | `tool_invoke`、`skill_scan`、`network_protection` |
| `knowledge_memory` | `rag_poisoning`、`memory_theft` |
| `identity_credential` | `identity_credential` |
| `config_component` | `baseline_check`（免费）、`vulnerability_scan`（免费） |

`free=true` 的策略在未开通高级防护时仍然生效；其余策略需开通后才会实际拦截。

> **注意**：`/overview` 的 `capabilities`（5 项能力开关）与 `/policies` 的 `policy_code`（11 条策略）是两套不同粒度的枚举，不存在一一对应关系，不要互相映射。

## 告警查询与导出

### 查询告警列表

`GET /agent_logs`，参数与响应字段见 [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md)。

常用查询参数（均可选）：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `current_page` / `page_size` | 1 / 20 | 页码与每页条数 |
| `risk_level` | — | `high` / `medium` / `low` |
| `status` / `status_list` | — | 处置状态，单值 / 多值 |
| `risk_name` / `app_name` / `vendor` | — | 名称类筛选 |
| `asset_type` | — | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `order_by` / `order` | `check_time` / `desc` | 排序字段与方向 |
| `lang` | — | `zh` / `en` |

响应：`stats`（`total` 与 `high`/`medium`/`low` 分组数量）、`data`（告警数组）、`next_page`（末页为 `null`）。列表项关键字段：`alert_id`（纯数字字符串，详情查询主键）、`risk_level`、`risk_name`、`asset_type`、`asset_name`、`app_id`、`app_name`、`agent_name`、`status`（`unhandled`/`handling`/`intercepted` 等）、`source`（`aiguard`/`Agent-Runtime-Guard`/`cspm` 等）、`check_time`、`handle_time`（均为**毫秒时间戳字符串**）。

```bash
curl -X GET "$BASE_URL/agent_logs?current_page=1&page_size=20&risk_level=high&order_by=check_time&order=desc&lang=zh" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

> **注意**：文档描述为"游标分页"，但入参实际是 `current_page` + `page_size` 的页码分页，`next_page` 返回的是下一页页码。建议按页码递增遍历，以 `next_page` 为 `null` 作为终止条件，不要按不透明游标语义实现。

### 查询告警详情

`GET /agent_logs/{alert_id}`，`alert_id` 取自列表。相比列表额外返回（见 [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md)）：

- `risk_detail`：原始 Prompt 或风险详情，Markdown 格式的事件摘要与攻击模式分析。
- `risk_handle`：拦截话术或处置建议。
- `event_id`：事件标识，即 Trace ID，可用于链路排查。
- `file_name`：Skill 文件名，仅 Skill 静态扫描类告警返回，其余为 `null`。

MCP 类风险的 `asset_type` 统一归为 `tool`。

> **注意**：详情文档将 `app_name` 描述为"Agent 名称"，而列表文档中 `app_name` 为"应用名称"，且详情响应示例出现了枚举外的 `asset_type: "app"`。以列表定义为准，客户端对 `asset_type` 做未知值兜底，展示名称时优先使用 `asset_name` / `agent_name`。

### 导出告警

`POST /export_agent_logs`，导出当前筛选条件对应的**全部记录**（不受分页限制），返回 `export_id`。请求体见 [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md)：

- `lang`（可选）：`zh` / `en`，建议与列表查询一致。
- `params`（必填）：列表查询参数序列化后的 **JSON 字符串**，不是嵌套对象。

```bash
curl -X POST "$BASE_URL/export_agent_logs" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "lang": "zh",
    "params": "{\"CurrentPage\":1,\"PageSize\":20,\"RiskLevel\":\"high\",\"OrderBy\":\"CheckTime\",\"Order\":\"desc\"}"
  }'
```

> **注意**：导出接口示例中的 `params` 使用 PascalCase 键名（`CurrentPage`、`RiskLevel`、`OrderBy=CheckTime`），与列表接口的 snake_case（`current_page`、`risk_level`、`order_by=check_time`）不一致。两处命名风格需按各自文档分别构造，不要直接复用同一份参数字典；若导出结果与列表筛选不符，优先核对键名大小写。

### 查询导出状态

`GET /export_status?export_id={id}`，`export_id` 为整数，取自导出接口返回值。响应字段见 [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md)：

| 字段 | 说明 |
| --- | --- |
| `export_status` | `init` / `exporting` / `success` |
| `progress` | 进度百分比 0–100 |
| `current_count` / `total_count` | 已导出条数 / 总条数 |
| `link` | Excel 下载链接，未完成或失败时为 `null` |
| `message` | 结果提示，成功时固定为 `success` |

推荐流程：提交导出 → 轮询 `export_status` → 仅当 `export_status == "success"` **且** `link` 非空时下载。

## 错误码与处理

错误响应结构（见 [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)）：

```json
{
  "type": "error",
  "error": {"code": "405", "message": "请求方法不支持"},
  "request_id": "82a2ff07-d30f-9905-b9d3-fa2d1c122e01"
}
```

`request_id` 与响应头 `x-request-id` 一致，排查问题时以此定位请求。

| code | HTTP | 说明 / 处理 |
| --- | --- | --- |
| `InvalidApiKey` | 401 | 未携带或 API Key 无效（网关层） |
| `Endpoint.AccessDenied` | 403 | 工作空间不存在或无权限（网关层） |
| `BadRequest.IllegalEndpoint` | 400 | 工作空间路由无效，检查 `workspace_id` 与 `region`（网关层） |
| `400` | 400 | 参数校验失败，`message` 给出具体原因 |
| `405` | 405 | 请求方法不支持，注意导出为 POST、其余为 GET |
| `12000093` | 503 | 云安全服务异常，对应能力暂不可用，稍后重试 |
| `12000094` | 503 | 告警查询失败，稍后重试 |

> **注意**：网关层错误（鉴权、工作空间路由）返回**扁平结构** `{"request_id", "code", "message"}`，业务错误才是嵌套的 `error.code`。错误解析需同时兼容两种结构，否则 401/403 会被漏判。

## 限制与注意事项

- **地域限制**：仅 `cn-beijing`，Endpoint 中的 `workspace_id` 必须与 API Key 所属账号有权限的工作空间一致。
- **时间窗口**：`/overview` 固定最近 24 小时，无时间参数；需要历史数据请通过告警列表与导出获取。
- **分页**：`/policies` 与 `/asset_summary` 不分页；`/agent_logs` 默认每页 20 条。
- **空值语义**：多处字段（资产统计、`link`、`handle_time`、`file_name`、`next_page`）以 `null` 表示"无数据/未完成"，不要按 `0` 或空字符串处理。
- **时间格式**：`check_time`、`handle_time` 为毫秒时间戳的字符串类型，需先转数值再格式化。
- **导出**：`params` 必须是 JSON 字符串；导出为异步任务，需轮询状态，`link` 为 Excel 下载地址。
- **安全**：API Key 为账号级凭证，建议通过环境变量注入（如示例中的 `BAILIAN_API_KEY`），避免硬编码。

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)



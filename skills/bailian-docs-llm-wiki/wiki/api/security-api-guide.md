# security api guide

Security API 是百炼 Agent Studio 的安全防护数据查询接口集合，提供防护总览、Agent 资产统计、安全策略、安全告警查询与告警导出能力。所有接口位于 `/api/v1/agentstudio/security` 路径前缀下，使用百炼 API Key 鉴权，当前仅支持 `cn-beijing` 地域。本文汇总各接口的路径、参数、调用流程与已知限制，便于开发者快速集成。

## 前提条件与 Endpoint

1. 已开通阿里云百炼并创建 API Key。
2. 获取工作空间 ID（控制台右上角下拉菜单查看）。
3. 按工作空间与地域拼装基地址：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，当前仅支持 `cn-beijing`

详细的前置说明见 [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)。下文示例中的 `$BASE_URL` 均指上述基地址。

## 认证

全部请求通过 HTTP Header 携带 API Key：

```text
Authorization: Bearer <your-api-key>
```

API Key 在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)的 **API Key** 页面创建。API Key 具有账号级权限，不要提交到代码仓库或公开分享。获取与使用细节见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)。

## 接口一览

| 功能 | 方法与路径 | 入参 | 说明 |
| --- | --- | --- | --- |
| 查询 Agent 资产 | `GET /asset_summary` | 无 | 按业务空间统计 Agent 及挂载资源数（去重） |
| 查询防护总览 | `GET /overview` | 无 | 固定统计最近 24 小时 |
| 查询安全策略 | `GET /policies` | 无 | 固定返回 11 条策略，不分页 |
| 查询告警列表 | `GET /agent_logs` | 查询参数 | 分页 + 多维筛选 |
| 查询告警详情 | `GET /agent_logs/{alert_id}` | 路径参数 | 单条告警的完整事件信息 |
| 导出告警 | `POST /export_agent_logs` | JSON 请求体 | 提交异步导出任务 |
| 查询导出状态 | `GET /export_status` | `export_id` | 轮询进度与下载链接 |

### 资产统计（/asset_summary）

以 Agent 为中心统计挂载资源，字段包括 `agent_count`、`model`、`tool`、`skill`、`knowledge_base`、`memory`、`channel`、`network`、`identity`。其中 `skill` 仅 Managed Agent 支持，`knowledge_base` / `memory` 仅 Agent 1.0/2.0 支持；`network` 仅计入 `enable_web_search=true` 的模型。取不到的字段返回 `null` 而非 0，客户端需做空值判断。详见 [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)。

### 防护总览（/overview）

返回三类数据：

- `capabilities`：防护能力开关，`key` 取值为 `agent_identity`、`content_safety`、`supply_chain_scan`、`credential_isolation`、`session_lifecycle`。
- `protection`：模块防护覆盖开关，`key` 取值为 `flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`。
- `content_safety` / `file_scan` / `skill_scan`：统计卡片，各含 `hit`（拦截或异常次数）与 `scanned`（检测总次数）。

汇总扫描总数 = 各项 `scanned` 之和，风险数 = 各项 `hit` 之和。字段定义见 [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)。

### 安全策略（/policies）

每条策略含 `policy_code`、`risk_domain`、`enabled`、`free`。`free=true` 的策略（`baseline_check`、`vulnerability_scan`）在未开通高级防护时仍生效。

| risk_domain | policy_code |
| --- | --- |
| `model_interaction` | `content_safety`、`prompt_attack`、`sensitive_data_leak` |
| `runtime_tool` | `tool_invoke`、`skill_scan`、`network_protection` |
| `knowledge_memory` | `rag_poisoning`、`memory_theft` |
| `identity_credential` | `identity_credential` |
| `config_component` | `baseline_check`（免费）、`vulnerability_scan`（免费） |

完整取值与示例见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。

## 关键参数

### 告警列表查询参数（GET /agent_logs）

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `current_page` | integer | 1 | 当前页码 |
| `page_size` | integer | 20 | 每页条数 |
| `risk_level` | string | — | `high` / `medium` / `low` |
| `status` | string | — | 处置状态，如 `unhandled` / `handling` / `intercepted` |
| `status_list` | array | — | 处置状态批量筛选 |
| `risk_name` | string | — | 风险名称 |
| `app_name` | string | — | 应用名称 |
| `asset_type` | string | — | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `vendor` | string | — | 厂商 |
| `order_by` | string | `check_time` | 排序字段 |
| `order` | string | `desc` | `asc` / `desc` |
| `lang` | string | — | `zh` / `en` |

响应结构为 `data.stats`（`total` 与按等级分组数量）、`data.data`（告警数组）、`data.next_page`（末页为 `null`）。列表项的 `alert_id` 为纯数字字符串，用于详情查询；`check_time` / `handle_time` 为**毫秒时间戳字符串**。

> **注意**：[查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) 将分页描述为"游标分页"，但实际入参是 `current_page` / `page_size` 的页码分页，仅出参保留了 `next_page`。集成时按页码分页实现，并以 `next_page` 是否为 `null` 判断终止。

### 告警详情（GET /agent_logs/{alert_id}）

相比列表额外返回：

- `risk_detail`：原始 Prompt 或风险详情，Markdown 格式的事件摘要与攻击模式分析。
- `risk_handle`：拦截话术或处置建议。
- `event_id`：事件标识，即 Trace ID，可用于链路排查。
- `file_name`：Skill 文件名，仅 Skill 静态扫描类告警返回，其余为 `null`。

> **注意**：详情文档中 `app_name` 释义为"Agent 名称"，而列表文档中为"应用名称"；详情响应示例的 `asset_type` 为 `app`，不在列表筛选枚举内（MCP 统一归为 `tool`）。字段语义以实际返回为准，不要对 `asset_type` 做严格枚举校验。参见 [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md)。

### 导出请求体（POST /export_agent_logs）

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `lang` | string | 否 | `zh` / `en`，建议与列表查询一致 |
| `params` | string | 是 | 列表查询参数序列化后的 **JSON 字符串**，不是嵌套对象 |

返回 `export_id`（integer），用于查询进度。

> **注意**：[导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) 的示例中 `params` 内部使用大驼峰键名（`CurrentPage`、`PageSize`、`RiskLevel`、`OrderBy`、`Order`），与列表接口的下划线命名不一致。构造导出参数时按导出示例的大驼峰写法，不要直接复用列表查询的 query 对象。

### 导出状态（GET /export_status）

必填 `export_id`。返回 `export_status`（`init` / `exporting` / `success`）、`progress`（0–100）、`current_count`、`total_count`、`link`、`message`。**仅当 `export_status=success` 且 `link` 非空时才可下载** Excel 文件；未完成或失败时 `link` 为 `null`。

## 使用方式

典型集成流程：资产盘点 → 防护态势 → 策略核对 → 告警拉取 → 详情下钻 → 批量导出。

```bash
BASE_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/security"

# 1. 资产与防护态势
curl -X GET "$BASE_URL/asset_summary" -H "Authorization: Bearer $BAILIAN_API_KEY"
curl -X GET "$BASE_URL/overview"      -H "Authorization: Bearer $BAILIAN_API_KEY"
curl -X GET "$BASE_URL/policies"      -H "Authorization: Bearer $BAILIAN_API_KEY"

# 2. 拉取高危告警
curl -X GET "$BASE_URL/agent_logs?current_page=1&page_size=20&risk_level=high&order_by=check_time&order=desc&lang=zh" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"

# 3. 下钻单条告警
curl -X GET "$BASE_URL/agent_logs/4289016" -H "Authorization: Bearer $BAILIAN_API_KEY"

# 4. 提交导出任务（params 为 JSON 字符串）
curl -X POST "$BASE_URL/export_agent_logs" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "lang": "zh",
    "params": "{\"CurrentPage\":1,\"PageSize\":20,\"RiskLevel\":\"high\",\"OrderBy\":\"CheckTime\",\"Order\":\"desc\"}"
  }'

# 5. 轮询导出状态，success 且 link 非空后下载
curl -X GET "$BASE_URL/export_status?export_id=131231" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

导出为异步任务，建议以固定间隔轮询 `export_status`，用 `progress` / `current_count` 展示进度，避免高频请求。

## 错误处理

业务错误响应结构（`request_id` 与响应头 `x-request-id` 一致）：

```json
{
  "type": "error",
  "error": { "code": "405", "message": "请求方法不支持" },
  "request_id": "82a2ff07-d30f-9905-b9d3-fa2d1c122e01"
}
```

| code | HTTP | 说明 |
| --- | --- | --- |
| 405 | 405 | 请求方法不支持 |
| 400 | 400 | 参数校验失败，`message` 给出具体原因（如 `参数类型错误: page_size`） |
| InvalidApiKey | 401 | 未携带或 API Key 无效（网关层） |
| Endpoint.AccessDenied | 403 | 工作空间不存在或无权限（网关层） |
| BadRequest.IllegalEndpoint | 400 | 工作空间路由无效（网关层） |
| 12000093 | 503 | 云安全服务异常，稍后重试 |
| 12000094 | 503 | 告警查询失败，稍后重试 |

> **注意**：网关层错误（鉴权、工作空间路由）返回**扁平结构** `{"request_id", "code", "message"}`，业务错误返回嵌套的 `error.code`。错误解析需兼容两种结构，详见 [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)。

## 限制与注意事项

- **地域限制**：Endpoint 仅支持 `cn-beijing`，`workspace_id` 错误会触发 `BadRequest.IllegalEndpoint` 或 `Endpoint.AccessDenied`。
- **时间窗口固定**：`/overview` 固定统计最近 24 小时，不支持自定义时间范围；需要历史数据请通过告警列表与导出获取。
- **只读接口**：本组接口均为查询/导出，不提供策略开关的写入能力，`enabled` 变更需在控制台完成。
- **策略数量固定**：`/policies` 固定返回 11 条，不分页；客户端不要硬编码条数，按 `policy_code` 匹配。
- **空值语义**：资产统计取不到的字段返回 `null` 而非 0；`handle_time`、`file_name`、`link` 等字段在特定状态下为 `null`，需做空值保护。
- **时间格式**：`check_time` / `handle_time` 为毫秒时间戳的字符串类型，需先转数值再格式化。
- **导出参数一致性**：导出的筛选条件应与列表查询保持等价（含 `lang`），否则导出结果与页面所见不一致。
- **凭证安全**：API Key 为账号级权限，建议通过环境变量或密钥管理服务注入，避免明文落盘。

## 来源文档

- [Security API](../../raw/application-api-reference/security-api-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-guide)
- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-overview)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-authentication)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-errors)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-protection-overview)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-policies)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alerts)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-alert-detail)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-export-status)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security-api-assets)



# security api guide

Security API 是阿里云百炼提供的 Agent 安全防护数据查询接口，用于获取防护总览、Agent 资产统计、安全策略状态以及告警的查询与导出。所有接口均为只读或异步任务型（GET 查询 + POST 提交导出），路径前缀统一为 `/api/v1/agentstudio/security`。本文汇总接入方式、各接口的关键参数与调用注意事项。

## 前提条件与 Endpoint

调用前需完成两件事：开通百炼并创建 API Key；在控制台右上角下拉菜单获取工作空间 ID。详见 [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)。

基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/security
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

下文示例中的 `$BASE_URL` 均指该地址。

## 认证

采用 API Key 鉴权，所有请求通过 HTTP Header 携带：

```text
Authorization: Bearer <your-api-key>
```

API Key 在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)的 **API Key** 页面创建。Key 具有账号级权限，不要提交到代码仓库或在公开渠道分享。完整说明见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)。

## 接口一览

| 方法 | 路径 | 用途 | 分页 |
| --- | --- | --- | --- |
| GET | `/overview` | 防护总览（固定最近 24 小时） | 无 |
| GET | `/asset_summary` | Agent 及挂载资源数量统计 | 无入参 |
| GET | `/policies` | 安全策略列表（固定 11 条全量） | 不分页 |
| GET | `/agent_logs` | 告警列表，支持多条件筛选 | 游标分页 |
| GET | `/agent_logs/{alert_id}` | 单条告警详情 | — |
| POST | `/export_agent_logs` | 提交告警导出任务 | — |
| GET | `/export_status` | 查询导出进度与下载链接 | — |

### 防护总览 `/overview`

返回三类信息：

- `capabilities`：防护能力开关，`key` 取值为 `agent_identity`、`content_safety`、`supply_chain_scan`、`credential_isolation`、`session_lifecycle`，顺序固定。
- `protection`：模块覆盖开关，`key` 取值为 `flow_agent`、`managed_agent`、`knowledge_base`、`memory`、`mcp`、`external_agent`。
- `content_safety` / `file_scan` / `skill_scan`：统计卡片，各含 `hit`（拦截或异常次数）与 `scanned`（检测总次数）。顶部汇总扫描总数 = 各项 `scanned` 之和，风险数 = 各项 `hit` 之和。

时间窗口固定为最近 24 小时，无法通过参数调整。字段定义见 [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)。

### Agent 资产 `/asset_summary`

以 Agent 为中心统计去重后的挂载资源数：`agent_count`、`model`、`tool`、`skill`、`knowledge_base`、`memory`、`channel`、`network`、`identity`。

几个易踩坑的口径：

- `skill` 仅 Managed Agent 支持；`knowledge_base`、`memory` 仅 Agent 1.0/2.0 支持。
- `channel` 排除已删除、已过期渠道；`network` 仅统计 `enable_web_search=true` 且按模型去重。
- **取不到的字段返回 `null`，不是 0**，客户端做空值判断时不要直接参与算术运算。

### 安全策略 `/policies`

固定返回 11 条策略，每项含 `policy_code`、`risk_domain`、`enabled`、`free`。`free=true` 的策略（`baseline_check`、`vulnerability_scan`）在未开通高级防护时仍然生效。

`risk_domain` 分五组：`model_interaction`、`runtime_tool`、`knowledge_memory`、`identity_credential`、`config_component`。策略与分组的对应关系见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。

### 告警列表 `/agent_logs`

常用查询参数（全部可选）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `current_page` | integer | 页码，默认 1 |
| `page_size` | integer | 每页条数，默认 20 |
| `risk_level` | string | `high` / `medium` / `low` |
| `status` / `status_list` | string / array | 处置状态，单值或批量 |
| `asset_type` | string | `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel` |
| `risk_name` / `app_name` / `vendor` | string | 名称类筛选 |
| `order_by` / `order` | string | 默认 `check_time` / `desc` |
| `lang` | string | `zh` / `en` |

响应中 `stats` 给出 `total` 与按等级分组数量，`data` 为告警数组，`next_page` 为下一页游标，末页返回 `null`。列表项的 `alert_id` 为纯数字字符串，用于查详情；`check_time`、`handle_time` 均为**毫秒时间戳字符串**。

```bash
curl -X GET "$BASE_URL/agent_logs?current_page=1&page_size=20&risk_level=high&order_by=check_time&order=desc&lang=zh" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

> **注意**：[查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md) 描述为"游标分页"，但入参是 `current_page` + `page_size` 的页码式分页，出参又用 `next_page` 表示游标。翻页请以响应中的 `next_page` 为准（为 `null` 即终止），不要自行按 `total / page_size` 推算页数。

### 告警详情 `/agent_logs/{alert_id}`

在列表字段基础上增加：

- `risk_detail`：原始 Prompt 或风险详情，Markdown 格式的事件摘要与攻击模式分析，渲染时注意转义。
- `risk_handle`：拦截话术或处置建议。
- `event_id`：事件标识，即 Trace ID，可用于串联链路排查。
- `file_name`：仅 Skill 静态扫描类告警返回，其余为 `null`。

MCP 类风险在 `asset_type` 中统一归为 `tool`。

> **注意**：[查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md) 的字段表将 `app_name` 注释为"Agent 名称"，而列表示例中 `app_name` 为应用名、`agent_name` 才是 Agent 名；详情响应示例里 `asset_type` 取值 `app` 也不在列表文档给出的枚举内。以实际返回为准，展示层建议对未知 `asset_type` 做兜底。

### 导出告警 `/export_agent_logs` 与 `/export_status`

两步异步流程：POST 提交任务拿到 `export_id`（integer），再轮询 GET `/export_status?export_id=...`。

请求体只有两个字段：

- `lang`（可选）：`zh` / `en`，建议与列表查询保持一致。
- `params`（必填）：**列表查询参数序列化后的 JSON 字符串**，不是嵌套对象。

```bash
curl -X POST "$BASE_URL/export_agent_logs" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "lang": "zh",
    "params": "{\"CurrentPage\":1,\"PageSize\":20,\"RiskLevel\":\"high\",\"OrderBy\":\"CheckTime\",\"Order\":\"desc\"}"
  }'
```

导出状态字段：`export_status`（`init` / `exporting` / `success`）、`progress`（0–100）、`current_count`、`total_count`、`link`（Excel 下载链接）、`message`。**仅当 `export_status` 为 `success` 且 `link` 非空时才可下载**，任务未完成或失败时 `link` 为 `null`。参见 [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md)。

> **注意**：导出接口示例中 `params` 内部使用大驼峰键名（`CurrentPage`、`RiskLevel`、`OrderBy`、`CheckTime`），而 `/agent_logs` 查询参数使用下划线小写（`current_page`、`risk_level`、`order_by`、`check_time`）。两处命名不一致，直接把列表 query 序列化后塞进 `params` 可能导致筛选条件失效，建议按导出示例的大驼峰形式构造并验证导出条数。

## 错误处理

业务错误响应结构如下，`request_id` 与响应头 `x-request-id` 一致：

```json
{
  "type": "error",
  "error": { "code": "405", "message": "请求方法不支持" },
  "request_id": "82a2ff07-d30f-9905-b9d3-fa2d1c122e01"
}
```

| code | HTTP | 说明 |
| --- | --- | --- |
| `405` | 405 | 请求方法不支持 |
| `400` | 400 | 参数校验失败，`message` 给出具体原因 |
| `InvalidApiKey` | 401 | 未携带或 API Key 无效（网关层） |
| `Endpoint.AccessDenied` | 403 | 工作空间不存在或无权限（网关层） |
| `BadRequest.IllegalEndpoint` | 400 | 工作空间路由无效（网关层） |
| `12000093` | 503 | 云安全服务异常，稍后重试 |
| `12000094` | 503 | 告警查询失败，稍后重试 |

> **注意**：网关层错误（鉴权、工作空间路由）返回的是扁平结构 `{"request_id", "code", "message"}`，没有 `type` 和 `error` 包装；业务错误才有 `error.code`。解析时需兼容两种结构，详见 [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)。

## 限制与注意事项

- **地域限制**：Endpoint 仅支持 `cn-beijing`，其他地域拼装的地址会触发 `BadRequest.IllegalEndpoint`。
- **只读为主**：本组接口不提供策略开关、告警处置等写操作，`enabled`、`status` 等字段仅供读取，配置变更需在控制台完成。
- **固定窗口与固定条数**：`/overview` 固定最近 24 小时，`/policies` 固定 11 条不分页，不要传分页参数。
- **空值语义**：资产统计缺失字段返回 `null` 而非 0；时间字段为毫秒时间戳字符串，需显式转换。
- **导出为异步任务**：需轮询 `/export_status`，建议设置退避间隔与超时上限，避免高频轮询。
- **排障**：保留 `request_id`（或响应头 `x-request-id`）用于定位请求；告警侧可用 `event_id`（Trace ID）关联运行时链路。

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



# security api guide

Security API 提供 Agent 安全防护数据的查询与告警导出能力，覆盖防护概况、资产统计、策略配置、告警列表及详情等核心安全运营场景。所有接口均基于工作空间隔离，通过 API Key 鉴权，基地址为 `/api/v1/agentstudio/security`。开发者需先完成工作空间 ID 获取与 API Key 配置，方可调用。

## 支持的模型/功能

Security API 不涉及模型推理，而是面向 Agent 安全治理的**数据服务型 API**，提供以下五类功能：

- **防护概况**：实时获取防护能力开关状态、模块覆盖情况及拦截统计（如内容安全、文件扫描、技能扫描）。详见 [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)。
- **Agent 资产统计**：按业务空间聚合 Agent 及其挂载资源（模型、工具、技能、知识库、记忆库等）数量，支持资产清点与合规审计。详见 [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)。
- **安全策略管理**：查询全部 11 条预置策略的启用状态、风险域归属与免费标识，用于策略合规性核查。详见 [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)。
- **告警全生命周期操作**：支持分页查询告警列表、获取单条告警详情（含攻击分析与处置建议）、提交导出任务及轮询导出状态。
- **告警导出**：支持按筛选条件（如 `risk_level=high`）异步导出 Excel 报表，适用于安全事件归档与 SOC 平台对接。

> **注意**：文档 7（[查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md)）中 `asset_type` 参数说明为 `agent` / `tool` / `skill` / `knowledge_base` / `memory` / `channel`，但文档 8（[查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md)）响应体示例中 `asset_type` 值为 `"app"`，且文档 6 明确将 MCP 工具统一归为 `tool`。实际调用应以列表接口定义的枚举值为准，`app` 属于历史兼容字段，新接入请忽略。

## 关键参数

| 参数 | 位置 | 类型 | 必填 | 说明 |
|------|------|------|------|------|
| `Authorization` | Header | string | 是 | `Bearer <your-api-key>`，API Key 从百炼控制台获取，详见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)。 |
| `workspace_id` | Host | string | 是 | 工作空间 ID，控制台右上角下拉菜单查看；拼入 Endpoint 主机名，如 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。 |
| `region` | Host | string | 是 | 固定为 `cn-beijing`，当前仅支持该地域。 |
| `alert_id` | Path | string | 是（仅 `/agent_logs/{alert_id}`） | 纯数字字符串，取自告警列表响应中的 `alert_id` 字段。 |
| `export_id` | Query | integer | 是（仅 `/export_status`） | 导出任务 ID，由 `/export_agent_logs` 接口返回。 |
| `params` | Body（POST） | string | 是（仅 `/export_agent_logs`） | 列表查询参数的 JSON 字符串（非对象），需手动序列化，例如 `"{\"risk_level\":\"high\"}"`。 |

## 使用方式

1. **准备环境**  
   - 登录百炼控制台，开通服务并创建 API Key（见 [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)）；
   - 记录工作空间 ID（形如 `ws-xxxxxx`）；
   - 拼装 `BASE_URL`：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/security`。

2. **调用示例（curl）**  
   ```bash
   # 查询防护总览
   curl -X GET "$BASE_URL/overview" \
     -H "Authorization: Bearer $BAILIAN_API_KEY"

   # 查询高风险告警列表
   curl -X GET "$BASE_URL/agent_logs?risk_level=high&page_size=50" \
     -H "Authorization: Bearer $BAILIAN_API_KEY"

   # 提交导出任务（导出同上筛选条件）
   curl -X POST "$BASE_URL/export_agent_logs" \
     -H "Authorization: Bearer $BAILIAN_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{"lang":"zh","params":"{\"risk_level\":\"high\",\"page_size\":50}"}'

   # 查询导出状态（用上一步返回的 export_id）
   curl -X GET "$BASE_URL/export_status?export_id=131231" \
     -H "Authorization: Bearer $BAILIAN_API_KEY"
   ```

3. **错误处理**  
   - 所有错误响应均含 `request_id`，用于问题定位；
   - 网关层错误（如 `InvalidApiKey`、`Endpoint.AccessDenied`）返回扁平结构 `{"request_id", "code", "message"}`；
   - 业务层错误（如 `12000093`）返回嵌套结构 `{"error": {"code", "message"}}`，详见 [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)。

## 限制和注意事项

- **地域限制**：Endpoint 中 `region` 固定为 `cn-beijing`，不支持其他地域。
- **分页机制**：告警列表（`/agent_logs`）使用游标分页，依赖 `next_page` 字段获取后续页；`current_page` 和 `page_size` 仅用于首次请求，后续应使用 `next_page` 值。
- **导出参数一致性**：`/export_agent_logs` 的 `params` 字段必须是 URL-safe 的 JSON 字符串，且其中的参数名（如 `risk_level`）须与列表接口文档一致（小写 snake_case），大小写错误将导致导出失败。
- **空值处理**：资产统计接口（`/asset_summary`）中未统计到的字段返回 `null` 而非 `0`，调用方需做空值判断。
- **策略固定性**：`/policies` 接口返回全量 11 条策略，无分页、无过滤，且策略列表不可变更。
- **时间范围**：防护总览（`/overview`）固定查询最近 24 小时数据，不支持自定义时间窗口。

## 来源文档

- [概览](../../raw/application-api-reference/security-api-guide/security-api-overview.md)
- [认证](../../raw/application-api-reference/security-api-guide/security-api-authentication.md)
- [Security API 错误码](../../raw/application-api-reference/security-api-guide/security-api-errors.md)
- [查询防护总览](../../raw/application-api-reference/security-api-guide/security-api-protection-overview.md)
- [查询 Agent 资产](../../raw/application-api-reference/security-api-guide/security-api-protection-overview/security-api-assets.md)
- [查询安全策略](../../raw/application-api-reference/security-api-guide/security-api-policies.md)
- [查询告警列表](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alerts.md)
- [查询告警详情](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-alert-detail.md)
- [查询导出状态](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export-status.md)
- [导出告警](../../raw/application-api-reference/security-api-guide/security-api-policies/security-api-export.md)



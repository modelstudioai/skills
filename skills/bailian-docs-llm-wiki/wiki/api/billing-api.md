# billing api

billing api 是百炼平台提供的用于查询账户账单信息的一组 RESTful 接口，支持按时间范围获取账单概览与消费趋势数据。所有接口均需通过 API Key 认证，并遵循统一的请求签名规范。该 API 仅面向已开通计费功能的企业主体开放，个人开发者不可调用。

## 支持的模型/功能

billing api 当前提供两类核心功能：
- `GET /billing/overview`：返回指定周期内（最多 31 天）的总消费金额、用量明细及服务维度拆分（如模型调用、存储、API 网关等），详见 [查询账单概览](../../raw/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md)；
- `GET /billing/trend`：返回连续日期（最多 90 天）的日粒度消费趋势，支持按服务类型聚合，详见 [查询账单趋势](../../raw/billing-api/api-modelstudio-2026-02-10-getbillingtrend.md)。

> **注意**：原始文档中未明确说明是否支持按项目（project_id）或工作空间（workspace_id）维度筛选账单；但实际接口参数要求必须传入 `workspace_id`，该约束在 [查询账单概览](../../raw/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 的请求示例中有体现，而文档正文中未同步更新，建议以接口实际行为为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `workspace_id` | string | 是 | 百炼工作空间唯一标识，可在控制台「设置 > 工作空间信息」中获取 |
| `start_date` | string (YYYY-MM-DD) | 是 | 查询起始日期（含），支持最早追溯至 90 天前 |
| `end_date` | string (YYYY-MM-DD) | 是 | 查询结束日期（含），`end_date - start_date ≤ 30`（概览）或 `≤ 89`（趋势） |
| `service_type` | string | 否 | 过滤特定服务（如 `llm`, `embedding`, `storage`），默认返回全部 |

## 使用方式

1. 在百炼控制台「API 密钥管理」中创建并启用 API Key；
2. 构造 HTTP 请求，Header 中携带 `Authorization: Bearer <api_key>` 和 `Content-Type: application/json`；
3. 发送 GET 请求至对应端点（如 `https://dashscope.aliyuncs.com/api/v1/billing/overview`），附带上述查询参数；
4. 解析 JSON 响应体中的 `data` 字段，结构与 [查询账单概览](../../raw/billing-api/api-modelstudio-2026-02-10-getbillingoverview.md) 文档定义一致。

## 限制和注意事项

- 单账号每分钟限流 60 次（按 workspace_id + endpoint 组合计数）；
- `start_date` 和 `end_date` 必须为自然日，不支持时分秒；跨月查询需自行分段处理；
- 账单数据延迟约 2 小时，T+1 日凌晨 2 点后可查完整昨日数据；
- 若响应中 `code` 为 `403` 且 `message` 包含 `"billing not enabled"`，表示当前 workspace 未开通计费，请先完成实名认证与支付方式绑定。

## 来源文档

- [账单](../../raw/model-api-reference/billing-api.md)



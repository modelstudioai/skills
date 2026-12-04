# 业务空间与权限管理

业务空间（Workspace）是百炼平台资源隔离、模型授权与费用归集的基本单元，每个空间拥有独立的 API Key、模型授权、限流配额以及监控/日志/账单数据。权限管理则定义主账号、RAM 子账号与业务空间三个维度上的资源可见性与操作权限，是所有模型调用、应用管理和治理能力的前置条件。

## 权限模型的四个层次

| 层次 | 作用 | 典型载体 |
| --- | --- | --- |
| 阿里云账号 / RAM 身份 | 决定能否进入控制台、能否调用管理类 OpenAPI | 主账号、RAM 用户、AccessKey、服务角色授权 |
| 业务空间 | 资源与数据的隔离边界，费用分账维度 | WorkspaceId、默认空间 / 子业务空间 |
| 模型授权 | 空间对某个模型可做什么 | 推理（inference）/ 微调 / 部署授权 |
| API Key | 调用凭证，绑定到具体空间与地域 | 永久 Key（`sk-`）、临时 Key（`st-`）、团队版 Key |

四层的常见组合是：**RAM 身份决定管理面权限，业务空间 + 模型授权 + API Key 决定数据面（推理）权限**。管理面与数据面的认证方式不同，不能混用。

## 在不同场景中的使用

### 1. 模型调用与鉴权

- 调用必须使用**目标业务空间自己的 API Key**。默认空间的 Key 权限过大，不适合下发给 RAM 用户或客户端。
- 调用标准模型（如 `qwen-plus`）前，需为该空间授予模型调用权限；调用在百炼调优并部署的模型**无需额外授权**，但只能由其所在空间的 Key 调用。
- 子业务空间典型用途：模型权限管控 + 费用分账，按业务线/环境（生产、压测）拆分空间与 Key。
- 不可信环境（浏览器、移动端）由后端持永久 Key 换取临时 Key，临时 Key **完整继承签发者的权限**（含模型、知识库访问限制），因此签发用的永久 Key 必须先做最小权限收敛。

### 2. Endpoint 与地域

多数地域的 Endpoint 域名中嵌入业务空间 ID：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/...
```

- 美国（弗吉尼亚）`https://dashscope-us.aliyuncs.com/api/v1/...` **不含** `{WorkspaceId}` 前缀。
- 子业务空间调用的兼容模式 Endpoint：北京为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，新加坡为 `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`。
- 各地域的 API Key 与 Endpoint **不通用**，跨地域调用会鉴权失败。

### 3. 模型管理 API

模型管理接口直接以业务空间为操作对象：

| 能力 | 方法与路径 |
| --- | --- |
| 查询模型授权 | `GET /api/v1/models/permissions` |
| 更新模型授权（推理/微调/部署） | `POST /api/v1/models/permissions` |
| 查询模型限额（QPM/TPM、异步并发） | `GET /api/v1/models/limits` |
| 更新模型限流 | `POST /api/v1/models/limits` |

均使用 `Authorization: Bearer <API Key>` 认证；查询类走 Query String，更新类走 JSON Body。更新类接口的「请求说明」仅列出华北2（北京），文档中的 curl 示例仍使用旧域名 `dashscope.aliyuncs.com`，建议以 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 为准。

### 4. 可观测与治理

- **模型监控、模型告警、模型日志、模型用量**的数据均按业务空间隔离；监控页的 API-Key 筛选项只列出**当前空间下已存在的 Key**。
- 告警内容模板支持业务空间、模型、当前值等变量占位符。
- 首次配置监控投递/告警需完成**云监控服务角色授权**（自动开通云监控、SLS、Prometheus）；应用观测需完成 OpenTelemetry 服务角色授权与 LogStore 初始化。这类授权建议由主账号执行，子账号需预先被授权。
- Agent Governance（Evolution / Security）以**业务空间内的百炼应用/Agent** 为治理对象，外部未纳管 Agent 不会被自动识别为资产。

### 5. 费用与分账

账单 API（`GET /modelstudio/billing/overview`、`GET /modelstudio/billing/trend`）把业务空间作为一等分组/筛选维度：

- `groupBy[].code = "WORKSPACE_ID"`：按空间分摊费用（`groupBy` 必须且只能有一个元素）。
- `filter.dimensions[].code = "WORKSPACE_ID"` + `values` + `selectType`（`IN` / `NOT`）：只看或排除某些空间。
- 可与 `API_KEY_ID`、`BASE_MODEL`、`MAAS_TYPE` 等维度组合使用，实现「空间 → Key → 模型」的逐级下钻。
- 注意：监控/用量数据仅供参考，**不作为计费依据**，对账以费用中心账单为准。

### 6. Token Plan 团队版

团队版走的是**组织（Organization）—成员（Member）—席位（Seat）** 这套模型，与业务空间是不同维度：

- 管理类接口属于 ModelStudio OpenAPI（`2026-02-10`，`ACS3-HMAC-SHA256` 签名）与 BssOpenApi（`2023-09-30`，RPC 签名），使用 **AccessKey** 认证，**不支持** `Bearer <API Key>`。
- 需要为 RAM 用户授予对应 Action 权限（如 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`）。
- 管理面拿到/轮换的 Key（`CreateTokenPlanKey` / `RotateTokenPlanKey`）仍用于推理调用，推理接口不能用 AccessKey 签名方式访问。
- 团队额度若为共享池，应为压测、批处理等非线上任务分配独立 Key 或独立空间，避免耗尽生产额度。

## 关键参数与配置

| 参数 / 配置 | 位置 | 说明 |
| --- | --- | --- |
| `{WorkspaceId}` | Endpoint 域名前缀 | 除美国（弗吉尼亚）外均需嵌入 |
| `Authorization: Bearer <API Key>` | 数据面请求头 | Key 必须属于目标空间与地域 |
| `expire_in_seconds` | `POST /api/v1/tokens` | 临时 Key TTL，`[1, 1800]` 秒，默认 **60**；返回 `token`（`st-****`）与 `expires_at` |
| 模型授权类型 | `/api/v1/models/permissions` | 推理 / 微调 / 部署 |
| QPM / TPM、异步任务并发 |

## 关联主题页

- [model monitoring](../guides/model-monitoring.md)
- [model management](../api/model-management.md)
- [billing api](../api/billing-api.md)
- [more about models](../api/more-about-models.md)
- [security and compliance](../guides/security-and-compliance.md)
- [agent governance](../guides/agent-governance.md)
- [token plan api](../guides/token-plan-api.md)
- [token plan team edition](../guides/token-plan-team-edition.md)



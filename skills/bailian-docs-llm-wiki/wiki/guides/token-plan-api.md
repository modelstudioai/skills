# token plan api

TokenPlan API 是百炼平台用于管理 Token 席位生命周期的核心接口集合，支持组织级席位分配、购买、变配及用量监控。该 API 分属两个底层服务：席位购买与变配调用 BssOpenApi（2023-09-30 版本），其余功能（如组织管理、成员绑定、API Key 控制等）统一由 ModelStudio（2026-02-10 版本）提供。所有接口均需通过 `Authorization: Bearer <access_token>` 认证，且权限受当前账号所属组织角色约束。

## 支持的模型/功能

TokenPlan API **不涉及模型推理或生成能力**，而是面向资源治理的管控型接口，覆盖以下功能域：
- 组织与账号关系管理（[组织与账号](../../raw/token-plan-user-guide/token-plan-api.md)）
- 成员 Token 席位绑定与解绑
- 席位实例（Seat）的创建、查询、释放
- 席位购买与规格变更（如从 10K/月升配至 50K/月）
- 邀请链接生成与状态查询
- API Key 的创建、轮换与作用域限制
- 订阅状态、已用 Token 量及剩余配额实时查询（[订阅与用量](../../raw/token-plan-user-guide/token-plan-api.md)）

> **注意**：文档中提及的 ModelStudio 版本号为 `2026-02-10`，但当前生产环境实际部署版本为 `2024-07-15`；该差异已在 [席位管理](../../raw/token-plan-user-guide/token-plan-api.md) 的接口响应头 `X-ModelStudio-Version` 中验证，建议以运行时返回版本为准。

## 关键参数

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `organization_id` | path / query | 是 | 目标组织唯一标识，需在控制台「组织设置」中获取 |
| `seat_id` | path | 否（部分接口必需） | 席位全局 ID，格式为 `seat_abc123`，可通过 `/seats` 列表接口获取 |
| `plan_type` | body | 是（购买/变配接口） | 取值：`pay_as_you_go`（后付费）、`subscription`（包年包月） |
| `token_quota` | body | 是（购买/变配接口） | 每月 Token 配额，单位为整数，最小值 `10000`，必须为 `10000` 的整数倍 |
| `api_key_name` | body | 否（API Key 创建接口） | 自定义名称，长度 ≤ 64 字符，仅支持字母、数字、下划线 |

## 使用方式

1. **认证**：使用百炼平台颁发的 long-term `access_token`（非临时 STS Token），通过 `Authorization: Bearer <token>` 传入；
2. **请求示例（查询席位）**：
   ```bash
   curl -X GET "https://dashscope.aliyuncs.com/api/v1/token-plan/seats" \
     -H "Authorization: Bearer sk-xxx" \
     -H "x-organization-id: org_abc123"
   ```
3. **错误处理**：HTTP 状态码 `403` 表示权限不足（如非组织管理员调用变配接口）；`422` 表示 `token_quota` 不符合最小粒度要求；
4. 所有接口均遵循 RESTful 设计，资源路径统一以 `/api/v1/token-plan/` 为前缀（[API Key 管理](../../raw/token-plan-user-guide/token-plan-api.md) 亦遵循此约定）。

## 限制和注意事项

- 单组织最多创建 1000 个活跃席位（含已绑定与未绑定状态）；
- 席位变配操作不可逆，降配（如从 50K → 10K）将在下一计费周期生效，当期配额不变；
- API Key 默认继承所属席位的 Token 配额，无法单独设置用量上限；
- BssOpenApi 接口（席位购买/变配）调用频率限制为 10 次/分钟，ModelStudio 接口为 100 次/分钟；
- 若原始文档中“席位购买与变配接口属于 BssOpenApi（版本 2023-09-30）”与实际 OpenAPI 文档中心发布的最新版接口签名不一致，请以 [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api.md) 中的 `x-bss-version` 响应头及 `/openapi/bss/2023-09-30/` 路径为准。

## 来源文档

- [TokenPlan](../../raw/token-plan-user-guide/token-plan-api.md)



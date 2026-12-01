# token plan api

[Token](../concepts/token.md)Plan API 是百炼平台用于管理组织级 [Token](../concepts/token.md) 配额计划的核心接口集合，支持席位生命周期管理（购买、变配、释放）、成员与组织关系配置、API Key 控制及用量监控。该 API 分属两个底层服务：席位购买与变配由 BssOpenApi 提供，其余功能由 ModelStudio 承载。开发者需根据操作类型选择对应服务端点与鉴权方式。

## 支持的模型/功能

- **席位管理**：创建、查询、升级、降配、释放 [Token](../concepts/token.md) 席位（如 10K/月、100K/月等规格）  
- **组织与成员**：绑定/解绑组织与成员关系，设置成员默认席位归属 [组织与账号](../../raw/token-plan-user-guide/token-plan-api.md)  
- **API Key 管理**：为成员生成、禁用或轮换 API Key，并关联指定席位配额 [API Key 管理](../../raw/token-plan-user-guide/token-plan-api.md)  
- **用量与订阅**：实时查询席位剩余 Token 量、历史消耗明细及当前订阅状态 [订阅与用量](../../raw/token-plan-user-guide/token-plan-api.md)  

> **注意**：席位购买与变配接口（如 `CreateSeatOrder`, `ModifySeatConfig`）属于 BssOpenApi（版本 2023-09-30），而组织、成员、API Key 等接口属于 ModelStudio（版本 2026-02-10）。两套服务的 endpoint、鉴权 scheme（BSS 使用阿里云 STS Token，ModelStudio 使用 AccessKey + Signature V4）和错误码体系互不兼容，不可混用。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `seat_id` | string | 否（部分接口必填） | 席位唯一标识，由 `CreateSeatOrder` 返回，后续变配/释放必须提供 |
| `organization_id` | string | 是 | 组织 ID，通过 [组织与账号](../../raw/token-plan-user-guide/token-plan-api.md) 接口获取 |
| `member_id` | string | 是（成员相关接口） | 百炼平台内成员 UID，非阿里云主账号 ID |
| `plan_type` | string | 是（购买接口） | 取值：`token_10k_monthly`, `token_100k_monthly` 等，详见产品文档 |
| `effective_time` | string (ISO8601) | 否 | 变配生效时间，默认立即生效；仅 BssOpenApi 接口支持 |

## 使用方式

1. **认证**：  
   - ModelStudio 接口：使用 `AccessKeyId` + `AccessKeySecret` 签名（V4），Header 中携带 `x-acs-signature-method: HMAC-SHA256`  
   - BssOpenApi 接口：需先调用 STS `AssumeRole` 获取临时凭证，再以 `SecurityToken` + `AccessKeyId`/`AccessKeySecret` 签名  

2. **调用示例（Python）**：  
   ```python
   # ModelStudio 接口：查询成员已绑定席位
   requests.get(
       "https://modelstudio.aliyuncs.com/api/v1/organizations/{org_id}/members/{member_id}/seats",
       headers={"Authorization": "ACS <access_key_id>:<signature>"}
   )
   # BssOpenApi 接口：提交席位升级订单
   requests.post(
       "https://bssopenapi.aliyuncs.com/?Action=ModifySeatConfig&Version=2023-09-30",
       params={"SeatId": "st-xxx", "NewPlanType": "token_100k_monthly"},
       headers={"x-acs-security-token": "<sts_token>"}
   )
   ```

## 限制和注意事项

- 单次最多可购买 10 个席位；单组织总席位数上限为 1000（可通过工单申请提升）  
- 席位变配后，新配额**立即生效**，旧配额余额不结转（BssOpenApi 行为，与 [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api.md) 文档一致）  
- 成员解绑席位后，其已生成的 API Key 将**自动失效**，但历史调用产生的 Token 消耗仍计入原席位账单  
- ModelStudio 接口 QPS 限流为 50 次/秒（组织维度），BssOpenApi 为 10 次/秒（账号维度）  
- 所有接口均返回标准 HTTP 状态码（200/400/401/403/429/500），错误响应体含 `Code` 和 `Message` 字段，需按实际 `Code` 做重试或告警（如 `SeatNotExists`、`InsufficientBalance`）

## 来源文档

- [TokenPlan](../../raw/token-plan-user-guide/token-plan-api.md)



# token plan api

[Token](../concepts/token.md) Plan API 是百炼平台面向企业组织提供的账号、成员、席位与订阅全生命周期管理接口集合，基于阿里云 OpenAPI 规范实现。所有接口均采用 AccessKey 签名认证（`ACS3-HMAC-SHA256`），不支持 `Bearer` [Token](../concepts/token.md)；其中席位购买/变配类操作需调用 BssOpenApi（`HMAC-SHA1`），Endpoint 与签名机制独立。开发者需通过 RAM 授权获取必要权限，并推荐使用阿里云 SDK 自动处理签名。

## 支持的模型/功能

[Token](../concepts/token.md) Plan API 不涉及模型推理能力，其核心功能覆盖四类企业级管理场景：  
- **组织与账号管理**：包括获取当前账号详情（[获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)）、查询/更新组织信息；  
- **成员管理**：支持批量添加、查询、修改角色、移除成员，以及统计成员与席位分配状态（[获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)）；  
- **席位管理**：分为运行时分配（如批量分配/回收席位）与商业生命周期操作（新购、新增、升级、退订、续费）；  
- **协作与安全**：提供邀请链接生成与配置、API Key 创建与重置等能力。

> **注意**：文档中“席位类型”字段在多处存在不一致枚举值描述。例如 [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) 和 [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) 均明确列出 `standard`/`pro`/`max`，但 [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) 的返回参数说明中未列出具体取值。以 `standard`/`pro`/`max` 为准。

## 关键参数

| 参数 | 位置 | 类型 | 说明 |
|------|------|------|------|
| `x-acs-action` | Header | string | 必填，接口动作标识，如 `GetTokenPlanAccountDetail`、`BatchAssignSeats` |
| `x-acs-version` | Header | string | 必填，固定为 `2026-02-10`（OpenAPI 接口）或 `2023-09-30`（BssOpenApi 接口） |
| `x-acs-date` | Header | string | ISO8601 格式时间戳（UTC），精度到秒，如 `2026-01-01T12:00:00Z` |
| `x-acs-signature-nonce` | Header | string | 随机字符串，用于防止重放攻击，每次请求唯一 |
| `Authorization` | Header | string | `ACS3-HMAC-SHA256` 签名结果（OpenAPI）或 `HMAC-SHA1` 签名（BssOpenApi） |
| `ClientToken` | Query/Form | string | BssOpenApi 接口必填幂等性令牌，最大 64 字符 ASCII |
| `SeatType` / `SpecType` | Query | string | 席位规格，取值为 `standard`、`pro` 或 `max`，见 [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) |

## 使用方式

1. **认证准备**：配置环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，并确保 RAM 用户已授予 `AliyunTokenPlanFullAccess` 或最小化自定义策略权限；  
2. **选择 Endpoint**：  
   - 组织/成员/席位分配/邀请/API Key 等管理类接口 → `https://modelstudio.cn-beijing.aliyuncs.com/`；  
   - 席位购买、变配、续费、退订等计费类接口 → `https://business.aliyuncs.com/`（BssOpenApi）；  
3. **构造请求**：  
   - OpenAPI 接口：使用 `ACS3-HMAC-SHA256` 签名，携带全部 `x-acs-*` 头；  
   - BssOpenApi 接口：使用 `HMAC-SHA1` RPC 签名，参数通过 `application/x-www-form-urlencoded` 提交，含 `Action`、`Version`、`SignatureMethod` 等公共参数；  
4. **调用建议**：**必须使用阿里云 SDK（如 Python 的 `alibabacloud_tea_openapi` 或 Java 的 `aliyun-java-sdk-core`）**，避免手动实现复杂签名逻辑；OpenAPI Explorer 可用于调试和生成示例代码。

## 限制和注意事项

- **地域限制**：所有 OpenAPI 接口仅支持华北2（北京）地域，Endpoint 固定为 `modelstudio.cn-beijing.aliyuncs.com`；BssOpenApi 接口为中国站（`business.aliyuncs.com`）；  
- **席位回收约束**：调用 [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) 前，目标成员必须已解除与席位的绑定关系，否则操作失败；  
- **邀请链接唯一性**：每个组织同一时刻仅允许存在一个有效邀请链接，重复调用 [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) 将返回已有链接，需先调用 [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md)；  
- **API Key 安全**：`PlainApiKey` 仅在创建（[创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)）或重置（[重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)）响应中返回一次，务必安全存储，后续无法再次获取；  
- **分页规范**：列表接口（如成员列表、共享包明细）默认 `PageSize=20`，最大 `100`，`PageNo` 从 `1` 开始，非 `0`。

## 来源文档

- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)



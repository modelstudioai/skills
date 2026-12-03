# token plan api

Token Plan API 是一套面向 Token Plan 团队版的管理型 OpenAPI，用于自动化组织治理、成员与席位生命周期、邀请配置、API Key 轮换及订阅用量监控。所有接口均基于阿里云 AccessKey 认证，**不支持 `Authorization: Bearer {API_KEY}` 方式**；接口按功能域划分为 ModelStudio（`2026-02-10` 版本）和 BssOpenApi（`2023-09-30` 版本）两类，服务地址、签名算法与权限模型均不同，需严格区分调用。

## 支持的模型/功能

Token Plan API 不涉及模型推理能力，而是提供完整的团队版 SaaS 运营管理能力，覆盖以下核心功能域：

- **组织与账号管理**：查询账号详情、获取/更新组织信息（如名称、描述、状态）  
- **成员管理**：添加、查询、批量修改角色、移除成员，并支持按席位分配状态过滤（见 [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)）  
- **席位管理**：批量分配/回收席位至成员，分页查询席位明细（含规格、状态、绑定关系、周期额度）  
- **席位购买与变配**：通过 BssOpenApi 创建新购、新增、升级、退订、续费席位（需先调用 `QueryProductList` 获取商品参数）  
- **邀请管理**：创建/获取/撤销邀请链接，设置默认角色与席位分配策略（如 `HIGH_TO_LOW`）  
- **API Key 管理**：创建与轮换团队版 API Key（注意：`PlainApiKey` 仅在创建/重置时返回一次，需安全保存）  
- **订阅与用量**：获取订阅统计（总席位、已分配数、剩余 Credits）、查询共享包明细  

> **注意**：文档中多次出现 `ORG_OWNER` 角色（如 [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) 返回字段 `RoleCode`），但 [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md) 明确限定 `NewRoleCode` 仅支持 `ORG_ADMIN` 或 `ORG_MEMBER`，且错误码 `ORG-1003` 提示“系统预置角色不存在”。这表明 `ORG_OWNER` 为组织创建者专属只读角色，不可通过 API 变更，开发者应避免在角色操作中传入该值。

## 关键参数

| 参数类别 | 示例/说明 | 来源依据 |
|---------|-----------|----------|
| **通用认证头** | `x-acs-action`, `x-acs-version: 2026-02-10`, `x-acs-date`, `Authorization`（ModelStudio）；BssOpenApi 使用 `Action`, `Version=2023-09-30`, `SignatureMethod=HMAC-SHA1` | [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) |
| **席位规格** | `SpecType` / `SeatType`：`standard`（标准）、`pro`（高级）、`max`（尊享）——贯穿成员添加、席位分配、购买变配等接口 | [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)、[批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)、[创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) |
| **幂等性令牌** | `ClientToken`（BssOpenApi 接口必填，最大 64 ASCII 字符）——用于防止重复下单（如新增、续费、升级） | [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md)、[续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) |
| **邀请配置** | `DefaultRoleId`（`ORG_ADMIN`/`ORG_MEMBER`）、`SeatAssignStrategy`（`HIGH_TO_LOW`/`LOW_TO_HIGH`/`NONE`）——控制新成员加入后的默认权限与席位分配逻辑 | [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) |

## 使用方式

1. **环境准备**：配置 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET` 环境变量，避免硬编码  
2. **权限授予**：为 RAM 用户授予最小必要权限：  
   - ModelStudio 接口：`tokenplan:Describe*`, `tokenplan:Get*`, `tokenplan:Update*`, `tokenplan:Batch*` 等细粒度 Action  
   - BssOpenApi 接口：`bssapi:CreateCreditSeat`, `bssapi:AddCreditSeats`, `bssapi:UpgradeCreditSeat` 等（见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)）  
3. **调用流程**：  
   - **席位类操作**：先调用 `QueryProductList` → 获取 `ProductCode`/`ProductType` → 调用 BssOpenApi 接口（如 `CreateCreditSeat`）→ 用 `GetSubscriptionSeatDetails` 查询实例 ID → 后续变配（如 `UpgradeCreditSeat`）  
   - **成员/席位分配**：调用 `AddOrganizationMember` 创建成员 → 调用 `BatchAssignSeats` 分配席位（或启用 `SeatAssignStrategy` 自动分配）  
   - **邀请流程**：调用 `SetTokenPlanOrgInviteConfig` 配置默认策略 → `CreateTokenPlanInviteLink` 生成链接 → 分发给新成员  
4. **SDK 推荐**：优先使用阿里云官方 SDK（如 Python 的 `alibabacloud_tea_openapi`），自动处理签名、参数编码与重试逻辑，避免手动构造 CanonicalRequest 出错（如 `SignatureDoesNotMatch` 错误）

## 限制和注意事项

- **接口分域隔离**：ModelStudio 接口（`/tokenplan/*`）与 BssOpenApi 接口（`business.aliyuncs.com`）**不可混用认证头或版本号**。例如，在 ModelStudio 请求中误传 `Version=2023-09-30` 将触发 `InvalidAction.NotFound` 错误（见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)）  
- **席位退订限制**：`ReduceCreditSeats` 仅支持退订**未使用 Credits 的席位**，且必须提供 `InstanceId`（从 `GetSubscriptionSeatDetails` 获取），不支持按数量批量退订  
- **API Key 安全**：`PlainApiKey` 仅在 `CreateTokenPlanKey` 和 `RotateTokenPlanKey` 响应中返回一次，后续调用 `ListOrganizationMembers` 仅返回 `MaskedApiKey`（如 `sk-***cdef`）。若丢失明文 Key，必须重置而非查询  
- **分页参数一致性**：成员列表接口使用 `PageNum`/`PageSize`，而席位明细接口使用 `PageNo`/`PageSize`，二者语义相同但参数名不同，需按具体接口文档使用（见 [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) 与 [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)）  
- **邀请链接唯一性**：`CreateTokenPlanInviteLink` 接口遵循“用户只允许拥有一个有效链接”原则，重复调用将返回现有链接而非新建；需先调用 `RevokeTokenPlanInviteLink` 失效旧链接再创建新链接

## 来源文档

- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)



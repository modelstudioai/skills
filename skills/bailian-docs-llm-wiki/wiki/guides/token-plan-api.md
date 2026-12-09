# token plan api

Token Plan API 是百炼平台为 Token Plan 团队版提供的管理类 OpenAPI，用于以编程方式管理组织、成员、席位、邀请链接、API Key 以及订阅用量。接口分为两类：组织与资源管理属于 ModelStudio（版本 `2026-02-10`），席位购买与变配属于 BssOpenApi（版本 `2023-09-30`），两者使用不同的服务地址和签名算法。本文汇总接口目录、认证方式、关键参数与调用注意事项，完整接口清单见 [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md)。

## 接口范围与服务地址

| 类别 | 所属产品 / 版本 | Endpoint | 签名算法 |
| --- | --- | --- | --- |
| 组织、成员、席位分配/回收、邀请、API Key、订阅用量 | ModelStudio `2026-02-10` | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `ACS3-HMAC-SHA256` |
| 席位新购、新增、升级、退订、续费 | BssOpenApi `2023-09-30` | `https://business.aliyuncs.com/` | RPC 签名（`HMAC-SHA1`） |

下单前可通过 `QueryProductList` 获取商品参数（`ProductCode`、`ProductType`、`SubscriptionType`），通过 `DescribePricingModule` 和 `GetSubscriptionPrice`（版本 `2017-12-14`）查询定价；下单后可用 `GetOrders`（版本 `2023-09-30`）查询订单状态。详见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)。

### 接口目录

**组织与账号**
- `GET /tokenplan/account` — GetTokenPlanAccountDetail，获取账号详情及组织/工作空间成员关系
- `GET /tokenplan/organization` — GetOrganization，获取当前组织信息
- `POST /tokenplan/organization` — UpdateOrganization，修改组织名称、描述

**成员管理**
- `POST /tokenplan/organization/member-additions` — AddOrganizationMember，创建账号并添加成员
- `GET /tokenplan/organization/members` — ListOrganizationMembers，分页查询成员（含席位与额度信息）
- `POST /tokenplan/organization/members/update` — UpdateOrganizationMember，批量修改角色
- `POST /tokenplan/organization/member-removals` — RemoveOrganizationMember，移除成员
- `GET /tokenplan/organization/member-seat-stats` — GetOrganizationMemberSeatStats，成员与席位统计

**席位管理（ModelStudio）**
- `POST /tokenplan/subscription/seat-assignments` — BatchAssignSeats，批量分配席位
- `POST /tokenplan/subscription/seat-revocations` — BatchRevokeSeats，批量回收席位
- `GET /tokenplan/subscription/seat-detail` — GetSubscriptionSeatDetails，分页查询席位明细

**席位购买与变配（BssOpenApi，均为 POST）**
- CreateCreditSeat（新购）、AddCreditSeats（新增）、UpgradeCreditSeat（升级）、ReduceCreditSeats（退订）、RenewCreditSeat（续费）

**邀请管理**
- `POST /tokenplan/invite/link/create` — CreateTokenPlanInviteLink
- `GET /tokenplan/invite/link/get` — GetTokenPlanInviteLink
- `POST /tokenplan/invite/link/revoke` — RevokeTokenPlanInviteLink
- `GET /tokenplan/invite/config/get` / `POST /tokenplan/invite/config/set` — 邀请配置读写

**API Key 管理**
- `POST /tokenplan/api-keys` — CreateTokenPlanKey
- `POST /tokenplan/api-key-rotations` — RotateTokenPlanKey

**订阅与用量**
- `GET /tokenplan/subscription/stats` — GetSubscriptionStats，订阅周期、各规格席位数与剩余 Credits
- `GET /tokenplan/subscription/shared-packages` — ListSubscriptionSharedPackages，共享包明细

## 认证与 SDK

所有接口均使用阿里云 AccessKey 认证，**不支持** `Authorization: Bearer {API_KEY}` 方式。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，并为 RAM 用户授予对应权限（席位购买类如 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats` 等）。认证细节见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

ModelStudio 接口需携带公共请求头：`x-acs-action`（接口名）、`x-acs-version: 2026-02-10`、`x-acs-date`（UTC）、`x-acs-content-sha256`、`x-acs-signature-nonce` 及签名后的 `Authorization`。推荐使用 SDK 或 OpenAPI Explorer 自动计算签名。

SDK 安装（Python）：

```bash
pip install -U alibabacloud_modelstudio20260210   # ModelStudio
pip install -U alibabacloud_bssopenapi20230930    # BssOpenApi
```

Java 侧 ModelStudio 使用 `alibabacloud-modelstudio20260210`，BssOpenApi 示例基于 `aliyun-java-sdk-core` 的 `CommonRequest`。

## 关键参数约定

- **席位规格**：`standard`（标准）、`pro`（高级）、`max`（尊享），在 `SpecType` / `SeatType` / `Configs.N.Value`（`plan_type`）中使用。
- **角色编码**：组织角色 `ORG_OWNER` / `ORG_ADMIN` / `ORG_MEMBER`；添加/修改成员仅允许 `ORG_ADMIN`、`ORG_MEMBER`。邀请配置中的默认角色使用 `SYSTEM_ROLE_ORG_ADMIN` / `SYSTEM_ROLE_ORG_MEMBER`，席位分配策略为 `HIGH_TO_LOW` / `LOW_TO_HIGH` / `NONE`。
- **数组传参**：多数接口使用 Flat 格式（`AccountIds.1=...`、`Configs.1.Code=...`，序号从 1 开始）；但 `BatchRevokeSeats` 的 `Items` 是 JSON 字符串并需 URL 编码，例如 `Items=[{"AccountId":"acc_123456789"}]`。
- **分页**：成员列表用 `PageNum`（默认 1）+ `PageSize`（默认 20，最大 100）；席位明细与共享包用 `PageNo` + `PageSize`（默认 10）。
- **幂等令牌**：BssOpenApi 接口的 `ClientToken` 必填，每次请求生成唯一值，最长 64 个 ASCII 字符。
- **商品参数**：Token Plan 团队版示例取值为 `ProductCode=sfm`、`ProductType=sfm_tokenplanteams_dp_cn`、`SubscriptionType=Subscription`，实际以 `QueryProductList` 返回为准。
- **时间字段**：订阅周期、席位起止时间等多为毫秒时间戳。

## 典型使用流程

1. **购买席位**：调用 `QueryProductList` 确认商品参数后，用 [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)（CreateCreditSeat）下单，指定 `Period`、`PeriodUnit`（`Year`/`Month`）和 `SubscriptionConfigs`（支持一次创建多种规格）。
2. **添加成员并分配席位**：AddOrganizationMember 创建成员（可同时指定 `SpecType`），或用 BatchAssignSeats 按 `SeatType` 批量分配已有席位。
3. **创建 API Key**：CreateTokenPlanKey 为成员创建 Key，明文 `PlainApiKey` **仅在创建时返回一次**，需立即保存；泄露时用 RotateTokenPlanKey 重置（Key ID 不变，新明文同样只返回一次）。
4. **监控用量**：GetSubscriptionStats 查看各规格席位的总额度与本周期剩余 Credits；ListOrganizationMembers 返回成员级 `PackLimitInfo`（共享额度上限、已用/可用/冻结 Credits）。
5. **邀请加入**：CreateTokenPlanInviteLink 生成邀请 token（`SsoSource` 必填，取值 `SAML`/`DINGTALK`；`ExpireType` 默认 `DAYS_7`），自行拼接链接 `https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`。每个组织同时只允许一个有效链接，重复创建会返回已有链接，需先 Revoke 再新建。

## 响应格式与错误处理

- 成功：`Success=true` + `Data`；业务失败：HTTP 200 + `Success=false`、`Code`、`Message`；网关/鉴权/参数校验失败返回 4xx/5xx。
- ModelStudio 的 `RequestId` 在响应头 `x-acs-request-id` 中；BssOpenApi 的 `RequestId` 在响应体中。
- 常见错误码：`MissingParameter`、`InvalidParameter`、`SignatureDoesNotMatch`、`NotAuthorized`（RAM 权限不足或 UID 与资源归属不匹配）、`ASSIGN_SEAT_004`（无指定规格可用席位）、`RESOURCE-1004`（分页参数非法）等，完整列表见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)。

## 限制与注意事项

- **移除成员前必须先回收席位**：持有席位的成员会被拒绝移除（RemoveOrganizationMember）。
- **退订限制**：ReduceCreditSeats 仅支持未使用 Credits 的席位；外层 `Success` 只表示请求受理，退款结果以 `Data.Success` 为准。
- **续费即扣款**：RenewCreditSeat 对当前账号席位整体续费（不支持指定 `InstanceId`），调用成功立即生成订单并支付；`AutoRenew=false` 不会阻止本次支付。
- **静默成功的边界情况**：UpdateOrganizationMember 和 RemoveOrganizationMember 对不存在的 `AccountIds` 仍返回 `Success=true`；AddOrganizationMember 的 `AccountName` 同名不去重，会新增成员记录。调用方需自行校验结果。

> **注意**：分页参数命名在不同接口间不一致——成员列表使用 `PageNum`，席位明细和共享包使用 `PageNo`，混用会导致 `RESOURCE-1004` 错误。此外，`BatchRevokeSeats` 的数组参数采用 JSON 字符串格式，与其他接口的 Flat 格式（`参数名.序号`）不同，请勿套用同一序列化逻辑。

> **注意**：文档示例中的 `ClientToken`、`AccountIds`、`InstanceId` 均为占位值。实际调用时 `ClientToken` 必须每次请求唯一，席位实例 ID 应从 GetSubscriptionSeatDetails 返回的 `InstanceCode` 字段获取。若 `QueryProductList` 未返回席位商品，可使用控制台或订单中显示的商品参数。

## 来源文档

- [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api)
- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-overview)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-authentication)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-organization)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-account-detail)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-member)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) · [官网](https://help.aliyun.com/zh/model-studio/list-organization-members)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/add-organization-member)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization-member)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/remove-organization-member)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization-member-seat-stats)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-revoke-seats)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-assign-seats)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-seat-details)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat-purchase)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/create-credit-seat)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)



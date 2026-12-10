# token plan api

Token Plan API 是百炼 Token Plan 团队版的管理类 OpenAPI，用于以编程方式管理组织、成员、席位（购买/变配/分配/回收）、邀请链接、API Key 以及订阅额度与用量统计。它由两套接口组成：管理类接口属于 ModelStudio（版本 `2026-02-10`），席位购买与变配接口属于 BssOpenApi（版本 `2023-09-30`），两者的服务地址、签名算法和 SDK 均不同。本页面汇总接口清单、公共约定与调用注意事项，具体参数以各接口原文为准。

## 接口范围与服务地址

| 接口类别 | 产品 / 版本 | Endpoint | 签名算法 |
| --- | --- | --- | --- |
| 组织、成员、席位分配、邀请、API Key、订阅用量 | ModelStudio / `2026-02-10` | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `ACS3-HMAC-SHA256` |
| 席位新购、新增、升级、退订、续费 | BssOpenApi / `2023-09-30` | `https://business.aliyuncs.com/` | RPC 签名（`HMAC-SHA1`） |

详见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) 与 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

下单前可用 `QueryProductList` 获取 `ProductCode`、`ProductType`、`SubscriptionType`（团队版示例取值：`sfm`、`sfm_tokenplanteams_dp_cn`、`Subscription`），用 `DescribePricingModule`、`GetSubscriptionPrice`（版本 `2017-12-14`）查询定价，下单后用 `GetOrders`（版本 `2023-09-30`）查询订单状态。

> **注意**：Token Plan API 只做资源与账号管理，不提供模型推理能力。推理调用使用 [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) 生成的 Key，走百炼常规模型调用接口。

## 认证与权限

- 全部接口使用阿里云 AccessKey 签名，**不支持** `Authorization: Bearer {API_KEY}`。
- ModelStudio 接口需携带公共头：`x-acs-action`（接口名，如 `GetOrganization`）、`x-acs-version: 2026-02-10`、`x-acs-date`（UTC）、`x-acs-content-sha256`、`x-acs-signature-nonce`、`Authorization: ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`。
- BssOpenApi 接口全部参数通过表单或 Query String 传递，推荐使用 SDK 的 `CommonRequest`。
- 建议将 AccessKey 放入环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，不要写入代码或提交仓库。
- RAM 用户需单独授权：席位购买与变配对应 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat`；管理类接口按各接口文档授予 ModelStudio Token Plan 权限。主账号可直接调用。

## 接口清单

### 组织与账号

| 功能 | Action | 方法与路径 |
| --- | --- | --- |
| 获取账号详情 | `GetTokenPlanAccountDetail` | GET `/tokenplan/account` |
| 获取组织信息 | `GetOrganization` | GET `/tokenplan/organization` |
| 修改组织信息 | `UpdateOrganization` | POST `/tokenplan/organization` |

`GetTokenPlanAccountDetail` 返回账号类型（`ALIYUN`/`SSO`/`SA`）及树形的组织—工作空间成员关系，角色编码为 `ORG_OWNER`/`ORG_ADMIN`/`ORG_MEMBER` 与 `WS_ADMIN`/`WS_MEMBER`。

### 成员管理

| 功能 | Action | 方法与路径 |
| --- | --- | --- |
| 添加成员 | `AddOrganizationMember` | POST `/tokenplan/organization/member-additions` |
| 查询成员列表 | `ListOrganizationMembers` | GET `/tokenplan/organization/members` |
| 修改成员角色 | `UpdateOrganizationMember` | POST `/tokenplan/organization/members/update` |
| 移除成员 | `RemoveOrganizationMember` | POST `/tokenplan/organization/member-removals` |
| 成员与席位统计 | `GetOrganizationMemberSeatStats` | GET `/tokenplan/organization/member-seat-stats` |

- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)：必填 `AccountName`、`OrgRoleCode`（`ORG_ADMIN`/`ORG_MEMBER`），可选 `SpecType`（`standard`/`pro`/`max`）同时分配席位，返回 `AccountId` 与 `SeatAssigned`。
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)：支持 `Name` 模糊匹配（accountName 或 email，忽略大小写）、`Status`、`HasSeat` 过滤与分页；返回席位规格、脱敏 API Key、`PackLimitInfo`（共享额度上限、已用/可用/冻结 Credits、周期起止）和 `SubscriptionInfo`。
- 移除成员前必须先回收席位，持有席位会被拒绝。

### 席位管理（分配与查询）

| 功能 | Action | 方法与路径 |
| --- | --- | --- |
| 批量分配席位 | `BatchAssignSeats` | POST `/tokenplan/subscription/seat-assignments` |
| 批量回收席位 | `BatchRevokeSeats` | POST `/tokenplan/subscription/seat-revocations` |
| 查询订阅席位明细 | `GetSubscriptionSeatDetails` | GET `/tokenplan/subscription/seat-detail` |

[查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) 返回的 `InstanceCode` 即席位实例 ID，是升级、退订接口 `InstanceId` 的来源；同时返回 `AssignedStatus`（`ASSIGNED`/`UNASSIGNED`）、绑定成员、席位起止时间以及 `EquityList` 中的周期总额度 `CycleTotalValue` 与剩余额度 `CycleSurplusValue`。

### 席位购买与变配（BssOpenApi）

| 功能 | Action | 关键参数 |
| --- | --- | --- |
| 新购 | `CreateCreditSeat` | `Period`、`PeriodUnit`、`SubscriptionConfigs.N.Seats`、`SubscriptionConfigs.N.Configs.N.Code/Value`、`AutoRenew` |
| 新增 | `AddCreditSeats` | `Seats`、`Configs.N.Code/Value` |
| 升级 | `UpgradeCreditSeat` | `InstanceId`、`Configs.N.Code/Value`（目标档位 `pro`/`max`） |
| 退订 | `ReduceCreditSeats` | `InstanceId`（仅未使用 Credits 的席位） |
| 续费 | `RenewCreditSeat` | `Period`、`PeriodUnit`、`AutoRenew` |

五个接口均必填 `ProductCode`、`ProductType`、`SubscriptionType`、`ClientToken`。模块属性通常为 `plan_type` = `standard`/`pro`/`max`，`Code` 与 `Value` 必须成对填写。参见 [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)。

### 邀请管理

| 功能 | Action | 方法与路径 |
| --- | --- | --- |
| 创建邀请链接 | `CreateTokenPlanInviteLink` | POST `/tokenplan/invite/link/create` |
| 获取邀请链接 | `GetTokenPlanInviteLink` | GET `/tokenplan/invite/link/get` |
| 撤销邀请链接 | `RevokeTokenPlanInviteLink` | POST `/tokenplan/invite/link/revoke` |
| 获取邀请配置 | `GetTokenPlanOrgInviteConfig` | GET `/tokenplan/invite/config/get` |
| 设置邀请配置 | `SetTokenPlanOrgInviteConfig` | POST `/tokenplan/invite/config/set` |

- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)：必填 `SsoSource`（`SAML`/`DINGTALK`），可选 `ExpireType`（`DAYS_7` 默认 / `DAYS_30` / `MONTHS_6` / `YEAR_1`）。每个用户只允许一个有效链接，已有有效链接时直接返回原链接，需换新链接必须先 Revoke。
- 接口只返回 `Token`（及 `ExpireTime`，毫秒），链接需自行拼接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`。
- 邀请配置：`DefaultRoleId`（`SYSTEM_ROLE_ORG_ADMIN`/`SYSTEM_ROLE_ORG_MEMBER`）、`SeatAssignStrategy`（`HIGH_TO_LOW`/`LOW_TO_HIGH`/`NONE`），设置时两者均必填。

### API Key 管理

| 功能 | Action | 方法与路径 |
| --- | --- | --- |
| 创建 API Key | `CreateTokenPlanKey` | POST `/tokenplan/api-keys` |
| 重置 API Key | `RotateTokenPlanKey` | POST `/tokenplan/api-key-rotations` |

创建时必填 `AccountId`，可选 `Description`；重置时必填 `ApiKeyId`，重置后 **Key 值变化但 `ApiKeyId` 不变**。`PlainApiKey` 仅在创建/重置时返回一次，之后只能拿到 `MaskedApiKey`（如 `sk_***cdef`），需在返回时立即安全存储。

### 订阅与用量

| 功能 | Action | 方法与路径 |
| --- | --- | --- |
| 订阅席位与额度统计 | `GetSubscriptionStats` | GET `/tokenplan/subscription/stats` |
| 共享包明细 | `ListSubscriptionSharedPackages` | GET `/tokenplan/subscription/shared-packages` |

[获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) 返回订阅起止时间，以及按 `specType` 分组的 `TotalSeats`、`AssignedSeats`、`SeatCredits`、`SeatRemainingCredits`、`SeatRefreshTime`。共享包明细返回 `Status`：`CREATING`、`NORMAL`、`LIMIT`（欠费受限）、`RELEASE`（到期释放）、`STOP`（到期停机）、`REFUNDED`。

## 关键参数约定

- **参数位置**：ModelStudio 接口所有业务参数通过 Query String 传递（包括 POST 接口）；BssOpenApi 接口通过表单或 Query String 传递。
- **数组格式（两种，不统一）**：
  - Flat 格式：`AccountIds.1=acc_123456789`、`StatusList.1=NORMAL`、`SubscriptionConfigs.1.Configs.1.Code=plan_type`，序号从 1 开始。
  - JSON 字符串：`BatchRevokeSeats` 的 `Items` 需传 `[{"AccountId":"acc_123456789"}]` 并做 URL 编码。
- **席位规格命名**：添加成员与席位明细用 `SpecType`，批量分配与订阅统计用 `SeatType`，取值同为 `standard`（标准）/`pro`（高级）/`max`（尊享）。
- **分页**：成员列表用 `PageNum`（默认 1）+ `PageSize`（默认 20，最大 100）；席位明细与共享包用 `PageNo`（默认 1）+ `PageSize`（默认 10）。
- **幂等**：BssOpenApi 的 `ClientToken` 必填，需客户端生成、请求间唯一，最长 64 个 ASCII 字符。
- **时间单位**：订阅/席位/权益周期时间多为毫秒时间戳；组织与账号的 `GmtCreate`、`CreatedAt` 等为字符串。
- **多语言**：部分接口支持 `Locale`（`zh-CN`/`en-US`）。

> **注意**：分页参数名与默认值在不同接口间不一致（`PageNum`/20 vs `PageNo`/10），数组序列化方式也不一致（Flat vs JSON 字符串），跨接口复用封装代码时需分别处理，参见 [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)。

## 使用方式

推荐用 SDK 或 OpenAPI Explorer 调用，避免手工签名。

```bash
# ModelStudio（管理类接口）
pip install -U alibabacloud_modelstudio20260210
# BssOpenApi（席位购买与变配）
pip install -U alibabacloud_bssopenapi20230930
```

Java 侧 ModelStudio 使用 `com.aliyun:alibabacloud-modelstudio20260210`，BssOpenApi 示例使用 `aliyun-java-sdk-core` 的 `CommonRequest`。

典型自动化流程：

1. `QueryProductList` 获取商品参数 → `CreateCreditSeat` 新购席位（可用 `GetOrders` 轮询订单）。
2. `GetSubscriptionSeatDetails` 确认席位到账并记录 `InstanceCode`。
3. `AddOrganizationMember`（或邀请链接）加入成员 → `BatchAssignSeats` 分配席位。
4. `CreateTokenPlanKey` 为成员创建 API Key，保存一次性返回的 `PlainApiKey`。
5. `GetSubscriptionStats` / `ListOrganizationMembers` 周期性监控额度与用量；离职时先 `BatchRevokeSeats` 再 `RemoveOrganizationMember`。

ModelStudio GET 请求示例（签名值需由 SDK 计算）：

```bash
curl -X GET "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/subscription/stats" \
  --header "x-acs-action: GetSubscriptionStats" \
  --header "x-acs-version: 2026-02-10" \
  --header "x-acs-date: 2026-01-01T12:00:00Z" \
  --header "x-acs-content-sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" \
  --header "x-acs-signature-nonce: ${SIGNATURE_NONCE}" \
  --header "Authorization: ACS3-HMAC-SHA256 Credential=${ALIBABA_CLOUD_ACCESS_KEY_ID},SignedHeaders=host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version,Signature=${SIGNATURE}"
```

## 响应与错误处理

- 成功：`Success=true` + `Data`。
- 业务失败：**HTTP 200** + `Success=false` + `Code` + `Message`，必须判断 `Success` 而非仅看 HTTP 状态码。
- 网关/鉴权/参数/资源校验失败：4xx/5xx。
- `RequestId`：ModelStudio 在响应头 `x-acs-request-id`，BssOpenApi 在响应体。

常见错误码（完整列表见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)）：

| HTTP | Code | 处理建议 |
| --- | --- | --- |
| 400 | `MissingParameter` / `MissingPeriod` / `MissingSeats` / `MissingSeatType` / `MissingSsoSource` 等 | 补齐对应必填参数 |
| 400 | `InvalidParameter` | 检查类型、取值与数组格式（如 `Configs.1.Code`） |
| 400 | `SignatureDoesNotMatch` | 用 SDK 生成签名，检查算法、参数排序与编码 |
| 400 | `NotApplicable` | 席位购买与变配必须用 `business.aliyuncs.com` |
| 403 | `UnsupportedHTTPMethod` | BSS 席位接口只支持 POST；ModelStudio 用错方法返回 `InvalidAction.Mismatch`/`InvalidAction.NotFound` |
| 404 | `InvalidAction.NotFound` | 核对 Action 与 Version（`2023-09-30` / `2026-02-10`） |
| 404 | `InvalidAccessKeyId.NotFound` | AccessKey 错误、禁用或已删除 |
| — | `NotAuthorized` | 授权不足或调用者 UID 与资源归属不符，查看 `AccessDeniedDetail` |
| 200 | `ORG-1003` / `COMMON-1004` / `INVITE-1003` | 角色编码或参数取值非法 |
| 200 | `RESOURCE-1004` | `PageNo`/`PageNum`/`PageSize` 必须大于 0 |
| 200 | `ASSIGN_SEAT_004` / `ASSIGN_SEAT_005` | 无该规格可用席位 / 成员无可回收席位 |
| 500 | `InternalError` | 记录 `RequestId` 后重试，持续失败提交工单 |

## 限制与注意事项

- **计费类操作即时生效**：[续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) 调用成功即生成订单并支付，`AutoRenew=false` 只关闭后续自动续费，不阻止本次扣款；且续费为整体续费，**不支持指定 `InstanceId`**。
- **退订限制**：`ReduceCreditSeats` 仅支持未使用 Credits 的席位。外层 `Success` 只表示请求被受理，退款结果以 `Data.Success` 为准，失败原因见 `Data.ErrorInfo` / `Data.ErrorCode`（见 [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)）。
- **升级粒度**：`UpgradeCreditSeat` 一次升级单个席位，`InstanceId` 取自席位明细的 `InstanceCode`。
- **静默成功陷阱**：`UpdateOrganizationMember` 与 `RemoveOrganizationMember` 对不存在的 `AccountIds` 仍返回 `Success=true`，批量操作后应回查成员列表确认结果。
- **成员去重**：`AddOrganizationMember` 每次都创建新账号，`AccountName` 同名不会复用已有成员，重复调用会产生重复成员记录。
- **移除顺序**：先回收席位再移除成员，否则被拒绝。
- **席位不足**：分配席位前确认对应规格有未分配席位，否则返回 `ASSIGN_SEAT_004`。
- **Key 明文一次性**：`PlainApiKey` 仅创建/重置时返回，遗失只能重置。
- **邀请链接唯一**：换链接必须先撤销旧链接；返回的是 token，需自行拼接完整 URL。
- **文档示例中的占位值**：`ClientToken`、`AccountIds`、`InstanceId`、签名与时间戳均为演示值，实际调用需替换（`ClientToken` 每次请求唯一）。

> **注意**：`UpdateOrganizationMember`、`RemoveOrganizationMember`、`BatchAssignSeats` 的 `AccountIds` 在文档中标注为"可选"，但缺少目标账号时操作无实际对象；批量操作请始终显式传入账号列表，不要依赖默认行为。

## 来源文档

- [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api)
- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-overview)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-authentication)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-organization)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-account-detail)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-member)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/add-organization-member)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) · [官网](https://help.aliyun.com/zh/model-studio/list-organization-members)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization-member)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/remove-organization-member)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization-member-seat-stats)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-assign-seats)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-seat-details)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-revoke-seats)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/create-credit-seat)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat-purchase)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)



# token plan api

Token Plan API 是百炼平台为 Token Plan 团队版提供的管理类 OpenAPI，覆盖组织与账号、成员、席位（分配/回收/购买变配）、邀请链接、API Key 以及订阅用量查询。它分为两类接口：ModelStudio（版本 `2026-02-10`）负责日常资源管理，BssOpenApi（版本 `2023-09-30`）负责席位的下单与变配。所有接口均使用阿里云 AccessKey 签名认证，**不支持** `Authorization: Bearer {API_KEY}` 方式调用。

## 接口范围与服务地址

| 类别 | 版本 | Endpoint | 签名算法 |
| --- | --- | --- | --- |
| 席位购买与变配（BssOpenApi） | `2023-09-30` | `https://business.aliyuncs.com/` | RPC 签名（`HMAC-SHA1`） |
| 其他 Token Plan 接口（ModelStudio） | `2026-02-10` | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `ACS3-HMAC-SHA256` |

完整目录见 [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md)，接口分组、SDK 安装与响应格式见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)。

下单前可用 `QueryProductList` 获取商品参数（`ProductCode=sfm`、`ProductType=sfm_tokenplanteams_dp_cn`、`SubscriptionType=Subscription`），用 `DescribePricingModule` / `GetSubscriptionPrice`（版本 `2017-12-14`）查价，下单后用 `GetOrders`（版本 `2023-09-30`）查订单状态。若 `QueryProductList` 未返回席位商品，以控制台或订单中显示的商品参数为准。

## 认证与权限

详见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

- AccessKey 建议配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，不要写入代码或提交仓库。
- ModelStudio 接口需携带公共请求头：`x-acs-action`（接口名）、`x-acs-version: 2026-02-10`、`x-acs-date`（UTC）、`x-acs-content-sha256`（请求体 SHA256）、`x-acs-signature-nonce`、`Authorization: ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`。
- BssOpenApi 接口全部参数通过表单或 Query String 传递，推荐使用 SDK 的 `CommonRequest`。
- RAM 权限：席位购买与变配需授予 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat`；其余接口按文档授予 ModelStudio Token Plan 权限，主账号可直接调用。

推荐直接使用 SDK 或 OpenAPI Explorer，免去手工签名：

```bash
pip install -U alibabacloud_modelstudio20260210   # ModelStudio
pip install -U alibabacloud_bssopenapi20230930    # BssOpenApi
```

Java 侧 ModelStudio 使用 `com.aliyun:alibabacloud-modelstudio20260210`，BssOpenApi 示例使用 `aliyun-java-sdk-core` 的 `CommonRequest`。

## 核心接口一览

### 组织与账号

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `GetTokenPlanAccountDetail` | GET `/tokenplan/account` | 账号详情及组织/工作空间成员关系树 |
| `GetOrganization` | GET `/tokenplan/organization` | 当前调用者所属组织信息 |
| `UpdateOrganization` | POST `/tokenplan/organization` | 修改 `Name`、`Description`（均可选） |

账号类型 `AccountType` 取值 `ALIYUN` / `SSO` / `SA`；组织角色 `ORG_OWNER` / `ORG_ADMIN` / `ORG_MEMBER`，工作空间角色 `WS_ADMIN` / `WS_MEMBER`。参考 [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)。

### 成员管理

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `AddOrganizationMember` | POST `/tokenplan/organization/member-additions` | `AccountName`(必填)、`OrgRoleCode`(必填)、`SpecType`(可选) |
| `ListOrganizationMembers` | GET `/tokenplan/organization/members` | `Name`、`Status`、`HasSeat`、`PageNum`、`PageSize` |
| `UpdateOrganizationMember` | POST `/tokenplan/organization/members/update` | `AccountIds.N`、`NewRoleCode`(必填) |
| `RemoveOrganizationMember` | POST `/tokenplan/organization/member-removals` | `AccountIds.N`、`Locale` |
| `GetOrganizationMemberSeatStats` | GET `/tokenplan/organization/member-seat-stats` | 无参数 |

要点：

- `AddOrganizationMember` 会**创建新账号并添加成员**，同名不去重，返回 `AccountId` 与 `SeatAssigned`。详见 [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)。
- 移除成员前必须回收席位，持有席位会被拒绝；不存在的 `AccountIds` 仍返回 `Success=true`（[移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)）。
- `ListOrganizationMembers` 返回成员的席位规格、脱敏 API Key、`PackLimitInfo`（共享额度上限、已用/可用/冻结 Credits、周期起止时间）和 `SubscriptionInfo`，是做用量看板的主要数据源（[查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)）。

### 席位管理与购买变配

分配/回收（ModelStudio）：

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `BatchAssignSeats` | POST `/tokenplan/subscription/seat-assignments` | `SeatType`(必填)、`AccountIds.N`、`Locale` |
| `BatchRevokeSeats` | POST `/tokenplan/subscription/seat-revocations` | `Items`(必填，JSON 字符串)、`Locale` |
| `GetSubscriptionSeatDetails` | GET `/tokenplan/subscription/seat-detail` | `PageNo`、`PageSize`、`StatusList.N`、`SeatId`、`SeatType`、`InstanceCode`、`QueryAssigned` |

席位规格统一为 `standard`（标准）、`pro`（高级）、`max`（尊享）。注意两个批量接口的数组编码方式不同：分配用 Flat 格式 `AccountIds.1=...`，回收用 JSON 字符串 `Items=[{"AccountId":"acc_123456789"}]` 并做 URL 编码（[批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)）。

购买与变配（BssOpenApi，POST `https://business.aliyuncs.com/`）：

| Action | 用途 | 特有关键参数 |
| --- | --- | --- |
| `CreateCreditSeat` | 新购一个或多个席位 | `Period`、`PeriodUnit`(`Year`/`Month`)、`AutoRenew`、`SubscriptionConfigs.N.Seats`、`SubscriptionConfigs.N.Configs.N.Code/Value` |
| `AddCreditSeats` | 在现有订阅上新增席位 | `Seats`(≥1)、`Configs.N.Code/Value` |
| `UpgradeCreditSeat` | 升级单个席位档位 | `InstanceId`、`Configs.N.Value`（目标档位 `pro`/`max`） |
| `ReduceCreditSeats` | 退订单个未使用席位 | `InstanceId` |
| `RenewCreditSeat` | 整体续费 | `Period`、`PeriodUnit`、`AutoRenew` |

五个接口共同必填：`ProductCode`、`ProductType`、`SubscriptionType`、`ClientToken`（幂等令牌，≤64 ASCII 字符，每次请求唯一）。`Configs` 的 `Code`/`Value` 需成对填写，典型为 `plan_type` = `standard`/`pro`/`max`。新购示例见 [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)。

> **注意**：`RenewCreditSeat` 调用成功后**立即生成订单并支付**，`AutoRenew=false` 仅表示不开启后续自动续费，不会阻止本次扣款；且该接口不支持指定 `InstanceId`，续费对象为当前账号下的整个席位订阅（[续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)）。

> **注意**：`ReduceCreditSeats` 的外层 `Success` 只表示请求被受理，退款结果以 `Data.Success` 为准，失败时读取 `Data.ErrorInfo` / `Data.ErrorCode`；仅未消耗 Credits 的席位可退订（[退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)）。

### 邀请管理

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `CreateTokenPlanInviteLink` | POST `/tokenplan/invite/link/create` | `SsoSource`(必填：`SAML`/`DINGTALK`)、`ExpireType`(默认 `DAYS_7`，可选 `DAYS_30`/`MONTHS_6`/`YEAR_1`) |
| `GetTokenPlanInviteLink` | GET `/tokenplan/invite/link/get` | 无参数，返回 `Token`、`ExpireTime`(毫秒) |
| `RevokeTokenPlanInviteLink` | POST `/tokenplan/invite/link/revoke` | 无参数 |
| `GetTokenPlanOrgInviteConfig` | GET `/tokenplan/invite/config/get` | 无参数 |
| `SetTokenPlanOrgInviteConfig` | POST `/tokenplan/invite/config/set` | `DefaultRoleId`、`SeatAssignStrategy`（均必填） |

每个用户同时只能有一个有效邀请链接，重复创建会返回已有链接；需要新链接必须先 Revoke。接口只返回 token，链接需自行拼接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`（[创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)）。

邀请配置中 `DefaultRoleId` 取 `SYSTEM_ROLE_ORG_ADMIN` / `SYSTEM_ROLE_ORG_MEMBER`，`SeatAssignStrategy` 取 `HIGH_TO_LOW` / `LOW_TO_HIGH` / `NONE`（[设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md)）。

> **注意**：邀请配置使用带前缀的角色 ID（`SYSTEM_ROLE_ORG_MEMBER`），而成员接口使用角色 Code（`ORG_MEMBER`），两者不可混用，否则会触发 `ORG-1003` 或 `INVITE-1003`。

### API Key 管理

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `CreateTokenPlanKey` | POST `/tokenplan/api-keys` | `AccountId`(必填)、`Description`(可选) |
| `RotateTokenPlanKey` | POST `/tokenplan/api-key-rotations` | `ApiKeyId`(必填) |

`PlainApiKey` 明文**仅在创建或重置时返回一次**，之后只能通过 `MaskedApiKey`（如 `sk_***cdef`）识别；重置后 `ApiKeyId` 不变，只有 Key 值变化（[创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)、[重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)）。请在返回时立即持久化到密钥管理系统。

### 订阅与用量

| Action | 方法与路径 | 返回要点 |
| --- | --- | --- |
| `GetSubscriptionStats` | GET `/tokenplan/subscription/stats` | 订阅起止时间；按 `SeatType` 分组的 `TotalSeats`、`AssignedSeats`、`SeatCredits`、`SeatRemainingCredits`、`SeatRefreshTime` |
| `ListSubscriptionSharedPackages` | GET `/tokenplan/subscription/shared-packages` | 分页共享包明细，含 `EquityList`（`CycleTotalValue`、`CycleSurplusValue`、周期起止毫秒）与 `Status` |

共享包/席位状态枚举：`CREATING`、`NORMAL`、`LIMIT`（欠费受限）、`RELEASE`（到期释放）、`STOP`（到期停机）、`REFUNDED`。参见 [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) 与 [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)。

## 关键参数约定

- **参数位置**：ModelStudio 接口所有业务参数走 Query String（包括 POST 接口）；BssOpenApi 走表单或 Query String。
- **数组编码**：多数组用 Flat 格式 `参数名.序号`（序号从 1 开始），如 `AccountIds.1`、`StatusList.1=NORMAL`、`SubscriptionConfigs.1.Configs.1.Code`；`BatchRevokeSeats.Items` 例外，为 URL 编码后的 JSON 字符串。
- **分页**：成员列表用 `PageNum`（默认 1）+ `PageSize`（默认 20，最大 100）；席位明细与共享包用 `PageNo`（默认 1）+ `PageSize`（默认 10）。

> **注意**：分页参数命名在不同接口间不一致（`PageNum` vs `PageNo`），且默认页大小不同（20 vs 10），封装通用分页逻辑时需按接口区分。

- **时间字段**：`CycleStartTime`、`CycleEndTime`、`SubscriptionStartTime`、`ExpireTime` 等为毫秒时间戳（integer）；`CreatedAt`、`GmtCreate`、`ResetAt` 等为字符串时间。
- **多语言**：部分接口支持 `Locale`，取值 `zh-CN` / `en-US`。

## 使用方式

1. 创建 AccessKey 并配置环境变量，为 RAM 用户授权。
2. 安装对应 SDK（ModelStudio 与 BssOpenApi 是两个独立包）。
3. 通过 SDK 或 OpenAPI Explorer 发起调用，由 SDK 生成公共头/公共参数与签名。
4. 解析响应：成功为 `Success=true` + `Data`；业务失败为 HTTP 200 + `Success=false` + `Code` + `Message`。
5. 记录 RequestId 便于排障：ModelStudio 在响应头 `x-acs-request-id`，BssOpenApi 在响应体 `RequestId`。

典型流程：`CreateCreditSeat` 新购 → `GetSubscriptionSeatDetails` 拿到 `SeatId`/`InstanceCode` → `AddOrganizationMember` 或邀请链接加入成员 → `BatchAssignSeats` 分配席位 → `CreateTokenPlanKey` 生成调用凭证 → `GetSubscriptionStats` / `ListOrganizationMembers` 监控用量。

curl 示例（ModelStudio，签名需自行计算或用 SDK 生成）：

```bash
curl -X GET "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/subscription/stats" \
  --header "x-acs-action: GetSubscriptionStats" \
  --header "x-acs-version: 2026-02-10" \
  --header "x-acs-date: 2026-01-01T12:00:00Z" \
  --header "x-acs-content-sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" \
  --header "x-acs-signature-nonce: ${SIGNATURE_NONCE}" \
  --header "Authorization: ACS3-HMAC-SHA256 Credential=${ALIBABA_CLOUD_ACCESS_KEY_ID},SignedHeaders=host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version,Signature=${SIGNATURE}"
```

## 错误码与排查

完整列表见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)。常见项：

| HTTP | Code | 处理建议 |
| --- | --- | --- |
| 400 | `MissingParameter` / `MissingPeriod` / `MissingSeats` / `MissingAccountName` / `MissingOrgRoleCode` / `MissingNewRoleCode` / `MissingSeatType` / `MissingSsoSource` | 补齐对应必填参数 |
| 400 | `InvalidParameter` | 检查类型、取值与数组格式（Flat 序号、JSON 编码） |
| 400 | `SignatureDoesNotMatch` | 改用 SDK 签名，核对算法、参数排序与编码 |
| 400 | `NotApplicable` | 站点与域名地域不匹配，席位接口须用 `business.aliyuncs.com` |
| 403 | `Un[support](support.md)ed

## 来源文档

- [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api)
- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-overview)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-authentication)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-organization)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-account-detail)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-member)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/add-organization-member)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) · [官网](https://help.aliyun.com/zh/model-studio/list-organization-members)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization-member)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/remove-organization-member)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization-member-seat-stats)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-assign-seats)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-revoke-seats)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-seat-details)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat-purchase)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/create-credit-seat)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)



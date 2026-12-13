# token plan api

Token Plan API 是百炼 Token Plan 团队版的管理类 OpenAPI，用于以编程方式管理组织、成员、席位（购买/变配/分配/回收）、成员邀请、API Key 以及订阅额度与用量查询。它由两套接口组成：管理类接口属于 ModelStudio（版本 `2026-02-10`），席位购买与变配接口属于 BssOpenApi（版本 `2023-09-30`），两者的服务地址、签名算法和 SDK 均不同。所有接口使用阿里云 AccessKey 签名，**不支持** `Authorization: Bearer {API_KEY}`。

## 接口体系与服务地址

| 接口类别 | 产品 / 版本 | Endpoint | 签名算法 |
| --- | --- | --- | --- |
| 组织、成员、席位分配、邀请、API Key、订阅用量 | ModelStudio / `2026-02-10` | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `ACS3-HMAC-SHA256`（ROA 风格） |
| 席位购买与变配 | BssOpenApi / `2023-09-30` | `https://business.aliyuncs.com/` | RPC 签名 `HMAC-SHA1` |

详见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) 与 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

下单前可用 `QueryProductList` 获取 `ProductCode`、`ProductType`、`SubscriptionType`（Token Plan 团队版示例取值：`sfm`、`sfm_tokenplanteams_dp_cn`、`Subscription`）；用 `DescribePricingModule`、`GetSubscriptionPrice` 查询定价；下单后用 `GetOrders` 查询订单状态。

> **注意**：定价接口 `GetSubscriptionPrice` 使用版本 `2017-12-14`，与席位接口的 `2023-09-30` 不同；`GetOrders` 使用 `2023-09-30`。混用版本号会返回 `InvalidAction.NotFound`。若 `QueryProductList` 未返回席位商品，可改用控制台或订单中显示的商品参数。

## 认证与权限

1. 在阿里云控制台创建 AccessKey，建议注入环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，不要硬编码。
2. ModelStudio 接口需携带公共请求头：`x-acs-action`（接口名，如 `GetOrganization`）、`x-acs-version: 2026-02-10`、`x-acs-date`（UTC）、`x-acs-content-sha256`（请求体 SHA256）、`x-acs-signature-nonce`、`Authorization: ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`。
3. BssOpenApi 接口全部参数通过表单或 Query String 传递，推荐使用 SDK 的 `CommonRequest` 自动签名。
4. RAM 用户需授权：席位类为 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat`；其余按接口文档授予 ModelStudio Token Plan 权限。主账号可直接调用。

## 接口清单

### 组织与账号

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `GetTokenPlanAccountDetail` | GET `/tokenplan/account` | 无；返回账号类型（`ALIYUN`/`SSO`/`SA`）与组织→工作空间成员关系树 |
| `GetOrganization` | GET `/tokenplan/organization` | 无；按调用者身份返回当前组织 |
| `UpdateOrganization` | POST `/tokenplan/organization` | `Name`、`Description`（均可选） |

组织角色编码：`ORG_OWNER`、`ORG_ADMIN`、`ORG_MEMBER`；工作空间角色：`WS_ADMIN`、`WS_MEMBER`。参见 [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md)。

### 成员管理

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `AddOrganizationMember` | POST `/tokenplan/organization/member-additions` | `AccountName`（必填）、`OrgRoleCode`（必填，`ORG_ADMIN`/`ORG_MEMBER`）、`SpecType`（可选） |
| `ListOrganizationMembers` | GET `/tokenplan/organization/members` | `Name`（模糊匹配名称/邮箱）、`Status`、`HasSeat`、`PageNum`、`PageSize` |
| `UpdateOrganizationMember` | POST `/tokenplan/organization/members/update` | `AccountIds.N`、`NewRoleCode`（必填，批量统一变更） |
| `RemoveOrganizationMember` | POST `/tokenplan/organization/member-removals` | `AccountIds.N`、`Locale` |
| `GetOrganizationMemberSeatStats` | GET `/tokenplan/organization/member-seat-stats` | 无；返回成员总数、各角色人数、已/未分配席位数 |

`ListOrganizationMembers` 的返回项包含席位（`SeatId`、`SpecType`）、脱敏 API Key（`ApiKeyId`、`MaskedApiKey`）、额度限制 `PackLimitInfo`（`HasShareLimit`、`UpperLimit`、`UsedCredits`、`AvailableLimit`、`FrozenCredits`、周期起止时间）与 `SubscriptionInfo`，是做成员级用量巡检的主要数据源，见 [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)。

### 席位分配与查询（ModelStudio）

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `BatchAssignSeats` | POST `/tokenplan/subscription/seat-assignments` | `SeatType`（必填）、`AccountIds.N`、`Locale` |
| `BatchRevokeSeats` | POST `/tokenplan/subscription/seat-revocations` | `Items`（必填，JSON 字符串）、`Locale` |
| `GetSubscriptionSeatDetails` | GET `/tokenplan/subscription/seat-detail` | `PageNo`、`PageSize`、`StatusList.N`、`SeatId`、`SeatType`、`InstanceCode`、`QueryAssigned` |

席位明细返回 `InstanceCode`、`SeatId`、`SpecType`、`AssignedStatus`（`ASSIGNED`/`UNASSIGNED`）、绑定成员，以及 `EquityList` 中的周期额度（`CycleStartTime`/`CycleEndTime`/`CycleTotalValue`/`CycleSurplusValue`，时间为毫秒）。其中 `InstanceCode` 即购买变配接口所需的 `InstanceId`，见 [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)。

### 席位购买与变配（BssOpenApi，POST `https://business.aliyuncs.com/`）

| Action | 用途 | 特有关键参数 |
| --- | --- | --- |
| `CreateCreditSeat` | 新购一个或多个席位 | `Period`、`PeriodUnit`（`Year`/`Month`）、`AutoRenew`、`SubscriptionConfigs.N.Seats`、`SubscriptionConfigs.N.Configs.N.Code/Value` |
| `AddCreditSeats` | 在现有订阅上新增席位 | `Seats`（≥1）、`Configs.N.Code/Value` |
| `UpgradeCreditSeat` | 升级单个席位档位 | `InstanceId`、`Configs.N.Code/Value`（目标档位 `pro`/`max`） |
| `ReduceCreditSeats` | 退订单个未使用席位 | `InstanceId`（仅未消费 Credits 的席位） |
| `RenewCreditSeat` | 整体续费当前席位订阅 | `Period`、`PeriodUnit`、`AutoRenew`；不支持指定 `InstanceId` |

公共必填参数：`ProductCode`、`ProductType`、`SubscriptionType`、`ClientToken`（幂等令牌，≤64 ASCII 字符，每次请求唯一）。规格通过 `Configs` 的 `Code=plan_type`、`Value=standard|pro|max` 表达，`Code` 与 `Value` 必须成对填写。返回 `Data.OrderId` 与 `Data.InstanceId`。详见 [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)。

### 邀请管理

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `CreateTokenPlanInviteLink` | POST `/tokenplan/invite/link/create` | `SsoSource`（必填，`SAML`/`DINGTALK`）、`ExpireType`（默认 `DAYS_7`，可选 `DAYS_30`/`MONTHS_6`/`YEAR_1`） |
| `GetTokenPlanInviteLink` | GET `/tokenplan/invite/link/get` | 无；返回 `Token`、`ExpireTime`（毫秒） |
| `RevokeTokenPlanInviteLink` | POST `/tokenplan/invite/link/revoke` | 无 |
| `GetTokenPlanOrgInviteConfig` | GET `/tokenplan/invite/config/get` | 无 |
| `SetTokenPlanOrgInviteConfig` | POST `/tokenplan/invite/config/set` | `DefaultRoleId`（`SYSTEM_ROLE_ORG_ADMIN`/`SYSTEM_ROLE_ORG_MEMBER`）、`SeatAssignStrategy`（`HIGH_TO_LOW`/`LOW_TO_HIGH`/`NONE`），均必填 |

接口只返回 token，链接需自行拼接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`。每个用户同时只允许一个有效链接，重复创建会返回已有链接；需要新链接必须先调用 revoke，见 [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)。

### API Key 管理

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `CreateTokenPlanKey` | POST `/tokenplan/api-keys` | `AccountId`（必填，当前工作空间内账号）、`Description`；返回 `ApiKeyId`、`PlainApiKey`、`MaskedApiKey` |
| `RotateTokenPlanKey` | POST `/tokenplan/api-key-rotations` | `ApiKeyId`（必填）；仅 Key 值变化，`ApiKeyId` 不变，返回新 `PlainApiKey` 与 `ResetAt` |

`PlainApiKey` 仅在创建或重置时返回一次，必须立即持久化到密钥管理系统，后续只能通过 `MaskedApiKey` 识别，见 [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)。

### 订阅与用量

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `GetSubscriptionStats` | GET `/tokenplan/subscription/stats` | 订阅起止时间；按 `SeatType` 分组返回 `TotalSeats`、`AssignedSeats`、`SeatCredits`、`SeatRemainingCredits`、`SeatRefreshTime` |
| `ListSubscriptionSharedPackages` | GET `/tokenplan/subscription/shared-packages` | `PageNo`、`PageSize`、`StatusList.N`；返回共享包周期额度与 `Status` |

共享包/席位状态取值：`CREATING`、`NORMAL`、`LIMIT`（欠费受限）、`RELEASE`（到期释放）、`STOP`（到期停机）、`REFUNDED`。参见 [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)。

## 关键参数约定

- **席位规格**：`standard`（标准）、`pro`（高级）、`max`（尊享）。字段名随接口而变：添加成员/席位明细/统计用 `SpecType`，批量分配与席位明细筛选用 `SeatType`，购买变配用 `Configs.N.Value`。
- **数组传参**：多数接口用 Flat 格式 `参数名.序号`（序号从 1 开始），如 `AccountIds.1=acc_123456789`、`StatusList.1=NORMAL`、`SubscriptionConfigs.1.Configs.1.Code=plan_type`。
- **分页**：成员列表用 `PageNum`（默认 1）+ `PageSize`（默认 20，最大 100）；席位明细与共享包用 `PageNo`（默认 1）+ `PageSize`（默认 10）。分页参数必须大于 0，否则返回 `RESOURCE-1004`。
- **多语言**：部分接口支持 `Locale=zh-CN|en-US`，影响错误信息语言。
- **幂等**：仅 BssOpenApi 席位接口提供 `ClientToken`；ModelStudio 写接口无幂等令牌，重试需自行去重。

> **注意**：数组格式不统一——`BatchAssignSeats`/`UpdateOrganizationMember`/`RemoveOrganizationMember` 用 Flat 格式，而 `BatchRevokeSeats` 的 `Items` 是 JSON 字符串（如 `Items=[{"AccountId":"acc_123456789"}]`）且需 URL 编码。混用会导致 `InvalidParameter`。

> **注意**：分页参数名与默认值在不同接口间不一致（`PageNum`/20 与 `PageNo`/10），封装通用分页逻辑时需按接口区分。

## 使用方式

### 安装 SDK

```bash
# ModelStudio（组织/成员/席位分配/邀请/Key/订阅）
pip install -U alibabacloud_modelstudio20260210

# BssOpenApi（席位购买与变配）
pip install -U alibabacloud_bssopenapi20230930
```

Java 侧 ModelStudio 使用 `com.aliyun:alibabacloud-modelstudio20260210`；BssOpenApi 示例使用 `aliyun-java-sdk-core` 的 `CommonRequest`。也可在 OpenAPI Explorer（`https://api.aliyun.com/api/ModelStudio/2026-02-10/<Action>`）直接调试，免去手工签名。

### 调用示例（ModelStudio）

```bash
curl -X POST "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/subscription/seat-assignments?SeatType=standard&AccountIds.1=acc_123456789&Locale=zh-CN" \
  --header "x-acs-action: BatchAssignSeats" \
  --header "x-acs-version: 2026-02-10" \
  --header "x-acs-date: 2026-01-01T12:00:00Z" \
  --header "x-acs-content-sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" \
  --header "x-acs-signature-nonce: ${SIGNATURE_NONCE}" \
  --header "Authorization: ACS3-HMAC-SHA256 Credential=${ALIBABA_CLOUD_ACCESS_KEY_ID},SignedHeaders=host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version,Signature=${SIGNATURE}"
```

示例中的签名与 nonce 为占位值，实际调用请由 SDK 生成。空请求体的 `x-acs-content-sha256` 即上例中的空串 SHA256。

### 典型编排流程

1. `QueryProductList` → `CreateCreditSeat` 下单 → `GetOrders` 确认订单成功。
2. `GetSubscriptionSeatDetails` 获取 `InstanceCode` 与 `AssignedStatus`。
3. `AddOrganizationMember`（或邀请链接）建立成员 → `BatchAssignSeats` 分配席位。
4. `CreateTokenPlanKey` 为成员签发 API Key 并落库保存明文。
5. `GetSubscriptionStats` / `ListOrganizationMembers` 做额度与用量监控；离职时先 `BatchRevokeSeats` 再 `RemoveOrganizationMember`。

## 响应与错误处理

- 成功：`Success=true` + `Data`。
- 业务失败：HTTP 200 + `Success=false`、`Code`、`Message`（如 `ASSIGN_SEAT_004` 无可用席位、`ORG-1003` 预置角色不存在、`COMMON-1004` 参数取值无效、`INVITE-1003` 邀请角色不允许）。
- 网关/鉴权/参数校验失败：4xx/5xx，如 `MissingParameter`、`InvalidParameter`、`SignatureDoesNotMatch`、`InvalidAccessKeyId.NotFound`、`NotAuthorized`（附 `AccessDeniedDetail`）、`NotApplicable`（站点与域名地域不匹配）、`UnsupportedHTTPMethod`、`InternalError`。
- `RequestId` 位置不同：ModelStudio 在响应头 `x-acs-request-id`，BssOpenApi 在响应体。排障时务必记录。

完整列表见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)。

> **注意**：错误码文档中部分 ModelStudio 参数缺失类错误（如 `MissingAccountName`、`MissingSeatType`、`MissingSsoSource`）标为 HTTP 400，而概览描述业务失败统一返回 HTTP 200 + `Success=false`。客户端应同时判断 HTTP 状态码与响应体 `Success`/`Code`，不要只依赖其中一种。

## 限制与注意事项

- **计费类操作不可撤销**：`RenewCreditSeat` 调用成功即生成订单并支付，`AutoRenew=false` 仅表示不开启后续自动续费，不会阻止本次扣款；`CreateCreditSeat`、`AddCreditSeats`、`UpgradeCreditSeat` 同样会直接下单。参见 [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)。
- **退订条件严格**：`ReduceCreditSeats` 仅支持未使用 Credits 的席位，且一次一个 `InstanceId`。外层 `Success` 只表示请求被受理，退款结果以 `Data.Success` 为准，失败原因见 `Data.ErrorCode` / `Data.ErrorInfo`，见 [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)。
- **移除成员前置条件**：成员持有席位时会被拒绝移除，必须先回收席位。
- **静默成功语义**：`UpdateOrganizationMember` 与 `RemoveOrganizationMember` 对不存在的 `AccountIds` 仍返回 `Success=true`，不能据此判断操作实际生效，需回查成员列表。
- **成员同名不去重**：`AddOrganizationMember` 每次都会创建新账号与成员记录，`AccountName` 相同不会复用已有成员，批量脚本需自行做幂等控制。
- **明文 Key 一次性返回**：创建/重置后未保存 `PlainApiKey` 只能再次 `RotateTokenPlanKey`，会导致旧 Key 失效。
- **地域固定**：ModelStudio 接口目前仅 `cn-beijing` 域名；席位购买变配必须使用 `business.aliyuncs.com` 且方法为 POST，否则返回 `NotApplicable` 或 `UnsupportedHTTPMethod`。
- **AccessKey 安全**：AccessKey 代表账号或 RAM 用户身份，泄露即等同权限泄露；请使用环境变量或密钥托管，勿提交到代码仓库。

## 来源文档

- [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api)
- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-overview)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-authentication)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-account-detail)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-member)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) · [官网](https://help.aliyun.com/zh/model-studio/list-organization-members)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/add-organization-member)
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
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-organization)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)



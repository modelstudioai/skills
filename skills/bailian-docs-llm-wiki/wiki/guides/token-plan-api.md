# token plan api

Token Plan API 是百炼 Token Plan 团队版的管理类 OpenAPI，用于以编程方式管理组织、成员、席位（购买/分配/回收/变配）、邀请链接、API Key 以及订阅与 Credits 用量。它不是模型推理接口：所有管理类调用均使用阿里云 AccessKey 签名，**不支持** `Authorization: Bearer {API_KEY}`；生成的 API Key 才用于后续的模型调用。接口分为 ModelStudio（版本 `2026-02-10`）与 BssOpenApi（版本 `2023-09-30`，仅席位购买与变配）两类，签名方式与服务地址不同，详见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)。

## 功能范围与接口分组

| 分组 | 能力 | 所属服务 |
| --- | --- | --- |
| 组织与账号 | 获取账号详情、获取/修改组织信息 | ModelStudio |
| 成员管理 | 添加、查询、改角色、移除成员，成员与席位统计 | ModelStudio |
| 席位管理 | 批量分配/回收席位、查询订阅席位明细 | ModelStudio |
| 席位购买与变配 | 新购、新增、升级、退订、续费 | BssOpenApi |
| 邀请管理 | 创建/获取/撤销邀请链接、读写邀请配置 | ModelStudio |
| API Key 管理 | 创建、重置 API Key | ModelStudio |
| 订阅与用量 | 席位与额度统计、共享包明细 | ModelStudio |

席位规格（`SpecType` / `SeatType` / `plan_type`）统一为三档：`standard`（标准）、`pro`（高级）、`max`（尊享）。

## 服务地址与认证

| 接口类型 | Endpoint | 版本 | 签名 |
| --- | --- | --- | --- |
| 席位购买与变配 | `https://business.aliyuncs.com/` | `2023-09-30` | RPC 签名 `HMAC-SHA1` |
| 其他 Token Plan 接口 | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `2026-02-10` | `ACS3-HMAC-SHA256` |

ModelStudio 接口需携带公共请求头：`x-acs-action`（接口名，如 `GetOrganization`）、`x-acs-version`、`x-acs-date`（UTC）、`x-acs-content-sha256`（请求体 SHA256）、`x-acs-signature-nonce`、`Authorization`。BssOpenApi 接口的全部参数（含 `Action`、`Version`、签名公共参数）通过表单或 Query String 传递。推荐使用 SDK 或 OpenAPI Explorer 自动签名，配置细节见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

RAM 权限：席位购买与变配需授予 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat` 等；其他接口按接口文档授予 ModelStudio Token Plan 权限，主账号可直接调用。AccessKey 建议放在环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET` 中。

SDK 安装：

```bash
pip install -U alibabacloud_modelstudio20260210   # ModelStudio
pip install -U alibabacloud_bssopenapi20230930    # BssOpenApi
```

Java 侧 ModelStudio 使用 `com.aliyun:alibabacloud-modelstudio20260210`；BssOpenApi 示例使用 `aliyun-java-sdk-core` 的 `CommonRequest`。

## 关键参数约定

### 参数传递格式

- ModelStudio 接口：**所有参数走 Query String**（包括 POST 接口）。
- 数组参数默认使用 Flat 格式：`AccountIds.1=acc_123456789`、`StatusList.1=NORMAL`，序号从 1 开始。
- 例外：`BatchRevokeSeats` 的 `Items` 是 JSON 字符串并需 URL 编码，如 `Items=[{"AccountId":"acc_123456789"}]`，见 [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)。
- BssOpenApi 嵌套数组：`SubscriptionConfigs.1.Seats`、`SubscriptionConfigs.1.Configs.1.Code`。

> **注意**：数组序列化方式不统一（Flat vs JSON 字符串），不能对所有接口套用同一套编码逻辑；以各接口文档为准。

### 席位购买公共参数

`ProductCode`（如 `sfm`）、`ProductType`（如 `sfm_tokenplanteams_dp_cn`）、`SubscriptionType`（如 `Subscription`）通过 `QueryProductList` 获取；`ClientToken` 必填，需每次请求唯一，最长 64 个 ASCII 字符。定价可用 `DescribePricingModule` / `GetSubscriptionPrice`（版本 `2017-12-14`）查询，订单状态用 `GetOrders`（`2023-09-30`）查询。

> **注意**：文档示例中的 `ClientToken` 仅为演示值，直接复用会导致幂等命中；若 `QueryProductList` 未返回席位商品，需改用控制台或订单中显示的商品参数。

### 分页参数

| 接口 | 页码参数 | 默认每页 |
| --- | --- | --- |
| `ListOrganizationMembers` | `PageNum` | 20（最大 100） |
| `GetSubscriptionSeatDetails` | `PageNo` | 10 |
| `ListSubscriptionSharedPackages` | `PageNo` | 10 |

> **注意**：页码参数名与默认页大小在不同接口间不一致（`PageNum` vs `PageNo`），封装通用分页逻辑时需按接口区分；分页值必须大于 0，否则返回 `RESOURCE-1004`。

### 角色与策略枚举

- 组织角色：`ORG_OWNER`、`ORG_ADMIN`、`ORG_MEMBER`；工作空间角色：`WS_ADMIN`、`WS_MEMBER`。可写入的角色仅 `ORG_ADMIN` / `ORG_MEMBER`。
- 邀请配置 `DefaultRoleId`：`SYSTEM_ROLE_ORG_ADMIN`、`SYSTEM_ROLE_ORG_MEMBER`；`SeatAssignStrategy`：`HIGH_TO_LOW`、`LOW_TO_HIGH`、`NONE`。
- 邀请链接 `ExpireType`：`DAYS_7`（默认）、`DAYS_30`、`MONTHS_6`、`YEAR_1`；`SsoSource` 必填，取 `SAML` 或 `DINGTALK`。
- 席位状态：`CREATING`、`NORMAL`、`LIMIT`（欠费受限）、`RELEASE`、`STOP`、`REFUNDED`；分配状态 `ASSIGNED` / `UNASSIGNED`。

## 使用方式

### 典型流程

1. `GetTokenPlanAccountDetail` / `GetOrganization` 确认账号与组织上下文（均无请求参数，按调用者身份返回）。
2. 购买席位：`CreateCreditSeat`（新购，需 `Period`、`PeriodUnit`、`SubscriptionConfigs`）或 `AddCreditSeats`（在已有订阅上加席位，需 `Seats`）。
3. 加入成员：`AddOrganizationMember`（直接建号并可带 `SpecType` 分配席位）或邀请链接方式。
4. 分配席位：`BatchAssignSeats`（`SeatType` 必填 + `AccountIds.N`）；回收用 `BatchRevokeSeats`。
5. 为成员创建 API Key：`CreateTokenPlanKey`（`AccountId` 必填），返回的 `PlainApiKey` 用于模型调用。
6. 监控用量：`GetSubscriptionStats`、`GetOrganizationMemberSeatStats`、`GetSubscriptionSeatDetails`、`ListSubscriptionSharedPackages`。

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

### 接口速查

| Action | 方法与路径 |
| --- | --- |
| `GetTokenPlanAccountDetail` | GET `/tokenplan/account` |
| `GetOrganization` / `UpdateOrganization` | GET / POST `/tokenplan/organization` |
| `AddOrganizationMember` | POST `/tokenplan/organization/member-additions` |
| `ListOrganizationMembers` | GET `/tokenplan/organization/members` |
| `UpdateOrganizationMember` | POST `/tokenplan/organization/members/update` |
| `RemoveOrganizationMember` | POST `/tokenplan/organization/member-removals` |
| `GetOrganizationMemberSeatStats` | GET `/tokenplan/organization/member-seat-stats` |
| `BatchAssignSeats` / `BatchRevokeSeats` | POST `/tokenplan/subscription/seat-assignments` / `seat-revocations` |
| `GetSubscriptionSeatDetails` | GET `/tokenplan/subscription/seat-detail` |
| `GetSubscriptionStats` | GET `/tokenplan/subscription/stats` |
| `ListSubscriptionSharedPackages` | GET `/tokenplan/subscription/shared-packages` |
| `CreateTokenPlanInviteLink` / `GetTokenPlanInviteLink` / `RevokeTokenPlanInviteLink` | POST `create` / GET `get` / POST `revoke`，前缀 `/tokenplan/invite/link/` |
| `GetTokenPlanOrgInviteConfig` / `SetTokenPlanOrgInviteConfig` | GET `get` / POST `set`，前缀 `/tokenplan/invite/config/` |
| `CreateTokenPlanKey` | POST `/tokenplan/api-keys` |
| `RotateTokenPlanKey` | POST `/tokenplan/api-key-rotations` |
| `CreateCreditSeat` / `AddCreditSeats` / `UpgradeCreditSeat` / `ReduceCreditSeats` / `RenewCreditSeat` | POST `https://business.aliyuncs.com/`（`Action` 区分） |

### 响应格式

- 成功：`Success=true` + `Data`。
- 业务失败：**HTTP 200** + `Success=false` + `Code` + `Message`（如 `ASSIGN_SEAT_004`、`COMMON-1004`）。
- 网关/鉴权/参数校验失败：4xx/5xx。
- `RequestId`：ModelStudio 在响应头 `x-acs-request-id`；BssOpenApi 在响应体。

因此客户端不能仅以 HTTP 状态码判断成败，必须解析 `Success` 与 `Code`。

## 限制与注意事项

**成员与席位**

- `AddOrganizationMember` 会创建新账号，`AccountName` 同名**不去重**，重复调用会产生重复成员。
- 成员持有席位时 `RemoveOrganizationMember` 会拒绝移除，需先 `BatchRevokeSeats`。
- `UpdateOrganizationMember` / `RemoveOrganizationMember` 对不存在的 `AccountIds` 不报错，仍返回 `Success=true`，需自行校验结果。
- 分配席位失败常见码：`ASSIGN_SEAT_004`（无该规格可用席位）、`ASSIGN_SEAT_005`（成员无可回收席位）。

**购买与变配**

- `UpgradeCreditSeat`、`ReduceCreditSeats` 需 `InstanceId`，取自 `GetSubscriptionSeatDetails` 返回的 `InstanceCode`。
- 退订仅支持**未使用 Credits** 的席位；外层 `Success` 只表示请求被受理，退款结果看 `Data.Success`、`Data.ErrorInfo`、`Data.ErrorCode`，见 [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)。
- `RenewCreditSeat` 对当前账号下的席位订阅**整体续费**，不支持指定 `InstanceId`；调用成功即刻下单并支付。

> **注意**：`AutoRenew=false` 仅表示不开启后续自动续费，**不会阻止本次支付**；调用前务必确认 `Period` / `PeriodUnit` 与金额。

**邀请链接**

- 每个用户只允许存在一个有效邀请链接；已有有效链接时 `CreateTokenPlanInviteLink` 直接返回旧链接，需先 `RevokeTokenPlanInviteLink` 才能生成新链接。
- 接口只返回 `Token`（及 `ExpireTime`），链接需自行拼接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`。

**API Key**

- `PlainApiKey` 仅在创建（`CreateTokenPlanKey`）和重置（`RotateTokenPlanKey`）时返回一次，之后只能拿到 `MaskedApiKey`，必须即时安全存储。
- 重置只更换 Key 值，`ApiKeyId` 不变，依赖旧 Key 的服务需同步更新。

**常见错误码**（完整表见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)）

| Code | 含义与处理 |
| --- | --- |
| `MissingParameter` / `MissingPeriod` / `MissingSeats` / `MissingSeatType` / `MissingSsoSource` 等 | 补齐对应必填参数 |
| `InvalidParameter` | 检查取值与数组格式（`Configs.1.Code` 等） |
| `NotAuthorized` | RAM 权限不足或调用者 UID 与资源归属不符，参考 `AccessDeniedDetail` |
| `NotApplicable` | 站点与域名地域不匹配，席位接口须用 `business.aliyuncs.com` |
| `UnsupportedHTTPMethod` (403) | BSS 席位接口须用 POST；ModelStudio 用错方法返回 `InvalidAction.Mismatch` / `InvalidAction.NotFound` |
| `InvalidAction.NotFound` (404) | 检查 `Action` 与 `Version`（`2023-09-30` vs `2026-02-10`） |
| `SignatureDoesNotMatch` | 改用 SDK 签名，检查排序与编码 |
| `ORG-1003` / `COMMON-1004` / `INVITE-1003` / `RESOURCE-1004` | 角色码、参数取值、邀请角色、分页参数非法（HTTP 200） |
| `InternalError` (500) | 记录 `RequestId` 后重试，持续失败提交工单 |

## 来源文档

- [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api)
- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-overview)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-authentication)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-organization)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-account-detail)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/add-organization-member)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-member)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/remove-organization-member)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization-member)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization-member-seat-stats)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-assign-seats)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-seat-details)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-revoke-seats)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/create-credit-seat)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat-purchase)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) · [官网](https://help.aliyun.com/zh/model-studio/list-organization-members)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)



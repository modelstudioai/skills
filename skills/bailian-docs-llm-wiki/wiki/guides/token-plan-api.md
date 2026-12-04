# token plan api

Token Plan API 用于管理百炼 Token Plan 团队版的组织、成员、席位、邀请链接、API Key 和订阅用量，适合将团队版资源纳入自动化运维流程。接口分为两类：管理类接口属于 ModelStudio（版本 `2026-02-10`），席位购买与变配接口属于 BssOpenApi（版本 `2023-09-30`），两者的服务地址与签名算法不同。全部接口使用阿里云 AccessKey 认证，不支持 `Authorization: Bearer {API_KEY}`。

## 接口范围与服务地址

| 类别 | Endpoint | 版本 | 签名算法 |
| --- | --- | --- | --- |
| 席位购买与变配 | `https://business.aliyuncs.com/` | `2023-09-30` | RPC 签名（`HMAC-SHA1`） |
| 其他 Token Plan 接口 | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `2026-02-10` | `ACS3-HMAC-SHA256` |

接口按功能分为七组：组织与账号、成员管理、席位管理、席位购买与变配、邀请管理、API Key 管理、订阅与用量。完整分组与调用入口见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)。

下单前可通过 `QueryProductList` 获取商品参数，通过 `DescribePricingModule` 和 `GetSubscriptionPrice`（版本 `2017-12-14`）查询定价；下单成功后用 `GetOrders` 查询订单状态。若 `QueryProductList` 未返回席位商品，可使用控制台或订单中显示的商品参数。

## 认证与权限

AccessKey 建议配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，不要明文写入代码或提交到仓库。

**ModelStudio 接口**需携带公共请求头：`x-acs-action`（接口名）、`x-acs-version`（固定 `2026-02-10`）、`x-acs-date`（UTC）、`x-acs-content-sha256`（请求体 SHA256）、`x-acs-signature-nonce`（随机数）以及 `Authorization: ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`。

**BssOpenApi 接口**全部参数通过表单或 Query String 传递，推荐使用 SDK 的 `CommonRequest`。

RAM 权限方面，席位购买与变配需授予 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat` 等权限；其他接口按各接口文档授予 ModelStudio Token Plan 权限，主账号可直接调用。详见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

## 核心接口一览

### 组织与账号

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `GetTokenPlanAccountDetail` | GET `/tokenplan/account` | 账号详情及组织/工作空间成员关系树 |
| `GetOrganization` | GET `/tokenplan/organization` | 组织信息（名称、状态、Owner 等） |
| `UpdateOrganization` | POST `/tokenplan/organization` | 修改 `Name`、`Description`（均可选） |

账号类型有 `ALIYUN`、`SSO`、`SA`；组织角色编码为 `ORG_OWNER`、`ORG_ADMIN`、`ORG_MEMBER`，工作空间角色为 `WS_ADMIN`、`WS_MEMBER`。

> **注意**：[获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md) 的描述称"通过 OrgId 获取指定组织的信息"，但请求参数一节标注该接口无请求参数，实际以当前调用身份所属组织为准，无需传 `OrgId`。

### 成员管理

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `AddOrganizationMember` | POST `/tokenplan/organization/member-additions` | `AccountName`（必填）、`OrgRoleCode`（必填，仅 `ORG_ADMIN`/`ORG_MEMBER`）、`SpecType`（可选） |
| `ListOrganizationMembers` | GET `/tokenplan/organization/members` | `Name`、`Status`、`HasSeat`、`PageNum`（默认 1）、`PageSize`（默认 20，最大 100） |
| `UpdateOrganizationMember` | POST `/tokenplan/organization/members/update` | `AccountIds`（Flat 格式批量）、`NewRoleCode`（必填） |
| `RemoveOrganizationMember` | POST `/tokenplan/organization/member-removals` | `AccountIds`、`Locale` |
| `GetOrganizationMemberSeatStats` | GET `/tokenplan/organization/member-seat-stats` | 无参数，返回各角色人数与已/未分配席位数 |

添加成员时可同时指定席位规格并自动分配，返回值中的 `SeatAssigned` 表示席位是否分配成功。移除成员前会检查席位持有情况，**持有席位的成员会被拒绝移除**，需先回收席位，参见 [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)。成员列表返回中包含脱敏 API Key、额度包信息（`PackLimitInfo`）和订阅信息（`SubscriptionInfo`）。

### 席位管理

席位规格分三档：`standard`（标准）、`pro`（高级）、`max`（尊享）。

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `BatchAssignSeats` | POST `/tokenplan/subscription/seat-assignments` | `SeatType`（必填）、`AccountIds`（Flat 格式） |
| `BatchRevokeSeats` | POST `/tokenplan/subscription/seat-revocations` | `Items`（JSON 字符串数组，需 URL 编码） |
| `GetSubscriptionSeatDetails` | GET `/tokenplan/subscription/seat-detail` | `PageNo`、`PageSize`（默认 10）、`StatusList`、`SeatId`、`SeatType`、`QueryAssigned` |

席位状态包括 `CREATING`、`NORMAL`、`LIMIT`（欠费受限）、`RELEASE`（到期释放）、`STOP`（到期停机）、`REFUNDED`；分配状态为 `ASSIGNED`/`UNASSIGNED`。席位明细中的 `InstanceCode` 即购买变配接口所需的 `InstanceId`，`EquityList` 提供当前周期的总额度与剩余额度（`CycleTotalValue`/`CycleSurplusValue`），详见 [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)。

> **注意**：同为数组参数，`BatchAssignSeats` 的 `AccountIds` 使用 Flat 格式（`AccountIds.1=...`），而 `BatchRevokeSeats` 的 `Items` 是 JSON 字符串整体传值并做 URL 编码，两者不可混用。

### 席位购买与变配（BssOpenApi）

五个接口均 POST 到 `https://business.aliyuncs.com/`，公共必填参数为 `ProductCode`（如 `sfm`）、`ProductType`（如 `sfm_tokenplanteams_dp_cn`）、`SubscriptionType`（如 `Subscription`）和 `ClientToken`（幂等令牌，最长 64 个 ASCII 字符）。

| Action | 用途 | 特有参数 |
| --- | --- | --- |
| `CreateCreditSeat` | 新购一个或多个席位 | `Period`、`PeriodUnit`（`Year`/`Month`）、`AutoRenew`、`SubscriptionConfigs.N.Seats`、`SubscriptionConfigs.N.Configs.N.Code/Value` |
| `AddCreditSeats` | 现有订阅上新增席位 | `Seats`（≥1）、`Configs.N.Code/Value` |
| `UpgradeCreditSeat` | 升级单个席位 | `InstanceId`、`Configs`（目标档位 `pro`/`max`） |
| `ReduceCreditSeats` | 退订单个席位 | `InstanceId`，仅未使用 Credits 的席位可退 |
| `RenewCreditSeat` | 订阅整体续费 | `Period`、`PeriodUnit`、`AutoRenew` |

模块属性通过 `Configs` 的 `Code`/`Value` 成对填写，例如 `plan_type=standard`。新购示例见 [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)。

> **注意**：退订接口的双层结果语义容易误判——外层 `Success` 仅表示请求被受理，退款是否成功以 `Data.Success` 为准，失败原因见 `Data.ErrorInfo` 和 `Data.ErrorCode`，参见 [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)。

### 邀请管理

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `CreateTokenPlanInviteLink` | POST `/tokenplan/invite/link/create` | `SsoSource`（必填，`SAML`/`DINGTALK`）、`ExpireType`（默认 `DAYS_7`，可选 `DAYS_30`/`MONTHS_6`/`YEAR_1`） |
| `GetTokenPlanInviteLink` | GET `/tokenplan/invite/link/get` | 返回 `Token` 与 `ExpireTime` |
| `RevokeTokenPlanInviteLink` | POST `/tokenplan/invite/link/revoke` | 失效当前链接 |
| `GetTokenPlanOrgInviteConfig` | GET `/tokenplan/invite/config/get` | 查询默认角色与席位分配策略 |
| `SetTokenPlanOrgInviteConfig` | POST `/tokenplan/invite/config/set` | `DefaultRoleId`、`SeatAssignStrategy`（`HIGH_TO_LOW`/`LOW_TO_HIGH`/`NONE`） |

每个用户只允许一个有效邀请链接：已有有效链接时创建接口直接返回旧链接，需先撤销才能生成新链接。接口只返回 token，完整链接需自行拼接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`，详见 [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)。

> **注意**：邀请配置的 `DefaultRoleId` 在参数定义中为 `SYSTEM_ROLE_ORG_ADMIN`/`SYSTEM_ROLE_ORG_MEMBER`，但 [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) 的返回示例使用了 `ORG_MEMBER`，两处取值不一致，接入时建议以实际接口行为验证为准。另外 `ExpireTime` 文档标注单位为毫秒，而返回示例值 `1778379206` 为秒级时间戳，使用时需注意换算。

### API Key 管理

| Action | 方法与路径 | 关键参数 |
| --- | --- | --- |
| `CreateTokenPlanKey` | POST `/tokenplan/api-keys` | `AccountId`（必填）、`Description`（可选） |
| `RotateTokenPlanKey` | POST `/tokenplan/api-key-rotations` | `ApiKeyId`（必填） |

明文 API Key（`PlainApiKey`）**仅在创建或重置时返回一次**，之后只能获取脱敏值（`MaskedApiKey`），务必在返回时妥善保存。重置只更换 Key 值，`ApiKeyId` 不变，参见 [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)。注意此处生成的 API Key 用于模型调用，与本 API 自身的 AccessKey 认证是两套体系。

### 订阅与用量

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `GetSubscriptionStats` | GET `/tokenplan/subscription/stats` | 订阅周期、按规格分组的席位总数/已分配数、总 Credits 与本周期剩余 Credits |
| `ListSubscriptionSharedPackages` | GET `/tokenplan/subscription/shared-packages` | 分页查询共享包明细，支持 `StatusList` 过滤 |

统计接口返回 `SeatRefreshTime`（本周期刷新时间）可用于监控额度重置节点，详见 [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)。

## 响应格式与错误处理

- 成功：`Success=true` + `Data`。
- 业务失败：HTTP 200 + `Success=false`、`Code`、`Message`（如 `ASSIGN_SEAT_004` 表示无可用席位）。
- 网关/鉴权/参数校验失败：4xx/5xx。
- `RequestId` 位置不同：ModelStudio 在响应头 `x-acs-request-id`，BssOpenApi 在响应体。

常见错误码及处理：

| Code | 场景 | 处理 |
| --- | --- | --- |
| `MissingParameter` / `MissingPeriod` / `MissingSeats` | 缺少必填参数 | 按接口文档补齐 |
| `InvalidParameter` | 参数格式非法 | 检查 Flat 数组格式与取值 |
| `SignatureDoesNotMatch` | 签名不匹配 | 使用 SDK；Query String 需按 RFC 3986 百分号编码 |
| `NotAuthorized` | RAM 无权限或 UID 与资源归属不符 | 授权并核对账号，参考 `AccessDeniedDetail` |
| `NotApplicable` | 站点与域名地域不匹配 | 席位购买使用 `business.aliyuncs.com` |
| `InvalidAction.NotFound` | Action/版本错误 | 席位接口 `2023-09-30`，其余 `2026-02-10` |
| `ASSIGN_SEAT_004` / `ASSIGN_SEAT_005` | 无可分配席位 / 无可回收席位 | 先购买席位或确认成员已持有席位 |
| `InternalError` | 服务端异常 | 记录 `RequestId` 重试，持续失败提工单 |

完整列表见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)。

## 限制与注意事项

- **认证方式**：所有接口仅支持 AccessKey 签名，Bearer API Key 无效；强烈建议使用阿里云 SDK 或 OpenAPI Explorer，避免手工签名出错。
- **中文参数编码**：curl 示例中的中文取值为便于阅读未编码，实际签名时 CanonicalRequest 的 Query String 必须按 RFC 3986 编码，否则返回 `SignatureDoesNotMatch`。
- **幂等性**：席位购买与变配接口的 `ClientToken` 必填且需请求间唯一，重试时复用同一 token 可避免重复下单。
- **操作顺序约束**：移除成员前必须先回收其席位；退订仅支持未消耗 Credits 的席位；升级/退订所需的 `InstanceId` 从席位明细的 `InstanceCode` 获取。
- **敏感信息**：明文 API Key 只返回一次；AccessKey 泄露会导致对应身份权限被滥用，请通过环境变量管理。
- **分页差异**：成员列表用 `PageNum`（默认每页 20，上限 100），席位明细与共享包用 `PageNo`（默认每页 10），字段名不统一，封装客户端时需注意。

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
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)



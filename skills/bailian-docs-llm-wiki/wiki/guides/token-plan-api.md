# token plan api

Token Plan API 用于以编程方式管理百炼 Token Plan 团队版的组织、成员、席位、邀请链接、API Key 和订阅用量。接口分为两类：管理类接口属于 ModelStudio（版本 `2026-02-10`），席位购买与变配接口属于 BssOpenApi（版本 `2023-09-30`），两者使用不同的服务地址和签名算法。本文汇总接口清单、认证方式、关键参数和调用注意事项，详细字段定义见各接口的原始文档。

## 接口范围与服务地址

| 接口类型 | Endpoint | 版本 | 签名算法 |
| --- | --- | --- | --- |
| 席位购买与变配（BssOpenApi） | `https://business.aliyuncs.com/` | `2023-09-30` | RPC 签名（`HMAC-SHA1`） |
| 其他 Token Plan 接口（ModelStudio） | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `2026-02-10` | `ACS3-HMAC-SHA256` |

下单前可通过 `QueryProductList` 获取商品参数（`ProductCode`、`ProductType`、`SubscriptionType`），通过 `DescribePricingModule` 和 `GetSubscriptionPrice`（版本 `2017-12-14`）查询定价；下单成功后可用 `GetOrders` 查询订单状态。完整说明见[概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)。

## 认证与权限

所有接口均使用阿里云 AccessKey 认证，**不支持** `Authorization: Bearer {API_KEY}` 方式。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。

### ModelStudio 接口

请求需携带以下公共请求头：

- `x-acs-action`：接口名称，如 `GetOrganization`
- `x-acs-version`：固定为 `2026-02-10`
- `x-acs-date`：UTC 时间
- `x-acs-content-sha256`：请求体的 SHA256 摘要
- `x-acs-signature-nonce`：随机数
- `Authorization`：`ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`

### BssOpenApi 接口

全部参数通过表单或 Query String 传递，公共参数包括 `Action`、`Version`、`AccessKeyId`、`SignatureMethod=HMAC-SHA1`、`SignatureVersion=1.0`、`SignatureNonce`、`Timestamp`、`Signature` 等。

推荐使用阿里云 SDK（BssOpenApi 用 `CommonRequest`）或 OpenAPI Explorer 发起调用，可自动生成公共参数并计算签名。RAM 用户需按接口授予对应权限，例如 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat`；主账号可直接调用。详见[认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

## 接口清单

### 组织与账号（ModelStudio）

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `GetTokenPlanAccountDetail` | GET `/tokenplan/account` | 账号详情及组织/工作空间成员关系 |
| `GetOrganization` | GET `/tokenplan/organization` | 获取组织信息 |
| `UpdateOrganization` | POST `/tokenplan/organization` | 修改组织名称、描述 |

### 成员管理（ModelStudio）

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `AddOrganizationMember` | POST `/tokenplan/organization/member-additions` | 创建账号并添加成员，可同时分配席位 |
| `ListOrganizationMembers` | GET `/tokenplan/organization/members` | 分页查询成员（含席位、API Key、额度信息） |
| `UpdateOrganizationMember` | POST `/tokenplan/organization/members/update` | 批量修改成员角色 |
| `RemoveOrganizationMember` | POST `/tokenplan/organization/member-removals` | 批量移除成员 |
| `GetOrganizationMemberSeatStats` | GET `/tokenplan/organization/member-seat-stats` | 成员与席位统计 |

### 席位管理（ModelStudio）

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `BatchAssignSeats` | POST `/tokenplan/subscription/seat-assignments` | 按规格批量分配席位给成员 |
| `BatchRevokeSeats` | POST `/tokenplan/subscription/seat-revocations` | 批量回收成员席位 |
| `GetSubscriptionSeatDetails` | GET `/tokenplan/subscription/seat-detail` | 分页查询席位明细（状态、绑定成员、周期额度） |

### 席位购买与变配（BssOpenApi）

| Action | 说明 |
| --- | --- |
| `CreateCreditSeat` | 新购席位，支持一次创建多种规格 |
| `AddCreditSeats` | 在现有订阅上新增席位 |
| `UpgradeCreditSeat` | 升级单个席位档位 |
| `ReduceCreditSeats` | 退订单个未使用的席位 |
| `RenewCreditSeat` | 对席位订阅整体续费 |

均为 POST `https://business.aliyuncs.com/`。参数细节见[创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)等原始文档。

### 邀请管理（ModelStudio）

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `CreateTokenPlanInviteLink` | POST `/tokenplan/invite/link/create` | 创建邀请链接（返回 token） |
| `GetTokenPlanInviteLink` | GET `/tokenplan/invite/link/get` | 获取当前有效邀请链接的 token 和过期时间 |
| `RevokeTokenPlanInviteLink` | POST `/tokenplan/invite/link/revoke` | 撤销当前邀请链接 |
| `GetTokenPlanOrgInviteConfig` | GET `/tokenplan/invite/config/get` | 获取邀请默认角色和席位分配策略 |
| `SetTokenPlanOrgInviteConfig` | POST `/tokenplan/invite/config/set` | 设置邀请配置 |

### API Key 管理（ModelStudio）

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `CreateTokenPlanKey` | POST `/tokenplan/api-keys` | 为指定账号创建 API Key |
| `RotateTokenPlanKey` | POST `/tokenplan/api-key-rotations` | 重置 API Key（ID 不变，Key 值变化） |

### 订阅与用量（ModelStudio）

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `GetSubscriptionStats` | GET `/tokenplan/subscription/stats` | 订阅周期、各规格席位数、已分配数与剩余 Credits |
| `ListSubscriptionSharedPackages` | GET `/tokenplan/subscription/shared-packages` | 分页查询共享包明细 |

## 关键参数与取值

### 席位规格（SpecType / SeatType / plan_type）

- `standard`：标准席位
- `pro`：高级席位
- `max`：尊享席位

### 角色编码

- 组织角色：`ORG_OWNER`、`ORG_ADMIN`、`ORG_MEMBER`。`AddOrganizationMember` 的 `OrgRoleCode` 只允许 `ORG_ADMIN` 或 `ORG_MEMBER`。
- 工作空间角色：`WS_ADMIN`、`WS_MEMBER`。

### 席位购买公共参数

- `ProductCode` / `ProductType` / `SubscriptionType`：通过 `QueryProductList` 获取，示例取值为 `sfm`、`sfm_tokenplanteams_dp_cn`、`Subscription`。
- `ClientToken`：幂等性令牌，客户端生成，最大 64 个 ASCII 字符，不同请求间需唯一。
- `Period` / `PeriodUnit`：付费周期数（≥1）和单位（`Year` / `Month`），新购和续费必填。
- `Configs.N.Code` / `Configs.N.Value`：模块属性成对填写，如 `plan_type=pro`。

### 数组参数格式

多数接口使用 Flat 格式（`AccountIds.1=acc_xxx&AccountIds.2=...`，序号从 1 开始）。但 `BatchRevokeSeats` 的 `Items` 是 JSON 字符串，需 URL 编码后传递，例如 `Items=[{"AccountId":"acc_123456789"}]`，参见[批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)。

### 分页参数

> **注意**：分页参数命名在不同接口间不一致——`ListOrganizationMembers` 使用 `PageNum`（默认 20，最大 100），而 `GetSubscriptionSeatDetails` 和 `ListSubscriptionSharedPackages` 使用 `PageNo`（默认每页 10 条）。编写通用分页逻辑时需按接口区分。

### 邀请相关

- `SsoSource`（创建邀请链接必填）：`SAML` 或 `DINGTALK`。
- `ExpireType`：`DAYS_7`（默认）、`DAYS_30`、`MONTHS_6`、`YEAR_1`。
- `SeatAssignStrategy`：`HIGH_TO_LOW`、`LOW_TO_HIGH`、`NONE`。
- 每个用户只允许一个有效邀请链接；已有有效链接时创建接口会直接返回旧链接，需先调用 `RevokeTokenPlanInviteLink` 才能生成新链接。
- 接口只返回 token，完整链接需自行拼接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`。

> **注意**：邀请配置的 `DefaultRoleId` 在[获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md)的参数说明中为 `SYSTEM_ROLE_ORG_ADMIN` / `SYSTEM_ROLE_ORG_MEMBER`，但返回示例和设置接口的请求示例使用的是 `ORG_MEMBER`。两种写法并存，实际取值建议以联调结果为准。另外，获取邀请链接文档标注 `ExpireTime` 单位为毫秒，但返回示例值 `1778379206` 更接近秒级时间戳，使用时请验证。

## 使用方式

### 调用示例（ModelStudio）

以获取组织信息为例（`${SIGNATURE}` 需按 `ACS3-HMAC-SHA256` 计算，推荐直接用 SDK）：

```bash
curl -X GET "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/organization" \
    --header "x-acs-action: GetOrganization" \
    --header "x-acs-version: 2026-02-10" \
    --header "x-acs-date: 2026-01-01T12:00:00Z" \
    --header "x-acs-content-sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" \
    --header "x-acs-signature-nonce: ${SIGNATURE_NONCE}" \
    --header "Authorization: ACS3-HMAC-SHA256 Credential=${ALIBABA_CLOUD_ACCESS_KEY_ID},SignedHeaders=host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version,Signature=${SIGNATURE}"
```

### 典型流程

1. **购买席位**：`QueryProductList` 获取商品参数 → `CreateCreditSeat` 下单 → `GetOrders` 确认订单。
2. **添加成员并分配席位**：`AddOrganizationMember`（可带 `SpecType` 直接分配），或先添加成员再 `BatchAssignSeats`；也可通过邀请链接让成员自助加入。
3. **发放 API Key**：`CreateTokenPlanKey` 为成员创建 Key，明文 `PlainApiKey` 只在创建/重置时返回一次，需立即保存。
4. **监控用量**：`GetSubscriptionStats` 查看整体额度，`ListOrganizationMembers` 或 `GetSubscriptionSeatDetails` 查看成员级消耗。

### 响应格式

- 成功：`Success=true` + `Data`。
- 业务失败：HTTP 200 + `Success=false`、`Code`、`Message`。
- 网关/鉴权/参数校验失败：4xx/5xx。
- `RequestId` 位置不同：ModelStudio 在响应头 `x-acs-request-id`，BssOpenApi 在响应体中。排查问题时注意区分。

## 限制和注意事项

- **移除成员前必须先回收席位**：`RemoveOrganizationMember` 会检查成员是否持有席位，持有席位时拒绝移除。
- **退订限制**：`ReduceCreditSeats` 仅支持未使用 Credits 的席位；外层 `Success` 只表示请求被受理，退款结果以 `Data.Success` 为准，失败时查看 `Data.ErrorInfo` 和 `Data.ErrorCode`。
- **升级/退订需要 InstanceId**：从 `GetSubscriptionSeatDetails` 返回的 `InstanceCode` 获取。
- **API Key 明文只返回一次**：创建和重置时返回 `PlainApiKey`，之后只能获取脱敏值 `MaskedApiKey`；重置后 `ApiKeyId` 不变。
- **Query String 编码**：手工签名时，CanonicalRequest 的 Query String 需按 RFC 3986 对键和取值做百分号编码（含中文），否则返回 `SignatureDoesNotMatch`；SDK 会自动处理。
- **席位状态枚举**：`CREATING`（创建中）、`NORMAL`（有效）、`LIMIT`（欠费受限）、`RELEASE`（到期释放）、`STOP`（到期停机）、`REFUNDED`（已退款）。
- **常见错误码**：`MissingParameter`（缺必填参数）、`NotAuthorized`（RAM 权限不足或 UID 与资源归属不匹配）、`ASSIGN_SEAT_004`（无指定规格可用席位）、`COMMON-1004`（`OrgRoleCode` 无效）、`SignatureDoesNotMatch`（签名不匹配）等，完整列表和处理建议见[错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)。
- **AccessKey 安全**：AccessKey 代表所属账号身份，泄露可能导致权限被滥用，不要分享或提交到代码仓库。

## 来源文档

- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)



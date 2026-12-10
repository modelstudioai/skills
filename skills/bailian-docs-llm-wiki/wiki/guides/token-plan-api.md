# token plan api

Token Plan API 用于管理百炼 Token Plan 团队版的组织、成员、席位、邀请链接、API Key 和订阅用量。接口分为两类：管理类接口属于 ModelStudio（版本 `2026-02-10`），席位购买与变配接口属于 BssOpenApi（版本 `2023-09-30`），两者使用不同的服务地址和签名算法。本文汇总接口清单、认证方式、关键参数和调用注意事项，详细字段以各接口原文为准。

## 接口范围与服务地址

| 类别 | 版本 | Endpoint | 签名算法 |
| --- | --- | --- | --- |
| 席位购买与变配（BssOpenApi） | `2023-09-30` | `https://business.aliyuncs.com/` | RPC 签名（`HMAC-SHA1`） |
| 其他 Token Plan 接口（ModelStudio） | `2026-02-10` | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `ACS3-HMAC-SHA256` |

完整接口目录见 [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md)，接口范围与响应格式说明见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)。

### 接口清单

**组织与账号**

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `GetTokenPlanAccountDetail` | GET `/tokenplan/account` | 账号详情及组织/工作空间成员关系 |
| `GetOrganization` | GET `/tokenplan/organization` | 当前调用者所属组织信息 |
| `UpdateOrganization` | POST `/tokenplan/organization` | 修改组织名称、描述 |

**成员管理**

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `AddOrganizationMember` | POST `/tokenplan/organization/member-additions` | 创建账号并添加成员，可同时分配席位 |
| `ListOrganizationMembers` | GET `/tokenplan/organization/members` | 分页查询成员（含席位、额度信息） |
| `UpdateOrganizationMember` | POST `/tokenplan/organization/members/update` | 批量修改成员角色 |
| `RemoveOrganizationMember` | POST `/tokenplan/organization/member-removals` | 批量移除成员（持有席位时拒绝） |
| `GetOrganizationMemberSeatStats` | GET `/tokenplan/organization/member-seat-stats` | 成员数与席位分配统计 |

**席位管理**

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `BatchAssignSeats` | POST `/tokenplan/subscription/seat-assignments` | 按规格批量分配席位给成员 |
| `BatchRevokeSeats` | POST `/tokenplan/subscription/seat-revocations` | 批量回收成员席位 |
| `GetSubscriptionSeatDetails` | GET `/tokenplan/subscription/seat-detail` | 分页查询席位明细（周期额度、分配状态） |

**席位购买与变配（BssOpenApi）**

| Action | 说明 |
| --- | --- |
| `CreateCreditSeat` | 新购一个或多个席位，支持一次创建多种规格 |
| `AddCreditSeats` | 在现有订阅上新增席位 |
| `UpgradeCreditSeat` | 升级单个席位档位（需 `InstanceId`） |
| `ReduceCreditSeats` | 退订单个未使用 Credits 的席位 |
| `RenewCreditSeat` | 对当前账号席位订阅整体续费 |

**邀请管理**

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `CreateTokenPlanInviteLink` | POST `/tokenplan/invite/link/create` | 创建邀请链接 token |
| `GetTokenPlanInviteLink` | GET `/tokenplan/invite/link/get` | 获取当前有效邀请链接 token 与过期时间 |
| `RevokeTokenPlanInviteLink` | POST `/tokenplan/invite/link/revoke` | 撤销当前邀请链接 |
| `GetTokenPlanOrgInviteConfig` | GET `/tokenplan/invite/config/get` | 获取默认角色与席位分配策略 |
| `SetTokenPlanOrgInviteConfig` | POST `/tokenplan/invite/config/set` | 设置默认角色与席位分配策略 |

**API Key 管理**

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `CreateTokenPlanKey` | POST `/tokenplan/api-keys` | 为指定账号创建 API Key |
| `RotateTokenPlanKey` | POST `/tokenplan/api-key-rotations` | 重置 API Key（ID 不变，Key 值变化） |

**订阅与用量**

| Action | 方法与路径 | 说明 |
| --- | --- | --- |
| `GetSubscriptionStats` | GET `/tokenplan/subscription/stats` | 订阅周期、各规格席位数与剩余 Credits |
| `ListSubscriptionSharedPackages` | GET `/tokenplan/subscription/shared-packages` | 分页查询共享包明细 |

## 认证

所有接口均使用阿里云 AccessKey 认证，**不支持** `Authorization: Bearer {API_KEY}` 方式。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。详见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

**ModelStudio 接口**需携带以下公共请求头：

- `x-acs-action`：接口名称，如 `GetOrganization`
- `x-acs-version`：固定 `2026-02-10`
- `x-acs-date`：UTC 时间
- `x-acs-content-sha256`：请求体 SHA256 摘要
- `x-acs-signature-nonce`：随机数
- `Authorization`：`ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`

**BssOpenApi 接口**全部参数通过表单或 Query String 传递，推荐使用 SDK 的 `CommonRequest` 自动计算签名。

RAM 权限要求：

- 席位购买与变配：授予对应 BssOpenApi 权限，如 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat`。
- 其他接口：按接口文档授予 ModelStudio Token Plan 权限；阿里云主账号可直接调用。

## 关键参数与取值

### 席位规格（SpecType / SeatType / plan_type）

- `standard`：标准席位
- `pro`：高级席位
- `max`：尊享席位

### 角色编码

- 组织角色：`ORG_OWNER`、`ORG_ADMIN`、`ORG_MEMBER`（添加/修改成员仅支持 `ORG_ADMIN`、`ORG_MEMBER`）
- 工作空间角色：`WS_ADMIN`、`WS_MEMBER`
- 邀请默认角色 ID：`SYSTEM_ROLE_ORG_ADMIN`、`SYSTEM_ROLE_ORG_MEMBER`

### 席位购买与变配公共参数

- `ProductCode` / `ProductType` / `SubscriptionType`：通过 `QueryProductList` 获取，示例取值为 `sfm`、`sfm_tokenplanteams_dp_cn`、`Subscription`。
- `ClientToken`：幂等令牌，每次请求需生成唯一值，最大 64 个 ASCII 字符。
- `Period` / `PeriodUnit`：付费周期数（≥1）与单位（`Year` / `Month`）。
- `Configs.N.Code` / `Configs.N.Value`：模块属性成对填写，如 `plan_type=pro`。
- 下单前可用 `DescribePricingModule`、`GetSubscriptionPrice`（版本 `2017-12-14`）查询定价；下单后用 `GetOrders`（版本 `2023-09-30`）查询订单状态。

详见 [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)。

### 数组参数格式

多数接口的数组参数使用 Flat 格式（`参数名.序号`，序号从 1 开始），例如 `AccountIds.1=acc_123456789`。

> **注意**：[批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) 的 `Items` 参数是例外——取值为 JSON 字符串（如 `Items=[{"AccountId":"acc_123456789"}]`），发起请求时需做 URL 编码，不要套用 Flat 格式。

### 邀请相关参数

- `ExpireType`：`DAYS_7`（默认）、`DAYS_30`、`MONTHS_6`、`YEAR_1`
- `SsoSource`（必填）：`SAML` 或 `DINGTALK`
- `SeatAssignStrategy`：`HIGH_TO_LOW`、`LOW_TO_HIGH`、`NONE`
- 接口只返回 token，邀请链接需自行拼接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`

### 分页参数

> **注意**：分页参数命名不统一。[查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) 使用 `PageNum`（默认 1）+ `PageSize`（默认 20，最大 100）；席位明细和共享包明细接口使用 `PageNo` + `PageSize`（默认 10）。调用时请按对应接口文档传参。

## 使用方式

### 安装 SDK

```bash
# Python - ModelStudio
pip install -U alibabacloud_modelstudio20260210

# Python - BssOpenApi
pip install -U alibabacloud_bssopenapi20230930
```

Java（Maven）依赖为 `com.aliyun:alibabacloud-modelstudio20260210`；BssOpenApi 的 Java 示例使用 `aliyun-java-sdk-core` 的 `CommonRequest`。推荐使用 SDK 或 OpenAPI Explorer 发起调用，可免去自行计算签名。

### 调用示例（ModelStudio）

```bash
curl -X GET "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/organization" \
    --header "x-acs-action: GetOrganization" \
    --header "x-acs-version: 2026-02-10" \
    --header "x-acs-date: 2026-01-01T12:00:00Z" \
    --header "x-acs-content-sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" \
    --header "x-acs-signature-nonce: ${SIGNATURE_NONCE}" \
    --header "Authorization: ACS3-HMAC-SHA256 Credential=${ALIBABA_CLOUD_ACCESS_KEY_ID},SignedHeaders=host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version,Signature=${SIGNATURE}"
```

### 响应格式

- 成功：`Success=true` + `Data`。
- 业务失败：HTTP 200 + `Success=false`、`Code`、`Message`。
- 网关/鉴权/参数校验失败：4xx/5xx。
- `RequestId` 位置不同：ModelStudio 在响应头 `x-acs-request-id` 中返回；BssOpenApi 在响应体中返回。

## 限制和注意事项

1. **续费立即扣款**：`RenewCreditSeat` 调用成功后立即生成订单并支付，`AutoRenew=false` 只表示不开启后续自动续费，不会阻止本次支付。且该接口对当前账号席位整体续费，不支持指定 `InstanceId`。详见 [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)。
2. **退订条件**：`ReduceCreditSeats` 仅支持未使用 Credits 的席位。外层 `Success` 表示请求是否受理，退款结果以 `Data.Success` 为准，失败时查看 `Data.ErrorInfo` / `Data.ErrorCode`。
3. **移除成员前置检查**：成员持有席位时会被拒绝移除，需先调用 `BatchRevokeSeats` 回收席位。
4. **静默成功的操作**：`UpdateOrganizationMember` 和 `RemoveOrganizationMember` 对不存在的 `AccountIds` 不报错，仍返回 `Success=true`，调用方需自行校验 ID 有效性。
5. **成员同名不去重**：`AddOrganizationMember` 每次调用都会创建新账号，`AccountName` 相同不会复用已有成员。
6. **API Key 明文只返回一次**：`CreateTokenPlanKey` 和 `RotateTokenPlanKey` 的 `PlainApiKey` 仅在创建/重置时返回一次，请立即妥善保存；重置后旧 Key 失效但 `ApiKeyId` 不变。
7. **邀请链接唯一性**：每个用户只允许一个有效邀请链接，已有有效链接时 `CreateTokenPlanInviteLink` 直接返回旧链接；需新链接时先调用 `RevokeTokenPlanInviteLink`。
8. **幂等令牌**：席位购买与变配接口的 `ClientToken` 必须每次请求唯一，文档示例中的值仅为演示。
9. **商品参数获取**：若 `QueryProductList` 未返回席位商品，可使用控制台或订单中显示的商品参数。

## 常见错误码

| HTTP | Code | 处理建议 |
| --- | --- | --- |
| 400 | `MissingParameter` / `MissingPeriod` / `MissingSeats` 等 | 按接口文档补齐必填参数 |
| 400 | `InvalidParameter` | 检查参数类型、取值和数组格式 |
| 400 | `SignatureDoesNotMatch` | 使用 SDK 生成签名，检查算法与编码 |
| — | `NotAuthorized` | 授予 RAM 权限，确认调用者 UID 与资源归属一致 |
| 400 | `NotApplicable` | 席位购买与变配须使用 `business.aliyuncs.com` |
| 403 | `UnsupportedHTTPMethod` | BSS 席位接口须用 POST |
| 404 | `InvalidAction.NotFound` | 检查 Action 与 Version（席位 `2023-09-30`，其他 `2026-02-10`） |
| 200 | `ASSIGN_SEAT_004` | 无指定规格可用席位，先购买或释放席位 |
| 200 | `ASSIGN_SEAT_005` | 成员没有可回收的席位 |
| 200 | `RESOURCE-1004` | 分页参数须大于 0 |
| 500 | `InternalError` | 记录 `RequestId` 后重试，持续失败提交工单 |

完整列表见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)。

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
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization-member)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) · [官网](https://help.aliyun.com/zh/model-studio/list-organization-members)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/remove-organization-member)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization-member-seat-stats)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-assign-seats)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-revoke-seats)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-seat-details)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat-purchase)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/create-credit-seat)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)



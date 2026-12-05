# token plan api

Token Plan API 用于管理百炼 Token Plan 团队版的组织、成员、席位、邀请链接、API Key 和订阅用量，适合需要通过程序化方式完成团队开通与日常运维的开发者。接口分为两类：席位购买与变配属于 BssOpenApi（版本 `2023-09-30`），其余管理类接口属于 ModelStudio（版本 `2026-02-10`），两者使用不同的服务地址和签名算法。完整接口目录见 [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md)。

## 接口范围与服务地址

| 接口类别 | 所属产品 / 版本 | Endpoint | 签名算法 |
| --- | --- | --- | --- |
| 席位购买与变配 | BssOpenApi `2023-09-30` | `https://business.aliyuncs.com/` | RPC 签名（`HMAC-SHA1`） |
| 其他 Token Plan 接口 | ModelStudio `2026-02-10` | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `ACS3-HMAC-SHA256` |

功能分组如下：

- **组织与账号**：获取账号详情（`GetTokenPlanAccountDetail`）、获取组织信息（`GetOrganization`）、修改组织信息（`UpdateOrganization`）。
- **成员管理**：添加成员、查询成员列表、修改成员角色、移除成员、获取成员与席位统计。
- **席位管理**：批量分配席位、批量回收席位、查询订阅席位明细。
- **席位购买与变配**：新购（`CreateCreditSeat`）、新增（`AddCreditSeats`）、升级（`UpgradeCreditSeat`）、退订（`ReduceCreditSeats`）、续费（`RenewCreditSeat`）。
- **邀请管理**：创建 / 获取 / 撤销邀请链接，获取 / 设置邀请配置。
- **API Key 管理**：创建 API Key（`CreateTokenPlanKey`）、重置 API Key（`RotateTokenPlanKey`）。
- **订阅与用量**：获取订阅席位与额度统计、查询共享包明细。

各接口的请求参数、返回结构和示例代码详见对应原始文档，例如 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) 中的接口分组说明。

## 认证与权限

Token Plan API **只支持阿里云 AccessKey 认证，不支持 `Authorization: Bearer {API_KEY}`**。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码或提交到仓库。

### ModelStudio 接口公共请求头

调用 `/tokenplan/*` 路径下的接口时，需携带以下请求头（推荐使用 SDK 自动生成）：

- `x-acs-action`：接口名称，如 `GetOrganization`
- `x-acs-version`：固定 `2026-02-10`
- `x-acs-date`：UTC 时间
- `x-acs-content-sha256`：请求体 SHA256 摘要
- `x-acs-signature-nonce`：随机数
- `Authorization`：`ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`

### BssOpenApi 接口

全部参数通过表单或 Query String 传递，推荐使用 SDK 的 `CommonRequest` 自动计算签名。

### RAM 权限

- 席位购买与变配：授予 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat` 等权限。
- 其他接口：按接口文档授予 ModelStudio Token Plan 权限；阿里云主账号可直接调用。

详细签名流程见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

## SDK 安装

```bash
# Python - ModelStudio
pip install -U alibabacloud_modelstudio20260210

# Python - BssOpenApi
pip install -U alibabacloud_bssopenapi20230930
```

Java（Maven）分别引入 `com.aliyun:alibabacloud-modelstudio20260210` 和 `com.aliyun:aliyun-java-sdk-core`（BssOpenApi 示例使用 `CommonRequest`），版本号以 Maven Central 最新版为准。也可通过 OpenAPI Explorer 在线调试，免去自行计算签名。

## 关键参数与约定

### 席位规格（SpecType / SeatType / plan_type）

三个取值贯穿成员、席位与购买接口：

| 取值 | 含义 |
| --- | --- |
| `standard` | 标准席位 |
| `pro` | 高级席位 |
| `max` | 尊享席位 |

### 角色编码

- 组织角色：`ORG_OWNER`、`ORG_ADMIN`、`ORG_MEMBER`；工作空间角色：`WS_ADMIN`、`WS_MEMBER`。
- 添加成员和修改角色的 `OrgRoleCode` / `NewRoleCode` 只允许 `ORG_ADMIN` 或 `ORG_MEMBER`。
- 邀请配置的 `DefaultRoleId` 取值为 `SYSTEM_ROLE_ORG_ADMIN` 或 `SYSTEM_ROLE_ORG_MEMBER`。

> **注意**：[设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) 的参数说明要求 `DefaultRoleId` 为 `SYSTEM_ROLE_ORG_ADMIN` / `SYSTEM_ROLE_ORG_MEMBER`，但同文档的 curl 示例使用了 `ORG_MEMBER`。请以参数说明中的枚举值为准，示例可能过时。

### 数组参数格式

不同接口的数组传参方式不一致，需注意区分：

- **Flat 格式**（多数接口）：`AccountIds.1=acc_123456789&AccountIds.2=...`，序号从 1 开始。适用于移除成员、修改成员角色、批量分配席位、`StatusList` 等。
- **JSON 字符串**：[批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) 的 `Items` 参数需传 JSON 字符串并做 URL 编码，如 `Items=[{"AccountId":"acc_123456789"}]`。
- **嵌套 Flat 格式**（BssOpenApi）：`SubscriptionConfigs.1.Seats`、`SubscriptionConfigs.1.Configs.1.Code`、`Configs.1.Value` 等。

### 分页参数

- 成员列表使用 `PageNum`（默认 1）+ `PageSize`（默认 20，最大 100）。
- 席位明细和共享包明细使用 `PageNo`（默认 1）+ `PageSize`（默认 10）。
- 所有分页参数必须大于 0，否则返回 `RESOURCE-1004`。

### 席位购买公共参数

购买与变配接口均需传入：

- `ProductCode`（如 `sfm`）、`ProductType`（如 `sfm_tokenplanteams_dp_cn`）、`SubscriptionType`（如 `Subscription`）——通过 `QueryProductList` 获取；若未返回席位商品，可使用控制台或订单中显示的商品参数。
- `ClientToken`：客户端生成的幂等令牌，最大 64 个 ASCII 字符，不同请求间需唯一。
- 新购和续费还需 `Period`（≥1）和 `PeriodUnit`（`Year` / `Month`），可选 `AutoRenew`。
- 下单前可用 `DescribePricingModule` 和 `GetSubscriptionPrice`（版本 `2017-12-14`）查询定价；下单后用 `GetOrders` 查询订单状态。

完整参数见 [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)。

## 典型使用流程

1. **购买席位**：调用 `CreateCreditSeat` 新购，或在已有订阅上 `AddCreditSeats` 扩容；返回 `Data.OrderId` 和 `Data.InstanceId`。
2. **添加成员**：`AddOrganizationMember` 创建账号并加入组织，可通过 `SpecType` 同时分配席位（返回 `SeatAssigned` 表示分配是否成功）；也可通过邀请链接让成员自助加入。
3. **分配 / 回收席位**：`BatchAssignSeats` 按 `SeatType` + `AccountIds` 批量分配；`BatchRevokeSeats` 按 `Items` 回收。
4. **创建 API Key**：`CreateTokenPlanKey` 为指定 `AccountId` 创建 Key，明文 `PlainApiKey` **只在创建时返回一次**，需立即保存；泄露时用 `RotateTokenPlanKey` 重置（Key ID 不变，新明文同样只返回一次）。
5. **监控用量**：`GetSubscriptionStats` 查看各规格席位数、已分配数和本周期剩余 Credits；`GetSubscriptionSeatDetails` 和 `ListSubscriptionSharedPackages` 查看明细。

### 邀请链接

`CreateTokenPlanInviteLink` 需指定 `SsoSource`（`SAML` 或 `DINGTALK`），过期档位 `ExpireType` 支持 `DAYS_7`（默认）、`DAYS_30`、`MONTHS_6`、`YEAR_1`。每个用户只允许一个有效链接，重复创建会返回已有链接；需换新链接时先调用 `RevokeTokenPlanInviteLink`。接口只返回 token，完整链接需自行拼接：

```
https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]
```

邀请配置中的 `SeatAssignStrategy` 控制新成员默认席位分配策略：`HIGH_TO_LOW`、`LOW_TO_HIGH`、`NONE`。

## 响应格式与错误处理

- 成功：`Success=true` + `Data`。
- 业务失败：**HTTP 200** + `Success=false`、`Code`、`Message`（如 `ASSIGN_SEAT_004`、`COMMON-1004`），不要仅凭 HTTP 状态码判断成败。
- 网关 / 鉴权 / 参数校验失败：返回 4xx/5xx。
- `RequestId` 位置不同：ModelStudio 在响应头 `x-acs-request-id`，BssOpenApi 在响应体中。排查问题时请记录该值。

常见错误码及处理建议（完整列表见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)）：

| Code | 说明 | 处理建议 |
| --- | --- | --- |
| `MissingParameter` / `InvalidParameter` | 缺少必填参数或格式不合法 | 检查必填项与数组格式（如 `Configs.1.Code`） |
| `NotAuthorized` | RAM 无权限或 UID 与资源归属不匹配 | 授权并核对 UID，参考 `AccessDeniedDetail` |
| `SignatureDoesNotMatch` | 签名不匹配 | 使用 SDK；Query String 需按 RFC 3986 百分号编码 |
| `InvalidAction.NotFound` | Action 或版本错误 | 席位接口用 `2023-09-30`，其他用 `2026-02-10` |
| `ASSIGN_SEAT_004` | 无指定规格的可用席位 | 先购买或释放对应规格席位 |
| `ASSIGN_SEAT_005` | 成员无可回收席位 | 确认成员已分配席位 |
| `MissingSsoSource` | 创建邀请链接缺少 SSO 来源 | 传入 `SAML` 或 `DINGTALK` |
| `InternalError` | 服务端异常 | 记录 `RequestId` 后重试，持续失败提工单 |

## 限制与注意事项

- **移除成员前必须先回收席位**：成员持有席位时 `RemoveOrganizationMember` 会拒绝移除。
- **退订限制**：`ReduceCreditSeats` 仅支持未使用 Credits 的席位；且外层 `Success` 只表示请求被受理，退款结果以 `Data.Success` 为准，失败时查看 `Data.ErrorInfo` / `Data.ErrorCode`。
- **升级 / 退订需要 InstanceId**：可从 `GetSubscriptionSeatDetails` 返回的 `InstanceCode` 获取。
- **中文参数编码**：curl 示例中的中文取值为便于阅读未编码；实际签名时 CanonicalRequest 的 Query String 必须按 RFC 3986 编码，否则报 `SignatureDoesNotMatch`。SDK 会自动处理。
- **明文 Key 不可再取**：创建和重置返回的 `PlainApiKey` 均只出现一次，后续只能获取脱敏形式（如 `sk_***cdef`）。
- **站点匹配**：席位购买与变配必须使用 `business.aliyuncs.com`，站点与域名地域不匹配会返回 `NotApplicable`。

## 来源文档

- [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api)
- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-overview)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-authentication)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-organization)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-account-detail)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-member)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) · [官网](https://help.aliyun.com/zh/model-studio/list-organization-members)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/add-organization-member)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/remove-organization-member)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization-member)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization-member-seat-stats)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-assign-seats)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-revoke-seats)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-seat-details)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat-purchase)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/create-credit-seat)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)




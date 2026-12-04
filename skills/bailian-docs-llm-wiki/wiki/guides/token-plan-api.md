# token plan api

Token Plan API 是百炼 Token Plan 团队版的管理类 OpenAPI，用于管理组织、成员、席位、邀请链接、团队版 API Key 以及订阅用量。它由两套阿里云 OpenAPI 组成：席位购买与变配属于 BssOpenApi（`2023-09-30`），其余接口属于 ModelStudio（`2026-02-10`），两者服务地址与签名算法不同。注意该 API 只负责资源与账号管理，模型推理调用仍使用创建/重置得到的 API Key，不能用 AccessKey 签名方式调用推理接口。

## 功能与接口清单

接口按业务分为七组，详见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)。

| 分组 | Action | 方法与路径 |
| --- | --- | --- |
| 组织与账号 | `GetTokenPlanAccountDetail` | GET `/tokenplan/account` |
| 组织与账号 | `GetOrganization` | GET `/tokenplan/organization` |
| 组织与账号 | `UpdateOrganization` | POST `/tokenplan/organization` |
| 成员管理 | `AddOrganizationMember` | POST `/tokenplan/organization/member-additions` |
| 成员管理 | `ListOrganizationMembers` | GET `/tokenplan/organization/members` |
| 成员管理 | `UpdateOrganizationMember` | POST `/tokenplan/organization/members/update` |
| 成员管理 | `RemoveOrganizationMember` | POST `/tokenplan/organization/member-removals` |
| 成员管理 | `GetOrganizationMemberSeatStats` | GET `/tokenplan/organization/member-seat-stats` |
| 席位管理 | `BatchAssignSeats` | POST `/tokenplan/subscription/seat-assignments` |
| 席位管理 | `BatchRevokeSeats` | POST `/tokenplan/subscription/seat-revocations` |
| 席位管理 | `GetSubscriptionSeatDetails` | GET `/tokenplan/subscription/seat-detail` |
| 席位购买与变配 | `CreateCreditSeat` / `AddCreditSeats` / `UpgradeCreditSeat` / `ReduceCreditSeats` / `RenewCreditSeat` | POST `https://business.aliyuncs.com/` |
| 邀请管理 | `CreateTokenPlanInviteLink` / `GetTokenPlanInviteLink` / `RevokeTokenPlanInviteLink` | POST/GET `/tokenplan/invite/link/{create,get,revoke}` |
| 邀请管理 | `GetTokenPlanOrgInviteConfig` / `SetTokenPlanOrgInviteConfig` | GET/POST `/tokenplan/invite/config/{get,set}` |
| API Key | `CreateTokenPlanKey` | POST `/tokenplan/api-keys` |
| API Key | `RotateTokenPlanKey` | POST `/tokenplan/api-key-rotations` |
| 订阅与用量 | `GetSubscriptionStats` | GET `/tokenplan/subscription/stats` |
| 订阅与用量 | `ListSubscriptionSharedPackages` | GET `/tokenplan/subscription/shared-packages` |

席位规格（`SpecType` / `SeatType` / `Configs.Value`）统一为 `standard`（标准）、`pro`（高级）、`max`（尊享）。

## 认证与服务地址

Token Plan API 使用阿里云 AccessKey 认证，**不支持** `Authorization: Bearer {API_KEY}`。建议将 AccessKey 写入环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`，并为 RAM 用户授予对应权限（席位类如 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats` 等）。完整说明见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

| 接口类型 | Endpoint | 版本 | 签名 |
| --- | --- | --- | --- |
| ModelStudio（组织/成员/席位/邀请/Key/订阅） | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `2026-02-10` | `ACS3-HMAC-SHA256` |
| BssOpenApi（席位购买与变配） | `https://business.aliyuncs.com/` | `2023-09-30` | RPC 签名 `HMAC-SHA1` |

ModelStudio 接口需携带公共请求头：`x-acs-action`、`x-acs-version`、`x-acs-date`（UTC）、`x-acs-content-sha256`、`x-acs-signature-nonce`、`Authorization: ACS3-HMAC-SHA256 Credential=...,SignedHeaders=...,Signature=...`。BssOpenApi 接口全部参数通过表单或 Query String 传递，公共参数由 SDK 的 `CommonRequest` 生成。推荐直接使用阿里云 SDK 或 OpenAPI Explorer，避免手工签名。

## 关键参数

### 席位购买与变配（BssOpenApi）

- `ProductCode`、`ProductType`、`SubscriptionType`（必填）：通过 `QueryProductList` 获取，团队版示例取值为 `sfm`、`sfm_tokenplanteams_dp_cn`、`Subscription`。
- `ClientToken`（必填）：幂等令牌，客户端生成，请求间唯一，最长 64 个 ASCII 字符。
- `Period` / `PeriodUnit`：周期数（≥1）与单位（`Year` / `Month`），用于新购与续费。
- `Seats`：新增席位数量（≥1），用于 `AddCreditSeats`。
- `InstanceId`：升级、退订的目标席位实例，取自 `GetSubscriptionSeatDetails` 返回的 `InstanceCode`。
- `SubscriptionConfigs.N.Seats`、`Configs.N.Code` / `Configs.N.Value`：规格模块，`Code` 与 `Value` 必须成对填写（如 `plan_type` = `pro`）。数组使用 Flat 格式，序号从 1 开始。

参数细节参见 [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) 与 [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)。

### 成员与席位分配（ModelStudio）

- `AccountName`、`OrgRoleCode`（`ORG_ADMIN` / `ORG_MEMBER`）、`SpecType`：添加成员并可选同步分配席位，返回 `AccountId` 与 `SeatAssigned`。
- `AccountIds`：批量操作账号列表，Flat 格式 `AccountIds.1=acc_xxx&AccountIds.2=...`。
- `NewRoleCode`：批量修改角色时的统一目标角色。
- `Items`：`BatchRevokeSeats` 的回收项，取值为 JSON 字符串并需 URL 编码，例如 `Items=[{"AccountId":"acc_123456789"}]`。
- 查询过滤：`Name`（模糊匹配名称/邮箱）、`Status`、`HasSeat`、`SeatId`、`SeatType`、`QueryAssigned`、`StatusList.N`。
- `Locale`：`zh-CN` / `en-US`，影响错误信息语言。

### 邀请与 API Key

- `SsoSource`（必填）：`SAML` 或 `DINGTALK`；`ExpireType`：`DAYS_7`（默认）/ `DAYS_30` / `MONTHS_6` / `YEAR_1`。
- `DefaultRoleId`、`SeatAssignStrategy`（`HIGH_TO_LOW` / `LOW_TO_HIGH` / `NONE`）：邀请默认角色与席位分配策略。
- `AccountId` + `Description`：创建 API Key；`ApiKeyId`：重置 API Key（ID 不变，仅 Key 值变化）。

## 使用方式

### 典型流程

1. 通过 `QueryProductList` 获取商品参数，必要时用 `DescribePricingModule`、`GetSubscriptionPrice`（`2017-12-14`）询价。
2. 调用 `CreateCreditSeat` 新购席位，返回 `Data.OrderId` 与 `Data.InstanceId`；可用 `GetOrders` 查询订单状态。
3. 用 `GetSubscriptionSeatDetails` 确认席位状态为 `NORMAL`，再用 `BatchAssignSeats` 分配给成员，或用 `AddOrganizationMember` 一步创建成员并分配。
4. 用 `CreateTokenPlanKey` 为成员创建团队版 API Key，保存返回的 `PlainApiKey`，后续用于模型调用。
5. 用 `GetSubscriptionStats`、`ListSubscriptionSharedPackages`、`ListOrganizationMembers` 监控席位与 Credits 用量。

### 请求示例（ModelStudio）

```bash
curl -X POST "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/subscription/seat-assignments?SeatType=standard&AccountIds.1=acc_123456789&Locale=zh-CN" \
    --header "x-acs-action: BatchAssignSeats" \
    --header "x-acs-version: 2026-02-10" \
    --header "x-acs-date: 2026-01-01T12:00:00Z" \
    --header "x-acs-content-sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" \
    --header "x-acs-signature-nonce: ${SIGNATURE_NONCE}" \
    --header "Authorization: ACS3-HMAC-SHA256 Credential=${ALIBABA_CLOUD_ACCESS_KEY_ID},SignedHeaders=host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version,Signature=${SIGNATURE}"
```

### 响应约定

- 成功：`Success=true` + `Data`。
- 业务失败：HTTP 200 + `Success=false`、`Code`、`Message`（如 `ASSIGN_SEAT_004` 表示无该规格可用席位）。
- 网关/鉴权/参数错误：4xx/5xx，常见 `MissingParameter`、`InvalidParameter`、`SignatureDoesNotMatch`、`NotAuthorized`、`InvalidAction.NotFound`，处理方式见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)。
- `RequestId`：ModelStudio 在响应头 `x-acs-request-id`，BssOpenApi 在响应体。

## 限制与注意事项

- **签名编码**：Query String 中的中文等非 ASCII 取值必须按 RFC 3986 做百分号编码后再参与 CanonicalRequest 计算，否则返回 `SignatureDoesNotMatch`；文档示例为便于阅读未编码。
- **席位与成员耦合**：`RemoveOrganizationMember` 会校验成员是否持有席位，持有席位时拒绝移除，需先 `BatchRevokeSeats`。
- **退订限制**：`ReduceCreditSeats` 仅支持未使用 Credits 的席位；外层 `Success` 只表示请求被受理，退款结果以 `Data.Success` 为准，失败查看 `Data.ErrorInfo` / `Data.ErrorCode`。
- **升级粒度**：`UpgradeCreditSeat` 一次只升级一个 `InstanceId`，`Configs.Value` 填目标档位（`pro` / `max`）。
- **邀请链接唯一性**：一个用户同时只能有一个有效邀请链接，重复创建会返回旧链接；需新链接时先调用 `RevokeTokenPlanInviteLink`。接口只返回 `Token`，链接需自行拼接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]`。
- **API Key 明文只返回一次**：`CreateTokenPlanKey` 与 `RotateTokenPlanKey` 的 `PlainApiKey` 仅在当次响应返回，之后只能获取 `MaskedApiKey`，务必即时安全存储。
- **站点匹配**：席位购买与变配必须使用 `business.aliyuncs.com`，否则返回 `NotApplicable`；HTTP 方法必须为 POST，否则 `UnsupportedHTTPMethod`。
- **权限归属**：RAM 用户需具备对应 Action 权限，且调用者 UID 与资源归属一致，否则返回 `NotAuthorized`（`AccessDeniedDetail` 提供调用者信息）。
- **分页上限**：`ListOrganizationMembers` 的 `PageSize` 默认 20、最大 100；席位与共享包查询默认 10。分页参数必须大于 0，否则返回 `RESOURCE-1004`。

> **注意**：分页参数命名在不同接口间不一致——`ListOrganizationMembers` 使用 `PageNum`（响应为 `PageNo`），而 `GetSubscriptionSeatDetails`、`ListSubscriptionSharedPackages` 使用 `PageNo`，默认每页条数也不同（20 vs 10）。编码时请以各接口文档为准，不要复用同一套分页封装。

> **注意**：邀请配置接口 [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) 与 [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) 的参数说明写的是 `SYSTEM_ROLE_ORG_ADMIN` / `SYSTEM_ROLE_ORG_MEMBER`，但请求/返回示例使用 `ORG_MEMBER`。两种取值口径不一致，建议以实际接口返回为准并在联调中确认。

> **注意**：[获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) 声明 `ExpireTime` 单位为毫秒，但示例值 `1778379206` 为秒级时间戳；`GetTokenPlanAccountDetail` 中 `IsDeleted` 类型为 boolean 却按 `0=正常，1=已冻结` 描述。解析这两处字段时需做兼容处理。

> **注意**：部分参数标注为"可选"但实际必填，例如 `BatchRevokeSeats` 的 `Items` 注明"不可为空"、`BatchAssignSeats` / `UpdateOrganizationMember` 的 `AccountIds` 为空时无操作对象；`GetOrganization` 描述为"通过 OrgId 获取指定组织"，但请求参数为空（组织由调用身份推导）。以接口行为为准，不要依赖"可选"标注。

## 来源文档

- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)
- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md)



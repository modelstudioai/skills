# token plan api

Token Plan API 是一套面向企业组织的账号、成员、席位与订阅管理接口，用于自动化 Token Plan 团队版的组织治理、成员生命周期管理及资源配额分配。所有接口均基于阿里云 OpenAPI 规范，采用 AccessKey 签名认证（`ACS3-HMAC-SHA256`），不支持 `Bearer` 类型 API Key 认证。核心能力覆盖组织信息维护、成员增删改查、席位批量分配与回收、邀请链接管理、API Key 生命周期控制，以及订阅与用量统计。

## 支持的模型/功能

Token Plan API 不涉及模型调用，其功能聚焦于**组织级资源治理**，主要包括以下四类能力：

- **组织与账号管理**：获取当前账号详情、查询/修改组织基本信息（如名称、描述）；详见 [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) 和 [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md)。
- **成员全生命周期管理**：支持添加、查询、修改角色、移除成员，并提供成员与席位统计；其中 [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) 接口支持在创建账号的同时指定席位规格（`standard`/`pro`/`max`）。
- **席位与订阅管理**：分为两层：
  - *成员层席位*：通过 `/tokenplan/subscription/seat-assignments` 等接口进行批量分配、回收（见 [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)）；
  - *订购层席位*：通过 BssOpenApi（`business.aliyuncs.com`）调用 `CreateCreditSeat`、`UpgradeCreditSeat` 等接口完成新购、变配、续费等商业操作（见 [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md)）。
- **辅助治理能力**：包括邀请链接生成与配置（[创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)）、API Key 创建与重置（[创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)）、以及用量统计（[获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)）。

> **注意**：文档中存在两类不同 Endpoint 和签名体系的接口。`modelstudio.cn-beijing.aliyuncs.com` 下的接口（如成员、席位分配、邀请）统一使用 `ACS3-HMAC-SHA256` 签名；而 `business.aliyuncs.com` 下的订购类接口（如 `CreateCreditSeat`）属于 BssOpenApi，必须使用 `HMAC-SHA1` RPC 签名。开发者需严格区分，混用将导致 `SignatureDoesNotMatch` 错误。

## 关键参数

- **认证参数**：所有 `modelstudio` 域名接口必需携带标准阿里云 OpenAPI 公共请求头：`x-acs-action`（接口 Action 名）、`x-acs-version: 2026-02-10`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 及 `Authorization`。AccessKey 应通过环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID`/`ALIBABA_CLOUD_ACCESS_KEY_SECRET` 配置。
- **席位规格（`SpecType` / `SeatType`）**：在成员管理（如 `AddOrganizationMember`）、席位分配（如 `BatchAssignSeats`）及订阅统计（如 `GetSubscriptionStats`）中广泛使用，取值为 `standard`、`pro` 或 `max`，代表不同等级的 Token 配额与功能权限。
- **批量操作标识**：数组型参数（如 `AccountIds`、`StatusList`）均采用 Flat 格式（`AccountIds.1=xxx&AccountIds.2=yyy`）或 JSON 字符串 URL 编码（如 `Items=%5B%7B%22AccountId%22%3A%22acc_123%22%7D%5D`），具体格式需参照各接口文档说明。
- **幂等性令牌（`ClientToken`）**：BssOpenApi 接口（如 `CreateCreditSeat`）强制要求，用于保障重复请求的幂等性，客户端需保证其全局唯一。

## 使用方式

1. **初始化认证**：配置阿里云 AccessKey，并优先使用阿里云 SDK（如 Python 的 `aliyun-python-sdk-core`）发起调用，SDK 可自动处理签名、公共参数和错误重试。
2. **组织与成员操作**：
   - 获取组织 ID：调用 `GetTokenPlanAccountDetail` 或 `GetOrganization`；
   - 添加成员：`POST /tokenplan/organization/member-additions?AccountName=xxx&OrgRoleCode=ORG_MEMBER&SpecType=standard`；
   - 分配席位：`POST /tokenplan/subscription/seat-assignments?SeatType=pro&AccountIds.1=acc_xxx`。
3. **订购与变配操作**：
   - 查询商品：先调用 BssOpenApi 的 `QueryProductList` 获取 `ProductCode`（如 `sfm`）、`ProductType`（如 `sfm_tokenplanteams_dp_cn`）；
   - 新购席位：`POST https://business.aliyuncs.com/`，Action=`CreateCreditSeat`，传入 `ProductCode`、`Period`、`SubscriptionConfigs.N.Seats` 等。
4. **查询与统计**：
   - 成员列表：`GET /tokenplan/organization/members?PageNum=1&PageSize=50`；
   - 订阅统计：`GET /tokenplan/subscription/stats`；
   - 席位明细：`GET /tokenplan/subscription/seat-detail?SeatType=pro&QueryAssigned=true`。

## 限制和注意事项

- **认证方式限制**：所有接口**仅支持 AccessKey 签名**，明确不支持 `Authorization: Bearer {API_KEY}` 方式。尝试使用 Token Plan 控制台生成的 API Key 进行认证将失败。
- **地域与 Endpoint**：当前所有 `modelstudio` 接口仅支持华北2（北京）地域，Endpoint 固定为 `https://modelstudio.cn-beijing.aliyuncs.com`；BssOpenApi 接口使用中国站 `https://business.aliyuncs.com`。
- **席位回收约束**：`RemoveOrganizationMember` 接口在成员持有席位时会拒绝移除；若需先回收席位，必须调用 `BatchRevokeSeats` 或 `BatchAssignSeats`（传空 `AccountIds`）进行解绑。
- **邀请链接唯一性**：`CreateTokenPlanInviteLink` 接口遵循“一组织一有效链接”原则，重复调用返回已有链接；如需更新，须先调用 `RevokeTokenPlanInviteLink` 失效旧链接。
- **参数编码要求**：Query String 中含中文或特殊字符时（如 `AccountName=张三`），必须按 RFC 3986 进行百分号编码，否则签名计算失败（见 [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) 文档示例说明）。

## 来源文档

- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md)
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
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)



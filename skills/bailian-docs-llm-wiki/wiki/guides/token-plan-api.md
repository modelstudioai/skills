# token plan api

Token Plan API 是百炼平台面向企业组织提供的账号、成员、席位、邀请及订阅管理的 OpenAPI 接口集合，基于阿里云统一 OpenAPI 体系构建。所有接口均需使用阿里云 AccessKey 进行 ACS3-HMAC-SHA256 签名认证（除 BssOpenApi 相关席位购销接口使用 HMAC-SHA1），不支持 `Authorization: Bearer {API_KEY}` 方式。接口按功能域划分为组织与账号、成员管理、席位管理、邀请管理、API Key 管理、订阅与用量六大类，覆盖 Token Plan 团队版全生命周期运营需求。

## 支持的模型/功能

Token Plan API **不涉及模型调用**，其核心功能聚焦于企业级资源治理与权限管控，包括：
- **组织与账号管理**：获取账号详情、组织信息，修改组织基础属性（[获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)、[获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md)）；
- **成员全生命周期管理**：添加/查询/修改/移除成员，统计成员与席位分配状态（[添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)、[获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)）；
- **席位精细化运营**：批量分配/回收席位、查询席位明细与订阅统计（[批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)、[获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)）；
- **邀请策略配置**：创建/获取/撤销邀请链接，设置默认角色与席位分配策略（[创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)、[设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md)）；
- **API Key 安全管控**：创建与重置 UAC API Key（[创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)）；
- **订阅与用量洞察**：查询共享包明细、订阅周期及 Credits 剩余量（[查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)）。

> **注意**：席位购买、新增、升级、退订、续费等商业化操作属于 BssOpenApi 范畴（Endpoint `business.aliyuncs.com`，版本 `2023-09-30`），其签名算法为 `HMAC-SHA1`，与主服务 OpenAPI 的 `ACS3-HMAC-SHA256` 不兼容，开发者需区分调用链路与 SDK 配置。

## 关键参数

- **认证参数**：所有主服务接口（`modelstudio.cn-beijing.aliyuncs.com`）必需 `x-acs-action`、`x-acs-version: 2026-02-10`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 及 `Authorization` 头；BssOpenApi 接口必需 `Action`、`Version`、`AccessKeyId`、`SignatureMethod=HMAC-SHA1` 等 RPC 公共参数。
- **路径参数**：无显式路径参数，全部通过 Query String 或请求体传递。
- **Query String 参数**：
  - 批量操作（如 `AccountIds`、`StatusList`）采用 Flat 格式（`AccountIds.1=xxx&AccountIds.2=yyy`）；
  - 席位类型（`SeatType`/`SpecType`）固定取值：`standard`、`pro`、`max`；
  - 分页参数统一为 `PageNo`/`PageSize`（部分接口为 `PageNum`/`PageSize`，见 [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)）；
  - 邀请过期类型（`ExpireType`）支持 `DAYS_7`、`DAYS_30`、`MONTHS_6`、`YEAR_1`。
- **必选标识**：`AccountId`（成员操作）、`ApiKeyId`（Key 管理）、`InstanceId`（BssOpenApi 席位操作）、`ProductCode`/`ProductType`（BssOpenApi 商业化操作）均为关键必填项。

## 使用方式

1. **环境准备**：配置环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免硬编码；
2. **SDK 推荐**：优先使用阿里云官方 SDK（如 Python `aliyun-python-sdk-core` + `aliyun-python-sdk-modelstudio`），自动处理签名、重试与错误解析；
3. **调试工具**：通过 [OpenAPI Explorer](https://api.aliyun.com/api/ModelStudio/2026-02-10/) 在线调试，生成各语言示例代码；
4. **调用流程示例**（成员邀请）：
   - 调用 `GetTokenPlanOrgInviteConfig` 获取当前策略；
   - 调用 `SetTokenPlanOrgInviteConfig` 更新 `DefaultRoleId` 和 `SeatAssignStrategy`；
   - 调用 `CreateTokenPlanInviteLink` 生成 Token；
   - 拼接完整链接：`https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=<Token>&orgId=<OrgId>`。

## 限制和注意事项

- **地域限制**：所有主服务接口仅支持华北2（北京）地域（Endpoint `modelstudio.cn-beijing.aliyuncs.com`），BssOpenApi 接口仅支持中国站（`business.aliyuncs.com`）；
- **幂等性**：BssOpenApi 接口（如 `CreateCreditSeat`、`AddCreditSeats`）必需传入 `ClientToken` 实现幂等，主服务接口无此要求；
- **席位回收约束**：`BatchRevokeSeats` 接口要求 `Items` 参数为 URL 编码的 JSON 字符串（如 `Items=%5B%7B%22AccountId%22%3A%22acc_xxx%22%7D%5D`），非普通 Query Array；
- **邀请链接唯一性**：`CreateTokenPlanInviteLink` 接口遵循“单组织单有效链接”原则，重复调用返回已有链接，需先调用 `RevokeTokenPlanInviteLink` 再新建；
- **API Key 安全**：`PlainApiKey` 仅在 `CreateTokenPlanKey` 和 `RotateTokenPlanKey` 响应中**一次性返回**，务必安全存储，后续无法再次获取；
- **错误处理**：主服务接口统一返回 `Success` 字段标识业务成功，BssOpenApi 接口外层 `Success` 表示请求受理，实际退款结果需检查 `Data.Success`（见 [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)）。

## 来源文档

- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md)



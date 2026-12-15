# token plan api

Token Plan API 是百炼平台用于管理 Token Plan 团队版核心资源的接口集合，涵盖组织账号、成员席位、邀请链接、API Key 及订阅用量等全生命周期管理。该 API 由两类服务组成：大部分管理功能属于 ModelStudio 服务（版本 `2026-02-10`），而涉及计费的席位购买与变配则属于 BssOpenApi 服务（版本 `2023-09-30`）。开发者需根据具体业务场景选择对应的 SDK 和认证方式发起调用。

## 支持的模型/功能

Token Plan API 主要提供以下五大类功能模块：

*   **组织与账号管理**：获取账号详情、查询及修改组织基本信息。
*   **成员管理**：添加成员、查询成员列表（含席位状态）、修改成员角色、移除成员以及获取成员与席位统计。
*   **席位管理**：批量分配席位至成员、批量回收席位、查询订阅席位的详细权益与额度信息。
*   **席位购买与变配**：包括创建新购席位、在现有订阅上新增席位、升级席位规格、退订未使用席位以及续费席位。
*   **邀请与 API Key 管理**：生成、获取及撤销成员邀请链接，配置邀请策略；创建和重置成员的 API Key。
*   **订阅与用量监控**：获取订阅整体席位与额度统计，查询共享包明细。

## 关键参数与服务地址

由于接口分属不同服务，调用时需严格区分 Endpoint、版本号及签名算法。

### 1. ModelStudio 接口（常规管理）
*   **Endpoint**: `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*`
*   **版本**: `2026-02-10`
*   **签名算法**: `ACS3-HMAC-SHA256`
*   **公共请求头**: 必须包含 `x-acs-action` (接口名), `x-acs-version`, `x-acs-date`, `x-acs-content-sha256`, `x-acs-signature-nonce` 和 `Authorization`。
*   **SDK**: Python (`alibabacloud_modelstudio20260210`) 或 Java (`alibabacloud-modelstudio20260210`)。

### 2. BssOpenApi 接口（席位购买/变配）
*   **Endpoint**: `https://business.aliyuncs.com/`
*   **版本**: `2023-09-30`
*   **签名算法**: RPC 签名 (`HMAC-SHA1`)
*   **传参方式**: 全部参数通过表单或 Query String 传递，数组参数使用 Flat 格式（如 `SubscriptionConfigs.1.Seats`）。
*   **SDK**: Python (`alibabacloud_bssopenapi20230930`) 或 Java (`aliyun-java-sdk-core` 的 `CommonRequest`)。

> **注意**：席位购买与变配接口的示例中，`ClientToken` 仅用于演示。实际调用时需为每次请求生成唯一值以保证幂等性。此外，下单前可通过 `QueryProductList` 获取商品参数，若未返回席位商品，可参考控制台显示的商品参数。

## 使用方式

所有接口均使用阿里云 AccessKey 进行身份验证，**不支持** `Authorization: Bearer {API_KEY}` 方式。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。

### RAM 权限配置
*   **ModelStudio 接口**：需为 RAM 用户授予 ModelStudio Token Plan 相关权限。
*   **BssOpenApi 接口**：需授予特定的席位操作权限，例如 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat` 等。详见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

### 响应格式
*   **成功**：返回 `Success=true` 和业务数据 `Data`。
*   **业务失败**：HTTP 状态码通常为 200，但返回 `Success=false`，并包含 `Code` 和 `Message`。
*   **网关/鉴权失败**：返回 4xx/5xx 错误码。
*   **RequestId**：ModelStudio 接口的 RequestId 位于响应头 `x-acs-request-id`，BssOpenApi 接口的 RequestId 位于响应体中。

### 典型调用流程
1.  **准备阶段**：安装对应 SDK，配置 AccessKey 环境变量，确认 RAM 权限。
2.  **资源创建**：若需新购席位，调用 BssOpenApi 的 `CreateCreditSeat`；若需添加成员，调用 ModelStudio 的 `AddOrganizationMember`。
3.  **席位分配**：调用 ModelStudio 的 `BatchAssignSeats` 将已购买的席位分配给成员。
4.  **密钥管理**：调用 `CreateTokenPlanKey` 为成员生成 API Key，注意明文 Key 仅在创建时返回一次。
5.  **用量监控**：定期调用 `GetSubscriptionStats` 或 `GetSubscriptionSeatDetails` 检查剩余额度和席位状态。

## 限制和注意事项

*   **席位退订限制**：仅支持退订**未使用 Credits** 的席位。若席位已产生消耗，无法直接退订。
*   **成员移除限制**：移除成员前会检查其是否持有席位。若成员仍绑定有效席位，接口将拒绝移除，需先调用 `BatchRevokeSeats` 回收席位。
*   **邀请链接唯一性**：每个用户只允许拥有一个有效的邀请链接。若已有有效链接，再次调用创建接口将返回现有链接；如需新建，必须先调用撤销接口。
*   **分页参数差异**：不同接口的分页参数名称可能不一致（如 `PageNum` vs `PageNo`），请参照具体接口文档。例如 [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) 使用 `PageNum`，而 [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) 使用 `PageNo`。
*   **错误处理**：遇到 `NotAuthorized` 错误时，请检查 RAM 权限及调用者 UID 是否与资源归属匹配；遇到 `SignatureDoesNotMatch` 时，建议使用官方 SDK 以避免手动计算签名的误差。更多错误码定义见 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)。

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
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-assign-seats)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-revoke-seats)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-seat-details)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat-purchase)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/create-credit-seat)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)



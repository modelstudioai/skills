---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes
---

# 错误码

Token Plan API 的错误码与处理方法。

| 错误码 | Code | 说明 | 处理建议 |
| --- | --- | --- | --- |
| 400 | `MissingPeriod` | `CreateCreditSeat` 缺少 `Period`。 | 补充 `Period`，取值至少为 1。 |
| 400 | `MissingSeats` | `AddCreditSeats` 缺少 `Seats`。 | 补充 `Seats`，取值至少为 1。 |
| 400 | `MissingParameter` | 缺少必填参数。 | 按对应接口文档补齐必填参数；席位购买与变配接口包括 `ProductCode`、`ProductType`、`SubscriptionType`、`ClientToken` 等。 |
| 400 | `InvalidParameter` | 参数取值或格式不合法。 | 检查参数类型、取值和数组格式，例如 `SubscriptionConfigs.1.Seats`、`Configs.1.Code`。 |
| — | `NotAuthorized` | RAM 用户没有调用权限，或调用者 UID 与资源归属不匹配；响应中的 `AccessDeniedDetail` 提供调用者信息。 | 为 RAM 用户授予对应权限，并确认调用者 UID 与资源归属一致。 |
| 400 | `NotApplicable` | 调用站点与 API 域名所属地域不匹配。 | 席位购买与变配接口使用 `business.aliyuncs.com`。 |
| 403 | `UnsupportedHTTPMethod` | BSS 席位购买与变配接口使用了不支持的 HTTP 方法。 | 席位购买与变配接口使用 POST。ModelStudio 接口用错方法返回 `InvalidAction.Mismatch` 或 `InvalidAction.NotFound`。 |
| 404 | `InvalidAction.NotFound` | Action 或版本不存在。 | 检查 `Action` 和 `Version`；席位接口版本为 `2023-09-30`，其他接口版本为 `2026-02-10`。 |
| 404 | `InvalidAccessKeyId.NotFound` | AccessKey 不存在。 | 检查 AccessKey ID 是否正确、是否已禁用或删除。 |
| 400 | `SignatureDoesNotMatch` | 请求签名不匹配。 | 使用 SDK 生成签名，检查签名算法、参数排序和编码。 |
| 400 | `MissingAccessKeyId` | 请求缺少 AccessKey 鉴权信息，例如未携带 `Authorization` 请求头。 | 补充 `Authorization` 请求头，使用阿里云 AccessKey 进行 ACS3 签名；推荐使用阿里云 SDK 或 OpenAPI Explorer 发起调用。 |
| 400 | `MissingDate` | 请求缺少日期请求头，该 Action 必须携带 `x-acs-date` 请求头。 | 补充 `x-acs-date` 请求头；推荐使用阿里云 SDK 或 OpenAPI Explorer 发起调用。 |
| 400 | `InvalidTimeStamp.Format` | `x-acs-date` 日期格式不合法。 | 检查 `x-acs-date` 的格式；推荐使用阿里云 SDK 或 OpenAPI Explorer 发起调用。 |
| 500 | `InternalError` | 服务端处理异常。 | 记录 `RequestId` 后重试；持续失败时提交工单。 |
| 200 | `ORG-1003` | 系统预置角色不存在。 | 检查 `RoleCode` 或 `NewRoleCode`，使用接口支持的预置角色。 |
| 200 | `COMMON-1004` | 参数取值无效，例如 `OrgRoleCode` 取值非法、`SsoSource` 或 `AccountName` 为空。 | 检查参数取值，按对应接口文档传入合法值。 |
| 200 | `INVITE-1003` | 邀请角色不允许。 | 检查 `DefaultRoleId`。 |
| 200 | `RESOURCE-1004` | 分页参数非法。 | `PageNo`、`PageNum` 和 `PageSize` 需要大于 0。 |
| 200 | `ASSIGN_SEAT_004` | 没有指定规格的可用席位。 | 先购买或释放对应规格的席位后重试。 |
| 200 | `ASSIGN_SEAT_005` | 成员没有可回收的席位。 | 确认成员已分配席位。 |
| 400 | `MissingSsoSource` | 创建邀请链接缺少 `SsoSource`。 | 传入 `SAML` 或 `DINGTALK`。 |
| 400 | `MissingAccountName` | `AddOrganizationMember` 缺少 `AccountName`。 | 补充 `AccountName`。 |
| 400 | `MissingOrgRoleCode` | `AddOrganizationMember` 缺少 `OrgRoleCode`。 | 补充 `OrgRoleCode`。 |
| 400 | `MissingNewRoleCode` | `UpdateOrganizationMember` 缺少 `NewRoleCode`。 | 补充 `NewRoleCode`。 |
| 400 | `MissingSeatType` | `BatchAssignSeats` 缺少 `SeatType`。 | 补充 `SeatType`。 |
| 400 | `MissingAccountId` | `CreateTokenPlanKey` 缺少 `AccountId`。 | 补充 `AccountId`。 |
| 400 | `MissingApiKeyId` | `RotateTokenPlanKey` 缺少 `ApiKeyId`。 | 补充 `ApiKeyId`。 |
| 400 | `InvalidAction.Mismatch` | 请求方法与 Action 不匹配。 | 使用接口文档指定的 HTTP 方法。 |
| 200 | `COMMON-1005` | 批量分配或回收席位时成员不存在等系统异常。 | 检查 `AccountIds` 或 `Items` 中的成员 ID，稍后重试。 |
| 200 | `APIKEY-1005` | 账号不属于当前工作空间。 | 使用当前工作空间内的账号 ID。 |
| 200 | `APIKEY-1002` | API Key 不存在。 | 检查 `ApiKeyId`。 |
| 200 | `INVITE-1010` | 席位分配策略无效。 | 使用 `HIGH_TO_LOW`、`LOW_TO_HIGH` 或 `NONE`。 |
| 200 | `INVITE-1012` | 邀请链接过期档位无效。 | 使用 `DAYS_7`、`DAYS_30`、`MONTHS_6` 或 `YEAR_1`。 |

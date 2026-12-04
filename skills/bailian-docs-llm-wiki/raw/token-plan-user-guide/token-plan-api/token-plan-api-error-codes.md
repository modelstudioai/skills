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
| 403 | `UnsupportedHTTPMethod` | 使用了不支持的 HTTP 方法。 | 使用对应接口文档指定的 HTTP 方法；席位购买与变配接口使用 POST。 |
| 404 | `InvalidAction.NotFound` | Action 或版本不存在。 | 检查 `Action` 和 `Version`；席位接口版本为 `2023-09-30`，其他接口版本为 `2026-02-10`。 |
| 404 | `InvalidAccessKeyId.NotFound` | AccessKey 不存在。 | 检查 AccessKey ID 是否正确、是否已禁用或删除。 |
| 400 | `SignatureDoesNotMatch` | 请求签名不匹配。 | 使用 SDK 生成签名，检查签名算法、参数排序和编码。 |
| 500 | `InternalError` | 服务端处理异常。 | 记录 `RequestId` 后重试；持续失败时提交工单。 |
| 200 | `ORG-1003` | 系统预置角色不存在。 | 检查 `RoleCode` 或 `NewRoleCode`，使用接口支持的预置角色。 |
| 200 | `COMMON-1004` | `OrgRoleCode` 取值无效。 | 只支持 `ORG_ADMIN` 或 `ORG_MEMBER`。 |
| 200 | `INVITE-1003` | 邀请角色不允许。 | 检查 `DefaultRoleId`。 |
| 200 | `RESOURCE-1004` | 分页参数非法。 | `PageNo`、`PageNum` 和 `PageSize` 需要大于 0。 |
| 200 | `ASSIGN_SEAT_004` | 没有指定规格的可用席位。 | 先购买或释放对应规格的席位后重试。 |
| 200 | `ASSIGN_SEAT_005` | 成员没有可回收的席位。 | 确认成员已分配席位。 |
| 400 | `MissingSsoSource` | 创建邀请链接缺少 `SsoSource`。 | 传入 `SAML` 或 `DINGTALK`。 |

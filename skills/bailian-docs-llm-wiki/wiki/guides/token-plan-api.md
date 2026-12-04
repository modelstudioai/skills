# token plan api

Token Plan API 是百炼平台为 Token Plan 团队版提供的管理类 OpenAPI，覆盖组织与账号、成员、席位、邀请链接、API Key 以及订阅用量等资源的程序化管理。它由两套接口组成：大部分管理接口属于 ModelStudio（版本 `2026-02-10`），席位的购买与变配接口属于 BssOpenApi（版本 `2023-09-30`），两者使用不同的服务地址和签名算法。本文汇总接口分组、认证方式、关键参数与常见限制，便于开发者快速接入。

## 接口范围与服务地址

按 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) 的划分，两类接口的归属和入口如下：

| 接口类别 | 产品 / 版本 | Endpoint | 签名算法 |
| --- | --- | --- | --- |
| 席位购买与变配 | BssOpenApi `2023-09-30` | `https://business.aliyuncs.com/` | RPC 签名（`HMAC-SHA1`） |
| 其他管理接口 | ModelStudio `2026-02-10` | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `ACS3-HMAC-SHA256` |

下单前可通过 `QueryProductList` 获取商品参数，通过 `DescribePricingModule`、`GetSubscriptionPrice`（版本 `2017-12-14`）查询定价；调用成功后生成订单，可用 `GetOrders` 查询订单状态。若 `QueryProductList` 未返回席位商品，可使用控制台或订单中显示的商品参数。

### 功能分组

- **组织与账号**：[获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md)、获取组织信息、修改组织信息。
- **成员管理**：添加成员、查询成员列表、修改成员角色、移除成员、获取成员与席位统计。
- **席位管理**：批量分配席位、批量回收席位、查询订阅席位明细。
- **席位购买与变配**：创建席位（新购）、新增席位、升级席位、退订席位、续费席位。
- **邀请管理**：创建 / 获取 / 撤销邀请链接、获取 / 设置邀请配置。
- **API Key 管理**：创建 API Key、重置 API Key。
- **订阅与用量**：获取订阅席位与额度统计、查询共享包明细。

## 认证与权限

根据 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)，所有接口均使用阿里云 AccessKey 认证，**不支持** `Authorization: Bearer {API_KEY}` 方式（该方式仅用于模型推理调用，不适用于本管理 API）。

- 建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。
- **ModelStudio 接口**需携带公共请求头：`x-acs-action`（接口名，如 `GetOrganization`）、`x-acs-version`（固定 `2026-02-10`）、`x-acs-date`（UTC 时间）、`x-acs-content-sha256`（请求体 SHA256）、`x-acs-signature-nonce`（随机数）以及 `Authorization`（签名结果）。
- **BssOpenApi 接口**全部参数通过表单或 Query String 传递，推荐使用 SDK 的 `CommonRequest`。
- RAM 用户需授予对应权限，例如席位接口的 `bssapi:CreateCreditSeat`、`bssapi:AddCreditSeats`、`bssapi:UpgradeCreditSeat`、`bssapi:ReduceCreditSeats`、`bssapi:RenewCreditSeat`；主账号可直接调用。

> **注意**：AccessKey 代表其所属账号或 RAM 用户的身份，泄露会导致权限被滥用，请勿分享或提交到代码仓库。

## 安装 SDK 与调用方式

两类接口使用不同 SDK：

```bash
# ModelStudio
pip install -U alibabacloud_modelstudio20260210
# BssOpenApi
pip install -U alibabacloud_bssopenapi20230930
```

Java 侧 ModelStudio 使用 `alibabacloud-modelstudio20260210`，BssOpenApi 示例使用 `aliyun-java-sdk-core` 的 `CommonRequest`。推荐通过阿里云 SDK 或 OpenAPI Explorer 发起调用，可自动生成公共请求头并计算签名。

以获取组织信息为例（`${SIGNATURE}` 需按 `ACS3-HMAC-SHA256` 计算）：

```bash
curl -X GET "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/organization" \
    --header "x-acs-action: GetOrganization" \
    --header "x-acs-version: 2026-02-10" \
    --header "x-acs-date: 2026-01-01T12:00:00Z" \
    --header "x-acs-content-sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" \
    --header "x-acs-signature-nonce: ${SIGNATURE_NONCE}" \
    --header "Authorization: ACS3-HMAC-SHA256 Credential=${ALIBABA_CLOUD_ACCESS_KEY_ID},SignedHeaders=...,Signature=${SIGNATURE}"
```

### 响应格式

- 成功：返回 `Success=true` 与 `Data`。
- 业务失败：HTTP 200，`Success=false`，附带 `Code`、`Message`。
- 网关 / 鉴权 / 参数 / 资源校验失败：返回 4xx/5xx。
- `RequestId`：ModelStudio 在响应头 `x-acs-request-id` 中返回；BssOpenApi 在响应体中返回。

## 关键参数约定

### 席位规格（SpecType / SeatType）

统一取值：`standard`（标准席位）、`pro`（高级席位）、`max`（尊享席位）。购买类接口通过 `Configs.N.Code=plan_type` 与 `Configs.N.Value` 成对指定档位。

### 数组参数格式

多数组参数使用 Flat 格式，即 `参数名.序号`，序号从 1 开始，例如 `AccountIds.1=acc_123456789`、`StatusList.1=NORMAL`、`SubscriptionConfigs.1.Seats`。

> **注意**：[批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) 的 `Items` 参数是个例外——它是一个 JSON 字符串（如 `Items=[{"AccountId":"acc_123456789"}]`），需整体做 URL 编码，而非 Flat 格式。集成时不要与其他数组参数混用同一套序列化逻辑。

### 分页参数命名不统一

- 成员列表使用 `PageNum`（默认 1）+ `PageSize`（默认 20，最大 100）。
- 席位明细、共享包明细使用 `PageNo`（默认 1）+ `PageSize`（默认 10）。

> **注意**：不同接口的页码字段名（`PageNum` vs `PageNo`）和默认每页条数不一致，封装通用分页逻辑时需按接口区分。

### 购买与变配公共参数

席位购买类接口均需 `ProductCode`（如 `sfm`）、`ProductType`（如 `sfm_tokenplanteams_dp_cn`）、`SubscriptionType`（如 `Subscription`）和幂等令牌 `ClientToken`（客户端生成、请求间唯一、最多 64 个 ASCII 字符）。新购与续费还需 `Period`（≥1）和 `PeriodUnit`（`Year` / `Month`）。

### 角色与邀请配置取值

> **注意**：邀请配置的 `DefaultRoleId` 在 [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) 的参数说明中定义为 `SYSTEM_ROLE_ORG_ADMIN` / `SYSTEM_ROLE_ORG_MEMBER`，但同文档的 curl 示例却使用了 `ORG_MEMBER`。二者取值不一致，实际调用请以参数说明中的枚举为准并做验证，避免因角色标识错误触发 `INVITE-1003`。

## 典型使用流程

1. **购买席位**：调用 `CreateCreditSeat` 新购，或在已有订阅上 `AddCreditSeats` 新增；返回 `Data.OrderId` 与 `Data.InstanceId`。
2. **添加成员**：`AddOrganizationMember` 创建账号并入组织，`OrgRoleCode` 仅允许 `ORG_ADMIN` 或 `ORG_MEMBER`，可选 `SpecType` 同时分配席位。也可通过邀请链接让成员自助加入。
3. **分配 / 回收席位**：`BatchAssignSeats` 按 `SeatType` 批量分配，`BatchRevokeSeats` 回收。
4. **创建 API Key**：`CreateTokenPlanKey` 为指定 `AccountId` 生成 Key，明文 `PlainApiKey` **仅在创建时返回一次**；`RotateTokenPlanKey` 重置后同样只返回一次新明文，且 API Key ID 不变。
5. **查询用量**：`GetSubscriptionStats` 查看各规格席位数与剩余 Credits，`GetSubscriptionSeatDetails` / `ListSubscriptionSharedPackages` 查看明细。

### 邀请链接拼接

创建 / 获取邀请链接接口只返回 `Token`（及过期时间），完整链接需自行拼接：

```
https://tokenplan-enterprise.bailian.aliyunportal.com/accept-invite?token=[token]&orgId=[orgId]
```

每个用户只允许拥有一个有效邀请链接；若已存在，创建接口会返回原链接，需先调用 `RevokeTokenPlanInviteLink` 失效后才能创建新链接。创建时 `SsoSource` 必填（`SAML` 或 `DINGTALK`），`ExpireType` 默认 `DAYS_7`。

## 限制与注意事项

- **移除成员前置校验**：`RemoveOrganizationMember` 会检查成员是否持有席位，持有席位时拒绝移除，需先回收席位。
- **退订限制**：`ReduceCreditSeats` 仅支持退订**未使用 Credits** 的席位；`InstanceId` 可从席位明细返回的 `InstanceCode` 获取。外层 `Success` 表示请求是否受理，退款结果以 `Data.Success` 为准，失败时查看 `Data.ErrorInfo` / `Data.ErrorCode`。
- **升级取值**：`UpgradeCreditSeat` 的 `Configs.N.Value` 填写目标档位（如 `pro`、`max`）。
- **签名编码**：Query String 中含中文等非 ASCII 取值时，规范化请求需按 RFC 3986 对键和值做百分号编码，否则返回 `SignatureDoesNotMatch`；使用 SDK 会自动处理。
- **明文 Key 一次性返回**：创建与重置返回的 `PlainApiKey` 只出现一次，务必即时安全保存。

### 常见错误码

参考 [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md)：

| Code | 含义 | 处理建议 |
| --- | --- | --- |
| `MissingParameter` / `MissingPeriod` / `MissingSeats` | 缺少必填参数 | 补齐参数，`Period`、`Seats` 至少为 1 |
| `InvalidParameter` | 参数取值或格式非法 | 检查类型、取值与数组格式 |
| `NotAuthorized` | RAM 无权限或 UID 与资源归属不匹配 | 授权并核对 UID，查看 `AccessDeniedDetail` |
| `NotApplicable` | 站点与域名地域不匹配 | 席位接口使用 `business.aliyuncs.com` |
| `InvalidAction.NotFound` | Action 或版本不存在 | 席位接口版本 `2023-09-30`，其他 `2026-02-10` |
| `SignatureDoesNotMatch` | 签名不匹配 | 用 SDK 生成签名，检查排序与编码 |
| `ASSIGN_SEAT_004` | 无指定规格可用席位 | 先购买或释放对应规格席位 |
| `ASSIGN_SEAT_005` | 成员无可回收席位 | 确认成员已分配席位 |
| `COMMON-1004` | `OrgRoleCode` 无效 | 仅支持 `ORG_ADMIN` / `ORG_MEMBER` |
| `RESOURCE-1004` | 分页参数非法 | `PageNo` / `PageNum` / `PageSize` 需大于 0 |
| `MissingSsoSource` | 创建邀请链接缺 `SsoSource` | 传入 `SAML` 或 `DINGTALK` |

> **注意**：业务类错误码（如 `ORG-1003`、`ASSIGN_SEAT_004`）随 HTTP 200 返回，需通过响应体的 `Success=false` 与 `Code` 判断，不能仅依赖 HTTP 状态码。

## 来源文档

- [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api)
- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-overview)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-authentication)
- [组织与账号](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-organization)
- [获取账号详情](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-token-plan-account-detail.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-account-detail)
- [获取组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/get-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization)
- [修改组织信息](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-organization/update-organization.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization)
- [成员管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-member)
- [查询成员列表](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/list-organization-members.md) · [官网](https://help.aliyun.com/zh/model-studio/list-organization-members)
- [添加成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/add-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/add-organization-member)
- [修改成员角色](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/update-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/update-organization-member)
- [获取成员与席位统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/get-organization-member-seat-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-organization-member-seat-stats)
- [移除成员](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-member/remove-organization-member.md) · [官网](https://help.aliyun.com/zh/model-studio/remove-organization-member)
- [批量分配席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-assign-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-assign-seats)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [批量回收席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/batch-revoke-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-revoke-seats)
- [席位购买与变配](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat-purchase)
- [查询订阅席位明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat/get-subscription-seat-details.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-seat-details)
- [创建席位（新购）](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/create-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/create-credit-seat)
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)




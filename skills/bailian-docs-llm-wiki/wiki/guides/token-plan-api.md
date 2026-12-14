# token plan api

Token Plan API 是百炼平台用于管理 Token Plan 团队版核心资源的接口集合，涵盖组织账号、成员席位、邀请链接、API Key 及订阅用量等全生命周期管理。该 API 由 ModelStudio 和 BssOpenApi 两类服务组成，分别处理业务逻辑与计费购买操作，开发者需根据具体功能选择对应的 SDK 和认证方式。

## 支持的模型与功能范围

Token Plan API 主要服务于企业级团队协作场景，其功能模块划分为以下两大类：

1.  **ModelStudio 接口**（版本 `2026-02-10`）：
    *   **组织与账号**：获取账号详情、查询/修改组织信息。
    *   **成员管理**：添加/移除成员、查询成员列表、修改角色、获取成员与席位统计。
    *   **席位管理**：批量分配/回收席位、查询订阅席位明细。
    *   **邀请管理**：创建/撤销/获取邀请链接、配置邀请策略。
    *   **API Key 管理**：创建、重置 UAC API Key。
    *   **订阅与用量**：获取订阅统计、查询共享包明细。
    *   详细接口目录参见 [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md)。

2.  **BssOpenApi 接口**（版本 `2023-09-30`）：
    *   **席位购买与变配**：新购席位、新增席位、升级席位、退订席位、续费席位。
    *   此类接口直接对接阿里云计费系统，涉及订单生成与支付状态查询。

## 关键参数与服务地址

不同类别的接口使用不同的 Endpoint 和签名算法，调用前需严格区分。

| 接口类型 | Endpoint | 签名算法 | SDK 依赖 |
| :--- | :--- | :--- | :--- |
| **ModelStudio** (业务管理) | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` | `ACS3-HMAC-SHA256` | `alibabacloud_modelstudio20260210` |
| **BssOpenApi** (购买变配) | `https://business.aliyuncs.com/` | `HMAC-SHA1` (RPC) | `aliyun-java-sdk-core` / `alibabacloud_bssopenapi20230930` |

### 公共请求头要求
所有 ModelStudio 接口必须携带以下 Header：
*   `x-acs-action`: 接口名称（如 `GetOrganization`）
*   `x-acs-version`: 固定为 `2026-02-10`
*   `x-acs-date`: UTC 时间
*   `Authorization`: 包含签名信息的字符串

> **注意**：Token Plan API **不支持** `Authorization: Bearer {API_KEY}` 方式进行认证，必须使用阿里云 AccessKey 签名。详见 [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md)。

### 常见业务参数
*   **席位规格 (`SpecType`)**：支持 `standard`（标准）、`pro`（高级）、`max`（尊享）。
*   **角色编码 (`RoleCode`)**：组织层级支持 `ORG_OWNER`、`ORG_ADMIN`、`ORG_MEMBER`；工作空间层级支持 `WS_ADMIN`、`WS_MEMBER`。
*   **幂等性令牌 (`ClientToken`)**：在 BssOpenApi 购买类接口中必填，需保证每次请求唯一，最大长度 64 ASCII 字符。

## 使用方式

### 1. SDK 安装
建议通过官方 SDK 发起调用以自动处理签名计算。

**Python:**
```bash
pip install -U alibabacloud_modelstudio20260210
pip install -U alibabacloud_bssopenapi20230930
```

**Java (Maven):**
```xml
<!-- ModelStudio -->
<dependency>
    <groupId>com.aliyun</groupId>
    <artifactId>alibabacloud-modelstudio20260210</artifactId>
    <version>the-latest-version</version>
</dependency>
<!-- BssOpenApi -->
<dependency>
    <groupId>com.aliyun</groupId>
    <artifactId>aliyun-java-sdk-core</artifactId>
    <version>the-latest-version</version>
</dependency>
```

### 2. 典型调用流程
以“添加成员并分配席位”为例：
1.  调用 `AddOrganizationMember` 创建账号并指定初始角色。
2.  若需绑定特定规格席位，可调用 `BatchAssignSeats` 进行批量分配。
3.  若需购买新席位，先通过 `QueryProductList` 获取商品参数，再调用 `CreateCreditSeat` 或 `AddCreditSeats`。

### 3. 响应格式
*   **成功**：HTTP 200，Body 中 `Success=true`，数据位于 `Data` 字段。
*   **业务失败**：HTTP 200，Body 中 `Success=false`，错误信息位于 `Code` 和 `Message`。
*   **网关/鉴权失败**：HTTP 4xx/5xx，具体错误码参见 [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) 中的错误码章节。

## 限制和注意事项

1.  **RAM 权限配置**：
    *   调用 ModelStudio 接口需授予相应的 `modelstudio:*` 权限。
    *   调用 BssOpenApi 接口需授予 `bssapi:*` 相关权限（如 `bssapi:CreateCreditSeat`）。
    *   主账号可直接调用，子账号需显式授权。

2.  **席位与成员的关联约束**：
    *   **移除成员限制**：如果成员当前持有已分配的席位，调用 `RemoveOrganizationMember` 会失败。必须先调用 `BatchRevokeSeats` 回收席位，再移除成员。
    *   **同名成员**：`AddOrganizationMember` 接口中，`AccountName` 仅作为显示名称，同名不会复用已有成员记录，而是创建新的账号 ID。

3.  **购买与变配的特殊性**：
    *   **立即生效**：调用 `RenewCreditSeat`（续费）成功后，系统会立即生成订单并尝试扣款。即使设置 `AutoRenew=false`，也不会阻止本次手动续费的支付行为。
    *   **退订条件**：仅支持退订**未使用 Credits** 的席位实例。已产生消耗的席位无法直接退订。
    *   **商品参数获取**：下单前务必通过 `QueryProductList` 获取最新的 `ProductCode` 和 `ProductType`，避免硬编码导致下单失败。

4.  **分页与数组参数格式**：
    *   ModelStudio 接口中，数组类型参数（如 `AccountIds`）通常采用 Flat 格式传递，例如 `AccountIds.1=acc_123&AccountIds.2=acc_456`。
    *   部分接口（如 `BatchRevokeSeats`）可能要求 JSON 字符串格式的数组参数，需注意 URL 编码。

## 来源文档

- [概览](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-overview)
- [Token Plan API](../../raw/token-plan-user-guide/token-plan-api.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api)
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
- [新增席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/add-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/add-credit-seats)
- [席位管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-seat)
- [退订席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/reduce-credit-seats.md) · [官网](https://help.aliyun.com/zh/model-studio/reduce-credit-seats)
- [续费席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/renew-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/renew-credit-seat)
- [邀请管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-invite)
- [创建成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/create-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-invite-link)
- [撤销成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/revoke-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/revoke-token-plan-invite-link)
- [获取邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-org-invite-config)
- [设置邀请配置](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/set-token-plan-org-invite-config.md) · [官网](https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config)
- [API Key 管理](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-key)
- [创建 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/create-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/create-token-plan-key)
- [重置 API Key](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-key/rotate-token-plan-key.md) · [官网](https://help.aliyun.com/zh/model-studio/rotate-token-plan-key)
- [订阅与用量](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-subscription)
- [获取订阅席位与额度统计](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/get-subscription-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/get-subscription-stats)
- [升级席位](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-seat-purchase/upgrade-credit-seat.md) · [官网](https://help.aliyun.com/zh/model-studio/upgrade-credit-seat)
- [错误码](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-error-codes.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-error-codes)
- [查询共享包明细](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-subscription/list-subscription-shared-packages.md) · [官网](https://help.aliyun.com/zh/model-studio/list-subscription-shared-packages)
- [获取成员邀请链接](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-invite/get-token-plan-invite-link.md) · [官网](https://help.aliyun.com/zh/model-studio/get-token-plan-invite-link)
- [认证](../../raw/token-plan-user-guide/token-plan-api/token-plan-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-api-authentication)



---
source_url: https://help.aliyun.com/zh/model-studio/token-plan-api-overview
---

# 概览

Token Plan API 的接口范围、服务地址、响应格式和调用入口。

Token Plan API 用于管理 Token Plan 团队版的组织、成员、席位、邀请、API Key 和订阅用量。

<a id="接口范围"></a>

## 接口范围

席位购买与变配接口属于 BssOpenApi（版本 `2023-09-30`），其余接口属于 ModelStudio（版本 `2026-02-10`）。两类接口的服务地址和签名算法见[认证](token-plan-api-authentication.md)，错误响应格式见[错误码](token-plan-api-error-codes.md)。

<a id="服务地址"></a>

## 服务地址

| 接口 | Endpoint |
| --- | --- |
| 席位购买与变配 | `https://business.aliyuncs.com/` |
| 其他 Token Plan 接口 | `https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/*` |

下单前可通过 `QueryProductList` 获取商品参数，通过 `DescribePricingModule` 和 `GetSubscriptionPrice`（版本 `2017-12-14`）查询定价。如果 `QueryProductList` 未返回席位商品，可使用 Token Plan 团队版控制台或订单中显示的商品参数。调用成功后生成订单，可通过 `GetOrders`（版本 `2023-09-30`）查询订单状态。

> **说明**
>
> 席位购买与变配接口的示例中，`ClientToken` 仅用于演示。实际调用时需为每次请求生成唯一值。

<a id="安装-sdk"></a>

## 安装 SDK

Token Plan API 的两类接口使用不同的 SDK，安装命令如下：

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```bash
# ModelStudio
pip install -U alibabacloud_modelstudio20260210

# BssOpenApi
pip install -U alibabacloud_bssopenapi20230930
```

<a id="fig-code-group-java-maven-tab"></a>

Java (Maven)

<a id="code-code-group-java-maven"></a>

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

将 `the-latest-version` 替换为最新版本号，版本号见 [Maven Central](https://central.sonatype.com/namespace/com.aliyun)。BssOpenApi 的 Java 示例使用 `aliyun-java-sdk-core` 的 `CommonRequest`。其他语言和详细安装步骤见[阿里云 SDK 开发参考](https://help.aliyun.com/zh/sdk/developer-reference/)。

<a id="响应格式"></a>

## 响应格式

-   成功响应返回 `Success=true` 和 `Data`。
-   业务失败返回 HTTP 200 和 `Success=false`、`Code`、`Message`。
-   网关、鉴权、参数或资源校验失败返回 4xx/5xx，响应格式见[错误码](token-plan-api-error-codes.md)。
-   ModelStudio 的 `RequestId` 在响应头 `x-acs-request-id` 中返回；BssOpenApi 的 `RequestId` 在响应体中返回。

<a id="接口分组"></a>

## 接口分组

-   [组织与账号](token-plan-api-organization.md)：查询账号详情、获取和修改组织信息。
-   [成员管理](token-plan-api-member.md)：添加、查询、修改和移除成员，统计成员席位。
-   [席位管理](token-plan-api-seat.md)：分配和回收席位，查询订阅席位明细。
-   [席位购买与变配](token-plan-api-seat-purchase.md)：创建、新增、升级、退订和续费席位。
-   [邀请管理](token-plan-api-invite.md)：创建和撤销邀请链接，管理邀请配置。
-   [API Key 管理](token-plan-api-key.md)：创建和轮换团队版 API Key。
-   [订阅与用量](token-plan-api-subscription.md)：查询订阅统计和共享包明细。

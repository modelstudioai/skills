---
source_url: https://help.aliyun.com/zh/model-studio/create-credit-seat
---

# 创建席位（新购）

创建一个或多个 Token Plan 团队版席位。

<a id="前提条件"></a>

<a id="tp62b9724f4f"></a>

## 前提条件

已获取阿里云账号或 RAM 用户的 AccessKey，并已为其授予调用 BssOpenApi 所需的 RAM 权限。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。

已通过 `QueryProductList` 获取 `ProductCode`、`ProductType` 和 `SubscriptionType`。Token Plan 团队版的示例取值为 `sfm`、`sfm_tokenplanteams_dp_cn` 和 `Subscription`。

<a id="接口"></a>

<a id="tpe35f1bc93d"></a>

## 接口

POST`https://business.aliyuncs.com/`

本接口属于 BssOpenApi（版本 `2023-09-30`），采用 AccessKey 签名（RPC 签名，`HMAC-SHA1`），不支持 `Authorization: Bearer {API_KEY}` 方式。

推荐使用阿里云 SDK 的 `CommonRequest` 发起调用，SDK 会自动生成公共参数并计算签名。详细说明见[认证](../token-plan-api-authentication.md)。

<a id="请求参数"></a>

<a id="tpa80112db33"></a>

## 请求参数

全部参数通过表单或 Query String 传递。数组参数使用 Flat 格式：`SubscriptionConfigs.1.Seats`、`SubscriptionConfigs.1.Configs.1.Code`，序号从 1 开始。

`ProductCode`string必填

产品代码。通过 `QueryProductList` 获取，例如 `sfm`。

`ProductType`string必填

产品类型。通过 `QueryProductList` 获取，例如 `sfm_tokenplanteams_dp_cn`。

`SubscriptionType`string必填

订阅类型。通过 `QueryProductList` 获取，例如 `Subscription`。

`ClientToken`string必填

幂等性令牌。由客户端生成，需保证不同请求间唯一，最大 64 个 ASCII 字符。

`Period`integer必填

付费周期数，至少为 1。

`PeriodUnit`string必填

付费周期单位。取值：  
`Year`：年  
`Month`：月

`AutoRenew`boolean可选

是否开启自动续费。

`SubscriptionConfigs`Array必填

订阅规格列表，支持一次创建多种规格。

`SubscriptionConfigs.N.Seats`long必填

席位数量，至少为 1。

`SubscriptionConfigs.N.Configs`Array必填

模块属性列表。

`SubscriptionConfigs.N.Configs.N.Code`string可选

模块属性 code，例如 `plan_type`。

`SubscriptionConfigs.N.Configs.N.Value`string可选

模块属性 value，例如 `standard`、`pro`、`max`。

> **说明**
>
> `Configs` 中的 `Code` 和 `Value` 需成对填写，取值以商品支持的属性为准。

<a id="返回参数"></a>

<a id="tpe5e734b3b6"></a>

## 返回参数

`RequestId`string

请求 ID。

`Success`boolean

是否成功。

`Code`string

结果码，成功为 `Success`。

`Message`string

结果描述。

`Data`object

业务数据。

`Data.OrderId`long

订单 ID。

`Data.InstanceId`Array\[string\]

实例 ID 列表。

`Data.HostId`string

站点标识。中国站返回 `cn`；部分响应可能不返回该字段。

`AccessDeniedDetail`string

RAM 权限被拒绝时的详细错误信息。

<a id="请求示例"></a>

<a id="tp8a3ac35913"></a>

## 请求示例

本接口使用 BssOpenApi 的 RPC 签名。下例中 `${SIGNATURE}` 需按签名算法计算，`SignatureNonce` 和 `Timestamp` 需替换为实际值。使用阿里云 SDK 时会自动处理公共参数和签名。

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "https://business.aliyuncs.com/" \
    --data-urlencode "Action=CreateCreditSeat" \
    --data-urlencode "Version=2023-09-30" \
    --data-urlencode "Format=JSON" \
    --data-urlencode "AccessKeyId=${ALIBABA_CLOUD_ACCESS_KEY_ID}" \
    --data-urlencode "SignatureMethod=HMAC-SHA1" \
    --data-urlencode "SignatureVersion=1.0" \
    --data-urlencode "SignatureNonce=${SIGNATURE_NONCE}" \
    --data-urlencode "Timestamp=2026-01-01T12:00:00Z" \
    --data-urlencode "Signature=${SIGNATURE}" \
    --data-urlencode "ProductCode=sfm" \
    --data-urlencode "ProductType=sfm_tokenplanteams_dp_cn" \
    --data-urlencode "SubscriptionType=Subscription" \
    --data-urlencode "ClientToken=example-client-token-001" \
    --data-urlencode "Period=1" \
    --data-urlencode "PeriodUnit=Month" \
    --data-urlencode "AutoRenew=false" \
    --data-urlencode "SubscriptionConfigs.1.Seats=1" \
    --data-urlencode "SubscriptionConfigs.1.Configs.1.Code=plan_type" \
    --data-urlencode "SubscriptionConfigs.1.Configs.1.Value=standard"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os

from alibabacloud_bssopenapi20230930.client import Client
from alibabacloud_bssopenapi20230930 import models
from alibabacloud_tea_openapi import models as open_api_models

config = open_api_models.Config(
    access_key_id=os.environ["ALIBABA_CLOUD_ACCESS_KEY_ID"],
    access_key_secret=os.environ["ALIBABA_CLOUD_ACCESS_KEY_SECRET"],
    endpoint="business.aliyuncs.com",
)
client = Client(config)

request = models.CreateCreditSeatRequest(
    product_code="sfm",
    product_type="sfm_tokenplanteams_dp_cn",
    subscription_type="Subscription",
    client_token="example-client-token-001",
    period=1,
    period_unit="Month",
    auto_renew=False,
    subscription_configs=[
        models.CreateCreditSeatRequestSubscriptionConfigs(
            seats=1,
            configs=[
                models.CreateCreditSeatRequestSubscriptionConfigsConfigs(
                    code="plan_type",
                    value="standard",
                )
            ],
        )
    ],
)
response = client.create_credit_seat(request)
print(response.body)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.aliyuncs.CommonRequest;
import com.aliyuncs.CommonResponse;
import com.aliyuncs.DefaultAcsClient;
import com.aliyuncs.IAcsClient;
import com.aliyuncs.http.MethodType;
import com.aliyuncs.http.ProtocolType;
import com.aliyuncs.profile.DefaultProfile;

public class CreateCreditSeat {
    public static void main(String[] args) throws Exception {
        DefaultProfile profile = DefaultProfile.getProfile(
            "cn-hangzhou",
            System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"),
            System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"));
        IAcsClient client = new DefaultAcsClient(profile);

        CommonRequest request = new CommonRequest();
        request.setSysMethod(MethodType.POST);
        request.setSysProtocol(ProtocolType.HTTPS);
        request.setSysDomain("business.aliyuncs.com");
        request.setSysVersion("2023-09-30");
        request.setSysAction("CreateCreditSeat");
        request.putQueryParameter("ProductCode", "sfm");
        request.putQueryParameter("ProductType", "sfm_tokenplanteams_dp_cn");
        request.putQueryParameter("SubscriptionType", "Subscription");
        request.putQueryParameter("ClientToken", "example-client-token-001");
        request.putQueryParameter("Period", "1");
        request.putQueryParameter("PeriodUnit", "Month");
        request.putQueryParameter("AutoRenew", "false");
        request.putQueryParameter("SubscriptionConfigs.1.Seats", "1");
        request.putQueryParameter("SubscriptionConfigs.1.Configs.1.Code", "plan_type");
        request.putQueryParameter("SubscriptionConfigs.1.Configs.1.Value", "standard");

        CommonResponse response = client.getCommonResponse(request);
        System.out.println(response.getData());
    }
}
```

<a id="返回示例"></a>

<a id="tpbf48b06c35"></a>

## 返回示例

<a id="code-block"></a>

```json
{
  "RequestId": "request-id-example",
  "Success": true,
  "Code": "Success",
  "Message": "Successful!",
  "Data": {
    "OrderId": 1234567890123456,
    "InstanceId": ["subs-example0000000001"],
    "HostId": "cn"
  }
}
```

<a id="错误码"></a>

<a id="tp21ac144641"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见 [Token Plan API 错误码](../token-plan-api-error-codes.md)。

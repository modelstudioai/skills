---
source_url: https://help.aliyun.com/zh/model-studio/batch-assign-seats
---

# 批量分配席位

批量分配席位至成员层

<a id="前提条件"></a>

<a id="tp6382e87e35"></a>

## 前提条件

已获取阿里云账号或 RAM 用户的 AccessKey，并已为其授予调用本接口所需的 RAM 权限。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。

<a id="接口"></a>

<a id="tpcfee812749"></a>

## 接口

POST`/tokenplan/subscription/seat-assignments`

本接口是阿里云 OpenAPI，采用 AccessKey 签名（签名算法 `ACS3-HMAC-SHA256`），不支持 `Authorization: Bearer {API_KEY}` 方式。请求需携带公共请求头 `x-acs-action: BatchAssignSeats`、`x-acs-version: 2026-02-10`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 以及 `Authorization`。

推荐使用阿里云 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/api/ModelStudio/2026-02-10/BatchAssignSeats) 发起调用，可免去自行计算签名。详细说明见[认证](../token-plan-api-authentication.md)。

<a id="请求参数"></a>

<a id="tp38dd14e63f"></a>

## 请求参数

所有参数均通过 Query String 传递。数组类型参数（AccountIds）使用 Flat 格式：以 `参数名.序号` 逐个传递，序号从 1 开始，例如 `AccountIds.1=acc_123456789`、`AccountIds.2=<第二个取值>`。

`SeatType`string必填

席位类型  
standard - 标准席位  
pro - 高级席位  
max - 尊享席位

`AccountIds`Array可选

目标成员 id 列表

`Locale`string可选

多语言信息 zh-CN/en-US

<a id="返回参数"></a>

<a id="tpe7b8a7707d"></a>

## 返回参数

`Success`boolean

是否成功

`Code`string

响应状态码。

`Message`string

响应信息。

<a id="请求示例"></a>

<a id="tpfaeb6105bf"></a>

## 请求示例

本接口使用阿里云 OpenAPI 签名，下例中 `${SIGNATURE}` 需按 `ACS3-HMAC-SHA256` 算法计算得出，`x-acs-date`、`x-acs-signature-nonce` 需替换为实际值；SDK 会自动处理公共请求头和签名。

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/subscription/seat-assignments?SeatType=standard&AccountIds.1=acc_123456789&Locale=zh-CN" \
    --header "x-acs-action: BatchAssignSeats" \
    --header "x-acs-version: 2026-02-10" \
    --header "x-acs-date: 2026-01-01T12:00:00Z" \
    --header "x-acs-content-sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" \
    --header "x-acs-signature-nonce: ${SIGNATURE_NONCE}" \
    --header "Authorization: ACS3-HMAC-SHA256 Credential=${ALIBABA_CLOUD_ACCESS_KEY_ID},SignedHeaders=host;x-acs-action;x-acs-content-sha256;x-acs-date;x-acs-signature-nonce;x-acs-version,Signature=${SIGNATURE}"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os

from alibabacloud_modelstudio20260210.client import Client
from alibabacloud_modelstudio20260210 import models
from alibabacloud_tea_openapi import models as open_api_models

config = open_api_models.Config(
    access_key_id=os.environ["ALIBABA_CLOUD_ACCESS_KEY_ID"],
    access_key_secret=os.environ["ALIBABA_CLOUD_ACCESS_KEY_SECRET"],
    endpoint="modelstudio.cn-beijing.aliyuncs.com",
)
client = Client(config)

request = models.BatchAssignSeatsRequest(
    seat_type="standard",
    account_ids=["acc_123456789"],
    locale="zh-CN",
)
response = client.batch_assign_seats(request)
print(response.body)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import java.util.Arrays;

import com.aliyun.auth.credentials.Credential;
import com.aliyun.auth.credentials.provider.StaticCredentialProvider;
import com.aliyun.sdk.service.modelstudio20260210.AsyncClient;
import com.aliyun.sdk.service.modelstudio20260210.DefaultAsyncClientBuilder;
import com.aliyun.sdk.service.modelstudio20260210.models.BatchAssignSeatsRequest;
import com.aliyun.sdk.service.modelstudio20260210.models.BatchAssignSeatsResponse;

public class BatchAssignSeats {
    public static void main(String[] args) throws Exception {
        StaticCredentialProvider provider = StaticCredentialProvider.create(Credential.builder()
            .accessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
            .accessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"))
            .build());
        AsyncClient client = new DefaultAsyncClientBuilder()
            .credentialsProvider(provider)
            .region("cn-beijing")
            .build();

        BatchAssignSeatsRequest request = BatchAssignSeatsRequest.builder()
            .seatType("standard")
            .accountIds(Arrays.asList("acc_123456789"))
            .locale("zh-CN")
            .build();
        BatchAssignSeatsResponse response = client.batchAssignSeats(request).get();
        System.out.println(response.getBody());
        client.close();
    }
}
```

Python 示例依赖 `alibabacloud_modelstudio20260210`，Java 示例依赖 `com.aliyun:alibabacloud-modelstudio20260210`。

<a id="返回示例"></a>

<a id="tp13609e866a"></a>

## 返回示例

<a id="code-block"></a>

```json
{
  "Success": true
}
```

<a id="错误码"></a>

<a id="tp3b18ee207e"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见[Token Plan API 错误码](../token-plan-api-error-codes.md)。

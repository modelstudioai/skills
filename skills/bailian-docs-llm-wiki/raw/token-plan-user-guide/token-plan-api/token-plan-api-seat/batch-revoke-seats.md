---
source_url: https://help.aliyun.com/zh/model-studio/batch-revoke-seats
---

# 批量回收席位

批量回收成员层席位

<a id="前提条件"></a>

<a id="tpb2b333a88a"></a>

## 前提条件

已获取阿里云账号或 RAM 用户的 AccessKey，并已为其授予调用本接口所需的 RAM 权限。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。

<a id="接口"></a>

<a id="tpbc9a7695b8"></a>

## 接口

POST`/tokenplan/subscription/seat-revocations`

本接口是阿里云 OpenAPI，采用 AccessKey 签名（签名算法 `ACS3-HMAC-SHA256`），不支持 `Authorization: Bearer {API_KEY}` 方式。请求需携带公共请求头 `x-acs-action: BatchRevokeSeats`、`x-acs-version: 2026-02-10`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 以及 `Authorization`。

推荐使用阿里云 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/api/ModelStudio/2026-02-10/BatchRevokeSeats) 发起调用，可免去自行计算签名。详细说明见[认证](../token-plan-api-authentication.md)。

<a id="请求参数"></a>

<a id="tpa05bf997c0"></a>

## 请求参数

所有参数均通过 Query String 传递。数组类型参数 Items 的取值是一个 JSON 字符串，例如 `Items=[{"AccountId": "acc_123456789"}]`，实际发起请求时需对该取值做 URL 编码。

`Items`Array\[Object\]可选

回收项列表，不可为空

`Items[].AccountId`string可选

当前绑定的成员 ID

`Locale`string可选

多语言信息 zh-CN/en-US

<a id="返回参数"></a>

<a id="tp47f344869b"></a>

## 返回参数

`Success`boolean

是否成功

`Code`string

错误码（成功时为空）

`Message`string

错误信息（成功时为空）

<a id="请求示例"></a>

<a id="tpf399c50eb7"></a>

## 请求示例

本接口使用阿里云 OpenAPI 签名，下例中 `${SIGNATURE}` 需按 `ACS3-HMAC-SHA256` 算法计算得出，`x-acs-date`、`x-acs-signature-nonce` 需替换为实际值。

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/subscription/seat-revocations?Items=%5B%7B%22AccountId%22%3A%22acc_123456789%22%7D%5D&Locale=zh-CN" \
    --header "x-acs-action: BatchRevokeSeats" \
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

request = models.BatchRevokeSeatsRequest(
    items=[models.BatchRevokeSeatsRequestItems(account_id="acc_123456789")],
    locale="zh-CN",
)
response = client.batch_revoke_seats(request)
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
import com.aliyun.sdk.service.modelstudio20260210.models.BatchRevokeSeatsRequest;
import com.aliyun.sdk.service.modelstudio20260210.models.BatchRevokeSeatsResponse;
import com.aliyun.sdk.service.modelstudio20260210.models.BatchRevokeSeatsRequest.Items;

public class BatchRevokeSeats {
    public static void main(String[] args) throws Exception {
        StaticCredentialProvider provider = StaticCredentialProvider.create(Credential.builder()
            .accessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
            .accessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"))
            .build());
        AsyncClient client = new DefaultAsyncClientBuilder()
            .credentialsProvider(provider)
            .region("cn-beijing")
            .build();

        BatchRevokeSeatsRequest request = BatchRevokeSeatsRequest.builder()
            .items(Arrays.asList(BatchRevokeSeatsRequest.Items.builder().accountId("acc_123456789").build()))
            .locale("zh-CN")
            .build();
        BatchRevokeSeatsResponse response = client.batchRevokeSeats(request).get();
        System.out.println(response.getBody());
        client.close();
    }
}
```

<a id="返回示例"></a>

<a id="tp9e18149c2a"></a>

## 返回示例

<a id="code-block"></a>

```json
{
  "Success": true
}
```

<a id="错误码"></a>

<a id="tp8da3c12901"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见[Token Plan API 错误码](../token-plan-api-error-codes.md)。

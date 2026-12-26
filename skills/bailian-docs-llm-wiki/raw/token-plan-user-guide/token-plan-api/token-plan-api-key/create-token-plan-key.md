---
source_url: https://help.aliyun.com/zh/model-studio/create-token-plan-key
---

# 创建 API Key

创建 UAC API Key

<a id="前提条件"></a>

<a id="tp641fff3c06"></a>

## 前提条件

已获取阿里云账号或 RAM 用户的 AccessKey，并已为其授予调用本接口所需的 RAM 权限。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。

<a id="接口"></a>

<a id="tpda2c918e9e"></a>

## 接口

POST`/tokenplan/api-keys`

本接口是阿里云 OpenAPI，采用 AccessKey 签名（签名算法 `ACS3-HMAC-SHA256`），不支持 `Authorization: Bearer {API_KEY}` 方式。请求需携带公共请求头 `x-acs-action: CreateTokenPlanKey`、`x-acs-version: 2026-02-10`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 以及 `Authorization`。

推荐使用阿里云 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/api/ModelStudio/2026-02-10/CreateTokenPlanKey) 发起调用，可免去自行计算签名。详细说明见[认证](../token-plan-api-authentication.md)。

<a id="请求参数"></a>

<a id="tp3a89dd91f3"></a>

## 请求参数

所有参数均通过 Query String 传递。

`AccountId`string必填

当前工作空间内的账号 ID。

`Name`string可选

API Key 名称，最长 128 个字符。省略或留空时使用默认名称 `默认API KEY`。

`Description`string可选

Key 描述

<a id="返回参数"></a>

<a id="tpbca07af3f9"></a>

## 返回参数

`Success`boolean

是否成功

`Code`string

错误码（成功时为空）

`Message`string

错误信息（成功时为空）

`Data`object

业务数据

`ApiKeyId`string

API Key ID（系统生成）

`SourceId`string

BaiLian 返回的 source\_id

`PlainApiKey`string

BaiLian 返回的明文 API Key（只在创建时返回一次）

`MaskedApiKey`string

BaiLian 返回的 masked\_api\_key（如 sk\_\*\*\*cdef）

`Description`string

Key 描述

`CreatedAt`string

Key 创建时间

`KeyType`string

Key 类型。`MAIN` 为主 API Key，`DERIVED` 为副 API Key。

`ParentApiKeyId`string

副 API Key 对应的主 API Key ID。主 API Key 为空。

`Name`string

API Key 名称。

<a id="请求示例"></a>

<a id="tpf4db855648"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/api-keys?AccountId=acc_123456789&Name=APIKEY名称&Description=APIKEY描述" \
    --header "x-acs-action: CreateTokenPlanKey" \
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

request = models.CreateTokenPlanKeyRequest(
    account_id="acc_123456789",
    description="APIKEY描述",
)
response = client.create_token_plan_key(request)
print(response.body)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.aliyun.auth.credentials.Credential;
import com.aliyun.auth.credentials.provider.StaticCredentialProvider;
import com.aliyun.sdk.service.modelstudio20260210.AsyncClient;
import com.aliyun.sdk.service.modelstudio20260210.DefaultAsyncClientBuilder;
import com.aliyun.sdk.service.modelstudio20260210.models.CreateTokenPlanKeyRequest;
import com.aliyun.sdk.service.modelstudio20260210.models.CreateTokenPlanKeyResponse;

public class CreateTokenPlanKey {
    public static void main(String[] args) throws Exception {
        StaticCredentialProvider provider = StaticCredentialProvider.create(Credential.builder()
            .accessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
            .accessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"))
            .build());
        AsyncClient client = new DefaultAsyncClientBuilder()
            .credentialsProvider(provider)
            .region("cn-beijing")
            .build();

        CreateTokenPlanKeyRequest request = CreateTokenPlanKeyRequest.builder()
            .accountId("acc_123456789")
            .description("APIKEY描述")
            .build();
        CreateTokenPlanKeyResponse response = client.createTokenPlanKey(request).get();
        System.out.println(response.getBody());
        client.close();
    }
}
```

<a id="返回示例"></a>

<a id="tp0e80d0b394"></a>

## 返回示例

<a id="code-block"></a>

```json
{
  "Success": true,
  "Data": {
    "ApiKeyId": "ak-123456",
    "SourceId": "123",
    "PlainApiKey": "sk-ws.abc123456",
    "MaskedApiKey": "sk_***6",
    "Description": "APIKEY描述",
    "CreatedAt": "2025-07-18T03:19:17Z",
    "KeyType": "DERIVED",
    "ParentApiKeyId": "ak-000000",
    "Name": "APIKEY名称"
  }
}
```

<a id="错误码"></a>

<a id="tp7b8b488425"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见[Token Plan API 错误码](../token-plan-api-error-codes.md)。

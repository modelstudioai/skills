---
source_url: https://help.aliyun.com/zh/model-studio/add-organization-member
---

# 添加成员

创建账号并直接添加成员

<a id="前提条件"></a>

<a id="tp801488f71e"></a>

## 前提条件

已获取阿里云账号或 RAM 用户的 AccessKey，并已为其授予调用本接口所需的 RAM 权限。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。

<a id="接口"></a>

<a id="tp7e353d22d5"></a>

## 接口

POST`/tokenplan/organization/member-additions`

本接口是阿里云 OpenAPI，采用 AccessKey 签名（签名算法 `ACS3-HMAC-SHA256`），不支持 `Authorization: Bearer {API_KEY}` 方式。请求需携带公共请求头 `x-acs-action: AddOrganizationMember`、`x-acs-version: 2026-02-10`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 以及 `Authorization`。

推荐使用阿里云 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/api/ModelStudio/2026-02-10/AddOrganizationMember) 发起调用，可免去自行计算签名。详细说明见[认证](../token-plan-api-authentication.md)。

<a id="请求参数"></a>

<a id="tp63fef110fd"></a>

## 请求参数

所有参数均通过 Query String 传递。

`AccountName`string必填

显示名称，若非空则同步更新账号的 name 字段

`OrgRoleCode`string必填

组织角色编码，只允许 ORG\_ADMIN 或 ORG\_MEMBER，默认 ORG\_MEMBER

`SpecType`string可选

席位规格  
standard - 标准席位  
pro - 高级席位  
max - 尊享席位

<a id="返回参数"></a>

<a id="tpf3429f8b35"></a>

## 返回参数

`Success`boolean

是否成功

`Code`string

响应状态码。

`Message`string

响应信息。

`Data`object

业务数据

`AccountId`string

账号 ID

`SeatAssigned`boolean

席位分配是否成功

`HttpStatusCode`integer

HTTP 状态码

`RequestId`string

请求唯一标识

<a id="请求示例"></a>

<a id="tp372f4f2d13"></a>

## 请求示例

本接口使用阿里云 OpenAPI 签名，下例中 `${SIGNATURE}` 需按 `ACS3-HMAC-SHA256` 算法计算得出，`x-acs-date`、`x-acs-signature-nonce` 需替换为实际值。示例 URL 中的中文取值为便于阅读未做编码；实际计算签名时，规范化请求（CanonicalRequest）的 Query String 需按 RFC 3986 对键和取值做百分号编码，否则会返回 `SignatureDoesNotMatch`。使用阿里云 SDK 时会自动处理。

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/organization/member-additions?AccountName=账号名称&OrgRoleCode=ORG_MEMBER&SpecType=standard" \
    --header "x-acs-action: AddOrganizationMember" \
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

request = models.AddOrganizationMemberRequest(
    account_name="账号名称",
    org_role_code="ORG_MEMBER",
    spec_type="standard",
)
response = client.add_organization_member(request)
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
import com.aliyun.sdk.service.modelstudio20260210.models.AddOrganizationMemberRequest;
import com.aliyun.sdk.service.modelstudio20260210.models.AddOrganizationMemberResponse;

public class AddOrganizationMember {
    public static void main(String[] args) throws Exception {
        StaticCredentialProvider provider = StaticCredentialProvider.create(Credential.builder()
            .accessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
            .accessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"))
            .build());
        AsyncClient client = new DefaultAsyncClientBuilder()
            .credentialsProvider(provider)
            .region("cn-beijing")
            .build();

        AddOrganizationMemberRequest request = AddOrganizationMemberRequest.builder()
            .accountName("账号名称")
            .orgRoleCode("ORG_MEMBER")
            .specType("standard")
            .build();
        AddOrganizationMemberResponse response = client.addOrganizationMember(request).get();
        System.out.println(response.getBody());
        client.close();
    }
}
```

<a id="返回示例"></a>

<a id="tp70e3e38f8f"></a>

## 返回示例

<a id="code-block"></a>

```json
{
  "Success": true,
  "Data": {
    "AccountId": "acc_123456789",
    "SeatAssigned": true
  }
}
```

<a id="错误码"></a>

<a id="tp57697600fa"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见[Token Plan API 错误码](../token-plan-api-error-codes.md)。

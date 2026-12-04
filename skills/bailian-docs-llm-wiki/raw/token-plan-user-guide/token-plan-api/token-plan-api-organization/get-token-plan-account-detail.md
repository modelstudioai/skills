---
source_url: https://help.aliyun.com/zh/model-studio/get-token-plan-account-detail
---

# 获取账号详情

获取TokenPlan账号详情及组织信息

<a id="前提条件"></a>

<a id="tpd8c7ec13af"></a>

## 前提条件

已获取阿里云账号或 RAM 用户的 AccessKey，并已为其授予调用本接口所需的 RAM 权限。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。

<a id="接口"></a>

<a id="tpfecdfb73cd"></a>

## 接口

GET`/tokenplan/account`

本接口是阿里云 OpenAPI，采用 AccessKey 签名（签名算法 `ACS3-HMAC-SHA256`），不支持 `Authorization: Bearer {API_KEY}` 方式。请求需携带公共请求头 `x-acs-action: GetTokenPlanAccountDetail`、`x-acs-version: 2026-02-10`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 以及 `Authorization`。

推荐使用阿里云 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/api/ModelStudio/2026-02-10/GetTokenPlanAccountDetail) 发起调用，可免去自行计算签名。详细说明见[认证](../token-plan-api-authentication.md)。

<a id="请求参数"></a>

<a id="tp18869f904b"></a>

## 请求参数

该接口无请求参数。

<a id="返回参数"></a>

<a id="tp76888e64bf"></a>

## 返回参数

`Success`boolean

调用接口是否成功：true 成功，false 失败。

`Code`string

响应状态码。

`Message`string

响应信息。

`Data`object

业务数据。

`AccountId`string

账号 ID。

`AccountType`string

账号类型：`ALIYUN`、`SSO`、`SA`。

`IsDeleted`boolean

账号全局状态：0=正常，1=已冻结。

`Name`string

账号显示名称。

`AliyunUid`string

阿里云 UID（ALIYUN 类型账号）。

`Email`string

邮箱（SSO 类型账号）。

`CreatedAt`string

创建时间。

`OrgMemberships`Array\[Object\]

组织成员关系列表（树形结构，组织 → 工作空间）。

`OrgId`string

组织 ID。

`MemberStatus`string

组织成员状态：`ACTIVE`、`INITIAL`、`FROZEN`。

`RoleId`string

组织角色 ID。

`RoleCode`string

组织角色编码：`ORG_OWNER`、`ORG_ADMIN`、`ORG_MEMBER`。

`Workspaces`Array\[Object\]

该组织下账号已加入的工作空间列表。

`WorkspaceId`string

工作空间 ID。

`MemberStatus`string

成员状态：`ACTIVE`、`FROZEN`。

`RoleId`string

工作空间角色 ID。

`RoleCode`string

工作空间角色编码：`WS_ADMIN`、`WS_MEMBER`。

`HttpStatusCode`integer

HTTP 状态码。

`RequestId`string

请求唯一标识。

<a id="请求示例"></a>

<a id="tp042836b244"></a>

## 请求示例

本接口使用阿里云 OpenAPI 签名，下例中 `${SIGNATURE}` 需按 `ACS3-HMAC-SHA256` 算法计算得出，`x-acs-date`、`x-acs-signature-nonce` 需替换为实际值。

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/account" \
    --header "x-acs-action: GetTokenPlanAccountDetail" \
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

request = models.GetTokenPlanAccountDetailRequest()
response = client.get_token_plan_account_detail(request)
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
import com.aliyun.sdk.service.modelstudio20260210.models.GetTokenPlanAccountDetailRequest;
import com.aliyun.sdk.service.modelstudio20260210.models.GetTokenPlanAccountDetailResponse;

public class GetTokenPlanAccountDetail {
    public static void main(String[] args) throws Exception {
        StaticCredentialProvider provider = StaticCredentialProvider.create(Credential.builder()
            .accessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
            .accessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"))
            .build());
        AsyncClient client = new DefaultAsyncClientBuilder()
            .credentialsProvider(provider)
            .region("cn-beijing")
            .build();

        GetTokenPlanAccountDetailRequest request = GetTokenPlanAccountDetailRequest.builder().build();
        GetTokenPlanAccountDetailResponse response = client.getTokenPlanAccountDetail(request).get();
        System.out.println(response.getBody());
        client.close();
    }
}
```

<a id="返回示例"></a>

<a id="tpc58f9bfcab"></a>

## 返回示例

<a id="code-block"></a>

```json
{
  "Success": true,
  "Data": {
    "AccountId": "acc_123456789",
    "AccountType": "ALIYUN",
    "IsDeleted": true,
    "Name": "test_name",
    "AliyunUid": "1122334455",
    "Email": "test@email.com",
    "CreatedAt": "Thu May 28 14:33:52 CST 2026",
    "OrgMemberships": [
      {
        "OrgId": "org_123456789",
        "MemberStatus": "ENABLE",
        "RoleId": "SYSTEM_ROLE_ORG_OWNER",
        "RoleCode": "ORG_MEMBER",
        "Workspaces": [
          {
            "WorkspaceId": "ws_123456789",
            "MemberStatus": "ACTIVE",
            "RoleId": "SYSTEM_ROLE_WS_ADMIN",
            "RoleCode": "WS_ADMIN"
          }
        ]
      }
    ]
  }
}
```

<a id="错误码"></a>

<a id="tp23a3979af5"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见[Token Plan API 错误码](../token-plan-api-error-codes.md)。

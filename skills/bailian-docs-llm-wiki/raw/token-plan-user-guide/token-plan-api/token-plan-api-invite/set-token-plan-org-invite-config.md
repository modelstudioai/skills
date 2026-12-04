---
source_url: https://help.aliyun.com/zh/model-studio/set-token-plan-org-invite-config
---

# 设置邀请配置

设置TokenPlan成员邀请配置

<a id="前提条件"></a>

<a id="tp61b1ad8128"></a>

## 前提条件

已获取阿里云账号或 RAM 用户的 AccessKey，并已为其授予调用本接口所需的 RAM 权限。建议将 AccessKey 配置为环境变量 `ALIBABA_CLOUD_ACCESS_KEY_ID` 和 `ALIBABA_CLOUD_ACCESS_KEY_SECRET`，避免明文写入代码。

<a id="接口"></a>

<a id="tpc7d18900aa"></a>

## 接口

POST`/tokenplan/invite/config/set`

本接口是阿里云 OpenAPI，采用 AccessKey 签名（签名算法 `ACS3-HMAC-SHA256`），不支持 `Authorization: Bearer {API_KEY}` 方式。请求需携带公共请求头 `x-acs-action: SetTokenPlanOrgInviteConfig`、`x-acs-version: 2026-02-10`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 以及 `Authorization`。

推荐使用阿里云 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/api/ModelStudio/2026-02-10/SetTokenPlanOrgInviteConfig) 发起调用，可免去自行计算签名。详细说明见[认证](../token-plan-api-authentication.md)。

<a id="请求参数"></a>

<a id="tpedf733b75a"></a>

## 请求参数

所有参数均通过 Query String 传递。

`DefaultRoleId`string必填

默认分配的组织角色 ID  
SYSTEM\_ROLE\_ORG\_ADMIN  
SYSTEM\_ROLE\_ORG\_MEMBER

`SeatAssignStrategy`string必填

默认的席位分配策略  
HIGH\_TO\_LOW  
LOW\_TO\_HIGH  
NONE

<a id="返回参数"></a>

<a id="tp4d66ac44c2"></a>

## 返回参数

`Success`boolean

调用接口是否成功：  
true：成功  
false：失败

`Code`string

响应状态码。

`Message`string

响应信息。

<a id="请求示例"></a>

<a id="tp14a3b6174f"></a>

## 请求示例

本接口使用阿里云 OpenAPI 签名，下例中 `${SIGNATURE}` 需按 `ACS3-HMAC-SHA256` 算法计算得出，`x-acs-date`、`x-acs-signature-nonce` 需替换为实际值。

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "https://modelstudio.cn-beijing.aliyuncs.com/tokenplan/invite/config/set?DefaultRoleId=ORG_MEMBER&SeatAssignStrategy=NONE" \
    --header "x-acs-action: SetTokenPlanOrgInviteConfig" \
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

request = models.SetTokenPlanOrgInviteConfigRequest(
    default_role_id="ORG_MEMBER",
    seat_assign_strategy="NONE",
)
response = client.set_token_plan_org_invite_config(request)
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
import com.aliyun.sdk.service.modelstudio20260210.models.SetTokenPlanOrgInviteConfigRequest;
import com.aliyun.sdk.service.modelstudio20260210.models.SetTokenPlanOrgInviteConfigResponse;

public class SetTokenPlanOrgInviteConfig {
    public static void main(String[] args) throws Exception {
        StaticCredentialProvider provider = StaticCredentialProvider.create(Credential.builder()
            .accessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
            .accessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"))
            .build());
        AsyncClient client = new DefaultAsyncClientBuilder()
            .credentialsProvider(provider)
            .region("cn-beijing")
            .build();

        SetTokenPlanOrgInviteConfigRequest request = SetTokenPlanOrgInviteConfigRequest.builder()
            .defaultRoleId("ORG_MEMBER")
            .seatAssignStrategy("NONE")
            .build();
        SetTokenPlanOrgInviteConfigResponse response = client.setTokenPlanOrgInviteConfig(request).get();
        System.out.println(response.getBody());
        client.close();
    }
}
```

<a id="返回示例"></a>

<a id="tpe191e33b97"></a>

## 返回示例

<a id="code-block"></a>

```json
{
  "Success": true
}
```

<a id="错误码"></a>

<a id="tp7bd8555033"></a>

## 错误码

如果调用失败，会返回错误信息。更多错误码及解决方法，请参见[Token Plan API 错误码](../token-plan-api-error-codes.md)。

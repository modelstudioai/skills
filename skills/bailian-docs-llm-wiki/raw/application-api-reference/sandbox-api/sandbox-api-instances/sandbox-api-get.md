---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-get
---

# 获取实例

获取指定实例的详细信息，包含资源规格、数据面访问信息、网络与生命周期配置。兼容 E2B 获取实例协议，对应 SDK 的 get\_info()。

<a id="前提"></a>

<a id="h-sbxapi-get-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-get-endpoint"></a>

## 接口

GET`/sandboxes/{sandboxID}`

获取指定实例的详细信息。兼容 E2B 获取实例协议，对应 SDK 的 `get_info()`。实例不存在时返回 404，错误文案为“沙箱实例不存在”。无网络或生命周期配置时，对应字段省略或返回空对象。

<a id="路径参数"></a>

<a id="h-sbxapi-get-path"></a>

## 路径参数

`sandboxID`string必填

实例唯一 ID

<a id="响应字段"></a>

<a id="h-sbxapi-get-dto"></a>

## 响应字段

`sandboxID`string

实例唯一 ID

`bailianSandboxId`string

阿里云百炼扩展标识；开发者通常无需使用

`templateID`string

模版 ID

`state`string

实例状态，例如 `running`

`cpuCount`integer

vCPU 核数

`memoryMB`integer

内存大小，单位 MB

`envdVersion`string

envd 版本

`domain`string

数据面访问域名

`envdAccessToken`string

envd 访问 token

`trafficAccessToken`string

流量访问 token

`envdUrl`string

envd 访问地址

`allowInternetAccess`boolean

是否允许实例访问公网

`network`object

实例级网络配置。

`network.allowPublicTraffic`boolean

是否允许公网流量

`network.allowOut`array<string>

出口白名单

`network.denyOut`array<string>

出口黑名单

无网络配置时省略或返回空对象

`lifecycle`object

生命周期配置。

`lifecycle.onTimeout`string

到期行为，例如 `pause`

`lifecycle.autoResume`boolean

暂停后连接是否自动恢复

无生命周期配置时省略或返回空对象

<a id="请求示例"></a>

<a id="h-sbxapi-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/sandboxes/sbx-xxx" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
SandboxInfo sandbox = client.sandboxes().get("sbx-xxx");
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
sandbox = client.sandboxes.get("sbx-xxx")
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-get-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "sandboxID": "sbx-xxx",
  "bailianSandboxId": "your-bailian-sandbox-id",
  "templateID": "your-template-id",
  "state": "running",
  "cpuCount": 1,
  "memoryMB": 2048,
  "envdVersion": "your-envd-version",
  "domain": "your-sandbox-domain",
  "envdAccessToken": "your-envd-access-token",
  "trafficAccessToken": "your-traffic-access-token",
  "envdUrl": "your-envd-url",
  "allowInternetAccess": true,
  "network": {
    "allowPublicTraffic": true,
    "allowOut": ["example.com"],
    "denyOut": ["10.0.0.0/8"]
  },
  "lifecycle": {
    "onTimeout": "pause",
    "autoResume": true
  }
}
```

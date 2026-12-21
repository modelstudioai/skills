---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-create
---

# 创建实例

基于已构建完成的模版创建一个沙箱实例。创建成功后返回实例的 sandboxID，用于后续访问与管理。兼容 E2B 创建实例协议。模版尚未构建完成时返回 409。

<a id="前提"></a>

<a id="h-sbxapi-create-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-create-endpoint"></a>

## 接口

POST`/sandboxes`

基于已构建完成的模版创建一个沙箱实例。兼容 E2B 创建实例协议。模版尚未构建完成时返回 409。

<a id="请求体"></a>

<a id="h-sbxapi-create-req"></a>

## 请求体

`templateID`string必填

已创建且构建完成的模版 ID

`timeout`integer可选

实例生命周期时间，单位秒，取值范围 \[300,604800\]

仅 `imageType` 为 `BASE` 时生效。

`allow_internet_access`boolean可选

是否允许实例访问公网

`metadata`object可选

自定义元数据，键和值均为字符串

`envVars`object可选

实例级环境变量，键和值均为字符串

`autoPause`boolean可选

`timeout` 到期后是否暂停实例

`autoResume`boolean可选

是否在连接时自动恢复；兼容对象形式 `{"enabled": true}`

`lifecycle`object可选

生命周期配置。

`lifecycle.on_timeout`string可选

到期行为，`pause` 表示到期暂停；也可传对象形式携带 `action`

`lifecycle.auto_resume`boolean可选

暂停后连接是否自动恢复

`network`object可选

实例级网络配置。

`network.allowPublicTraffic`boolean可选

是否允许公网流量

`network.allowOut`array<string>可选

出口白名单

`network.denyOut`array<string>可选

出口黑名单

`network.maskRequestHost`string可选

可选的请求 Host 覆盖

`network.rules`object可选

扩展网络规则

同时兼容 E2B 的 snake\_case 写法：`allow_public_traffic`、`allow_out`、`deny_out`、`mask_request_host`；建议使用上面的主字段，不要同时传两套冲突值

<a id="响应字段"></a>

<a id="h-sbxapi-create-dto"></a>

## 响应字段

`clientID`string

客户端标识

`sandboxID`string

实例唯一 ID，用于后续生命周期与数据面调用

`bailianSandboxId`string

阿里云百炼扩展标识；开发者通常无需使用

`templateID`string

模版 ID

`alias`string

模版别名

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

`state`string

实例状态，例如 `running`

<a id="请求示例"></a>

<a id="h-sbxapi-create-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/sandboxes" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "templateID": "your-template-id",
    "timeout": 3600,
    "allow_internet_access": true,
    "metadata": {"team": "data"},
    "envVars": {"STAGE": "dev"},
    "autoPause": true,
    "lifecycle": {"on_timeout": "pause", "auto_resume": true}
  }'
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
SandboxHandle sandbox = client.sandboxes().create(
        SandboxCreateRequest.builder()
                .templateId("your-template-id")
                .timeout(Duration.ofMinutes(15))
                .build());
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
sandbox = client.sandboxes.create(
    SandboxCreateRequest(templateID="your-template-id", timeout=900)
)
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-create-resp"></a>

## 响应示例

创建成功返回 201。

<a id="code-block"></a>

```json
{
  "clientID": "your-client-id",
  "sandboxID": "sbx-xxx",
  "bailianSandboxId": "your-bailian-sandbox-id",
  "templateID": "your-template-id",
  "alias": "your-template-alias",
  "envdVersion": "your-envd-version",
  "domain": "your-sandbox-domain",
  "envdAccessToken": "your-envd-access-token",
  "trafficAccessToken": "your-traffic-access-token",
  "envdUrl": "your-envd-url",
  "state": "running"
}
```

---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-resume
---

# 恢复实例

恢复已暂停的实例，从暂停时的文件系统与内存状态继续运行。兼容 E2B 恢复实例协议。

<a id="前提"></a>

<a id="h-sbxapi-resume-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-resume-endpoint"></a>

## 接口

POST`/sandboxes/{sandboxID}/resume`

恢复已暂停的实例，从暂停时的文件系统与内存状态继续运行。兼容 E2B 恢复实例协议。

<a id="路径参数"></a>

<a id="h-sbxapi-resume-path"></a>

## 路径参数

`sandboxID`string必填

实例唯一 ID

<a id="请求体"></a>

<a id="h-sbxapi-resume-req"></a>

## 请求体

请求体可选。

`timeout`integer可选

恢复后实例的超时时间，单位秒，取值范围 \[300,604800\]

<a id="响应字段"></a>

<a id="h-sbxapi-resume-dto"></a>

## 响应字段

`sandboxID`string

实例唯一 ID

`templateID`string

模版 ID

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

<a id="h-sbxapi-resume-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/sandboxes/sbx-xxx/resume" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"timeout": 3600}'
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
SandboxHandle sandbox = client.sandboxes().resume("sbx-xxx");
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
sandbox = client.sandboxes.resume("sbx-xxx")
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-resume-resp"></a>

## 响应示例

恢复成功返回 200 与完整连接信息。

<a id="code-block"></a>

```json
{
  "sandboxID": "sbx-xxx",
  "templateID": "your-template-id",
  "envdVersion": "your-envd-version",
  "domain": "your-sandbox-domain",
  "envdAccessToken": "your-envd-access-token",
  "trafficAccessToken": "your-traffic-access-token",
  "envdUrl": "your-envd-url",
  "state": "running"
}
```

---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-pause
---

# 暂停实例

暂停指定实例，保留文件系统与内存状态。再次连接实例时自动恢复。兼容 E2B 暂停实例协议，对应 SDK 的 pause()。

<a id="前提"></a>

<a id="h-sbxapi-pause-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-pause-endpoint"></a>

## 接口

POST`/sandboxes/{sandboxID}/pause`

暂停指定实例，保留文件系统与内存状态。再次连接实例时自动恢复。兼容 E2B 暂停实例协议，对应 SDK 的 `pause()`。

<a id="路径参数"></a>

<a id="h-sbxapi-pause-path"></a>

## 路径参数

`sandboxID`string必填

实例唯一 ID

<a id="响应"></a>

<a id="h-sbxapi-pause-resp"></a>

## 响应

暂停成功返回 204，无响应体。

<a id="请求示例"></a>

<a id="h-sbxapi-pause-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$BASE_URL/sandboxes/sbx-xxx/pause" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
client.sandboxes().pause("sbx-xxx");
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
client.sandboxes.pause("sbx-xxx")
```

客户端初始化见[SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

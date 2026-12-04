---
source_url: https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication
---

# 认证

Flow Agent API 两类接口的鉴权方式。

Flow Agent API 包含两类接口，鉴权方式不同。

<a id="应用调用接口"></a>

<a id="h-flow-api-auth-invocation"></a>

## 应用调用接口

通过 DashScope 应用网关调用，使用**阿里云百炼 API Key** 鉴权，API Key 在[控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)创建：

<a id="code-block"></a>

```text
Authorization: Bearer <your-api-key>
```

<a id="组件类接口-prompt-模板等"></a>

<a id="h-flow-api-auth-components"></a>

## 组件类接口（Prompt 模板等）

属于**阿里云 OpenAPI**，采用 AccessKey 签名（`ACS3-HMAC-SHA256`），不支持 `Authorization: Bearer` 方式。推荐使用阿里云 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/) 发起调用，可免去自行计算签名。

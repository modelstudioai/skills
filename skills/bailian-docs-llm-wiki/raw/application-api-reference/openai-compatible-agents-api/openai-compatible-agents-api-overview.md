---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-overview
---

# 概览

OpenAI 兼容 API 的 Endpoint、认证方式与 SDK 安装。

<a id="前提条件"></a>

<a id="h-oa-prereq"></a>

## 前提条件

1.  已开通阿里云百炼，并[创建 API Key](openai-compatible-agents-api-authentication.md)。
2.  已获取工作空间 ID（`ws_xxxxxxxxxxxx`）。

<a id="endpoint"></a>

<a id="h-oa-endpoint"></a>

## Endpoint

<a id="code-block"></a>

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
```

-   `workspace_id`：工作空间 ID。
-   当前地域为 `cn-beijing`。
-   将 `{workspace_id}` 替换为实际工作空间 ID。
-   请求路径拼接在 Base URL 之后，例如 `POST {Base URL}/agents`。

<a id="认证"></a>

<a id="h-oa-auth"></a>

## 认证

全部请求通过 HTTP Header 携带 API Key：

<a id="code-block-2"></a>

```text
Authorization: Bearer $DASHSCOPE_API_KEY
```

兼容客户端可以同时发送 `OpenAI-Beta: agents=v1`；该接口不依赖该 Header 选择默认值。鉴权、工作空间路由和权限配置见[认证](openai-compatible-agents-api-authentication.md)。

<a id="sdk-安装"></a>

<a id="h-oa-sdk"></a>

## SDK 安装

安装 OpenAI Python SDK：

<a id="code-block-3"></a>

```bash
pip install openai requests
```

调用示例见[快速开始](openai-compatible-agents-api-quickstart.md)。

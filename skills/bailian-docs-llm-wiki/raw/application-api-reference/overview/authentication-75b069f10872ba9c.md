---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/authentication
---

# 认证

Evolution API 使用 DashScope API Key 鉴权，并通过工作空间专属域名访问。

Evolution API 使用阿里云百炼 API Key 鉴权。每个请求通过 HTTP Header 携带 API Key。

<a id="获取-api-key"></a>

<a id="h-evo-authentication-1"></a>

## 获取 API Key

1.  登录[阿里云百炼控制台](https://bailian.console.aliyun.com/)。
2.  前往 [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 创建或查看目标业务空间的 API Key。

> **警告**
>
> 请妥善保管 API Key，不要写入代码仓库或公开渠道。

<a id="配置访问地址"></a>

<a id="h-evo-authentication-2"></a>

## 配置访问地址

<a id="code-block"></a>

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution
```

-   `workspaceId`：目标业务空间 ID。登录百炼控制台后，在右上角工作空间菜单中复制。
-   API Key 须能访问目标业务空间，且目标资源必须归属该工作空间。

<a id="发起请求"></a>

<a id="h-evo-authentication-3"></a>

## 发起请求

将 API Key 配置到环境变量：

<a id="code-block-2"></a>

```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

每个请求携带 `Authorization` Header：

<a id="code-block-3"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets?maxResults=1&skip=0" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Accept: application/json"
```

<a id="权限说明"></a>

<a id="h-evo-authentication-4"></a>

## 权限说明

-   阿里云主账号可直接调用全部接口。
-   RAM 子账号需要获得对应权限授权。
-   API Key 的权限范围由控制台配置决定。

> **说明**
>
> API Key 缺失、无效或已失效时，网关返回 `401 InvalidApiKey`；Key 与工作空间专属域名授权不匹配时，返回 `403 Endpoint.AccessDenied`。错误处理见[错误码](errors-3b1e494e17877f95.md)。

---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/api-overview
---

# 概览

Evolution API 是阿里云百炼提供的评测开放接口，用于管理评测集、评估器与评测任务。

> **说明**
>
> 调用前请先配置[认证](authentication-75b069f10872ba9c.md)；错误处理见[错误码](errors-3b1e494e17877f95.md)。

<a id="前提条件"></a>

<a id="h-evo-overview-prereq"></a>

## 前提条件

1.  已开通阿里云百炼，并[创建 API Key](authentication-75b069f10872ba9c.md)。
2.  **获取工作空间 ID**：阿里云百炼控制台右上角下拉菜单查看。

<a id="endpoint"></a>

<a id="h-evo-overview-endpoint"></a>

## Endpoint

<a id="code-block"></a>

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution
```

-   `workspaceId`：工作空间 ID。
-   `cn-beijing`：固定使用北京地域。

<a id="请求与响应"></a>

<a id="h-evo-overview-req-resp"></a>

## 请求与响应

-   请求体为 JSON，`Content-Type: application/json`。
-   成功响应包含 `requestId`、`success`、`statusCode`、`data`、`errorCode` 和 `errorMsg`；`success` 表示本次调用是否成功，`errorCode` 和 `errorMsg` 在成功时为空。
-   请求头 `Authorization` 使用 `Bearer <DashScope API Key>`，API Key 须能访问目标业务空间，且目标资源必须归属该工作空间。
-   成功与失败以 HTTP 状态码和响应错误码为准。HTTP 202 表示异步操作已受理，请继续查询任务状态。
-   列表接口支持分页：`maxResults`（1～50，默认 10）和 `skip`（0～1000，默认 0）。同一轮遍历保持 `maxResults` 不变，并根据返回条数判断是否读完。

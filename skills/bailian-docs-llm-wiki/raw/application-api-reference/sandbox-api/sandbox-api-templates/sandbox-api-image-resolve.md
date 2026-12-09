---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-image-resolve
---

# 解析官方镜像

按官方镜像目录解析唯一镜像 URL，供个人模板创建使用。

<a id="前提"></a>

<a id="h-sbxapi-image-resolve-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../sandbox-api-overview.md)。

<a id="接口"></a>

<a id="h-sbxapi-image-resolve-endpoint"></a>

## 接口

GET`/sandbox/images/{imageName}`

按当前环境的官方镜像目录解析唯一镜像 URL。响应为裸 JSON 对象，不使用 `request_id`/`data` 包装。

SDK：`TemplateCreateRequest.Builder.image(OfficialImage)` 在 `templates().create(request)` 内自动调用本接口，把目录返回的地址写入模板的 `fromImage`。显式精确 URL 使用 `.fromImage(exactImageUrl)`，此时不调用本接口。

<a id="请求头"></a>

<a id="h-sbxapi-image-resolve-headers"></a>

## 请求头

`Authorization`string必填

`Bearer <平台APIKey>`，使用对当前工作空间有权限的百炼 API Key。SDK 通过客户端 `apiKey(...)` 自动设置。

<a id="路径参数"></a>

<a id="h-sbxapi-image-resolve-path"></a>

## 路径参数

`imageName`string必填

官方镜像目录名称，使用下方目录名称列表中的名称。名称非法、镜像缺失或候选版本不唯一时返回 HTTP 400。

<a id="查询参数"></a>

<a id="h-sbxapi-image-resolve-query"></a>

## 查询参数

`imageUrl`string可选

同一名称对应多个不同 URL 时，指定目录内的精确 URL。SDK 从 `fromImage(...)` 取得该筛选值。

<a id="目录名称"></a>

<a id="h-sbxapi-image-resolve-catalog"></a>

## 目录名称

`OfficialImage`enum

-   `CODE_INTERPRETER`：目录名称 `code-interpreter-v1`，不支持 Agent 启动。
-   `BROWSER`：目录名称 `browser`，不支持 Agent 启动。
-   `ALL_IN_ONE`：目录名称 `all-in-one`，不支持 Agent 启动。
-   `DEEPSEEK_HARNESS`：目录名称 `deepseek-harness`，支持 Agent 启动。
-   `OPENCLAW`：目录名称 `openclaw`，支持 Agent 启动。

<a id="sdk-参数"></a>

<a id="h-sbxapi-image-resolve-sdk"></a>

## SDK 参数

`image`OfficialImage选择枚举创建时必填

创建模板时传入的镜像枚举。SDK 先调用本接口解析，再把返回的 `imageUrl` 写入模板的 `fromImage`。`image` 是 SDK 本地参数，不作为 `POST /v3/templates` 的请求体字段。

`fromImage`string可选

精确镜像 URL。显式设置时跳过本接口，直接提交该地址。

<a id="响应字段"></a>

<a id="h-sbxapi-image-resolve-resp"></a>

## 响应字段

`imageName`string

本次解析的官方目录名称，同时用作模板展示名。

`imageUrl`string

当前环境匹配到的唯一镜像完整 URL。SDK 将其作为后续模板创建的 `fromImage`。

<a id="请求示例"></a>

<a id="h-sbxapi-image-resolve-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X GET "$BASE_URL/sandbox/images/browser" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
TemplateInfo template = client.templates().create(
        TemplateCreateRequest.builder()
                .name("browser-template")
                .cpuCount(2)
                .memoryMB(4096)
                .image(OfficialImage.BROWSER)
                .build());
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
template = client.templates.create(
    TemplateCreateRequest(
        name="browser-template",
        cpuCount=2,
        memoryMB=4096,
        image=OfficialImage.BROWSER,
    )
)
```

客户端初始化见 [SDK](../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio`，`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-sbxapi-image-resolve-resp-eg"></a>

## 响应示例

HTTP 200 返回裸 JSON 对象：

<a id="code-block"></a>

```json
{
  "imageName": "browser",
  "imageUrl": "registry.example.com/runtime/browser:<catalog-version>"
}
```

> **说明**
>
> 镜像地址与版本来自当前环境的官方目录。名称非法、镜像缺失、精确 URL 不匹配或候选版本不唯一时返回 HTTP 400。多个版本匹配时，用查询参数 `imageUrl` 指定目录中的精确 URL。使用镜像枚举时，SDK 先查询本接口，再把目录返回的地址作为 `fromImage` 提交到 `POST /v3/templates`；只提供 `fromImage` 且未设置枚举时跳过本查询。

错误码见 [Harness Sandbox API 错误码](../sandbox-api-errors.md)。

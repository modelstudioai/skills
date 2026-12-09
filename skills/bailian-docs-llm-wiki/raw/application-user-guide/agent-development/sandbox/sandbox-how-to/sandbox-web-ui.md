---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-web-ui
---

# Harness 原生 Web UI

通过 DashScope SDK 在本机启动预览代理，打开 DeepSeek Harness 或 OpenClaw 的原生页面。

Harness 原生 Web UI 通过 SDK 在本机启动 Node.js 代理，浏览器经本机代理访问 Sandbox 数据面和 Harness 自带页面。页面会话由 Harness 自身管理，与[托管 Agent（Harness）](sandbox-managed-agent.md) 的 Session、Turn 是两条独立链路。

> **说明**
>
> 这是 SDK 本地能力，不是平台 REST API；头像元数据是本机代理透传的 OpenClaw 原生接口。`SandboxWebUi` 句柄持有本机代理和本次资源，使用完毕后调用 `close()`。

<a id="前提"></a>

## 前提

-   已完成 [SDK](../sandbox-start-using/sandbox-dashscope-sdk.md) 客户端配置。
-   运行 SDK 的机器安装支持 `--use-system-ca` 的 Node.js（如 Node.js 22 及以上），并加入 `PATH`。
-   使用支持 WebSocket 的浏览器访问预览入口。
-   如需实际对话，准备模型服务地址和 API Key。
-   如需读取 OpenClaw 头像，预览保持存活，浏览器已换取有效会话 Cookie，并持有设备 Token 或 Gateway Token。

<a id="打开原生-web-ui"></a>

<a id="h-sandbox-webui-open"></a>

## 打开原生 Web UI

`openWebUi`（Python 为 `open_web_ui`）为 DeepSeek Harness 或 OpenClaw 创建或连接普通 Sandbox，在本机启动预览代理，返回 `SandboxWebUi` 句柄。浏览器经本机代理访问 Sandbox 数据面和 Harness 原生页面。

<a id="调用方式"></a>

<a id="h-sandbox-webui-open-call"></a>

### 调用方式

<a id="fig-code-group"></a>

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxWebUi;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.OfficialImage;

SandboxWebUi preview = client.sandboxes().openWebUi(OfficialImage.DEEPSEEK_HARNESS);
try {
    System.out.println(preview.previewUrl());
} finally {
    preview.close();
}
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

preview = client.sandboxes.open_web_ui(OfficialImage.DEEPSEEK_HARNESS)
try:
    print(preview.preview_url)
finally:
    preview.close()
```

`image` 仅支持 `DEEPSEEK_HARNESS` 和 `OPENCLAW`，传入其他枚举值会抛出参数异常。单参数调用自动创建模板和实例；需要复用资源、指定镜像或配置模型时，使用双参数重载传入 `SandboxWebUi.Options`。

<a id="参数"></a>

<a id="h-sandbox-webui-open-options"></a>

### 参数

下表列出方法参数和 Java 的 `SandboxWebUi.Options` 字段。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `image` | `OfficialImage` | 是 | 方法参数，仅支持 `DEEPSEEK_HARNESS` 和 `OPENCLAW`。 |
| `options` | `SandboxWebUi.Options` | 双参数重载必填 | 不能为 null。单参数重载自动创建全部字符串为空、自动配对为 true 的 Options。 |
| `sandboxId` | `String` | 否 | 为空时新建实例；非空时复用普通 Sandbox，并沿用模型配置。 |
| `readyTemplateId` | `String` | 否 | 为空时不指定；未提供 `sandboxId` 时使用已就绪模板新建实例。同时提供两者时校验模板归属。 |
| `imageUrl` | `String` | 否 | 仅新建模板时使用。为空时按枚举解析当前官方目录；也可指定目录内的精确 URL。与 `sandboxId`、`readyTemplateId` 互斥。 |
| `modelBaseUrl` | `String` | 按需 | 完整的 HTTP(S) 模型基础地址。设置模型 ID、Key 或 OpenClaw 模型协议时必填；自动新建模板时同步保存；复用实例时不可设置。 |
| `modelId` | `String` | 否 | 有模型地址时默认 `qwen3.7-plus`。最多 128 字符，首字符为字母或数字，其余允许字母、数字及 `._:/-`。 |
| `modelApiKey` | `String` | 否 | 模型调用 Key，独立于平台 API Key。自动新建模板时同步保存；复用实例时不可设置。 |
| `openClawModelApi` | `String` | 否 | 仅 OpenClaw 新实例。配置模型时未指定协议则使用 `openai-completions`，也支持 `anthropic-messages`；显式设置时需提供模型地址。 |
| `autoPairOpenClaw` | `boolean` | 否 | 默认 `true`，自动审批当前 OpenClaw 预览的首次设备配对；设为 `false` 时在原生页面手动配对。 |

全部模型字段省略时沿用镜像设置。

<a id="资源创建与复用"></a>

<a id="h-sandbox-webui-open-resources"></a>

### 资源创建与复用

-   未设置 `sandboxId` 和 `readyTemplateId`：自动读取默认规格并解析镜像，创建个人模板和普通 Sandbox。
-   设置 `readyTemplateId`：使用已有就绪模板创建新实例，不改写模板。
-   设置 `sandboxId`：连接已有普通 Sandbox，模型字段必须为空，并沿用实例配置。

`close()` 停止本机代理并清理本次预览持有的资源：

-   本次新建的模板和实例：释放实例并删除模板。
-   复用模板新建的实例：释放本次实例，保留模板。
-   复用已有 Sandbox：保留远端实例。

<a id="限制"></a>

<a id="h-sandbox-webui-open-limits"></a>

### 限制

-   本机代理启动失败时抛出 `SandboxApiException`。
-   实例上已有托管 Agent Gateway 时会拒绝预览；普通查询和连接不受影响。
-   `openWebUi` 不接管未经本预览管理的 OpenClaw Gateway。

<a id="获取浏览器预览入口"></a>

<a id="h-sandbox-webui-url"></a>

## 获取浏览器预览入口

`previewUrl()`（Python 为 `preview_url`）从 `SandboxWebUi` 读取本机一次性入口。入口只在运行 SDK 的机器上有效，浏览器首次访问后跳转到 Harness 原生页面。

<a id="获取入口"></a>

<a id="h-sandbox-webui-url-get"></a>

### 获取入口

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxWebUi;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.OfficialImage;

SandboxWebUi preview = client.sandboxes().openWebUi(OfficialImage.DEEPSEEK_HARNESS);
try {
    java.net.URI entry = preview.previewUrl();
    System.out.println(entry);
} finally {
    preview.close();
}
```

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

preview = client.sandboxes.open_web_ui(OfficialImage.DEEPSEEK_HARNESS)
try:
    entry = preview.preview_url
    print(entry)
finally:
    preview.close()
```

`previewUrl()` 同步返回已有 URI，不发起新的平台请求。该地址不是平台 API 地址，端口和临时路径由本次预览生成，没有固定值。

<a id="返回值与访问流程"></a>

<a id="h-sandbox-webui-url-flow"></a>

### 返回值与访问流程

| 项目 | 类型或位置 | 说明 |
| --- | --- | --- |
| 返回值 | `java.net.URI` | 完整的一次性本机回环入口，形如 `http://127.0.0.1:<port>/__preview/<entry>`。 |
| `Location` | 首次访问的 303 响应头 | 兑换成功后跳转到原生页面路径，具体路径由 Harness 决定。 |
| `Set-Cookie` | 首次访问的 303 响应头 | 设置本机预览会话 Cookie，包含 `Path=/`、`HttpOnly`、`SameSite=Strict`；名称和值为临时生成值。 |
| 响应体 | 首次访问的 303 响应 | 空，没有业务 JSON。 |
| 后续请求 | 本机预览会话 | 缺少有效本机会话时返回 403；入口只能兑换一次。 |

首次访问时，浏览器完成 303 跳转并取得 Cookie，原入口随后失效。入口、Cookie 和跳转路径都是临时访问材料，不要分享或长期保存。

<a id="code-block"></a>

```http
GET /__preview/<entry>
Host: 127.0.0.1:<port>

HTTP/1.1 303 See Other
Location: <native-page-path>
Set-Cookie: <preview-cookie>; Path=/; HttpOnly; SameSite=Strict
```

<a id="获取预览使用的-sandbox-id"></a>

<a id="h-sandbox-webui-sandbox"></a>

## 获取预览使用的 Sandbox ID

`sandboxId()`（Python 为 `sandbox_id`）读取预览对象保存的普通 Sandbox 公开 ID。新建实例时返回本次实例 ID；复用实例时返回实际连接的实例 ID。

<a id="获取-id"></a>

<a id="h-sandbox-webui-sandbox-get"></a>

### 获取 ID

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-java-tab"></a>

Java

<a id="code-code-group-3-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxWebUi;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.OfficialImage;

SandboxWebUi preview = client.sandboxes().openWebUi(OfficialImage.DEEPSEEK_HARNESS);
try {
    String sandboxId = preview.sandboxId();
    System.out.println(sandboxId);
} finally {
    preview.close();
}
```

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

preview = client.sandboxes.open_web_ui(OfficialImage.DEEPSEEK_HARNESS)
try:
    sandbox_id = preview.sandbox_id
    print(sandbox_id)
finally:
    preview.close()
```

<a id="返回值与用途"></a>

<a id="h-sandbox-webui-sandbox-usage"></a>

### 返回值与用途

| 用途 | 说明 |
| --- | --- |
| 返回值 | 普通 Sandbox 的公开 ID，类型为 `String`，示例值 `sb_example`。 |
| 实例查回 | 可传给 SDK 的 `get` 或 `connect` 方法。 |
| 后续预览 | 可作为下一次 `SandboxWebUi.Options.sandboxId` 复用实例；模型字段必须留空。 |
| 托管 Agent | 与托管 Agent 的 `instance_id` 不同，不能互相替代。 |

<a id="限制-2"></a>

<a id="h-sandbox-webui-sandbox-limits"></a>

### 限制

-   仅在实例仍存活时可用。`close()` 或实例释放后，返回的字符串不代表远端资源仍可用。
-   同步读取预览对象中的 ID，不调用新的平台接口。
-   复用实例时需沿用实例配置，不能同时设置模型字段。

> **说明**
>
> 需要再次打开同一实例时，在实例存活期间把 ID 传入 `Options.sandboxId`。

<a id="获取预览使用的模板-id"></a>

<a id="h-sandbox-webui-template"></a>

## 获取预览使用的模板 ID

`templateId()`（Python 为 `template_id`）读取预览保存的个人模板业务 ID。新建模板时返回本次创建的模板；复用模板或实例时返回实际关联的模板。

<a id="获取-id-2"></a>

<a id="h-sandbox-webui-template-get"></a>

### 获取 ID

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-java-tab"></a>

Java

<a id="code-code-group-4-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxWebUi;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.OfficialImage;

SandboxWebUi preview = client.sandboxes().openWebUi(OfficialImage.DEEPSEEK_HARNESS);
try {
    String templateId = preview.templateId();
    System.out.println(templateId);
} finally {
    preview.close();
}
```

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

preview = client.sandboxes.open_web_ui(OfficialImage.DEEPSEEK_HARNESS)
try:
    template_id = preview.template_id
    print(template_id)
finally:
    preview.close()
```

<a id="返回值与用途-2"></a>

<a id="h-sandbox-webui-template-usage"></a>

### 返回值与用途

| 用途 | 说明 |
| --- | --- |
| 返回值 | 个人模板的公开业务 ID，类型为 `String`，示例值 `tpl_example`。不是数据库主键、构建 ID 或镜像枚举。 |
| 后续预览 | 模板存在时可传给 `SandboxWebUi.Options.readyTemplateId`，创建另一个实例；读取 ID 不改变模板归属。 |
| 查回模板 | 可在模板仍存在时按 ID 查询模板详情。 |

<a id="限制-3"></a>

<a id="h-sandbox-webui-template-limits"></a>

### 限制

-   本次预览自动创建的模板由预览持有，`close()` 时随预览清理。
-   需要在自动创建的模板下再创建实例时，应在关闭原预览前完成。
-   复用模板或实例时，模板不由本次预览持有，关闭后保留。
-   同步读取预览对象中的 ID，不发起新的模板查询。

> **说明**
>
> 关闭预览会删除本次自动创建的模板；复用模板或实例时，原模板保留。

<a id="使用原生页面对话与-openclaw-配对"></a>

<a id="h-sandbox-webui-chat"></a>

## 使用原生页面对话与 OpenClaw 配对

打开原生 Web UI 后，模型字段决定新实例使用的模型，`autoPairOpenClaw` 控制 OpenClaw 的首次设备配对。OpenClaw 预览完成设备配对后进入原生 Chat 页面，页面对话由镜像内的原生服务处理，与[托管 Agent](sandbox-managed-agent.md) 的 Session、Turn 是两条独立链路。相关操作见[打开原生 Web UI](sandbox-web-ui.md)、[获取 OpenClaw 头像元数据](#h-sandbox-webui-avatar)和[关闭预览](#h-sandbox-webui-close)。

<a id="模型配置"></a>

<a id="h-sandbox-webui-chat-model"></a>

### 模型配置

`SandboxWebUi.Options`（Python 为 `WebUiOptions`）的模型字段用于新建实例。显式配置会保存到自动新建的个人模板，并用于新实例；复用 `readyTemplateId` 时只作用于本次新实例，不改写原模板；复用已有 `sandboxId` 时，模型字段必须为空，实例沿用原配置。全部模型字段省略时，沿用镜像的模型设置。模型 Key 不会返回给调用方。

模型 Key 独立于平台 API Key，SDK 不会自动复用 `BailianSandboxClient` 的 API Key。设置 `modelBaseUrl` 后，`modelId` 未指定时默认为 `qwen3.7-plus`。`modelBaseUrl` 必须是完整的 HTTP(S) 地址；平台 Base URL 不会自动作为模型地址。

| 字段 / 参数 | Java `Options` | Python `WebUiOptions` | 说明 |
| --- | --- | --- | --- |
| `modelBaseUrl` | `modelBaseUrl` | `model_base_url` | 完整 HTTP(S) 模型基础地址；设置 `modelId`、`modelApiKey` 或 `openClawModelApi` 时必填。 |
| `modelId` | `modelId` | `model_id` | 模型 ID；设置模型地址后默认 `qwen3.7-plus`；最多 128 字符。 |
| `modelApiKey` | `modelApiKey` | `model_api_key` | 模型调用 Key；独立于平台 API Key，不会自动复用 SDK 客户端的 Key。 |
| `openClawModelApi` | `openClawModelApi` | `openclaw_model_api` | 仅 OpenClaw；配置模型时默认 `openai-completions`，也可设为 `anthropic-messages`；设置时必须提供模型地址。 |
| `autoPairOpenClaw` | `autoPairOpenClaw` | `auto_pair_openclaw` | 默认 `true`；自动审批当前预览的首次设备配对。设为 `false` 时在原生页面手动配对。 |
| `sandboxId` 与模型字段 | `sandboxId` | `sandbox_id` | 复用已有 Sandbox 时，模型字段必须为空，实例沿用原配置。 |

Java 的七参数及更短构造器默认开启自动配对，八参数构造器需显式传入 `autoPairOpenClaw`。以下示例假设 `client` 已初始化，模型地址和 Key 为占位值：

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-java-tab"></a>

Java

<a id="code-code-group-5-java"></a>

```java
SandboxWebUi.Options options = new SandboxWebUi.Options(
        null, null, null,
        "https://example.com/v1", // 替换为模型服务地址
        null,
        System.getenv("MODEL_API_KEY"),
        "openai-completions",
        true);

try (SandboxWebUi preview = client.sandboxes().openWebUi(OfficialImage.OPENCLAW, options)) {
    System.out.println(preview.previewUrl());
}
```

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```python
import os
from dashscope.applications.agentstudio.sandbox import OfficialImage, WebUiOptions

options = WebUiOptions(
    model_base_url="https://example.com/v1",  # 替换为模型服务地址
    model_api_key=os.environ["MODEL_API_KEY"],
    openclaw_model_api="openai-completions",
    auto_pair_openclaw=True,
)

with client.sandboxes.open_web_ui(OfficialImage.OPENCLAW, options) as preview:
    print(preview.preview_url)
```

<a id="openclaw-配对"></a>

<a id="h-sandbox-webui-chat-pair"></a>

### OpenClaw 配对

`autoPairOpenClaw` 默认 `true`。开启后，SDK 自动审批当前预览首次登录返回的设备配对请求；配对成功后，原生页面重新连接。设为 `false` 时，需要在 OpenClaw 原生页面手动完成配对。

自动配对只处理当前预览的首次设备配对，不改变其他预览或浏览器的配对状态。配对结果通过原生页面和 WebSocket 返回，SDK 没有统一的配对结果字段。DeepSeek Harness 不使用该字段。

<a id="原生页面会话与托管-agent-turn"></a>

<a id="h-sandbox-webui-chat-session"></a>

### 原生页面会话与托管 Agent Turn

原生页面通过 HTTP 和 WebSocket 访问镜像内服务，会话、消息和事件格式由 DeepSeek Harness 或 OpenClaw 版本定义。SDK 只负责启动本机代理并准备实例，不会把这些消息转换为托管 Agent 的 Session / Turn JSON。

| 维度 | 原生页面 | 托管 Agent |
| --- | --- | --- |
| 会话管理 | 镜像内的 Harness 或 OpenClaw | Agent SDK 和 API |
| 消息协议 | 原生 HTTP / WebSocket | Session / Turn API |
| SDK 返回 | 无统一 DTO | Session、Turn 和事件对象 |

需要以编程方式创建会话、提交 Turn、订阅事件或查询 Turn 状态时，使用[托管 Agent（Harness）](sandbox-managed-agent.md)和[托管 Agent API](../../../../application-api-reference/sandbox-api/sandbox-api-agent.md)。读取头像元数据见[获取 OpenClaw 头像元数据](#h-sandbox-webui-avatar)，结束预览见[关闭预览](#h-sandbox-webui-close)。

<a id="获取-openclaw-头像元数据"></a>

<a id="h-sandbox-webui-avatar"></a>

## 获取 OpenClaw 头像元数据

`GET /avatar/main?meta=1` 是 OpenClaw 原生页面读取头像元数据的接口。请求经 Harness 原生 Web UI 的本机代理转发到 Sandbox 内的 OpenClaw Gateway，不是平台 REST API，SDK 也没有对应的 Java 或 Python 方法。相关操作见[打开原生 Web UI](sandbox-web-ui.md)、[使用原生页面对话与 OpenClaw 配对](#h-sandbox-webui-chat)和[关闭预览](#h-sandbox-webui-close)。

<a id="请求"></a>

<a id="h-sandbox-webui-avatar-request"></a>

### 请求

请求路径为 `/avatar/main`，查询参数 `meta=1` 表示读取头像元数据。以下示例中的主机、Cookie 和 Token 均为占位值：

| 参数 | 位置 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- | --- |
| `main` | Path | string | 是 | 头像目标。本节请求 `/avatar/main`。 |
| `meta` | Query | integer | 是 | 取 `1`，表示请求头像元数据。 |
| 预览会话 Cookie | Header | string | 是 | 浏览器访问一次性预览入口后自动携带；缺少有效会话时本机代理返回 403。 |
| `Authorization` | Header | string | 是 | `Bearer <device-or-gateway-token>`，使用设备 Token 或 Gateway Token；由镜像内 Gateway 校验，不是平台 API Key。 |
| 请求来源 | 浏览器自动处理 | Origin / Fetch 元数据 | 是 | 从当前预览页面发起同源请求；来源校验失败时返回 403。 |

<a id="code-block-2"></a>

```http
GET /avatar/main?meta=1
Host: 127.0.0.1:<port>
Cookie: <preview-session-cookie>
Authorization: Bearer <device-or-gateway-token>
```

<a id="鉴权与错误"></a>

<a id="h-sandbox-webui-avatar-auth"></a>

### 鉴权与错误

本机代理只接受当前预览页面发起的同源请求，并校验预览会话 Cookie。头像读取请求需要携带设备 Token 或 Gateway Token，由镜像内的 OpenClaw Gateway 校验；平台 API Key 不能替代该 Token。

| 状态 | 返回方 | 说明 |
| --- | --- | --- |
| `200` | OpenClaw Gateway | 成功返回头像元数据 JSON。 |
| `401` | OpenClaw Gateway | 设备 Token 或 Gateway Token 无效。 |
| `403` | 本机代理 | 缺少有效预览会话，或请求来源校验失败；响应体可为空。 |

<a id="响应"></a>

<a id="h-sandbox-webui-avatar-response"></a>

### 响应

成功时返回 HTTP 200 和头像元数据 JSON。响应字段、扩展字段和空值形态由 OpenClaw 镜像版本决定。本机代理只做透传，SDK 不解析，也不承诺固定的 `avatar`、`url` 等字段。

<a id="code-block-3"></a>

```http
HTTP/1.1 200 OK

{"avatarStatus":"none"}
```

以上 `avatarStatus` 为某镜像版本的实测示例，不代表固定结构；读取时以实际响应为准。

> **说明**
>
> 预览会话 Cookie 和 Token 只用于当前预览，不要分享或长期保存。关闭预览后，本次预览的入口和会话不再可用。

<a id="与-sdk-的关系"></a>

<a id="h-sandbox-webui-avatar-sdk"></a>

### 与 SDK 的关系

头像请求通常由 OpenClaw 原生页面自动发出。需要在页面外调试时，从当前预览页面发起同源请求，并携带有效的预览会话 Cookie 和设备或 Gateway Token。SDK 只负责打开和关闭本机代理，不封装该接口，也不返回头像 DTO。

页面会话的其他操作见[使用原生页面对话与 OpenClaw 配对](#h-sandbox-webui-chat)；结束预览见[关闭预览](#h-sandbox-webui-close)。托管 Agent 的 Session、Turn 操作见[托管 Agent（Harness）](sandbox-managed-agent.md)。

<a id="关闭预览"></a>

<a id="h-sandbox-webui-close"></a>

## 关闭预览

`preview.close()` 结束 Harness 原生 Web UI 预览：停止本机代理，使预览入口失效，并按资源所有权清理本次创建的资源。复用的实例和模板保留。相关操作见[打开原生 Web UI](sandbox-web-ui.md)、[使用原生页面对话与 OpenClaw 配对](#h-sandbox-webui-chat)和[获取 OpenClaw 头像元数据](#h-sandbox-webui-avatar)。

<a id="调用方式-2"></a>

<a id="h-sandbox-webui-close-call"></a>

### 调用方式

`close()` 无参数。以下示例在 `finally` 中关闭预览：

<a id="fig-code-group-6"></a>

<a id="fig-code-group-6-java-tab"></a>

Java

<a id="code-code-group-6-java"></a>

```java
SandboxWebUi preview = client.sandboxes().openWebUi(OfficialImage.OPENCLAW);
try {
    System.out.println(preview.previewUrl());
} finally {
    preview.close();
}
```

<a id="fig-code-group-6-python-tab"></a>

Python

<a id="code-code-group-6-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

preview = client.sandboxes.open_web_ui(OfficialImage.OPENCLAW)
try:
    print(preview.preview_url)
finally:
    preview.close()
```

也可以在 Java 中使用 try-with-resources，或在 Python 中使用 with 语句，让代码块退出时自动调用 `close()`。

<a id="资源所有权"></a>

<a id="h-sandbox-webui-close-ownership"></a>

### 资源所有权

`close()` 先停止本机代理，使预览入口失效；随后释放本次创建的 Sandbox，最后删除本次创建的模板。复用模板新建实例时只释放实例；复用已有实例时不释放远端资源。

| 资源来源 | `close()` 行为 | 清理结果 |
| --- | --- | --- |
| 本次新建的 Sandbox 和模板 | 停止本机代理，释放 Sandbox，再删除模板 | 实例和模板均清理 |
| 使用 `readyTemplateId` 新建的 Sandbox | 停止本机代理，只释放本次 Sandbox | 模板保留 |
| 复用已有 `sandboxId` | 停止本机代理 | 远端 Sandbox 保留 |

清理失败通过运行时异常表达。需要在关闭 SDK 客户端前调用 `close()` 并处理异常。

<a id="关闭顺序"></a>

<a id="h-sandbox-webui-close-order"></a>

### 关闭顺序

先调用 `preview.close()`，再关闭 `BailianSandboxClient` 或 `SandboxClient`。

复用已有 `sandboxId` 时，`close()` 不影响远端 Sandbox；使用 `readyTemplateId` 新建实例时，`close()` 只释放本次实例，模板保留。

托管 Agent 的实例释放和会话清理由独立接口处理，见[托管 Agent（Harness）](sandbox-managed-agent.md)。

<a id="相关文档"></a>

## 相关文档

-   [SDK](../sandbox-start-using/sandbox-dashscope-sdk.md)
-   [托管 Agent（Harness）](sandbox-managed-agent.md)
-   [托管 Agent API](../../../../application-api-reference/sandbox-api/sandbox-api-agent.md)

---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-web-ui-open
---

# 打开原生 Web UI

通过 DashScope SDK 启动本机预览代理，打开 DeepSeek Harness 或 OpenClaw 原生页面，获取预览入口与资源 ID。

<a id="前提"></a>

<a id="h-sbxapi-agent-webui-prereq"></a>

## 前提

-   已完成 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) 客户端配置。
-   运行 SDK 的机器需要安装支持 `--use-system-ca` 参数的 Node.js（如 Node.js 22 及以上），并将其加入 `PATH`。

可以执行以下命令检查运行环境：

<a id="code-block"></a>

```bash
node --use-system-ca --version
```

<a id="接口"></a>

<a id="h-sbxapi-agent-webui-endpoint"></a>

## 接口

SDK`openWebUi(image, options)`

`openWebUi`（Python 为 `open_web_ui`）为 DeepSeek Harness 或 OpenClaw 创建或连接普通 Sandbox，在本机启动预览代理，返回 `SandboxWebUi` 句柄。浏览器经本机代理访问 Sandbox 数据面和 Harness 原生页面。这是 SDK 本地能力，不是平台 REST API。

<a id="方法参数"></a>

<a id="h-sbxapi-agent-webui-params"></a>

## 方法参数

`image`OfficialImage必填

方法参数，仅支持 `DEEPSEEK_HARNESS` 和 `OPENCLAW`。传入其他枚举值会抛出参数异常。

`options`SandboxWebUi.Options双参数重载必填

不能为 null。单参数重载自动创建全部字符串为空、自动配对为 true 的 Options。Python 使用 `WebUiOptions`。

`options.sandboxId`String可选

为空时新建实例；非空时复用普通 Sandbox，并沿用模型配置。Python `WebUiOptions` 对应字段为 `sandbox_id`。

`options.readyTemplateId`String可选

为空时不指定；未提供 `sandboxId` 时使用已就绪模板新建实例。同时提供两者时校验模板归属。

`options.imageUrl`String可选

仅新建模板时使用。为空时按枚举解析当前官方目录；也可指定目录内的精确 URL。与 `sandboxId`、`readyTemplateId` 互斥。

`options.modelBaseUrl`String按需

完整的 HTTP(S) 模型基础地址。设置模型 ID、Key 或 OpenClaw 模型协议时必填；自动新建模板时同步保存；复用实例时不可设置。Python `WebUiOptions` 对应字段为 `model_base_url`。

`options.modelId`String可选

有模型地址时默认 `qwen3.7-plus`。最多 128 字符，首字符为字母或数字，其余允许字母、数字及 `._:/-`。Python `WebUiOptions` 对应字段为 `model_id`。

`options.modelApiKey`String可选

模型调用 Key，独立于平台 API Key，不会自动复用 SDK 客户端的 Key。自动新建模板时同步保存；复用实例时不可设置。Python `WebUiOptions` 对应字段为 `model_api_key`。

`options.openClawModelApi`String可选

仅 OpenClaw 新实例。配置模型时未指定协议则使用 `openai-completions`，也支持 `anthropic-messages`；显式设置时需提供模型地址。Python `WebUiOptions` 对应字段为 `openclaw_model_api`。

`options.autoPairOpenClaw`boolean可选

默认 `true`，SDK 自动审批当前预览的首次设备配对请求。设置为 `false` 后，需要按照 OpenClaw 的设备管理流程完成授权。Python `WebUiOptions` 对应字段为 `auto_pair_openclaw`。

全部模型字段省略时沿用镜像设置。

<a id="模型配置"></a>

<a id="h-sbxapi-agent-webui-model"></a>

## 模型配置

`SandboxWebUi.Options`（Python 为 `WebUiOptions`）的模型字段用于新建实例。显式配置会保存到自动新建的个人模板，并用于新实例；复用 `readyTemplateId` 时只作用于本次新实例，不改写原模板；复用已有 `sandboxId` 时，模型字段必须为空，实例沿用原配置。全部模型字段省略时，沿用镜像的模型设置。模型 Key 不会返回给调用方。

模型 Key 独立于平台 API Key，SDK 不会自动复用 `BailianSandboxClient` 的 API Key。设置 `modelBaseUrl` 后，`modelId` 未指定时默认为 `qwen3.7-plus`。`modelBaseUrl` 必须是完整的 HTTP(S) 地址；平台 Base URL 不会自动作为模型地址。

<a id="返回值"></a>

<a id="h-sbxapi-agent-webui-return"></a>

## 返回值

返回 `SandboxWebUi` 句柄，持有本机代理和本次预览资源。后续方法见[获取浏览器预览入口](#h-sbxapi-agent-webui-preview-url)、[获取预览使用的 Sandbox ID](#h-sbxapi-agent-webui-sandbox-id)、[获取预览使用的模板 ID](#h-sbxapi-agent-webui-template-id) 和 [关闭预览](sandbox-api-agent-web-ui-close.md)。

<a id="资源创建与复用"></a>

<a id="h-sbxapi-agent-webui-resources"></a>

## 资源创建与复用

-   未设置 `sandboxId` 和 `readyTemplateId`：自动读取默认规格并解析镜像，创建个人模板和普通 Sandbox。
-   设置 `readyTemplateId`：使用已有就绪模板创建新实例，不改写模板。
-   设置 `sandboxId`：连接已有普通 Sandbox，模型字段必须为空，并沿用实例配置。

`close()` 停止本机代理并按资源所有权清理本次预览持有的资源，见[关闭预览](sandbox-api-agent-web-ui-close.md)。

<a id="限制"></a>

<a id="h-sbxapi-agent-webui-limits"></a>

## 限制

-   本机代理启动失败时抛出 `SandboxApiException`。
-   实例上已有托管 Agent Gateway 时会拒绝预览；普通查询和连接不受影响。
-   `openWebUi` 不接管未经本预览管理的 OpenClaw Gateway。

<a id="调用示例"></a>

<a id="h-sbxapi-agent-webui-eg"></a>

## 调用示例

<a id="fig-code-group"></a>

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxWebUi;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.OfficialImage;

try (SandboxWebUi preview = client.sandboxes()
        .openWebUi(OfficialImage.DEEPSEEK_HARNESS)) {
    System.out.println("浏览器访问：" + preview.previewUrl());
    System.out.println("按回车关闭预览");
    System.in.read();
}
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

with client.sandboxes.open_web_ui(
    OfficialImage.DEEPSEEK_HARNESS
) as preview:
    print("浏览器访问：", preview.preview_url)
    input("按回车关闭预览")
```

客户端初始化见 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

<a id="模型配置示例"></a>

<a id="h-sbxapi-agent-webui-model-eg"></a>

## 模型配置示例

Java 的七参数及更短构造器默认开启自动配对，八参数构造器需显式传入 `autoPairOpenClaw`。以下示例假设 `client` 已初始化，模型地址和 Key 为占位值：

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
SandboxWebUi.Options options = new SandboxWebUi.Options(
        null, null, null,
        "https://example.com/v1", // 替换为模型服务地址
        null,
        System.getenv("MODEL_API_KEY"),
        "openai-completions",
        true);

try (SandboxWebUi preview = client.sandboxes()
        .openWebUi(OfficialImage.OPENCLAW, options)) {
    System.out.println("浏览器访问：" + preview.previewUrl());
    System.out.println("按回车关闭预览");
    System.in.read();
}
```

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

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
    print("浏览器访问：", preview.preview_url)
    input("按回车关闭预览")
```

> **说明**
>
> 这是 SDK 本地能力，不是平台 REST API；`SandboxWebUi` 句柄持有本机代理和本次预览资源，使用完毕后调用 `close()`。原生页面的访问流程、模型配置与 OpenClaw 配对见 [Harness 原生 Web UI](../../../../application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md)。

<a id="获取浏览器预览入口"></a>

<a id="h-sbxapi-agent-webui-preview-url"></a>

## 获取浏览器预览入口

SDK`previewUrl()`

`previewUrl()`（Python 为 `preview_url`）从 `SandboxWebUi` 读取本机一次性入口。入口只在运行 SDK 的机器上有效，浏览器首次访问后跳转到 Harness 原生页面。

<a id="返回值-2"></a>

<a id="h-sbxapi-agent-webui-preview-url-return"></a>

## 返回值

`返回值`java.net.URI

完整的一次性本机回环入口，形如 `http://127.0.0.1:<port>/__preview/<entry>`。

同步返回已有 URI，不发起新的平台请求。该地址不是平台 API 地址，端口和临时路径由本次预览生成，没有固定值。

<a id="调用示例-2"></a>

<a id="h-sbxapi-agent-webui-preview-url-eg"></a>

## 调用示例

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-java-tab"></a>

Java

<a id="code-code-group-3-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxWebUi;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.OfficialImage;

try (SandboxWebUi preview = client.sandboxes()
        .openWebUi(OfficialImage.DEEPSEEK_HARNESS)) {
    java.net.URI entry = preview.previewUrl();
    System.out.println("浏览器访问：" + entry);
    System.out.println("按回车关闭预览");
    System.in.read();
}
```

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

with client.sandboxes.open_web_ui(
    OfficialImage.DEEPSEEK_HARNESS
) as preview:
    entry = preview.preview_url
    print("浏览器访问：", entry)
    input("按回车关闭预览")
```

<a id="访问流程"></a>

<a id="h-sbxapi-agent-webui-preview-url-flow"></a>

### 访问流程

| 项目 | 类型或位置 | 说明 |
| --- | --- | --- |
| 返回值 | `java.net.URI` | 完整的一次性本机回环入口，形如 `http://127.0.0.1:<port>/__preview/<entry>`。 |
| `Location` | 首次访问的 303 响应头 | 兑换成功后跳转到原生页面路径，具体路径由 Harness 决定。 |
| `Set-Cookie` | 首次访问的 303 响应头 | 设置本机预览会话 Cookie，包含 `Path=/`、`HttpOnly`、`SameSite=Strict`；名称和值为临时生成值。 |
| 响应体 | 首次访问的 303 响应 | 空，没有业务 JSON。 |
| 后续请求 | 本机预览会话 | 缺少有效本机会话时返回 403；入口只能兑换一次。 |

首次访问时，浏览器完成 303 跳转并取得 Cookie，原入口随后失效。入口、Cookie 和跳转路径都是临时访问材料，不要分享或长期保存。

<a id="code-block-2"></a>

```http
GET /__preview/<entry>
Host: 127.0.0.1:<port>

HTTP/1.1 303 See Other
Location: <native-page-path>
Set-Cookie: <preview-cookie>; Path=/; HttpOnly; SameSite=Strict
```

<a id="获取预览使用的-sandbox-id"></a>

<a id="h-sbxapi-agent-webui-sandbox-id"></a>

## 获取预览使用的 Sandbox ID

SDK`sandboxId()`

`sandboxId()`（Python 为 `sandbox_id`）读取预览对象保存的普通 Sandbox 公开 ID。新建实例时返回本次实例 ID；复用实例时返回实际连接的实例 ID。

<a id="返回值-3"></a>

<a id="h-sbxapi-agent-webui-sandbox-id-return"></a>

## 返回值

`返回值`String

普通 Sandbox 的公开 ID，示例值 `sb_example`。

<a id="用途"></a>

### 用途

-   可传给 SDK 的 `get` 或 `connect` 方法。
-   可作为下一次 `SandboxWebUi.Options.sandboxId` 复用实例；模型字段必须留空。
-   与托管 Agent 的 `instance_id` 不同，不能互相替代。

<a id="限制-2"></a>

### 限制

-   仅在实例仍存活时可用。`close()` 或实例释放后，返回的字符串不代表远端资源仍可用。
-   同步读取预览对象中的 ID，不调用新的平台接口。
-   复用实例时需沿用实例配置，不能同时设置模型字段。

> **说明**
>
> 需要再次打开同一实例时，在实例存活期间把 ID 传入 `Options.sandboxId`。

<a id="调用示例-3"></a>

<a id="h-sbxapi-agent-webui-sandbox-id-eg"></a>

## 调用示例

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-java-tab"></a>

Java

<a id="code-code-group-4-java"></a>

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

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

preview = client.sandboxes.open_web_ui(OfficialImage.DEEPSEEK_HARNESS)
try:
    sandbox_id = preview.sandbox_id
    print(sandbox_id)
finally:
    preview.close()
```

<a id="获取预览使用的模板-id"></a>

<a id="h-sbxapi-agent-webui-template-id"></a>

## 获取预览使用的模板 ID

SDK`templateId()`

`templateId()`（Python 为 `template_id`）读取预览保存的个人模板业务 ID。新建模板时返回本次创建的模板；复用模板或实例时返回实际关联的模板。

<a id="返回值-4"></a>

<a id="h-sbxapi-agent-webui-template-id-return"></a>

## 返回值

`返回值`String

个人模板的公开业务 ID，示例值 `tpl_example`。不是数据库主键、构建 ID 或镜像枚举。

<a id="用途-2"></a>

### 用途

-   模板存在时可传给 `SandboxWebUi.Options.readyTemplateId`，创建另一个实例；读取 ID 不改变模板归属。
-   可在模板仍存在时按 ID 查询模板详情。

<a id="限制-3"></a>

### 限制

-   本次预览自动创建的模板由预览持有，`close()` 时随预览清理。
-   需要在自动创建的模板下再创建实例时，应在关闭原预览前完成。
-   复用模板或实例时，模板不由本次预览持有，关闭后保留。
-   同步读取预览对象中的 ID，不发起新的模板查询。

> **说明**
>
> 关闭预览会删除本次自动创建的模板；复用模板或实例时，原模板保留。

<a id="调用示例-4"></a>

<a id="h-sbxapi-agent-webui-template-id-eg"></a>

## 调用示例

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-java-tab"></a>

Java

<a id="code-code-group-5-java"></a>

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

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

preview = client.sandboxes.open_web_ui(OfficialImage.DEEPSEEK_HARNESS)
try:
    template_id = preview.template_id
    print(template_id)
finally:
    preview.close()
```

---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-api-agent-web-ui-close
---

# 关闭预览

停止本机代理、使预览入口失效，并按资源所有权清理本次创建的资源。

<a id="前提"></a>

<a id="h-sbxapi-agent-webui-close-prereq"></a>

## 前提

已通过[打开原生 Web UI](sandbox-api-agent-web-ui-open.md)取得 `SandboxWebUi` 句柄，并已完成 [SDK](../../../../application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) 客户端配置。

<a id="接口"></a>

<a id="h-sbxapi-agent-webui-close-endpoint"></a>

## 接口

SDK`close()`

`preview.close()` 结束 Harness 原生 Web UI 预览：停止本机代理，使预览入口失效，并按资源所有权清理本次创建的资源。复用的实例和模板保留。

<a id="参数"></a>

## 参数

`close()` 无参数。

<a id="资源所有权"></a>

<a id="h-sbxapi-agent-webui-close-ownership"></a>

## 资源所有权

`close()` 先停止本机代理，使预览入口失效；随后释放本次创建的 Sandbox，最后删除本次创建的模板。复用模板新建实例时只释放实例；复用已有实例时不释放远端资源。

-   本次新建的 Sandbox 和模板：停止本机代理，释放 Sandbox，再删除模板；实例和模板均清理。
-   使用 `readyTemplateId` 新建的 Sandbox：停止本机代理，只释放本次 Sandbox；模板保留。
-   复用已有 `sandboxId`：停止本机代理；远端 Sandbox 保留。

清理失败通过运行时异常表达。需要在关闭 SDK 客户端前调用 `close()` 并处理异常。

<a id="关闭顺序"></a>

<a id="h-sbxapi-agent-webui-close-order"></a>

## 关闭顺序

先调用 `preview.close()`，再关闭 `BailianSandboxClient` 或 `SandboxClient`。

复用已有 `sandboxId` 时，`close()` 不影响远端 Sandbox；使用 `readyTemplateId` 新建实例时，`close()` 只释放本次实例，模板保留。

托管 Agent 的实例释放和会话清理由独立接口处理，见[托管 Agent（Harness）](../../../../application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md)。

<a id="调用示例"></a>

<a id="h-sbxapi-agent-webui-close-eg"></a>

## 调用示例

<a id="fig-code-group"></a>

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
SandboxWebUi preview = client.sandboxes().openWebUi(OfficialImage.OPENCLAW);
try {
    System.out.println("浏览器访问：" + preview.previewUrl());
    System.out.println("按回车关闭预览");
    System.in.read();
} finally {
    preview.close();
}
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import OfficialImage

preview = client.sandboxes.open_web_ui(OfficialImage.OPENCLAW)
try:
    print("浏览器访问：", preview.preview_url)
    input("按回车关闭预览")
finally:
    preview.close()
```

也可以在 Java 中使用 try-with-resources，或在 Python 中使用 `with` 语句，让代码块退出时自动调用 `close()`。

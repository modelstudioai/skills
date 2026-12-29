---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-web-ui
---

# Harness 原生 Web UI

通过 DashScope SDK 在本机启动预览代理，打开 DeepSeek Harness 或 OpenClaw 的原生页面。

Harness 原生 Web UI 通过 SDK 在本机启动 Node.js 代理，浏览器经本机代理访问 Sandbox 数据面和 Harness 自带页面。页面会话由 Harness 自身管理，与[托管 Agent（Harness）](sandbox-managed-agent.md) 的 Session、Turn 是两条独立链路。

> **说明**
>
> 这是 SDK 本地能力，不是平台 REST API。`SandboxWebUi` 句柄持有本机代理和本次资源，使用完毕后调用 `close()`。

<a id="前提"></a>

## 前提

-   已完成 [SDK](../sandbox-start-using/sandbox-dashscope-sdk.md) 客户端配置。
-   运行 SDK 的机器需要安装支持 `--use-system-ca` 参数的 Node.js（如 Node.js 22 及以上），并将其加入 `PATH`。
-   使用支持 WebSocket 的浏览器访问预览入口。
-   如需实际对话，准备模型服务地址和 API Key。

可以执行以下命令检查运行环境：

<a id="code-block"></a>

```bash
node --use-system-ca --version
```

<a id="打开原生-web-ui"></a>

<a id="h-sandbox-webui-open"></a>

## 打开原生 Web UI

`openWebUi`（Python 为 `open_web_ui`）为 DeepSeek Harness 或 OpenClaw 创建或连接普通 Sandbox，在本机启动预览代理，返回 `SandboxWebUi` 句柄。浏览器经本机代理访问 Sandbox 数据面和 Harness 原生页面。方法参数、`Options` 字段、返回值、资源创建规则与限制见[打开原生 Web UI](../../../../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-web-ui/sandbox-api-agent-web-ui-open.md)。

<a id="快速开始"></a>

<a id="h-sandbox-webui-open-call"></a>

### 快速开始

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

`image` 仅支持 `DEEPSEEK_HARNESS` 和 `OPENCLAW`。单参数调用自动创建模板和实例；需要复用资源、指定镜像或配置模型时，使用双参数重载传入 `SandboxWebUi.Options`。

<a id="在浏览器打开预览"></a>

<a id="h-sandbox-webui-url"></a>

## 在浏览器打开预览

在运行 SDK 的机器上用浏览器打开 `previewUrl()`（Python 为 `preview_url`）返回的本机一次性入口，即可访问 Harness 原生页面。入口一次性有效，返回值和访问流程见 [获取浏览器预览入口](../../../../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-web-ui/sandbox-api-agent-web-ui-open.md#h-sbxapi-agent-webui-preview-url)。

<a id="获取预览使用的资源-id"></a>

<a id="h-sandbox-webui-sandbox"></a>

<a id="h-sandbox-webui-template"></a>

## 获取预览使用的资源 ID

需要复用预览实例或模板时，通过 `sandboxId()`（Python 为 `sandbox_id`）读取普通 Sandbox 公开 ID，通过 `templateId()`（Python 为 `template_id`）读取个人模板业务 ID。返回值、用途和限制见 [获取预览使用的 Sandbox ID](../../../../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-web-ui/sandbox-api-agent-web-ui-open.md#h-sbxapi-agent-webui-sandbox-id) 和 [获取预览使用的模板 ID](../../../../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-web-ui/sandbox-api-agent-web-ui-open.md#h-sbxapi-agent-webui-template-id)。

<a id="使用原生页面对话与-openclaw-配对"></a>

<a id="h-sandbox-webui-chat"></a>

## 使用原生页面对话与 OpenClaw 配对

打开原生 Web UI 后，模型字段决定新实例使用的模型，`autoPairOpenClaw` 控制 OpenClaw 的首次设备配对。OpenClaw 预览完成设备配对后进入原生 Chat 页面，页面对话由镜像内的原生服务处理，与[托管 Agent](sandbox-managed-agent.md) 的 Session、Turn 是两条独立链路。相关操作见[打开原生 Web UI](#h-sandbox-webui-open)和[关闭预览](#h-sandbox-webui-close)。

<a id="模型配置"></a>

<a id="h-sandbox-webui-chat-model"></a>

### 模型配置

模型通过 `SandboxWebUi.Options`（Python 为 `WebUiOptions`）的模型字段配置；全部模型字段省略时沿用镜像设置，复用已有 `sandboxId` 时模型字段必须为空。字段说明、配置规则和配置示例见[打开原生 Web UI](../../../../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-web-ui/sandbox-api-agent-web-ui-open.md#h-sbxapi-agent-webui-model)。

<a id="openclaw-配对"></a>

<a id="h-sandbox-webui-chat-pair"></a>

### OpenClaw 配对

`autoPairOpenClaw` 默认为 `true`，SDK 自动审批当前预览的首次设备配对请求。设置为 `false` 后，需要按照 OpenClaw 的设备管理流程完成授权。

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

需要以编程方式创建会话、提交 Turn、订阅事件或查询 Turn 状态时，使用[托管 Agent（Harness）](sandbox-managed-agent.md)和[托管 Agent API](../../../../application-api-reference/sandbox-api/sandbox-api-agent.md)。结束预览见[关闭预览](#h-sandbox-webui-close)。

<a id="关闭预览"></a>

<a id="h-sandbox-webui-close"></a>

## 关闭预览

使用完毕后调用 `preview.close()` 停止本机代理并按资源所有权清理本次创建的资源，复用的实例和模板保留。方法说明、资源所有权和关闭顺序见 [关闭预览](../../../../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-web-ui/sandbox-api-agent-web-ui-close.md)。

<a id="相关文档"></a>

## 相关文档

-   [SDK](../sandbox-start-using/sandbox-dashscope-sdk.md)
-   [托管 Agent（Harness）](sandbox-managed-agent.md)
-   [托管 Agent API](../../../../application-api-reference/sandbox-api/sandbox-api-agent.md)
-   [打开原生 Web UI](../../../../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-web-ui/sandbox-api-agent-web-ui-open.md)
-   [关闭预览](../../../../application-api-reference/sandbox-api/sandbox-api-agent/sandbox-api-agent-web-ui/sandbox-api-agent-web-ui-close.md)

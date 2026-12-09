---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-dashscope-sdk
---

# 使用 SDK

使用 DashScope SDK（Java、Python）管理 Sandbox 模版、实例和托管 Agent；执行命令、运行代码等数据面操作使用 E2B SDK。

DashScope SDK 提供 Sandbox 管控面能力，可管理模版和实例，并启动托管 Agent。支持 Java 和 Python。执行命令、运行代码和读写文件等数据面操作使用 [E2B SDK](../sandbox-how-to/sandbox-instance-management.md)。

<a id="前提条件"></a>

<a id="h-sandbox-sdk-prereq"></a>

## 前提条件

-   已开通[阿里云百炼](https://bailian.console.aliyun.com/)并完成 Sandbox 服务授权，详见[快速开始](sandbox-quick-start.md)。
-   已获取工作空间 ID 和 API Key，API Key 需属于目标工作空间。
-   Java 需 JDK 8 及以上和 Maven；Python 需 Python 3.9 及以上。

<a id="安装-sdk"></a>

<a id="h-sandbox-sdk-install"></a>

## 安装 SDK

<a id="fig-code-group"></a>

<a id="fig-code-group-java-maven-tab"></a>

Java (Maven)

<a id="code-code-group-java-maven"></a>

```xml
<dependency>
  <groupId>com.alibaba</groupId>
  <artifactId>dashscope-sdk-java</artifactId>
  <version>3.0.0</version>
</dependency>
```

<a id="fig-code-group-python-pip-tab"></a>

Python (pip)

<a id="code-code-group-python-pip"></a>

```bash
pip install "dashscope==2.1.5"
```

Java SDK 3.0.0 及以上、Python SDK 2.1.5 及以上支持 Sandbox 与托管 Agent API。

<a id="创建客户端"></a>

<a id="h-sandbox-sdk-client"></a>

## 创建客户端

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.BailianSandboxClient;
import java.time.Duration;

String baseUrl = "https://{workspace_id}.cn-beijing.maas.aliyuncs.com";
String apiKey = System.getenv("DASHSCOPE_API_KEY");

BailianSandboxClient client = BailianSandboxClient.builder()
        .baseUrl(baseUrl)
        .apiKey(apiKey)
        .requestTimeout(Duration.ofSeconds(30))
        .pollInterval(Duration.ofMillis(350))
        .build();
```

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import os
from dashscope.applications.agentstudio.sandbox import SandboxClient

base_url = "https://{workspace_id}.cn-beijing.maas.aliyuncs.com"
api_key = os.environ["DASHSCOPE_API_KEY"]

client = SandboxClient(
    base_url=base_url,
    api_key=api_key,
)
```

Java 的 `client.templates()`、`client.sandboxes()`、`client.agents()` 和 Python 的 `client.templates`、`client.sandboxes`、`client.agents` 分别返回对应业务客户端。业务结束后调用 `close()` 释放本地资源；远端实例和模版需按对应方法释放或删除。

<a id="快速开始"></a>

<a id="h-sandbox-sdk-quick-start"></a>

## 快速开始

以下示例创建一个代码解释器模版，等待构建完成，再创建并释放一个实例。示例沿用创建客户端中的 `baseUrl` 和 `apiKey`。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-java-tab"></a>

Java

<a id="code-code-group-3-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxCreateRequest;
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.OfficialImage;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.TemplateCreateRequest;
import com.alibaba.dashscope.applications.agentstudio.sandbox.template.TemplateInfo;

try (BailianSandboxClient client = BailianSandboxClient.builder()
        .baseUrl(baseUrl)
        .apiKey(apiKey)
        .build()) {
    TemplateInfo template = client.templates().create(
            TemplateCreateRequest.builder()
                    .name("my-template")
                    .cpuCount(1)
                    .memoryMB(2048)
                    .image(OfficialImage.CODE_INTERPRETER)
                    .build());

    String buildId = template.buildId() != null && !template.buildId().isEmpty()
            ? template.buildId()
            : client.templates().get(template.id()).buildId();

    client.templates().awaitReady(
            template.id(), buildId, Duration.ofMinutes(5));

    SandboxHandle sandbox = client.sandboxes().create(
            SandboxCreateRequest.builder()
                    .templateId(template.id())
                    .timeout(Duration.ofMinutes(15))
                    .build());

    sandbox.release();
}
```

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
import os
from dashscope.applications.agentstudio.sandbox import (
    OfficialImage,
    SandboxClient,
    SandboxCreateRequest,
    TemplateCreateRequest,
)

base_url = "https://{workspace_id}.cn-beijing.maas.aliyuncs.com"
api_key = os.environ["DASHSCOPE_API_KEY"]

client = SandboxClient(base_url=base_url, api_key=api_key)

template = client.templates.create(
    TemplateCreateRequest(
        name="my-template",
        cpuCount=1,
        memoryMB=2048,
        image=OfficialImage.CODE_INTERPRETER,
    )
)
build_id = template.build_id or client.templates.get(template.id).build_id
client.templates.wait_ready(template.id, build_id, timeout=300)

sandbox = client.sandboxes.create(
    SandboxCreateRequest(templateID=template.id, timeout=900)
)
sandbox.release()
client.close()
```

Java 的 `awaitReady()` 和 Python 的 `wait_ready()` 按 SDK 的轮询间隔检查构建状态；构建失败或等待超时抛出异常。`timeout` 是实例生命周期，`release()` 释放远端实例；MANAGED 实例生命周期由平台管理。`OfficialImage` 提供代码解释器、浏览器、全能型、DeepSeek Harness、OpenClaw 等镜像；后两者创建 MANAGED 模版并自动设置对应的 `harnessType`。

<a id="sdk-能力与接口文档"></a>

<a id="h-sandbox-sdk-api"></a>

## SDK 能力与接口文档

| 能力 | Java | Python | 详细文档 |
| --- | --- | --- | --- |
| 模版管理 | `client.templates()` | `client.templates` | [模版 API](../../../../application-api-reference/sandbox-api/sandbox-api-templates.md) |
| 实例管理 | `client.sandboxes()` | `client.sandboxes` | [实例 API](../../../../application-api-reference/sandbox-api/sandbox-api-instances.md) |
| 模版文件 | `client.templateFiles()` | `client.template_files` | [文件上传](../../../../application-api-reference/sandbox-api/sandbox-api-overview.md#h-sandbox-api-file-upload) |
| 托管 Agent | `client.agents()` | `client.agents` | [托管 Agent（Harness）](../sandbox-how-to/sandbox-managed-agent.md) |
| 数据面操作 | E2B SDK | E2B SDK | [实例管理与使用](../sandbox-how-to/sandbox-instance-management.md) |
| 计费 | \- | \- | [Sandbox 计费](../../../agent-billing/sandbox-billing.md) |

<a id="错误处理"></a>

<a id="h-sandbox-sdk-errors"></a>

## 错误处理

Java 接口错误抛出 `SandboxApiException`，可通过 `httpStatus()`、`code()`、`requestId()` 和 `getMessage()` 读取；Python 抛出 `SandboxAPIError`，可通过 `status_code`、`code`、`request_id` 和 `str(error)` 读取。

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-java-tab"></a>

Java

<a id="code-code-group-4-java"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.SandboxApiException;

String sandboxId = "your-sandbox-id";

try {
    client.sandboxes().get(sandboxId);
} catch (SandboxApiException e) {
    int httpStatus = e.httpStatus();
    String code = e.code();
    String requestId = e.requestId();
    String message = e.getMessage();
}
```

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
from dashscope.applications.agentstudio.sandbox import SandboxAPIError

sandbox_id = "your-sandbox-id"

try:
    client.sandboxes.get(sandbox_id)
except SandboxAPIError as error:
    print(error.status_code, error.code, error.request_id, str(error))
```

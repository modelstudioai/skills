---
source_url: https://help.aliyun.com/zh/model-studio/sandbox-managed-agent
---

# 托管 Agent（Harness）

通过 DashScope Java SDK 启动 DeepSeek Harness 或 OpenClaw，管理会话、对话轮次和事件订阅。

DashScope Java SDK 可在 Sandbox 中启动托管 Agent，自动创建或复用模版、分配实例，并等待 Harness 服务和默认会话就绪。当前支持 DeepSeek Harness 和 OpenClaw。

<a id="前提条件"></a>

<a id="h-sandbox-agent-prereq"></a>

## 前提条件

-   已完成[SDK](../sandbox-start-using/sandbox-dashscope-sdk.md)中的客户端配置。
-   如需实际对话，准备模型 Endpoint 和 API Key。模型配置独立于平台配置，不复用 `BailianSandboxClient` 的 API Key；仅启动 Agent 时可以不配置。

<a id="快速开始"></a>

<a id="h-sandbox-agent-quick-start"></a>

## 快速开始

以下示例启动 DeepSeek Harness，提交一轮对话，然后释放 Agent：

<a id="code-block"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.LaunchRequest;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.ModelConfig;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.SessionHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.TurnHandle;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.TurnResult;

ModelConfig model = ModelConfig.builder()
        .baseUrl("https://dashscope.aliyuncs.com/compatible-mode/v1")
        .modelId("qwen3.7-plus")
        .apiKey(System.getenv("DASHSCOPE_API_KEY"))
        .build();

LaunchRequest request = LaunchRequest.deepSeek()
        .modelConfig(model)
        .runtimeBudget(Duration.ofMinutes(30))
        .build();

AgentHandle agent = client.agents().launch(request, Duration.ofMinutes(10));

SessionHandle session = agent.defaultSession();
TurnHandle turn = session.submit("你好", Duration.ofSeconds(120));
TurnResult result = turn.awaitResult(Duration.ofMinutes(3));

agent.release().awaitInfo(Duration.ofMinutes(3));
```

`launch()` 返回 READY 的 `AgentHandle`；`runtimeBudget` 是远端实例运行预算，`launch()` 的 `Duration` 是本地等待时间。`submit()` 的 `Duration` 是轮次执行期限，`awaitResult()` 的 `Duration` 是本地等待时间。将 `deepSeek()` 换成 `openClaw()` 可启动 OpenClaw。仅启动 Agent 时可省略 `modelConfig(...)`；实际对话需要模版或镜像已有可用模型配置。

<a id="异步启动与事件订阅"></a>

<a id="h-sandbox-agent-async"></a>

## 异步启动与事件订阅

<a id="code-block-2"></a>

```java
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.AgentsClient;
import com.alibaba.dashscope.applications.agentstudio.sandbox.agent.EventSubscription;

AgentsClient.LaunchOperation op = client.agents().launchAsync(request);
AgentHandle agent = op.await(Duration.ofMinutes(10));

long cursor;
try (EventSubscription subscription = agent.defaultSession()
        .submit("你好")
        .subscribe(0, event -> System.out.print(event.at("/payload/delta").asText()))) {
    subscription.completion().toCompletableFuture().get();
    cursor = subscription.lastSequence();
}

agent.release().awaitInfo(Duration.ofMinutes(3));
```

`launchAsync()` 返回创建回执，`op.await(wait)` 等到 READY。`subscribe(afterSequence, listener)` 从指定序号续读事件，`lastSequence()` 返回本次最后序号，供下次订阅传入。关闭订阅不会取消轮次。

<a id="web-ui"></a>

<a id="h-sandbox-agent-webui"></a>

## Web UI

需要打开 DeepSeek Harness 或 OpenClaw 的原生 Web UI 时，见 [Harness 原生 Web UI](sandbox-web-ui.md)：包含打开预览、获取本机入口、Sandbox/模板 ID、模型配置与 OpenClaw 配对、头像元数据和关闭清理。

<a id="更多"></a>

<a id="h-sandbox-agent-more"></a>

## 更多

-   托管 Agent 的完整接口参数见[托管 Agent API](../../../../application-api-reference/sandbox-api/sandbox-api-agent.md)。
-   错误处理见[SDK](../sandbox-start-using/sandbox-dashscope-sdk.md#h-sandbox-sdk-errors)。
-   计费：见 [Sandbox 计费](../../../agent-billing/sandbox-billing.md)。

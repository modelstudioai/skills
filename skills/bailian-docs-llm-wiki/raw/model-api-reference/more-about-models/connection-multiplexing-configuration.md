---
source_url: https://help.aliyun.com/zh/model-studio/connection-multiplexing-configuration
---

# DashScope SDK连接复用配置

在调用大模型服务时，高并发场景下可能会出现请求超时、资源消耗大等问题。为解决这些问题，可通过连接复用优化网络连接的使用效率。

<a id="连接复用"></a>

<a id="e5b80389damks"></a>

## 连接复用

DashScope SDK 支持通过复用已有的连接来减少资源消耗，提高请求处理效率。

-   **Java SDK**：3.x 起由 SDK 内部的 WebSocket 连接池自动完成连接复用，默认启用，无需手动创建或管理连接。
-   **Python SDK**：支持通过传入自定义 HTTP 客户端实现连接复用，包括同步和异步两种方式。

<a id="java-sdk"></a>

<a id="118335a2de2s2"></a>

## Java SDK

DashScope Java SDK 3.x 起，WebSocket 连接复用由 SDK 内部的连接池（WsConnectionPool）自动完成，默认启用。2.x 中手动创建、持有、传递连接的公开 API（如 `client.wsConnection()`）已在 3.x 删除，您无需也无法再手动管理连接。

连接复用遵循以下规则：

-   **串行复用**：一条物理连接同一时刻只承载一个任务。当新任务需要的连接无法由池内空闲连接满足（如空闲连接数已达上限）时，SDK 会新建 socket，而不是让任务排队等待。
-   **复用条件**：连接复用需同时满足——同一客户端实例；连接 Key 匹配（transport、url、module、options、capacity 完全一致）；连接未超过 keepAlive 有效期；且处于空闲健康状态。
-   **归还时机**：仅在任务正常接收完 task-finished 事件 终态后，连接才会被归还连接池供后续复用。任务未完成就关闭、业务失败或发生连接异常的连接会被直接淘汰，不进入复用池。
-   **例外**：Realtime（`realtime().connect`）与 Qwen Live 每个会话独占一条连接，不经过连接池；听悟实时与 ASR/TTS 使用同一连接池（按模块隔离物理连接），复用规则相同。

<a id="配置参数说明"></a>

<a id="8bda93ef11hjo"></a>

### 配置参数说明

| 参数 | 级别 | 含义 | 配置方式 |
| --- | --- | --- | --- |
| DASHSCOPE\_HTTP\_MAX\_KEEPALIVE\_CONNECTIONS | 客户端 | 连接池空闲连接上限。池内无可复用的空闲连接且已达上限时，新任务直接新建连接，不排队等待。 | 环境变量 |
| DASHSCOPE\_HTTP\_KEEPALIVE\_EXPIRY | 客户端 | 空闲连接的 keepAlive 有效期，超期的连接不再被复用。 | 环境变量 |
| wsQueueCapacity | 请求 | 单条连接的收发队列容量，控制一条连接上待发送、待接收消息的缓冲上限。 | RequestOptions |
| wsPingInterval | 客户端 | WebSocket ping 保活间隔，用于避免 NAT/代理因连接空闲而将其断开。 | builder 方法或环境变量 DASHSCOPE\_WS\_PING\_INTERVAL |

以上参数均未设置时使用 SDK 默认值。

<a id="代码示例"></a>

<a id="9cdd979f382k9"></a>

### 代码示例

运行代码前，请[配置API Key到环境变量](../preparations/get-api-key.md#20b17d4430qvt)并[安装最新版SDK](../preparations/install-sdk.md#75aa2ffbb2afo)。

以下代码示例需要 DashScope Java SDK 3.x 及以上版本，演示了连接自动复用的触发方式：使用同一客户端顺序创建多个识别会话，每个会话正常接收完 task-finished 事件 终态后，其健康连接由连接池自动回收，供下一个会话复用。将示例中的 `{WorkspaceId}` 替换为真实的业务空间 ID，`{YOUR_AUDIO_FILE}` 替换为本机 16 kHz WAV 文件路径。

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.RecognitionSession;
import com.alibaba.dashscope.types.audio.AsrResult;
import com.alibaba.dashscope.types.audio.AsrSessionParams;

import java.io.File;
import java.nio.ByteBuffer;
import java.nio.file.Files;

public class Main {
    // 16 kHz、单声道、16bit PCM 音频每 100ms 约 3200 字节
    static final int chunkBytes = 16000 * 100 / 1000 * 2;

    // 在同一客户端上顺序执行一次识别任务
    static void recognizeOnce(DashScopeClient client, String audioPath) throws Exception {
        try (RecognitionSession session = client.audio().asr().createSession(
                AsrSessionParams.builder()
                        .model("fun-asr-realtime")
                        .format("wav")
                        .sampleRate(16000)
                        .build())) {
            // 发送 run-task 并阻塞等待 task-started
            session.start();
            byte[] audio = Files.readAllBytes(new File(audioPath).toPath());
            for (int i = 0; i * chunkBytes < audio.length; i++) {
                int start = i * chunkBytes;
                int end = Math.min(start + chunkBytes, audio.length);
                session.sendAudioFrame(ByteBuffer.wrap(audio, start, end - start));
                Thread.sleep(100);
            }
            // 发送 finish-task 并阻塞等待 task-finished
            session.stop();
            // 拉取并消费全部识别结果，拼接每个完整句子的文本
            StringBuilder text = new StringBuilder();
            for (AsrResult result : session.results()) {
                AsrResult.Sentence sentence = result.getSentence();
                if (sentence != null && Boolean.TRUE.equals(sentence.getSentenceEnd())) {
                    text.append(sentence.getText());
                }
            }
            System.out.println("识别结果：" + text);
        }
        // try-with-resources 关闭会话：任务已正常接收完 task-finished 事件，
        // 健康的底层连接被归还连接池，供下一个任务复用
    }

    public static void main(String[] args) throws Exception {
        // 同一客户端顺序创建多个会话，正常消费到终态后健康连接自动复用
        try (DashScopeClient client = DashScopeClient.builder()
                // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build()) {
            recognizeOnce(client, "{YOUR_AUDIO_FILE}");
            // 第二次调用复用第一个会话归还的健康连接
            recognizeOnce(client, "{YOUR_AUDIO_FILE}");
        }
        System.exit(0);
    }
}
```

<a id="python-sdk"></a>

<a id="e4956fdf79ycl"></a>

## Python SDK

DashScope Python SDK 支持通过传入自定义 HTTP 客户端（`httpx.Client` / `httpx.AsyncClient`）实现连接复用，提供[HTTP异步](connection-multiplexing-configuration.md#41cb49b5d22i8)（协程）和[HTTP同步](connection-multiplexing-configuration.md#21a3c6f345ipv)两种调用方式。

<a id="http异步调用方式"></a>

<a id="41cb49b5d22i8"></a>

### HTTP异步调用方式

在异步调用场景中，您可以通过 `httpx.AsyncClient` 配合 `httpx.Limits` 实现连接复用。`httpx.Limits` 支持配置连接数限制等参数：

| 参数 | 含义 | 默认值 | 备注 |
| --- | --- | --- | --- |
| max\_connections | 总连接数限制 | None（无限制） | 控制最大连接数。在高并发场景下，适当增加此值可以提高并发能力。 |
| max\_keepalive\_connections | 保持长连接的最大数量 | None（无限制） | 控制连接池中保持活跃的连接数，避免对单一服务端造成过大压力。 |
| keepalive\_expiry | 长连接保活时间 | 5.0（秒） | 空闲长连接的超时时间，超过该时长后自动关闭连接。 |

<a id="代码示例-2"></a>

<a id="3ea96514990hx"></a>

#### 代码示例

运行代码前，请[配置API Key到环境变量](../preparations/get-api-key.md#20b17d4430qvt)并[安装最新版SDK](../preparations/install-sdk.md#75aa2ffbb2afo)。

以下代码示例展示了如何在异步场景下配置连接复用，并调用大模型服务：

<a id="code-block-2"></a>

```python
import asyncio
import httpx
import os
import dashscope

async def main():
    # 配置连接参数
    limits = httpx.Limits(
        max_connections=100,           # 总连接数限制
        max_keepalive_connections=30,  # 保持长连接的最大数量
    )

    # 创建自定义 HTTP 客户端并传入 Client 构造
    async with httpx.AsyncClient(limits=limits) as http_client:
        # 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key = "sk-xxx"
        aclient = dashscope.AsyncClient(
            api_key=os.getenv("DASHSCOPE_API_KEY"),
            http_client=http_client,  # 传入自定义 HTTP 客户端
        )
        response = await aclient.chat.completions.create(
            model='qwen-plus',
            messages=[{"role": "user", "content": '你好，请介绍一下你自己'}],
        )
        print(response)

asyncio.run(main())
```

<a id="http同步调用方式"></a>

<a id="21a3c6f345ipv"></a>

### HTTP同步调用方式

在同步调用场景中，您可以通过 `httpx.Client` 实现连接复用。在同一个 HTTP 客户端内的多次请求会复用底层 TCP 连接，避免重复建立连接的开销。

<a id="代码示例-3"></a>

<a id="e7906b9440daa"></a>

#### 代码示例

运行代码前，请[配置API Key到环境变量](../preparations/get-api-key.md#20b17d4430qvt)并[安装最新版SDK](../preparations/install-sdk.md#75aa2ffbb2afo)。

以下代码示例展示了如何在同步场景下配置连接复用，并调用大模型服务：

<a id="code-block-3"></a>

```python
import httpx
import os
import dashscope

# 使用 with 语句确保 HTTP 客户端正确关闭
with httpx.Client() as http_client:
    # 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key = "sk-xxx"
    client = dashscope.Client(
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        http_client=http_client,  # 传入自定义 HTTP 客户端
    )
    response = client.chat.completions.create(
        model='qwen-plus',
        messages=[{"role": "user", "content": '你好'}],
    )
    print(response)
```

如果需要在多次调用中复用同一个 HTTP 客户端，可以采用以下方式：

<a id="code-block-4"></a>

```python
import httpx
import os
import dashscope

# 创建 HTTP 客户端对象，并配置连接复用参数
http_client = httpx.Client(
    limits=httpx.Limits(
        max_connections=100,          # 总连接数限制
        max_keepalive_connections=30, # 保持长连接的最大数量
    ),
)

# 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 若没有配置环境变量，请用百炼API Key将下行替换为：api_key = "sk-xxx"
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    http_client=http_client,  # 传入自定义 HTTP 客户端
)

try:
    # 多次调用复用同一个 HTTP 客户端
    response1 = client.chat.completions.create(
        model='qwen-plus',
        messages=[{"role": "user", "content": '你好'}],
    )
    print(response1)

    response2 = client.chat.completions.create(
        model='qwen-plus',
        messages=[{"role": "user", "content": '介绍一下你自己'}],
    )
    print(response2)
finally:
    # 确保 HTTP 客户端正确关闭
    http_client.close()
```

<a id="最佳实践"></a>

<a id="7d5ba8ddefncl"></a>

## 最佳实践

-   **Java SDK**：3.x 连接复用由连接池自动完成，无需手动管理连接；高并发场景可通过 `DASHSCOPE_HTTP_MAX_KEEPALIVE_CONNECTIONS`、`DASHSCOPE_HTTP_KEEPALIVE_EXPIRY` 调整空闲连接上限与保活时长，经 NAT/代理部署时建议配置 `wsPingInterval` 保活；确保任务正常接收完 task-finished 事件，连接才能被复用。
-   **Python SDK**：推荐使用 `with` 语句自动管理 HTTP 客户端的生命周期，确保资源正确释放。
-   **选择合适的调用方式**：如果您的应用是异步架构（如使用 asyncio、FastAPI 等），建议使用异步调用方式；如果是传统同步架构，使用同步调用方式即可。

<a id="错误码"></a>

<a id="97e145aeabbwf"></a>

## 错误码

如果模型调用失败（Python SDK 会抛出 `DashScopeError` 异常，HTTP 调用返回报错信息），请参见[错误码](../preparations/error-code.md)进行解决。

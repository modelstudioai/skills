---
source_url: https://help.aliyun.com/zh/model-studio/tts-high-concurrency-best-practices
---

# 语音合成最佳实践

介绍语音合成的文本提交、音频处理、连接与并发资源管理，以及性能评估和问题诊断的最佳实践。

<a id="文本提交与任务控制"></a>

<a id="text-submission"></a>

## 文本提交与任务控制

使用复刻音色或设计音色时，合成请求中的模型须与创建音色时指定的目标模型一致。音色创建要求请参见[音色复刻](voice-customization/voice-cloning-user-guide.md)或[音色设计](voice-customization/voice-design-user-guide.md)。

<a id="文本分段与发送时序"></a>

<a id="text-timing"></a>

### 文本分段与发送时序

Qwen-Audio-TTS、CosyVoice 通过 WebSocket 接入时，收到 `task-started` 后再按顺序发送文本片段。服务端自动对文本分句：完整语句立即合成，不完整语句暂存，直到语句完整或收到 `finish-task` 时再合成。

分段输入时，过长的发送间隔会增加合成总时长；若上一段音频已经播完、下一段文本尚未到达，也会造成播放卡顿。单次文本长度、累计长度和发送间隔限制，请参见 [Qwen-Audio-TTS 客户端事件](../../../../_short/qwen-audio-tts-client-events-26c1ffacfaed1e62.md#h3continuetask)或 [CosyVoice 客户端事件](../../../../_short/cosyvoice-client-events-480a8821d2d60e18.md#h3continuetask)。

> **说明**
>
> 使用 SSML 时，需要一次提交完整的 SSML 文本，不支持分段输入。支持的模型、音色和接口请参见 [SSML 与 LaTeX](ssml-latex-user-guide.md#sl01_constraint_h3)。

<a id="任务完成与取消"></a>

<a id="task-completion"></a>

### 任务完成与取消

通过 WebSocket 原始协议调用 Qwen-Audio-TTS、CosyVoice 时，文本发送完毕后，发送 `finish-task` 通知服务端结束输入，并继续接收音频，直到收到 `task-finished`。不能省略结束通知，否则可能导致语音数据不完整。

需要中断当前轮次合成时，使用取消任务能力；服务端结束当前任务并返回 `task-finished`。各 SDK 与原始协议的使用方式及适用条件请参见[取消任务](realtime-tts-user-guide.md#rt_cancel_h3)。

<a id="音频接收与播放"></a>

<a id="audio-processing"></a>

## 音频接收与播放

<a id="音频接收与保存"></a>

<a id="audio-persistence"></a>

### 音频接收与保存

Qwen-Audio-TTS、CosyVoice 的不同接入方式返回音频的形式不同：

-   **HTTP 非流式输出**：从 `output.audio.url` 获取完整音频文件。URL 有效期为 24 小时，需要及时下载保存；过期后可重新合成。
-   **HTTP SSE 流式输出**：`output.audio.data` 为 Base64 编码的音频片段，按接收顺序解码并追加到同一文件。返回字段请参见 [Qwen-Audio-TTS HTTP API](../../../../_short/qwen-audio-tts-http-api-ee05f9b13900b687.md#0e1c44902ea1e)和 [CosyVoice HTTP API](../../../../_short/cosyvoice-tts-http-api-63e05680db50f996.md#0e1c44902ea1e)。
-   **WebSocket 原始协议**：通过 `binary` 通道接收音频，文本事件用于传递句子等信息。具体交互请参见 [Qwen-Audio-TTS WebSocket API](../../../../_short/qwen-audio-tts-websocket-api-6f9e2d20cf04ea96.md#62149ca39bx2i)和 [CosyVoice WebSocket API](../../../../_short/cosyvoice-websocket-api-5929268331632771.md#62149ca39bx2i)。

<a id="音频格式与播放器适配"></a>

<a id="audio-playback"></a>

### 音频格式与播放器适配

保存完整音频文件时，请求中的音频格式应与文件后缀一致，并确认播放器支持对应的格式和采样率。流式播放异常时，可先将音频流保存为完整文件：若文件也无法播放，检查格式与播放器；若文件能正常播放，则检查播放实现是否支持流式音频，例如 ffmpeg、pyaudio、AudioFormat、MediaSource 等。

流式返回 WAV 时，文件头可能无法反映最终音频长度。如需准确的时长信息，可将 `format` 设为 `pcm`，接收完整音频后添加包含实际长度的 WAV 文件头。

<a id="回调与播放调度"></a>

<a id="audio-callback"></a>

### 回调与播放调度

实时合成的回调运行在 WebSocket 线程，阻塞性业务逻辑会影响音频数据接收。可将音频写入独立缓冲区，在其他线程中处理。播放卡顿时，还需检查文本发送速度和网络稳定性；网络波动可能导致音频传输中断或延迟。

<a id="连接与并发资源管理"></a>

<a id="engineering-resources"></a>

## 连接与并发资源管理

<a id="连接复用与任务隔离"></a>

<a id="connection-reuse"></a>

### 连接复用与任务隔离

通过原始 WebSocket 协议调用 Qwen-Audio-TTS、CosyVoice 时，同一连接可顺序处理多轮合成。收到本轮 `task-finished` 后，必须使用新的 `task_id` 发送 `run-task`，再按该系列的流程发送文本；取消任务后也按此流程复用连接。

对于 Qwen-Audio-TTS、CosyVoice、Sambert，任务结束后空闲 60 秒会自动断开连接。长时间空闲后的调用应按重新建连的情况评估。

使用 Python SDK 的 `client.audio.tts.connect` 时，会话在任务结束或取消后默认关闭底层连接。需要复用连接时，可先通过 `client.ws_connection()` 创建共享连接，再以 `connection=` 传入会话；共享连接由调用方通过 `WsConnection.close` 关闭。

<a id="鉴权身份与隔离范围"></a>

<a id="鉴权与多-api-key"></a>

<a id="authentication"></a>

### 鉴权身份与隔离范围

API Key 仅在 WebSocket 建连握手时通过 `Authorization` 请求头进行鉴权，后续 `run-task` 消息不携带 API Key。连接复用期间，修改参数或全局配置中的 API Key 不会改变该连接的鉴权身份，可能导致身份、配额或计费归属与预期不一致。

<a id="sec-tabs"></a>

<a id="java-sdk"></a>

<a id="java-sdk-h4"></a>

#### Java SDK

Java 3.x 中，不同 API Key 应创建各自独立的 `DashScopeClient`，同一客户端始终使用构建时设置的 API Key。底层 WebSocket 连接由 SDK 内部连接池复用，复用期间修改 API Key 配置不会改变既有连接的鉴权身份。

<a id="python-sdk"></a>

<a id="python-sdk-h4"></a>

#### Python SDK

Python 应在创建池前设置 `dashscope.api_key`。池初始化时建立的连接沿用握手时的 API Key，`borrow_synthesizer` 不提供 API Key 参数。`SpeechSynthesizerObjectPool` 是进程内单例，多 API Key 应按进程隔离。

<a id="并发与资源规划"></a>

<a id="配置并发与资源池"></a>

<a id="concurrency"></a>

### 并发与资源规划

<a id="适用范围"></a>

<a id="scope"></a>

对象池通过保留合成对象及其 WebSocket 连接，减少反复创建对象、TCP/TLS 握手和协议升级的开销。支持的模型系列和 SDK 如下：

-   **Qwen-Audio-TTS、CosyVoice**：Python 对象池；Java SDK 3.x 通过共享客户端与 SDK 内部连接池复用连接，无需自建对象池。
-   **Sambert**：Java SDK 3.x 通过共享客户端复用连接，Python SDK 未提供对应的对象池封装。

根据预期同时运行的任务数和服务器规格配置资源池。模型限流按主账号统计，RAM 用户、业务空间和 API Key 共享主账号的额度；各模型的调用频率和并发限制请参见[限流](../../../get-started-with-models/rate-limit.md)。

对象池容量可从峰值并发数的 1.5～2 倍开始配置，并根据实际负载调整。 Python 池内对象全部借出后，仍可能创建额外对象；这些对象在使用时需要新建连接。

<a id="sec-tabs-2"></a>

<a id="服务器配置参考"></a>

<a id="服务器配置参考-h4"></a>

#### 服务器配置参考

<a id="服务器配置参考-h4-2"></a>

<a id="server-reference"></a>

以下为仅运行相应语音合成服务时的阿里云服务器参考配置。单机并发数指同一时刻运行的合成任务数，可根据实际负载调整配置。

表中的“连接池配置”同时作为 `DASHSCOPE_CONNECTION_POOL_SIZE`、`DASHSCOPE_MAXIMUM_ASYNC_REQUESTS` 和 `DASHSCOPE_MAXIMUM_ASYNC_REQUESTS_PER_HOST` 的参考值，即三项均设为 2000；对象池容量（Java 为并发上限）使用对应示例的环境变量配置。

| 系列 | 阿里云服务器规格 | 单机并发数 | 对象池容量 | 连接池配置 |
| --- | --- | --- | --- | --- |
| CosyVoice | 4 vCPU / 8 GiB | 100 | 500 | 2000 |
| CosyVoice | 8 vCPU / 16 GiB | 150 | 500 | 2000 |
| CosyVoice | 16 vCPU / 32 GiB | 200 | 500 | 2000 |
| Sambert | 4 vCPU / 8 GiB | 600 | 1200 | 2000 |

<a id="java-资源池参数"></a>

<a id="java-资源池参数-h4"></a>

#### Java 资源池参数

<a id="java-参数-h4"></a>

<a id="pool-settings"></a>

SDK 环境变量应在 Java 进程启动前设置。下列前 3 项是 SDK 配置，后面的对象池容量变量由示例代码自定义：

| 环境变量 | 默认值 | 说明 |
| --- | --- | --- |
| `DASHSCOPE_CONNECTION_POOL_SIZE` | 32 | 底层 OkHttp 空闲连接池的配置。 |
| `DASHSCOPE_MAXIMUM_ASYNC_REQUESTS` | 32 | 底层异步请求调度的最大请求数。 |
| `DASHSCOPE_MAXIMUM_ASYNC_REQUESTS_PER_HOST` | 32 | 底层异步请求调度的单主机最大请求数。 |
| `COSYVOICE_OBJECTPOOL_SIZE` | 500 | 本文 Qwen-Audio-TTS/CosyVoice Java 示例的并发上限（线程池大小），不是 SDK 内置参数。 |
| `SAMBERT_OBJECTPOOL_SIZE` | 500 | 本文 Sambert Java 示例的并发上限（线程池大小），不是 SDK 内置参数。 |

本文 Java 示例通过固定大小的线程池限制并发；达到上限后，新的合成任务将排队等待。合成任务结束后会话关闭，底层 WebSocket 连接由 SDK 连接池自动回收复用。

<a id="对象生命周期"></a>

<a id="应用于生产环境"></a>

<a id="production"></a>

<a id="资源管理"></a>

<a id="resources"></a>

### 对象生命周期

配置 API Key 和接入地址后，创建共享客户端（Java）或对象池（Python），供业务任务使用。

<a id="object-configuration"></a>

<a id="object-cleanup"></a>

<a id="sec-tabs-3"></a>

<a id="java-sdk-2"></a>

<a id="java-sdk-2-h4"></a>

#### Java SDK

1.  进程启动时创建共享的 `DashScopeClient`（线程安全），并按并发上限初始化线程池；不同 API Key 使用各自独立的客户端。
2.  每次合成任务新建 `SynthesisSession`（`createSession`）：`start` 建连后 `sendText` 发送文本，`stop` 结束输入，通过 `audioChunks()` 或监听器接收音频；会话结束后不可复用，底层连接由 SDK 连接池回收。
3.  任务正常或失败结束时，通过 try-with-resources 关闭会话即可，无需手动归还或废弃对象。
4.  进程退出前调用 `DashScopeClient` 的 `close()`，释放连接池资源。

Java 中，会话随任务创建与关闭，连接复用由 SDK 内部连接池完成；空闲连接在超时后自动释放。

<a id="python-sdk-2"></a>

<a id="python-sdk-2-h4"></a>

#### Python SDK

1.  调用 `borrow_synthesizer` 借用对象，传入模型、音色、格式和回调。
2.  调用 `call` 或 `streaming_call` 执行合成。
3.  任务正常完成后，调用 `return_synthesizer` 归还对象；未完成或失败时，调用对象的 `close()`，不得直接归还。
4.  所有任务结束后，调用 `shutdown()`，释放对象池资源。

<a id="返回-invalid-action-run-task-please-follow-the-protocol"></a>

<a id="issue-4"></a>

客户端异常中断任务后，服务端可能仍认为上一轮任务正在执行。此时复用连接发送新的 `run-task` 会造成协议顺序错误（`Invalid action('run-task')! Please follow the protocol!`）。应关闭连接并废弃该对象，再新建连接执行后续任务。

<a id="业务流量平稳-但-tcp-连接数持续上升"></a>

<a id="issue-1"></a>

频繁创建合成对象而未关闭旧连接，会使连接数持续增长，增加服务器资源开销。检查任务结束后是否正确归还对象，以及不再使用的连接是否关闭。

<a id="对象池调用示例"></a>

<a id="示例代码"></a>

<a id="examples"></a>

## 对象池调用示例

<a id="准备工作"></a>

<a id="prerequisites"></a>

-   [获取 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)并配置 `DASHSCOPE_API_KEY`，使用与调用地域对应的 API Key。
-   将示例中的 `{WorkspaceId}` 替换为对应地域的业务空间 ID，并按地域设置 WebSocket 地址。

<a id="sec-tabs-4"></a>

<a id="java-sdk-3"></a>

<a id="java-sdk-3-h4"></a>

#### Java SDK

-   **Qwen-Audio-TTS、CosyVoice**：DashScope Java SDK 3.0.0 及以上版本。
-   **Sambert**：DashScope Java SDK 3.0.0 及以上版本。

Java 示例通过 Maven 或 Gradle 配置依赖（`the-latest-version` 替换为最新版本号）：

<a id="fig-code-group"></a>

<a id="fig-code-group-maven-tab"></a>

Maven

<a id="code-code-group-maven"></a>

```xml
<dependencies>
    <dependency>
        <groupId>com.alibaba</groupId>
        <artifactId>dashscope-sdk-java</artifactId>
        <version>the-latest-version</version>
    </dependency>
</dependencies>
```

<a id="fig-code-group-gradle-tab"></a>

Gradle

<a id="code-code-group-gradle"></a>

```groovy
dependencies {
    implementation 'com.alibaba:dashscope-sdk-java:the-latest-version'
}
```

<a id="python-sdk-3"></a>

<a id="python-sdk-3-h4"></a>

#### Python SDK

Qwen-Audio-TTS、CosyVoice 的对象池需要 DashScope Python SDK 2.0.1 及以上版本：

<a id="code-block"></a>

```bash
pip install "dashscope>=2.0.1"
```

<a id="sec-tabs-5"></a>

<a id="qwen-audio-tts-cosyvoice"></a>

<a id="qwen-audio-tts-cosyvoice-h4"></a>

#### Qwen-Audio-TTS/CosyVoice

<a id="synthesis-pools"></a>

以下示例使用 qwen-audio-3.1-tts-flash 和 `longanhuan_v3.1`，并发执行 3 次合成。使用 CosyVoice 时，可将模型和音色分别改为 cosyvoice-v3-flash 和 `longanyang`；其他模型选择与音色要求参见[实时语音合成](realtime-tts-user-guide.md#4a43cc1bb7kxg)。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.SynthesisSession;
import com.alibaba.dashscope.types.audio.TtsSessionParams;
import java.io.FileOutputStream;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.*;

public class ConcurrentTts {
    // 每个任务：新建会话→发送文本→结束输入→拉取音频→写入本地文件
    static void synthesize(DashScopeClient client, int index) throws Exception {
        try (FileOutputStream audio = new FileOutputStream("output_" + index + ".mp3")) {
            // 每次合成前新建会话（会话结束后不可复用；底层WebSocket连接由SDK连接池回收复用）
            try (SynthesisSession session = client.audio().tts().createSession(
                    TtsSessionParams.builder()
                            .model("qwen-audio-3.1-tts-flash")
                            .voice("longanhuan_v3.1")
                            .format("mp3")
                            .sampleRate(24000)
                            .build())) {
                // 建立WebSocket连接，等待task-started
                session.start();
                // 发送文本（阻塞返回，音频数据先在会话内缓冲）
                session.sendText("你好，欢迎使用阿里云百炼。");
                // 结束输入并等待剩余音频返回
                session.stop();
                // 拉取模式：逐块取出音频数据
                for (byte[] chunk : session.audioChunks()) {
                    audio.write(chunk, 0, chunk.length);
                }
            }
        }
    }

    public static void main(String[] args) throws Exception {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        int poolSize = Integer.parseInt(System.getenv().getOrDefault("COSYVOICE_OBJECTPOOL_SIZE", "500"));
        // 示例并发执行3次合成；生产环境将线程池大小设为预期并发上限
        ExecutorService executor = Executors.newFixedThreadPool(Math.min(3, poolSize));
        // 共享客户端：线程安全，内部OkHttp连接池复用底层WebSocket连接
        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            List<Future<?>> futures = new ArrayList<>();
            for (int i = 0; i < 3; i++) {
                final int index = i;
                futures.add(executor.submit(() -> {
                    try { synthesize(client, index); }
                    catch (Exception e) { throw new RuntimeException(e); }
                }));
            }
            for (Future<?> future : futures) { future.get(60, TimeUnit.SECONDS); }
        } finally {
            executor.shutdownNow();
        }
    }
}
```

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import os
import threading
from concurrent.futures import ThreadPoolExecutor
import dashscope
from dashscope.audio.tts_v2 import SpeechSynthesizerObjectPool, ResultCallback, AudioFormat

dashscope.api_key = os.environ["DASHSCOPE_API_KEY"]
dashscope.base_websocket_api_url = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference"
pool = SpeechSynthesizerObjectPool(max_size=3)

def synthesize(index):
    done = threading.Event()
    errors = []
    with open(f"output_{index}.mp3", "wb") as audio:
        class Callback(ResultCallback):
            def on_data(self, data: bytes):
                audio.write(data)

            def on_complete(self):
                done.set()

            def on_error(self, message):
                errors.append(message)
                done.set()

        synthesizer = pool.borrow_synthesizer(
            model="qwen-audio-3.1-tts-flash",
            voice="longanhuan_v3.1",
            format=AudioFormat.MP3_24000HZ_MONO_256KBPS,
            callback=Callback(),
        )
        successful = False
        try:
            synthesizer.streaming_call("你好，欢迎使用阿里云百炼。")
            synthesizer.streaming_complete(60000)
            if not done.wait(60):
                raise TimeoutError("Synthesis timed out")
            if errors:
                raise RuntimeError(errors[0])
            successful = True
        finally:
            if successful:
                pool.return_synthesizer(synthesizer)
            else:
                synthesizer.close()

try:
    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(synthesize, range(3)))
finally:
    pool.shutdown()
```

<a id="sambert"></a>

<a id="sambert-h4"></a>

#### Sambert

<a id="sambert-java"></a>

以下示例共享一个客户端，并发执行 3 次流式合成，分别保存为 `sambert_0.mp3`、`sambert_1.mp3` 和 `sambert_2.mp3`。

<a id="code-block-2"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;
import com.alibaba.dashscope.types.common.ResponseStream;

import java.io.FileOutputStream;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.HashMap;
import java.util.concurrent.*;

public class ConcurrentSambert {
    // 每个任务：流式合成，逐块写入本地文件
    static void synthesize(DashScopeClient client, int index, String text) throws Exception {
        // 时间戳开关通过parameters透传
        Map<String, Object> parameters = new HashMap<>();
        parameters.put("word_timestamp_enabled", true);
        parameters.put("phoneme_timestamp_enabled", true);
        try (FileOutputStream audio = new FileOutputStream("sambert_" + index + ".mp3")) {
            // 流式调用：Sambert走HTTP路径，边生成边返回音频块
            try (ResponseStream<byte[]> stream = client.audio().tts().stream(
                    TtsSynthesizeParams.builder()
                            .model("sambert-zhichu-v1")
                            .text(text)
                            .format("mp3")
                            .parameters(parameters)
                            .build())) {
                for (byte[] chunk : stream) {
                    if (chunk == null || chunk.length == 0) {
                        continue;
                    }
                    audio.write(chunk, 0, chunk.length);
                }
            }
        }
    }

    public static void main(String[] args) throws Exception {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        int poolSize = Integer.parseInt(System.getenv().getOrDefault("SAMBERT_OBJECTPOOL_SIZE", "500"));
        // 示例并发执行3次合成；生产环境将线程池大小设为预期并发上限
        ExecutorService executor = Executors.newFixedThreadPool(Math.min(3, poolSize));
        // 共享客户端：线程安全，内部连接池复用底层连接
        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            String[] texts = {"床前明月光，疑似地上霜。", "举头望明月，低头思故乡。", "你好，欢迎使用阿里云百炼。"};
            List<Future<?>> futures = new ArrayList<>();
            for (int i = 0; i < texts.length; i++) {
                final int index = i;
                futures.add(executor.submit(() -> {
                    try { synthesize(client, index, texts[index]); }
                    catch (Exception e) { throw new RuntimeException(e); }
                }));
            }
            Exception failure = null;
            for (Future<?> future : futures) {
                try { future.get(60, TimeUnit.SECONDS); }
                catch (ExecutionException | TimeoutException e) { failure = e; }
            }
            if (failure != null) { throw failure; }
        } finally {
            executor.shutdownNow();
        }
    }
}
```

<a id="性能评估与问题诊断"></a>

<a id="预热与耗时统计"></a>

<a id="warm-up"></a>

<a id="常见问题"></a>

<a id="troubleshooting"></a>

## 性能评估与问题诊断

<a id="accordion-连接预热与启动恢复"></a>

连接预热与启动恢复

<a id="connection-warmup"></a>

<a id="服务启动或网络恢复后任务变慢"></a>

<a id="issue-3"></a>

Python 对象池初始化时会建立连接；Java 3.x 的 `SynthesisSession` 在首次 `start()` 时才建立连接，因此 Java 连接预热需要实际执行合成请求。

服务启动或网络恢复后先执行预热调用，逐步提高并发。性能测试前，可按目标并发持续预热（例如 1～2 分钟），待连接稳定复用后再采集数据。 逐步提高并发可避免同时建立大量 WebSocket 连接造成阻塞。

<a id="accordion-延迟与实时率评估"></a>

延迟与实时率评估

<a id="latency"></a>

首次调用包含 WebSocket 建连开销，应与复用连接后的首包延迟和任务总耗时分别统计。也可通过实时率（RTF，合成总耗时 / 音频时长）评估合成速度。

SDK 侧首包延迟包含建连和网络传输等耗时，不等同于纯模型推理耗时。Qwen-Audio-TTS/CosyVoice 的 Python 对象可通过 `get_first_package_delay()` 获取首包延迟，并通过 `get_last_request_id()` 获取请求 ID，用于关联请求日志。Java 通过 `SynthesisSession` 的 `getRequestId()` 与 `getFirstPackageDelay()` 获取请求 ID 与首包延迟。

<a id="accordion-对象池借用等待与超时"></a>

对象池借用等待与超时

<a id="任务出现额外等待或超时"></a>

<a id="issue-2"></a>

Java 线程池达到大小上限后，新的合成任务会排队等待。检查线程池大小及任务完成情况，避免任务因排队而增加耗时。

<a id="accordion-请求尖峰与限流"></a>

请求尖峰与限流

<a id="业务流量平稳-但调用量出现尖峰"></a>

<a id="issue-5"></a>

服务启动、网络中断或大量服务端错误后，集中重连可能使任务积压；连接恢复后，积压任务同时提交又会形成调用尖峰，并可能触发账号限流。

检查尖峰前是否出现网络异常或大量服务端错误，例如 `Requests rate limit exceeded, please try again later.`。 控制启动和恢复阶段的并发量。Java 可通过线程池大小限制同时执行的合成任务数。

核对账号限流额度；需要提额时，按[限流](../../../get-started-with-models/rate-limit.md)中的流程申请。 根据实际负载调整服务器配置或增加机器数。

<a id="accordion-网络带宽与服务器负载"></a>

网络带宽与服务器负载

<a id="所有任务都随并发增加而变慢"></a>

<a id="issue-6"></a>

检查网络带宽是否达到上限，以及实际并发数是否过高，再根据业务负载调整并发量或服务器配置。

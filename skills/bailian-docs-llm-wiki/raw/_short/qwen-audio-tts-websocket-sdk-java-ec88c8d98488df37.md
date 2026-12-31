---
source_url: https://help.aliyun.com/zh/model-studio/qwen-audio-tts-websocket-sdk-java
---

# Qwen-Audio-TTS Java SDK

使用 CosyVoice 时，请参见 [CosyVoice Java SDK](cosyvoice-websocket-sdk-java-a4920147be4869ef.md)。

<a id="前提条件"></a>

## 前提条件

-   [安装 Java SDK](../model-api-reference/preparations/install-sdk.md)
-   [获取并配置 API Key](../model-api-reference/preparations/get-api-key.md)

<a id="接口地址"></a>

<a id="model-qwen-audio-tts-h2-3r8w6k1j"></a>

<a id="shared-1"></a>

### 接口地址

<a id="model-cosyvoice-h2-3r8w6k1j"></a>

3.x SDK 的 WebSocket 接口地址由 SDK 根据业务空间（Workspace ID）与地域自动推导，无需手动设置。如需切换到其他地域，请修改 `DashScopeClient.builder()` 的 `.region()` 为对应地域。

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

`wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/inference`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

`wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/inference`

调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

> **重要**
>
> 阿里云百炼为华北2（北京）、新加坡地域推出了业务空间专属域名，能够为推理请求提供卓越的性能和更高的稳定性，建议迁移至新域名：
>
> -   华北2（北京）地域：从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
> -   新加坡地域：从 `dashscope-intl.aliyuncs.com` 迁移至 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

<a id="快速开始"></a>

## 快速开始

示例使用北京。将代码中的 `{WorkspaceId}` 替换为实际的[业务空间 ID](../application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md)。运行后，音频保存到当前目录的 `output.mp3`。

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.SynthesisSession;
import com.alibaba.dashscope.types.audio.TtsSessionParams;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;

public class Main {
    // 模型
    private static String model = "qwen-audio-4-tts";
    // 音色
    private static String voice = "longanhuan_v4";

    public static void streamAudioDataToSpeaker() {
        try (DashScopeClient client = DashScopeClient.builder()
                     // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                     .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                     // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                     .workspace("{WorkspaceId}")
                     .region("cn-beijing")
                     .build();
             // 创建语音合成会话（WebSocket双工；首个start()时才建立连接）
             SynthesisSession session = client.audio().tts().createSession(
                     TtsSessionParams.builder()
                             .model(model) // 模型
                             .voice(voice) // 音色
                             .format("mp3")
                             .sampleRate(24000)
                             .build())) {
            // 建立WebSocket连接，等待task-started
            session.start();
            // 发送完整文本（阻塞返回，音频数据先在会话内缓冲）
            session.sendText("今天天气怎么样？");
            // 发送finish-task并等待task-finished
            session.stop();
            // 拉取模式：阻塞式逐块取出音频数据
            ByteArrayOutputStream audio = new ByteArrayOutputStream();
            for (byte[] chunk : session.audioChunks()) {
                audio.write(chunk, 0, chunk.length);
            }
            // 将音频数据保存到本地文件"output.mp3"中
            File file = new File("output.mp3");
            // 首次发送文本时需建立 WebSocket 连接，因此首包延迟会包含连接建立的耗时
            System.out.println(
                    "[Metric] requestId为："
                            + session.getRequestId()
                            + "首包延迟（毫秒）为："
                            + (session.getFirstPackageDelay() == null ? -1 : session.getFirstPackageDelay().toMillis()));
            try (FileOutputStream fos = new FileOutputStream(file)) {
                fos.write(audio.toByteArray());
            } catch (IOException e) {
                throw new RuntimeException(e);
            }
        }
        // try-with-resources结束时自动关闭会话与WebSocket连接
    }

    public static void main(String[] args) {
        streamAudioDataToSpeaker();
        System.exit(0);
    }
}
```

<a id="qwen-audio-tts"></a>

<a id="model-qwen-audio-tts-6bc2d05715bdk"></a>

<a id="示例代码"></a>

<a id="model-cosyvoice-6bc2d05715bdk"></a>

<a id="示例代码-2"></a>

### Qwen-Audio-TTS

SDK提供了语音合成的关键接口，支持以下几种调用方式：

-   非流式调用：阻塞式，一次性发送完整文本，直接返回完整音频。适合短文本语音合成场景。
-   单向流式调用：非阻塞式，一次性发送完整文本，通过回调函数接收音频数据（可能分片）。适用于对实时性要求高的短文本语音合成场景。
-   双向流式调用：非阻塞式，可分多次发送文本片段，通过回调函数实时接收增量合成的音频流。适合实时性要求高的长文本语音合成场景。

更多示例，请参见[GitHub](https://github.com/aliyun/alibabacloud-bailian-speech-demo)。

<a id="sec-tabs-2"></a>

<a id="非流式调用"></a>

<a id="非流式调用-h4"></a>

#### 非流式调用

<a id="model-qwen-audio-tts-82d9324616ifx"></a>

<a id="model-cosyvoice-82d9324616ifx"></a>

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6892567871/CAEQURiBgIDHpsn4phkiIDQ0ZGE2OTk3NmY5NTRhNDVhZDQwNWE3ZGZiMzk4Yjk54709861_20241015153444.149.svg)

发送的文本长度不得超过20000字符。

> **重要**
>
> 每次合成前，需要新建`SynthesisSession`实例（会话结束后不可复用，可通过`createSession`再次创建）。

<a id="code-block-2"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.SynthesisSession;
import com.alibaba.dashscope.types.audio.TtsSessionParams;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;

public class Main {
    // 模型
    private static String model = "qwen-audio-4-tts";
    // 音色
    private static String voice = "longanhuan_v4";

    public static void streamAudioDataToSpeaker() {
        try (DashScopeClient client = DashScopeClient.builder()
                     // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                     // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                     .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                     // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                     .workspace("{WorkspaceId}")
                     .region("cn-beijing")
                     .build();
             // 创建语音合成会话（WebSocket双工；首个start()时才建立连接）
             SynthesisSession session = client.audio().tts().createSession(
                     TtsSessionParams.builder()
                             .model(model) // 模型
                             .voice(voice) // 音色
                             .format("mp3")
                             .sampleRate(24000)
                             .build())) {
            // 建立WebSocket连接，等待task-started
            session.start();
            // 发送完整文本（阻塞返回，音频数据先在会话内缓冲）
            session.sendText("今天天气怎么样？");
            // 发送finish-task并等待task-finished
            session.stop();
            // 拉取模式：阻塞式逐块取出音频数据
            ByteArrayOutputStream audio = new ByteArrayOutputStream();
            for (byte[] chunk : session.audioChunks()) {
                audio.write(chunk, 0, chunk.length);
            }
            // 将音频数据保存到本地文件"output.mp3"中
            File file = new File("output.mp3");
            // 首次发送文本时需建立 WebSocket 连接，因此首包延迟会包含连接建立的耗时
            System.out.println(
                    "[Metric] requestId为："
                            + session.getRequestId()
                            + "首包延迟（毫秒）为："
                            + (session.getFirstPackageDelay() == null ? -1 : session.getFirstPackageDelay().toMillis()));
            try (FileOutputStream fos = new FileOutputStream(file)) {
                fos.write(audio.toByteArray());
            } catch (IOException e) {
                throw new RuntimeException(e);
            }
        }
        // try-with-resources结束时自动关闭会话与WebSocket连接
    }

    public static void main(String[] args) {
        streamAudioDataToSpeaker();
        System.exit(0);
    }
}
```

<a id="单向流式调用"></a>

<a id="单向流式调用-h4"></a>

#### 单向流式调用

<a id="model-qwen-audio-tts-cc2a504f344s2"></a>

<a id="model-cosyvoice-cc2a504f344s2"></a>

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6892567871/CAEQVRiBgMCfo..hrBkiIGEyMjNkZjVlMWZiYzRhZDU4ZjEyZjdjMmMzYjM1YzMz4709861_20241015153444.149.svg)

发送的文本长度不得超过20000字符。

> **重要**
>
> 每次合成前，需要新建`SynthesisSession`实例（会话结束后不可复用，可通过`createSession`再次创建）。

<a id="code-block-3"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.SynthesisListener;
import com.alibaba.dashscope.resources.audio.SynthesisSession;
import com.alibaba.dashscope.types.audio.TtsSessionParams;
import com.fasterxml.jackson.databind.JsonNode;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.concurrent.CountDownLatch;

class TimeUtils {
    private static final DateTimeFormatter formatter =
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss.SSS");

    public static String getTimestamp() {
        return LocalDateTime.now().format(formatter);
    }
}

public class Main {
    // 模型
    private static String model = "qwen-audio-4-tts";
    // 音色
    private static String voice = "longanhuan_v4";

    public static void streamAudioDataToSpeaker() {
        CountDownLatch latch = new CountDownLatch(1);

        try (DashScopeClient client = DashScopeClient.builder()
                     // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                     // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                     .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                     // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                     .workspace("{WorkspaceId}")
                     .region("cn-beijing")
                     .build();
             // 创建语音合成会话
             SynthesisSession session = client.audio().tts().createSession(
                     TtsSessionParams.builder()
                             .model(model) // 模型
                             .voice(voice) // 音色
                             .format("mp3")
                             .sampleRate(24000)
                             .build())) {
            // 实现回调接口SynthesisListener，注册监听器后音频与事件通过回调异步传递
            session.setListener(new SynthesisListener() {
                @Override
                public void onAudio(byte[] audio) {
                    // 此处实现保存音频数据到本地的逻辑
                    System.out.println(TimeUtils.getTimestamp() + " 收到音频");
                }

                @Override
                public void onEvent(JsonNode event) {
                    // 获取输出信息，包含事件类型和原始文本
                    JsonNode output = event.path("payload").path("output");
                    if (output.has("type")) {
                        System.out.println("事件类型: " + output.get("type").asText()
                                + ", 原始文本: " + (output.has("original_text") ? output.get("original_text").asText() : ""));
                    }
                }

                @Override
                public void onComplete() {
                    System.out.println(TimeUtils.getTimestamp() + " 收到Complete，语音合成结束");
                    latch.countDown();
                }

                @Override
                public void onError(Throwable error) {
                    System.out.println("出现异常：" + error.toString());
                    latch.countDown();
                }
            });
            // 建立WebSocket连接，等待task-started
            session.start();
            // 非阻塞发送完整文本，二进制音频通过onAudio回调实时返回
            session.sendText("今天天气怎么样？");
            // 发送finish-task并等待task-finished
            session.stop();
            // 等待回调全部派发完成
            latch.await();
            // 首次发送文本时需建立 WebSocket 连接，因此首包延迟会包含连接建立的耗时
            System.out.println(
                    "[Metric] requestId为："
                            + session.getRequestId()
                            + "，首包延迟（毫秒）为："
                            + (session.getFirstPackageDelay() == null ? -1 : session.getFirstPackageDelay().toMillis()));
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
        // try-with-resources结束时自动关闭会话与WebSocket连接
    }

    public static void main(String[] args) {
        streamAudioDataToSpeaker();
        System.exit(0);
    }
}
```

<a id="双向流式调用"></a>

<a id="双向流式调用-h4"></a>

#### 双向流式调用

<a id="model-qwen-audio-tts-ba023aacfbr84"></a>

<a id="model-cosyvoice-ba023aacfbr84"></a>

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6892567871/CAEQVRiBgICHxPGhrBkiIGE3ZTVmMzY0YzI3NzQxYTFiYWE2MmU2NTBhMDgzZGM14709861_20241015153444.149.svg)

单次发送文本长度不得超过 20000 字符，且累计发送文本总长度不得超过 20 万字符。

-   流式输入时可多次调用`sendText`按顺序提交文本片段。服务端接收文本片段后自动进行分句：
    
    -   完整语句立即合成
    -   不完整语句缓存至完整后合成
    
    调用 `stop()` 时，服务端会强制合成所有已接收但未处理的文本片段（包括未完成的句子）。
    
-   发送文本片段的间隔不得超过23秒，否则触发“request timeout after 23 seconds”异常。
    
    若无待发送文本，需及时调用 `stop()`结束任务。
    
    > **重要**
    >
    > 请务必确保调用`stop()`方法，否则可能会导致结尾部分的文本无法成功转换为语音。
    
    > 服务端强制设定23秒超时机制，客户端无法修改该配置。
    

<a id="code-block-4"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.SynthesisListener;
import com.alibaba.dashscope.resources.audio.SynthesisSession;
import com.alibaba.dashscope.types.audio.TtsSessionParams;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

class TimeUtils {
    private static final DateTimeFormatter formatter =
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss.SSS");

    public static String getTimestamp() {
        return LocalDateTime.now().format(formatter);
    }
}

public class Main {
    private static String[] textArray = {"流式文本语音合成SDK，",
            "可以将输入的文本", "合成为语音二进制数据，", "相比于非流式语音合成，",
            "流式合成的优势在于实时性", "更强。用户在输入文本的同时",
            "可以听到接近同步的语音输出，", "极大地提升了交互体验，",
            "减少了用户等待时间。", "适用于调用大规模", "语言模型（LLM），以",
            "流式输入文本的方式", "进行语音合成的场景。"};
    private static String model = "qwen-audio-4-tts"; // 模型
    private static String voice = "longanhuan_v4"; // 音色

    public static void streamAudioDataToSpeaker() {
        try (DashScopeClient client = DashScopeClient.builder()
                     // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                     // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                     .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                     // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                     .workspace("{WorkspaceId}")
                     .region("cn-beijing")
                     .build();
             // 创建语音合成会话
             SynthesisSession session = client.audio().tts().createSession(
                     TtsSessionParams.builder()
                             .model(model)
                             .voice(voice)
                             .format("pcm") // 流式合成使用PCM或者MP3
                             .sampleRate(22050)
                             .build())) {
            // 配置回调函数
            session.setListener(new SynthesisListener() {
                @Override
                public void onAudio(byte[] audio) {
                    // 此处实现处理音频数据的逻辑
                    System.out.println(TimeUtils.getTimestamp() + " 收到音频");
                }

                @Override
                public void onComplete() {
                    System.out.println(TimeUtils.getTimestamp() + " 收到Complete，语音合成结束");
                }

                @Override
                public void onError(Throwable error) {
                    System.out.println("出现异常：" + error.toString());
                }
            });
            // 建立WebSocket连接，等待task-started
            session.start();
            for (String text : textArray) {
                // 发送文本片段，在onAudio回调中实时获取二进制音频
                session.sendText(text);
            }
            // 结束流式语音合成：发送finish-task并等待task-finished
            session.stop();
            // 首次发送文本时需建立 WebSocket 连接，因此首包延迟会包含连接建立的耗时
            System.out.println(
                    "[Metric] requestId为："
                            + session.getRequestId()
                            + "，首包延迟（毫秒）为："
                            + (session.getFirstPackageDelay() == null ? -1 : session.getFirstPackageDelay().toMillis()));
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
        // try-with-resources结束时自动关闭会话与WebSocket连接
    }

    public static void main(String[] args) {
        streamAudioDataToSpeaker();
        System.exit(0);
    }
}
```

<a id="拉取模式调用"></a>

<a id="model-qwen-audio-tts-b0f81fef83ojo"></a>

<a id="通过flowable调用-2"></a>

<a id="model-cosyvoice-b0f81fef83ojo"></a>

#### 拉取模式调用

拉取模式（pull mode）通过`SynthesisSession`的`audioChunks()`迭代器，阻塞式地逐块获取流式返回的二进制音频数据，适合不使用回调接口的场景。

`audioChunks()`与`setListener()`监听器模式互斥：同一会话内二者只能选用其一。

单次发送文本长度不得超过 20000 字符，且累计发送文本总长度不得超过 20 万字符。

<a id="sec-tabs-3"></a>

<a id="单向流式调用-2"></a>

<a id="单向流式调用-2-h4"></a>

#### 单向流式调用

以下示例展示了通过`audioChunks()`迭代器，阻塞式地获取每次流式返回的二进制音频数据。

<a id="code-block-5"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.SynthesisSession;
import com.alibaba.dashscope.types.audio.TtsSessionParams;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

class TimeUtils {
    private static final DateTimeFormatter formatter =
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss.SSS");

    public static String getTimestamp() {
        return LocalDateTime.now().format(formatter);
    }
}

public class Main {
    private static String model = "qwen-audio-4-tts"; // 模型
    private static String voice = "longanhuan_v4"; // 音色

    public static void streamAudioDataToSpeaker() {
        try (DashScopeClient client = DashScopeClient.builder()
                     // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                     // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                     .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                     // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                     .workspace("{WorkspaceId}")
                     .region("cn-beijing")
                     .build();
             // 创建语音合成会话
             SynthesisSession session = client.audio().tts().createSession(
                     TtsSessionParams.builder()
                             .model(model) // 模型
                             .voice(voice) // 音色
                             .format("mp3")
                             .sampleRate(24000)
                             .build())) {
            // 建立WebSocket连接，等待task-started
            session.start();
            // 发送完整文本
            session.sendText("今天天气怎么样?");
            // 发送finish-task并等待task-finished
            session.stop();
            // 拉取模式：阻塞式逐块获取音频数据，直至任务结束
            for (byte[] chunk : session.audioChunks()) {
                // 此处实现处理音频数据的逻辑
                System.out.println(TimeUtils.getTimestamp() + " 收到音频");
            }
            // 首次发送文本时需建立 WebSocket 连接，因此首包延迟会包含连接建立的耗时
            System.out.println(
                    "[Metric] requestId为："
                            + session.getRequestId()
                            + "首包延迟（毫秒）为："
                            + (session.getFirstPackageDelay() == null ? -1 : session.getFirstPackageDelay().toMillis()));
        }
        // try-with-resources结束时自动关闭会话与WebSocket连接
    }

    public static void main(String[] args) {
        streamAudioDataToSpeaker();
        System.exit(0);
    }
}
```

<a id="双向流式调用-2"></a>

<a id="双向流式调用-2-h4"></a>

#### 双向流式调用

以下示例展示了在后台线程中分片发送文本片段（模拟流式输入），同时通过`audioChunks()`迭代器阻塞式地获取每次流式返回的音频数据。

<a id="code-block-6"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.SynthesisSession;
import com.alibaba.dashscope.types.audio.TtsSessionParams;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;

class TimeUtils {
    private static final DateTimeFormatter formatter =
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss.SSS");

    public static String getTimestamp() {
        return LocalDateTime.now().format(formatter);
    }
}

public class Main {
    private static String[] textArray = {"流式文本语音合成SDK，",
            "可以将输入的文本", "合成为语音二进制数据，", "相比于非流式语音合成，",
            "流式合成的优势在于实时性", "更强。用户在输入文本的同时",
            "可以听到接近同步的语音输出，", "极大地提升了交互体验，",
            "减少了用户等待时间。", "适用于调用大规模", "语言模型（LLM），以",
            "流式输入文本的方式", "进行语音合成的场景。"};
    private static String model = "qwen-audio-4-tts";
    private static String voice = "longanhuan_v4";

    public static void streamAudioDataToSpeaker() {
        try (DashScopeClient client = DashScopeClient.builder()
                     // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                     // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                     .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                     // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                     .workspace("{WorkspaceId}")
                     .region("cn-beijing")
                     .build();
             // 创建语音合成会话
             SynthesisSession session = client.audio().tts().createSession(
                     TtsSessionParams.builder()
                             .model(model) // 模型
                             .voice(voice) // 音色
                             .format("mp3")
                             .sampleRate(24000)
                             .build())) {
            // 建立WebSocket连接，等待task-started
            session.start();
            // 模拟流式输入：后台线程按顺序发送文本片段
            Thread textSource = new Thread(() -> {
                try {
                    for (String text : textArray) {
                        session.sendText(text);
                        Thread.sleep(1000);
                    }
                    // 发送finish-task并等待task-finished
                    session.stop();
                } catch (Exception e) {
                    throw new RuntimeException(e);
                }
            });
            textSource.start();
            // 拉取模式：阻塞式逐块获取音频数据，边发送边消费，直至任务结束
            for (byte[] chunk : session.audioChunks()) {
                // 此处实现播放音频的逻辑
                System.out.println(
                        TimeUtils.getTimestamp() +
                                " 二进制音频大小为：" + chunk.length);
            }
            textSource.join();
            // 首次发送文本时需建立 WebSocket 连接，因此首包延迟会包含连接建立的耗时
            System.out.println(
                    "[Metric] requestId为："
                            + session.getRequestId()
                            + "，首包延迟（毫秒）为："
                            + (session.getFirstPackageDelay() == null ? -1 : session.getFirstPackageDelay().toMillis()));
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
        // try-with-resources结束时自动关闭会话与WebSocket连接
    }

    public static void main(String[] args) {
        streamAudioDataToSpeaker();
        System.exit(0);
    }
}
```

<a id="高并发调用"></a>

<a id="model-qwen-audio-tts-93d37d8ec4vw8"></a>

<a id="高并发调用-2"></a>

<a id="model-cosyvoice-93d37d8ec4vw8"></a>

#### 高并发调用

在DashScope Java SDK中，采用了OkHttp3的连接池技术，以减少重复建立连接的开销。详情请参见[高并发最佳实践](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#ug_hc_h3)。

<a id="请求参数"></a>

<a id="request-parameters"></a>

## 请求参数

<a id="qwen-audio-tts-2"></a>

### Qwen-Audio-TTS

使用 qwen-audio-4-tts 时，通过 `TtsSessionParams.builder().parameters(...)` 传入 `speaker_timbre`、`speaker_prosody`、`speech_mode`、`duration`。取值和适用条件见[合成参数](qwen-audio-tts-client-events-26c1ffacfaed1e62.md#qwen-tts4-controls)。

<a id="ttssessionparams"></a>

<a id="model-qwen-audio-tts-h3-6m2k9p5r"></a>

#### TtsSessionParams

**包路径**：`com.alibaba.dashscope.types.audio.TtsSessionParams`

**示例**：

<a id="code-block-7"></a>

```java
TtsSessionParams params = TtsSessionParams.builder()
    .model("qwen-audio-4-tts") // 模型
    .voice("longanhuan_v4") // 音色
    .format("wav") // 音频编码格式
    .sampleRate(8000) // 采样率
    .volume(50) // 音量，取值范围：[0, 100]
    .speechRate(1.0f) // 语速，取值范围：[0.5, 2]
    .pitchRate(1.0f) // 语调，取值范围：[0.5, 2]
    .build();
```

<a id="builder-方法"></a>

<a id="model-qwen-audio-tts-5a66d45053gnm"></a>

##### Builder 方法

<table><thead><tr><th><strong>方法</strong></th><th><strong>参数类型</strong></th><th><strong>必填</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><code>model(String)</code></td><td><code>String</code></td><td>是</td><td>模型名称。</td></tr><tr><td><code>voice(String)</code></td><td><code>String</code></td><td>是</td><td>语音合成所使用的音色。<ul><li><strong>系统音色</strong>：参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md">Qwen-Audio-TTS音色列表</a></li><li><strong>复刻音色</strong>：通过声音复刻功能定制</li><li><strong>声音设计音色</strong>：通过声音设计功能定制</li></ul></td></tr><tr><td><code>format(String)</code></td><td><code>String</code></td><td>否</td><td>音频编码格式。<p>可选值：pcm、wav、mp3、opus（不同模型支持范围不同），采样率需通过sampleRate单独设置。</p></td></tr><tr><td><code>sampleRate(Integer)</code></td><td><code>Integer</code></td><td>否</td><td>采样率（Hz），需与模型支持的采样率匹配，例如8000、16000、22050、24000、44100、48000。</td></tr><tr><td><code>volume(Integer)</code></td><td><code>Integer</code></td><td>否</td><td>音量。<p>默认值：50。</p><p>取值范围：[0, 100]。</p></td></tr><tr><td><code>speechRate(Float)</code></td><td><code>Float</code></td><td>否</td><td>语速。<p>默认值：1.0。</p><p>取值范围：[0.5, 2.0]。</p></td></tr><tr><td><code>pitchRate(Float)</code></td><td><code>Float</code></td><td>否</td><td>音调。<p>默认值：1.0。</p><p>取值范围：[0.5, 2.0]。</p></td></tr><tr><td><code>parameters(Map&lt;String, Object&gt;)</code>（键：<code>word_timestamp_enabled</code>）</td><td><code>Map</code></td><td>否</td><td>是否开启字级别时间戳。3.x中无独立builder方法，通过扩展参数开启：<code>.parameters(Collections.singletonMap(&quot;word_timestamp_enabled&quot;, true))</code>。<p>默认值：false。</p><p>仅在流式输出模式下可用。支持复刻音色；支持的系统音色请参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md">Qwen-Audio-TTS音色列表</a>。</p></td></tr><tr><td><code>seed(Integer)</code></td><td><code>Integer</code></td><td>否</td><td>生成时使用的随机数种子，用于控制合成结果的随机性。在模型版本、文本、音色及其他参数均相同的前提下，使用相同的 <code>seed</code> 有助于获得相近的合成结果，但不保证结果完全一致。由于模型推理具有非确定性，合成音频的时长可能存在差异。<p>默认值0。</p><p>取值范围：[0, 65535]。</p></td></tr><tr><td><code>languageHints(List&lt;String&gt;)</code></td><td><code>List&lt;String&gt;</code></td><td>否</td><td><p>指定语音合成的目标语言或方言。</p><p>每次传入一个语种或方言代号，数组中只有第一个元素生效。</p><p>当数字、缩写、符号等朗读方式或者小语种合成效果不符合预期时使用，例如：</p><ul><li>数字朗读方式不符合预期，“hello, this is 110”读成“hello, this is one one zero”而非“hello, this is 幺幺零”</li><li>符号朗读不准确，“@”读成“艾特”而非“at”</li><li>小语种合成效果差，合成不自然</li></ul><p>设置方式：</p><ul><li><p>qwen-audio-4-tts：从<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts4-languages">语言、方言和口音</a>中选择代码，例如 <code>Arrays.asList(&quot;zh-sh&quot;)</code> 表示上海话。</p></li><li><p>qwen-audio-3.1-tts-flash、qwen-audio-3.1-tts-plus、qwen-audio-3.0-tts-flash、qwen-audio-3.0-tts-plus：</p><a id="accordion-语种取值范围"></a><section><p>语种取值范围</p><div><ul><li><p>zh：中文</p></li><li><p>en：英语</p></li><li><p>fr：法语</p></li><li><p>de：德语</p></li><li><p>ja：日语</p></li><li><p>ko：韩语</p></li><li><p>ru：俄语</p></li><li><p>pt：葡萄牙语</p></li><li><p>th：泰语</p></li><li><p>id：印尼语</p></li><li><p>vi：越南语</p></li><li><p>es：西班牙语</p></li><li><p>it：意大利语</p></li><li><p>ms：马来西亚语</p></li><li><p>fil：菲律宾语</p></li><li><p>ar：阿拉伯语</p></li><li><p>other：其他语种（适用于 <code>qwen-audio-3.1-tts-flash</code>）</p><p>保加利亚语、荷兰语、匈牙利语、罗马尼亚语、丹麦语、克罗地亚语、希腊语、捷克语、挪威语、瑞典语、印地语、斯洛伐克语、芬兰语、乌尔都语、塞尔维亚语、墨西哥西班牙语、立陶宛语、拉脱维亚语、土耳其语、波斯语、希伯来语、蒙古语、斯洛文尼亚语、阿塞拜疆语、波兰语、加泰罗尼亚语、高棉语、巴西葡萄牙语、老挝语、格鲁吉亚语、南非荷兰语、尼泊尔语、白俄罗斯语、马拉雅拉姆语、卢森堡语、阿尔巴尼亚语、泰米尔语、僧伽罗语、泰卢固语、爱沙尼亚语、宿务语、波斯尼亚语、缅甸语、亚美尼亚语、拉丁语、冰岛语、马耳他语、斯瓦希里语、哈萨克语、塞舌尔克里奥尔语、乌克兰语。</p></li></ul></div></section><a id="accordion-方言取值范围"></a><section><p>方言取值范围</p><div><p>适用于 qwen-audio-3.1-tts-flash 的<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-audio-tts-voice-list.md#qwen-tts31-multilingual">多语种与方言音色</a>。具体支持的方言以所选音色为准。</p><ul><li>广东话：<code>zh-yue</code></li><li>东北话：<code>zh-ne</code></li><li>甘肃话：<code>zh-gs</code></li><li>贵州话：<code>zh-gz</code></li><li>河南话：<code>zh-ha</code></li><li>河北话：<code>zh-he</code></li><li>湖北话：<code>zh-hb</code></li><li>湖南话：<code>zh-hn</code></li><li>宁夏话：<code>zh-nx</code></li><li>陕西话：<code>zh-sx</code></li><li>山西话：<code>zh-shan</code></li><li>山东话：<code>zh-sd</code></li><li>青岛话：<code>zh-qd</code></li><li>四川话：<code>zh-sc</code></li><li>重庆话：<code>zh-cq</code></li><li>云南话：<code>zh-yn</code></li><li>江西话：<code>zh-jx</code></li><li>浙江话：<code>zh-zj</code></li><li>宁波话：<code>zh-nb</code></li><li>上海话：<code>zh-sh</code></li></ul><p>例如，合成上海话时，传入 <code>Arrays.asList(&quot;zh-sh&quot;)</code>。</p><p>同时使用 <code>instruction</code> 时，可用它控制语气或情感，不要再指定语种或方言。</p></div></section></li></ul><div><div><p><strong>说明</strong>此参数用于指定语音合成的目标语言，该设置与声音复刻时的样本音频的语种无关。如需设置复刻任务的源语言，请参见<a href="voice-clone-design-http-api-b6a5abbe2d5d2730.md#h2-create">声音复刻API参考</a>。</p></div></div></td></tr><tr><td><code>instruction(String)</code></td><td><code>String</code></td><td>否</td><td>设置指令，用于控制情感、语气、角色和表达风格等。<p>使用说明请参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#12884a10929p9">指令控制</a>。</p></td></tr><tr><td><code>parameters(Map&lt;String, Object&gt;)</code>（键：<code>hot_fix</code>）</td><td><code>Map</code></td><td>否</td><td>文本热修复配置，用于自定义指定词语的发音或对待合成文本进行替换。3.x中无独立builder方法，通过扩展参数设置。<p>参数介绍：</p><ul><li>pronunciation：自定义发音。指定词语的拼音标注，用于纠正默认发音不准确的情况。</li><li>replace：文本替换。在语音合成前将指定词语替换为目标文本，替换后的文本将作为实际合成内容。</li></ul><p>示例：</p><a id="code-block-8"></a><pre class="language-java"><code>List&lt;Map&lt;String, String&gt;&gt; pronunciation = new ArrayList&lt;&gt;();
pronunciation.add(Collections.singletonMap(&quot;天气&quot;, &quot;tian1 qi4&quot;));

List&lt;Map&lt;String, String&gt;&gt; replace = new ArrayList&lt;&gt;();
replace.add(Collections.singletonMap(&quot;今天&quot;, &quot;金天&quot;));

Map&lt;String, Object&gt; hotFix = new HashMap&lt;&gt;();
hotFix.put(&quot;pronunciation&quot;, pronunciation);
hotFix.put(&quot;replace&quot;, replace);
TtsSessionParams params = TtsSessionParams.builder()
                        .model(&quot;qwen-audio-4-tts&quot;) // 模型
                        .voice(&quot;longanhuan_v4&quot;) // 音色
                        .format(&quot;mp3&quot;)
                        .sampleRate(24000)
                        .parameters(Collections.singletonMap(&quot;hot_fix&quot;, hotFix))
                        .build();
</code></pre></td></tr><tr><td><code>parameters(Map&lt;String, Object&gt;)</code></td><td><code>Map</code></td><td>否</td><td>设置扩展参数。</td></tr></tbody></table>

<a id="扩展参数"></a>

<a id="model-qwen-audio-tts-8135356d13pvn"></a>

##### 扩展参数

通过 `parameters()` 设置。

**示例**：

<a id="code-block-9"></a>

```java
TtsSessionParams params = TtsSessionParams.builder()
  .model("qwen-audio-4-tts")
  .voice("longanhuan_v4")
  .format("mp3")
  .sampleRate(24000)
  .parameters(Collections.singletonMap("bit_rate", 32))
  .build();
```

<table><thead><tr><th><strong>参数名</strong></th><th><strong>类型</strong></th><th><strong>必填</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><code>bit_rate</code></td><td><code>integer</code></td><td>否</td><td>音频码率（kbps）。音频格式为mp3或opus时，支持通过<code>bit_rate</code>参数调整码率。<p>默认值：32。</p><p>取值范围：[6, 510]。</p></td></tr><tr><td><p><code>enable_llm_tn</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否启用智能文本规范化。默认值为 <code>true</code>。</p><ul><li><code>true</code>：使用大模型根据上下文判断数字、单位等的含义，选择合适的读法。开启后，首段音频（首包）的返回时间会延长。</li><li><code>false</code>：不使用大模型进行文本规范化。</li></ul><p>通过 <code>parameters(Collections.singletonMap(&quot;enable_llm_tn&quot;, false))</code> 关闭。</p><p><strong>示例</strong></p><ul><li>输入：请把 305 份资料送到 305 号会议室。</li><li>读法：请把三百零五份资料送到三零五号会议室。</li></ul></td></tr><tr><td><p><code>enable_markdown_filter</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否启用 Markdown 过滤。启用后，服务会在合成前将 Markdown 转换成适合朗读的文本。</p><p>默认值：<code>false</code>。设为 <code>true</code> 启用。</p><p>通过 <code>parameters(Collections.singletonMap(&quot;enable_markdown_filter&quot;, true))</code> 启用。</p></td></tr><tr><td><code>enable_aigc_tag</code></td><td><code>boolean</code></td><td>否</td><td>是否在生成的音频中添加AIGC隐性标识。设置为true时，会将隐性标识嵌入到支持格式（wav/mp3/opus）的音频中。<p>默认值：false。</p></td></tr><tr><td><code>aigc_propagator</code></td><td><code>String</code></td><td>否</td><td>设置AIGC隐性标识中的 <code>ContentPropagator</code> 字段，用于标识内容的传播者。仅在 <code>enable_aigc_tag</code> 为 <code>true</code> 时生效。<p>默认值：阿里云UID。</p></td></tr><tr><td><code>aigc_propagate_id</code></td><td><code>String</code></td><td>否</td><td>设置AIGC隐性标识中的 <code>PropagateID</code> 字段，用于唯一标识一次具体的传播行为。仅在 <code>enable_aigc_tag</code> 为 <code>true</code> 时生效。<p>默认值：本次语音合成请求Request ID。</p></td></tr></tbody></table>

<a id="接口参考"></a>

<a id="通用参考"></a>

<a id="sdk-reference"></a>

<a id="model-qwen-audio-tts"></a>

## 接口参考

<a id="synthesissession"></a>

<a id="model-qwen-audio-tts-h3-3k1w9m6p"></a>

<a id="model-cosyvoice-h3-3k1w9m6p"></a>

### SynthesisSession

**包路径**：`com.alibaba.dashscope.resources.audio.SynthesisSession`

<a id="createsession-创建语音合成会话"></a>

<a id="model-qwen-audio-tts-h4-7k2m9p5r"></a>

<a id="shared-3"></a>

#### createSession() - 创建语音合成会话

<a id="model-cosyvoice-h4-7k2m9p5r"></a>

**方法签名**：

<a id="code-block-10"></a>

```java
public SynthesisSession createSession(TtsSessionParams params)
```

**参数说明**：

-   `params`：语音合成参数，通过`TtsSessionParams.builder()`构建

**返回值**：`SynthesisSession`会话实例。会话为懒连接：调用`start()`时才建立WebSocket连接。推荐配合try-with-resources使用，结束时自动关闭会话。

<a id="start-启动会话"></a>

<a id="model-qwen-audio-tts-h4-cv-call"></a>

<a id="shared-5"></a>

#### start() - 启动会话

<a id="model-cosyvoice-h4-cv-call"></a>

**方法签名**：

<a id="code-block-11"></a>

```java
public void start()
```

**说明**：建立WebSocket连接，发送run-task并等待task-started。每个会话只能启动一次；会话结束后不可复用，需通过`createSession`新建。

<a id="sendtext-发送文本"></a>

<a id="model-qwen-audio-tts-h4-cv-streaming"></a>

<a id="shared-7"></a>

#### sendText() - 发送文本

<a id="model-cosyvoice-h4-cv-streaming"></a>

**方法签名**：

<a id="code-block-12"></a>

```java
public void sendText(String text)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `text` | `String` | 是 | 待合成的文本，长度不得超过20000字符。可多次调用，按顺序追加文本片段。 |

**说明**：发送文本（continue-task）。服务端接收文本片段后自动进行分句：完整语句立即合成，不完整语句缓存至完整后合成。

<a id="flush-立即合成已缓冲文本"></a>

<a id="model-qwen-audio-tts-h4-cv-flush"></a>

<a id="model-cosyvoice-h4-cv-flush"></a>

#### flush() - 立即合成已缓冲文本

**方法签名**：

<a id="code-block-13"></a>

```java
public void flush()
```

**说明**：通知服务端立即合成已接收但尚未处理的文本片段（包括未完成的句子），不结束任务。

<a id="stop-结束合成"></a>

<a id="model-qwen-audio-tts-h4-cv-sc-complete"></a>

<a id="shared-9"></a>

#### stop() - 结束合成

<a id="model-cosyvoice-h4-cv-sc-complete"></a>

**方法签名**：

<a id="code-block-14"></a>

```java
public void stop()
```

结束双向流式调用：发送finish-task并等待task-finished，通知服务端所有文本已发送完毕（已接收但未处理的文本片段会被强制合成）。支持带超时参数的重载`stop(Duration timeout)`。

<a id="audiochunks-拉取音频数据"></a>

<a id="model-qwen-audio-tts-h4-cv-flowable"></a>

<a id="shared-11"></a>

#### audioChunks() - 拉取音频数据

<a id="model-cosyvoice-h4-cv-flowable"></a>

**方法签名**：

<a id="code-block-15"></a>

```java
public Iterable<byte[]> audioChunks()
```

**返回值**：`Iterable<byte[]>`，阻塞式逐块获取二进制音频数据，直至任务结束。拉取模式单次使用，与`events()`、`setListener()`互斥。

<a id="events-拉取文本事件"></a>

<a id="model-qwen-audio-tts-h4-cv-sc-flowable"></a>

<a id="shared-13"></a>

#### events() - 拉取文本事件

<a id="model-cosyvoice-h4-cv-sc-flowable"></a>

**方法签名**：

<a id="code-block-16"></a>

```java
public Iterable<JsonNode> events()
```

**返回值**：`Iterable<JsonNode>`，阻塞式逐个获取文本事件（含task-finished）。仅包含文本事件，音频数据需通过`audioChunks()`获取。拉取模式单次使用，与`audioChunks()`、`setListener()`互斥。

<a id="close-关闭会话"></a>

<a id="model-qwen-audio-tts-h4-cv-close"></a>

<a id="shared-15"></a>

#### close() - 关闭会话

<a id="model-cosyvoice-h4-cv-close"></a>

**方法签名**：

<a id="code-block-17"></a>

```java
public void close()
```

**说明**：关闭会话并释放WebSocket连接，幂等且不可逆。推荐通过try-with-resources自动调用；`forceClose()`会立即中断连接，且不发送finish-task。

<a id="awaitcompletion-等待回调完成"></a>

<a id="model-qwen-audio-tts-h4-cv-await"></a>

<a id="model-cosyvoice-h4-cv-await"></a>

#### awaitCompletion() - 等待回调完成

**方法签名**：

<a id="code-block-18"></a>

```java
public boolean awaitCompletion(Duration timeout)
```

**返回值**：`boolean`，是否在超时前完成。注册`SynthesisListener`后使用，等待回调全部派发完成。不要在监听器线程内调用。

<a id="getrequestid-获取请求id"></a>

<a id="model-qwen-audio-tts-h4-cv-reqid"></a>

<a id="shared-17"></a>

#### getRequestId() - 获取请求ID

<a id="model-cosyvoice-h4-cv-reqid"></a>

**方法签名**：

<a id="code-block-19"></a>

```java
public String getRequestId()
```

**返回值**：`String`，请求ID。

<a id="getfirstpackagedelay-获取首包延迟"></a>

<a id="model-qwen-audio-tts-h4-cv-delay"></a>

<a id="shared-19"></a>

#### getFirstPackageDelay() - 获取首包延迟

<a id="model-cosyvoice-h4-cv-delay"></a>

**方法签名**：

<a id="code-block-20"></a>

```java
public Duration getFirstPackageDelay()
```

**返回值**：`Duration`，首包延迟，从发送第一段文本到收到首个结果，通过`.toMillis()`转换为毫秒。

<a id="getlastpackagedelay-获取尾包延迟"></a>

<a id="model-qwen-audio-tts-h4-cv-lastdelay"></a>

<a id="model-cosyvoice-h4-cv-lastdelay"></a>

#### getLastPackageDelay() - 获取尾包延迟

**方法签名**：

<a id="code-block-21"></a>

```java
public Duration getLastPackageDelay()
```

**返回值**：`Duration`，尾包延迟，从发送finish-task到收到task-finished。

<a id="gettaskid-getusage-getlastresponse-获取任务信息"></a>

<a id="model-qwen-audio-tts-h4-cv-taskinfo"></a>

<a id="model-cosyvoice-h4-cv-taskinfo"></a>

#### getTaskId() / getUsage() / getLastResponse() - 获取任务信息

**方法签名**：

<a id="code-block-22"></a>

```java
public String getTaskId()
public Usage getUsage()
public LastResponse getLastResponse()
```

**返回值**：分别返回任务ID、任务用量统计、最后一个文本事件的快照（含事件类型、requestId、错误码与错误信息）。

<a id="cancel-取消双向流式调用"></a>

<a id="streamingcancel-取消双向流式调用"></a>

<a id="model-qwen-audio-tts-h4-cv-sc-cancel"></a>

#### cancel() - 取消双向流式调用

**方法签名**：

<a id="code-block-23"></a>

```java
public void cancel()
```

**说明**：取消当前轮次的双向流式语音合成任务（发送finish-task并携带cancel指令）。调用后，SDK 会立即结束当前任务。取消后当前会话即终止，如需再次合成，请通过 `createSession` 新建 `SynthesisSession` 实例（SDK 连接池会复用底层 WebSocket 连接）。

> **重要**
>
> **版本要求**：使用该功能需要 Java SDK 版本不低于 3.0.0。

<a id="synthesislistener"></a>

<a id="model-qwen-audio-tts-h3-8m9k5p2r"></a>

<a id="model-cosyvoice-h3-8m9k5p2r"></a>

### SynthesisListener

**包路径**：`com.alibaba.dashscope.resources.audio.SynthesisListener`

通过`SynthesisSession`的`setListener()`方法注册监听器，须在首次`start()`之前注册，且与`events()`/`audioChunks()`拉取模式互斥。注册后，音频与文本事件在同一个SDK工作线程上串行派发。

<a id="setlistener-注册监听器"></a>

<a id="model-qwen-audio-tts-h4-cb-setlistener"></a>

#### setListener() - 注册监听器

**方法签名**：

<a id="code-block-24"></a>

```java
public void setListener(SynthesisListener listener)
```

**参数说明**：

-   `listener`：监听器实例，实现`SynthesisListener`接口

<a id="onaudio-接收音频数据"></a>

<a id="model-qwen-audio-tts-h4-cb-onaudio"></a>

<a id="model-cosyvoice-h4-cb-onaudio"></a>

#### onAudio() - 接收音频数据

**方法签名**：

<a id="code-block-25"></a>

```java
public void onAudio(byte[] audio)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `audio` | `byte[]` | 是 | 二进制音频数据块（可能分片）。 |

<a id="onevent-接收文本事件"></a>

<a id="model-qwen-audio-tts-h4-cb-onevent"></a>

<a id="shared-21"></a>

#### onEvent() - 接收文本事件

<a id="model-cosyvoice-h4-cb-onevent"></a>

**方法签名**：

<a id="code-block-26"></a>

```java
public void onEvent(JsonNode event)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `event` | `JsonNode` | 是 | 文本事件，包含事件类型和[输出信息](#model-qwen-audio-tts-h4-output-info)（原始文本、时间戳等）。 |

<a id="oncomplete-合成完成"></a>

<a id="model-qwen-audio-tts-h4-cb-oncomplete"></a>

<a id="shared-23"></a>

#### onComplete() - 合成完成

<a id="model-cosyvoice-h4-cb-oncomplete"></a>

**方法签名**：

<a id="code-block-27"></a>

```java
public void onComplete()
```

语音合成完成（task-finished）时触发。

<a id="onerror-错误处理"></a>

<a id="model-qwen-audio-tts-h4-cb-onerror"></a>

<a id="shared-25"></a>

#### onError() - 错误处理

<a id="model-cosyvoice-h4-cb-onerror"></a>

**方法签名**：

<a id="code-block-28"></a>

```java
public void onError(Throwable error)
```

**参数说明**：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `error` | `Throwable` | 是 | 发生错误时触发，包含异常信息。 |

另有`onConnected(WsConnectionInfo info)`回调（WebSocket连接建立时触发），接口中为默认空实现，按需覆写。

<a id="ttssynthesisresult"></a>

<a id="model-qwen-audio-tts-h3-8k2m9p5r"></a>

<a id="tts-h3-8k2m9p5r"></a>

<a id="model-cosyvoice-h3-8k2m9p5r"></a>

### TtsSynthesisResult

3.x SDK 的语音合成结果按调用方式分为两类：

-   **WebSocket 会话（`createSession`）**：无统一结果对象。二进制音频通过`onAudio(byte[])`回调或`audioChunks()`迭代器逐块获取；文本事件（含[输出信息](#model-qwen-audio-tts-h4-output-info)与时间戳）通过`onEvent(JsonNode)`回调或`events()`迭代器获取。
-   **HTTP 调用（`synthesize`/`stream`）**：返回`TtsSynthesisResult`结果对象。流式（SSE）形态下音频聚合在`getAudioData()`中；服务端返回JSON body时改带音频下载链接`getUrl()`。

**包路径**：`com.alibaba.dashscope.types.audio.TtsSynthesisResult`

> **重要**
>
> **版本要求**：使用上述接口需要 Java SDK 版本不低于 3.0.0。

<a id="getaudiodata-获取音频数据"></a>

<a id="model-qwen-audio-tts-h4-result-getframe"></a>

<a id="shared-27"></a>

#### getAudioData() - 获取音频数据

<a id="model-cosyvoice-h4-result-getframe"></a>

**方法签名**：

<a id="code-block-29"></a>

```java
public byte[] getAudioData()
```

**返回值**：`byte[]`，聚合的完整音频数据。仅流式（SSE）形态下非空，否则请通过`getUrl()`获取下载链接。

<a id="geturl-获取音频下载链接"></a>

<a id="model-qwen-audio-tts-h4-result-getts"></a>

<a id="shared-29"></a>

#### getUrl() - 获取音频下载链接

<a id="model-cosyvoice-h4-result-getts"></a>

**方法签名**：

<a id="code-block-30"></a>

```java
public String getUrl()
```

**返回值**：`String`，音频下载链接。仅JSON body形态下非空。

<a id="getrequestid-getusage-获取请求与用量信息"></a>

<a id="model-qwen-audio-tts-h4-result-getoutput"></a>

<a id="shared-31"></a>

#### getRequestId() / getUsage() - 获取请求与用量信息

<a id="model-cosyvoice-h4-result-getoutput"></a>

**方法签名**：

<a id="code-block-31"></a>

```java
public String getRequestId()
public Usage getUsage()
```

**返回值**：分别返回请求ID和本次合成的用量统计。

3.x 中时间戳不再通过`Sentence`/`Word`/`Phoneme`等独立类型暴露，而是作为文本事件JSON中的字段返回：在`onEvent`回调或`events()`迭代获取的`JsonNode`中，通过`payload.output.sentence`读取（`sentence-end`事件携带完整时间戳）。开启方式：通过`TtsSessionParams`扩展参数`.parameters(Collections.singletonMap("word_timestamp_enabled", true))`。

<a id="句子级别时间戳信息-sentence"></a>

<a id="句子级别时间戳信息-sentence-2"></a>

<a id="model-qwen-audio-tts-h4-sentence-ts"></a>

<a id="model-cosyvoice-h4-sentence-ts"></a>

<a id="句子级别时间戳信息-sentence-2-2"></a>

#### 句子级别时间戳信息（`sentence`）

`sentence`对象封装句子级别时间戳信息。

<a id="model-qwen-audio-tts-h5-sent-begin"></a>

<a id="shared-33"></a>

##### begin\_time - 句子开始时间

<a id="model-cosyvoice-h5-sent-begin"></a>

**字段类型**：`int`，句子开始时间，单位为ms。

<a id="model-qwen-audio-tts-h5-sent-end"></a>

<a id="shared-35"></a>

##### end\_time - 句子结束时间

<a id="model-cosyvoice-h5-sent-end"></a>

**字段类型**：`int`，句子结束时间，单位为ms。

<a id="model-qwen-audio-tts-h5-sent-words"></a>

<a id="shared-37"></a>

##### words - 字级别时间戳

<a id="model-cosyvoice-h5-sent-words"></a>

**字段类型**：[word](#tts-h4-word-ts)对象的数组，批量获取字级别时间戳信息，可能为空。

<a id="字级别时间戳信息-word"></a>

<a id="字级别时间戳信息-word-2"></a>

<a id="model-qwen-audio-tts-h4-word-ts"></a>

<a id="tts-h4-word-ts"></a>

<a id="model-cosyvoice-h4-word-ts"></a>

<a id="字级别时间戳信息-word-2-2"></a>

#### 字级别时间戳信息（`word`）

`word`对象封装字级别时间戳信息。

<a id="model-qwen-audio-tts-h5-word-begin"></a>

<a id="shared-39"></a>

##### begin\_time - 词开始时间

<a id="model-cosyvoice-h5-word-begin"></a>

**字段类型**：`int`，词开始时间，单位为ms。

<a id="model-qwen-audio-tts-h5-word-end"></a>

<a id="shared-41"></a>

##### end\_time - 词结束时间

<a id="model-cosyvoice-h5-word-end"></a>

**字段类型**：`int`，词结束时间，单位为ms。

<a id="model-qwen-audio-tts-h5-word-text"></a>

<a id="shared-43"></a>

##### text - 文本信息

<a id="model-cosyvoice-h5-word-text"></a>

**字段类型**：`String`，文本信息。

<a id="model-qwen-audio-tts-h5-word-phonemes"></a>

<a id="shared-45"></a>

##### phonemes - 音素级别时间戳

<a id="model-cosyvoice-h5-word-phonemes"></a>

**字段类型**：[phoneme](#tts-h4-phoneme-ts)对象的数组，批量获取音素级别时间戳信息，可能为空。

<a id="音素级别时间戳信息-phoneme"></a>

<a id="音素级别时间戳信息-phoneme-2"></a>

<a id="model-qwen-audio-tts-h4-phoneme-ts"></a>

<a id="tts-h4-phoneme-ts"></a>

<a id="model-cosyvoice-h4-phoneme-ts"></a>

<a id="音素级别时间戳信息-phoneme-2-2"></a>

#### 音素级别时间戳信息（`phoneme`）

`phoneme`对象封装音素级别时间戳信息。

<a id="model-qwen-audio-tts-h5-ph-begin"></a>

<a id="shared-47"></a>

##### begin\_time - 音素开始时间

<a id="model-cosyvoice-h5-ph-begin"></a>

**字段类型**：`int`，音素开始时间，单位为ms。

<a id="model-qwen-audio-tts-h5-ph-end"></a>

<a id="shared-49"></a>

##### end\_time - 音素结束时间

<a id="model-cosyvoice-h5-ph-end"></a>

**字段类型**：`int`，音素结束时间，单位为ms。

<a id="model-qwen-audio-tts-h5-ph-text"></a>

<a id="shared-51"></a>

##### text - 文本信息

<a id="model-cosyvoice-h5-ph-text"></a>

**字段类型**：`String`，文本信息。

<a id="model-qwen-audio-tts-h5-ph-tone"></a>

<a id="shared-53"></a>

##### tone - 音调

<a id="model-cosyvoice-h5-ph-tone"></a>

**字段类型**：`String`，音调。

-   英文中，0、1、2分别代表轻音、重音和次重音。
-   拼音中，1、2、3、4、5分别代表一声、二声、三声、四声和轻声。

<a id="输出信息-output"></a>

<a id="model-qwen-audio-tts-h4-output-info"></a>

<a id="shared-55"></a>

#### 输出信息（`output`）

<a id="model-cosyvoice-h4-output-info"></a>

文本事件（`JsonNode`）中的`payload.output`封装了合成事件的输出信息。在`onEvent`回调或`events()`迭代中获取。包含以下字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `type` | `String` | 事件类型。取值：`sentence-begin`（句子开始，返回待合成的文本内容）、`sentence-synthesis`（标识音频数据块，表示当前正在合成音频）、`sentence-end`（句子结束，返回文本内容和字级别时间戳）。 |
| `original_text` | `String` | 当前句子的原始文本内容。在`sentence-begin`和`sentence-end`事件中返回。 |
| `sentence` | `JsonObject` | 句子信息，包含句子编号（`index`）和字级别时间戳（`words`）。在`sentence-end`事件中包含完整的字级别时间戳信息。 |

---
source_url: https://help.aliyun.com/zh/model-studio/paraformer-real-time-speech-recognition-java-sdk
---

# Paraformer Java SDK

本文介绍Paraformer实时语音识别Java SDK的参数和接口细节。

<a id="819b16d82anlx"></a>

<a id="ef653d0bb7ol9"></a>

<a id="f7fe42677arpg"></a>

<a id="1ac8c3f01dd06"></a>

<a id="874eec6d83jkm"></a>

<a id="f0d00ff99cvjs"></a>

<a id="5add9e5334cwf"></a>

<a id="5d23a676caz62"></a>

> **重要**
>
> 阿里云百炼为华北2（北京）地域推出了业务空间专属域名，能够为推理请求提供卓越的性能和更高的稳定性，建议从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。
>
> `{WorkspaceId}`需要替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。现有域名仍可正常使用。

**用户指南：**关于模型介绍和选型建议请参见[实时语音识别-Fun-ASR/Paraformer](https://help.aliyun.com/zh/model-studio/real-time-speech-recognition)。

<a id="前提条件"></a>

<a id="8a24f2ed09vr0"></a>

## 前提条件

已开通服务并[获取与配置 API Key](../model-api-reference/preparations/get-api-key.md)。请[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)，而非硬编码在代码中，防范因代码泄露导致的安全风险。

> **说明**
>
> 当您需要为第三方应用或用户提供临时访问权限，或者希望严格控制敏感数据访问、删除等高风险操作时，建议使用[临时鉴权Token](../model-api-reference/more-about-models/generate-temporary-api-key.md)。
>
> 与长期有效的 API Key 相比，临时鉴权 Token 具备时效性短（60秒）、安全性高的特点，适用于临时调用场景，能有效降低API Key泄露的风险。
>
> 使用方式：在代码中，将原本用于鉴权的 API Key 替换为获取到的临时鉴权 Token 即可。

-   [安装最新版DashScope SDK](../model-api-reference/preparations/install-sdk.md)。

<a id="模型列表"></a>

<a id="1e173d999c1th"></a>

### 模型列表

<table><thead><tr><th></th><th><strong>paraformer-realtime-v2（推荐）</strong></th><th><strong>paraformer-realtime-8k-v2（推荐）</strong></th></tr></thead><tbody><tr><td><strong>适用场景</strong></td><td><p>直播、会议等场景</p></td><td><p>电话客服、语音信箱等 8kHz 音频的识别场景</p></td></tr><tr><td><strong>采样率</strong></td><td><p>任意</p></td><td><p>8kHz</p></td></tr><tr><td><strong>语种</strong></td><td><p>中文（包含中文普通话和各种方言）、英文、日语、韩语、德语、法语、俄语</p><p>支持的中文方言：上海话、吴语、闽南语、东北话、甘肃话、贵州话、河南话、湖北话、湖南话、江西话、宁夏话、山西话、陕西话、山东话、四川话、天津话、云南话、粤语</p></td><td><p>中文</p></td></tr><tr><td><strong>标点符号预测</strong></td><td><p>默认支持，无需配置</p></td><td><p>默认支持，无需配置</p></td></tr><tr><td><strong>逆文本正则化（ITN）</strong></td><td><p>默认支持，无需配置</p></td><td><p>默认支持，无需配置</p></td></tr><tr><td><strong>定制热词</strong></td><td><p>支持：参见<a href="../model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md">定制热词</a></p></td><td><p>支持：参见<a href="../model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md">定制热词</a></p></td></tr><tr><td><strong>指定待识别语种</strong></td><td><p>支持：通过<code>language_hints</code>参数指定</p></td><td><p>不支持</p></td></tr><tr><td><strong>情感识别</strong></td><td><p>不支持</p></td><td><a id="accordion-支持-点击查看使用方式"></a><section><p>支持：（点击查看使用方式）</p><div><p>情感识别遵循如下约束：</p><ul><li>仅限<code>paraformer-realtime-8k-v2</code>模型。</li><li>必须关闭语义断句（可通过<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#d72d661a1brzp">请求参数</a><code>semantic_punctuation_enabled</code>控制）。语义断句默认为关闭状态。</li><li>只有在<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#11a082e1d9ijq">实时识别结果（AsrResult）</a>中<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#e3e502b072h3a">单句信息（AsrResult.Sentence）</a>的<code>getSentenceEnd</code>方法返回结果为<code>true</code>时才显示情感识别结果。</li></ul><p>情感识别结果获取方式：通过<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#e3e502b072h3a">单句信息（AsrResult.Sentence）</a>的<code>getExtra()</code>方法读取<code>emo_tag</code>与<code>emo_confidence</code>字段，分别获取当前句子的情感和情感置信度。</p></div></section></td></tr></tbody></table>

<a id="快速开始"></a>

<a id="dd017b69c3byd"></a>

## 快速开始

[RecognitionSession会话](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#adcb5e9bddbyq)提供了非流式调用和双向流式调用接口。请根据实际需求选择合适的调用方式：

-   非流式调用：针对本地文件进行识别，并一次性返回完整的处理结果。适合处理录制好的音频。
-   双向流式调用：可直接对音频流进行识别，并实时输出结果。音频流可以来自外部设备（如麦克风）或从本地文件读取。适合需要即时反馈的场景。

<a id="非流式调用"></a>

<a id="8341058094tc3"></a>

### 非流式调用

提交单个语音实时转写任务，将本地文件按帧发送给识别服务，同步阻塞地拿到完整转写结果。

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5323116871/CAEQURiBgMDS0c2RpxkiIDNmYjBlMTE3ODQxYTQ3Nzk4MGMxNTc5MjY3OWVjZjlj4709861_20241015153444.149.svg)

创建`DashScopeClient`客户端实例后，调用[核心会话（createSession）](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#adcb5e9bddbyq)方法创建识别会话并绑定[请求参数](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#d72d661a1brzp)，发送本地文件音频帧，识别完成后通过`results()`拉取完整识别结果。

<a id="accordion-点击查看完整示例"></a>

点击查看完整示例

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.RecognitionSession;
import com.alibaba.dashscope.types.audio.AsrResult;
import com.alibaba.dashscope.types.audio.AsrSessionParams;

import java.io.File;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.time.Duration;
import java.util.Map;
import java.util.Collections;

public class Main {
    public static void main(String[] args) {
        // 16 kHz、单声道、16bit PCM 音频每 100ms 约 3200 字节
        int chunkBytes = 16000 * 100 / 1000 * 2;
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        // 若没有将API Key配置到环境变量中，需将下面这行代码注释放开，并将apiKey替换为自己的API Key
        // .apiKey("yourApikey")
        try (DashScopeClient client = DashScopeClient.builder()
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build();
            RecognitionSession session = client.audio().asr().createSession(
                AsrSessionParams.builder()
                        .model("paraformer-realtime-v2")
                        .format("wav")
                        .sampleRate(16000)
                        // “language_hints”只支持paraformer-realtime-v2模型
                        .parameters(Collections.singletonMap("language_hints", new String[]{"zh", "en"}))
                        .build())) {
            // 发送 run-task 并阻塞等待 task-started
            session.start();
            // 读取本地 WAV 文件，按 100ms 一帧发送给识别服务
            byte[] audio = Files.readAllBytes(new File("{YOUR_AUDIO_FILE}").toPath());
            for (int i = 0; i * chunkBytes < audio.length; i++) {
                int start = i * chunkBytes;
                int end = Math.min(start + chunkBytes, audio.length);
                session.sendAudioFrame(ByteBuffer.wrap(audio, start, end - start));
                Thread.sleep(100);
            }
            // 结束音频输入：发送 finish-task 并阻塞等待 task-finished
            session.stop();
            // 拉取识别结果，拼接每个完整句子的文本
            StringBuilder text = new StringBuilder();
            for (AsrResult result : session.results()) {
                AsrResult.Sentence sentence = result.getSentence();
                if (sentence != null && Boolean.TRUE.equals(sentence.getSentenceEnd())) {
                    if (text.length() > 0) {
                        text.append('\n');
                    }
                    text.append(sentence.getText());
                }
            }
            System.out.println("识别结果：" + text);
            Duration firstPackageDelay = session.getFirstPackageDelay();
            Duration lastPackageDelay = session.getLastPackageDelay();
            System.out.println(
                    "[Metric] requestId: "
                            + session.getRequestId()
                            + ", first package delay ms: "
                            + (firstPackageDelay == null ? -1 : firstPackageDelay.toMillis())
                            + ", last package delay ms: "
                            + (lastPackageDelay == null ? -1 : lastPackageDelay.toMillis()));
        } catch (Exception e) {
            e.printStackTrace();
        }
        // try-with-resources 结束时自动关闭 WebSocket 连接
        System.exit(0);
    }
}
```

<a id="双向流式调用-基于回调"></a>

<a id="9d1e5f6852jr8"></a>

### 双向流式调用：基于回调

提交单个语音实时转写任务，通过实现回调接口的方式流式输出实时识别结果。

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5323116871/CAEQURiBgID1ooWUpxkiIDcyOTEyYjZiZmUxNzRkZjVhMTNhYmNkYjI2NzYzYTMy4709861_20241015153444.149.svg)

1.  启动流式语音识别
    
    调用[核心会话（createSession）](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#adcb5e9bddbyq)方法创建识别会话，通过`setListener`方法绑定[回调接口（RecognitionListener）](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#3639e1cb40mxi)，再调用`start`方法启动流式语音识别。
    
2.  流式传输
    
    循环调用[RecognitionSession](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#adcb5e9bddbyq)的`sendAudioFrame`方法，将从本地文件或设备（如麦克风）读取的二进制音频流分段发送至服务端。
    
    在发送音频数据的过程中，服务端会通过[回调接口（RecognitionListener）](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#3639e1cb40mxi)的`onResult`方法，将识别结果实时返回给客户端。
    
    建议每次发送的音频时长约为100毫秒，数据大小保持在1KB至16KB之间。
    
3.  结束处理
    
    调用[RecognitionSession](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#adcb5e9bddbyq)的`stop`方法结束语音识别。
    
    该方法会发送finish-task并阻塞当前线程，直到收到task-finished；回调数据排空后，[回调接口（RecognitionListener）](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#3639e1cb40mxi)的`onComplete`或者`onError`会被触发。
    

<a id="accordion-点击查看完整示例-2"></a>

点击查看完整示例

<a id="fig-code-group"></a>

<a id="fig-code-group-识别传入麦克风的语音-tab"></a>

识别传入麦克风的语音

<a id="code-code-group-识别传入麦克风的语音"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.RecognitionListener;
import com.alibaba.dashscope.resources.audio.RecognitionSession;
import com.alibaba.dashscope.types.audio.AsrResult;
import com.alibaba.dashscope.types.audio.AsrSessionParams;

import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.TargetDataLine;

import java.nio.ByteBuffer;
import java.time.Duration;
import java.util.Map;
import java.util.Collections;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class Main {
    public static void main(String[] args) throws InterruptedException {
        ExecutorService executorService = Executors.newSingleThreadExecutor();
        executorService.submit(new RealtimeRecognitionTask());
        executorService.shutdown();
        executorService.awaitTermination(1, TimeUnit.MINUTES);
        System.exit(0);
    }
}

class RealtimeRecognitionTask implements Runnable {
    @Override
    public void run() {
        try (DashScopeClient client = DashScopeClient.builder()
                // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                // 若没有将API Key配置到环境变量中，需将apiKey替换为自己的API Key
                // .apiKey("yourApikey")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build();
            RecognitionSession session = client.audio().asr().createSession(
                AsrSessionParams.builder()
                        .model("paraformer-realtime-v2")
                        .format("wav")
                        .sampleRate(16000)
                        // “language_hints”只支持paraformer-realtime-v2模型
                        .parameters(Collections.singletonMap("language_hints", new String[]{"zh", "en"}))
                        .build())) {
            // 注册回调接口，须在 session.start() 之前设置
            session.setListener(new RecognitionListener() {
                @Override
                public void onResult(AsrResult result) {
                    AsrResult.Sentence sentence = result.getSentence();
                    if (sentence == null) {
                        return;
                    }
                    if (Boolean.TRUE.equals(sentence.getSentenceEnd())) {
                        System.out.println("Final Result: " + sentence.getText());
                    } else {
                        System.out.println("Intermediate Result: " + sentence.getText());
                    }
                }

                @Override
                public void onComplete() {
                    System.out.println("Recognition complete");
                }

                @Override
                public void onError(Throwable e) {
                    System.out.println("RecognitionListener error: " + e.getMessage());
                }
            });
            try {
                // 发送 run-task 并阻塞等待 task-started
                session.start();
                // 创建音频格式
                AudioFormat audioFormat = new AudioFormat(16000, 16, 1, true, false);
                // 根据格式匹配默认录音设备
                TargetDataLine targetDataLine =
                        AudioSystem.getTargetDataLine(audioFormat);
                targetDataLine.open(audioFormat);
                // 开始录音
                targetDataLine.start();
                ByteBuffer buffer = ByteBuffer.allocate(1024);
                long start = System.currentTimeMillis();
                // 录音50s并进行实时转写
                while (System.currentTimeMillis() - start < 50000) {
                    int read = targetDataLine.read(buffer.array(), 0, buffer.capacity());
                    if (read > 0) {
                        buffer.limit(read);
                        // 将录音音频数据发送给流式识别服务
                        session.sendAudioFrame(buffer);
                        buffer = ByteBuffer.allocate(1024);
                        // 录音速率有限，防止cpu占用过高，休眠一小会儿
                        Thread.sleep(20);
                    }
                }
                // 结束音频输入：发送 finish-task 并阻塞等待 task-finished
                session.stop();
            } catch (Exception e) {
                e.printStackTrace();
            }
            // 等待回调数据排空
            session.awaitCompletion(Duration.ofSeconds(30));
            Duration firstPackageDelay = session.getFirstPackageDelay();
            Duration lastPackageDelay = session.getLastPackageDelay();
            System.out.println(
                    "[Metric] requestId: "
                            + session.getRequestId()
                            + ", first package delay ms: "
                            + (firstPackageDelay == null ? -1 : firstPackageDelay.toMillis())
                            + ", last package delay ms: "
                            + (lastPackageDelay == null ? -1 : lastPackageDelay.toMillis()));
        } catch (Exception e) {
            e.printStackTrace();
        }
        // try-with-resources 结束时自动关闭 Websocket 连接
    }
}
```

<a id="fig-code-group-识别本地语音文件-tab"></a>

识别本地语音文件

<a id="code-code-group-识别本地语音文件"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.RecognitionListener;
import com.alibaba.dashscope.resources.audio.RecognitionSession;
import com.alibaba.dashscope.types.audio.AsrResult;
import com.alibaba.dashscope.types.audio.AsrSessionParams;

import java.io.FileInputStream;
import java.nio.ByteBuffer;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Map;
import java.util.Collections;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

class TimeUtils {
    private static final DateTimeFormatter formatter =
            DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss.SSS");

    public static String getTimestamp() {
        return LocalDateTime.now().format(formatter);
    }
}

public class Main {
    public static void main(String[] args) throws InterruptedException {
        ExecutorService executorService = Executors.newSingleThreadExecutor();
        executorService.submit(new RealtimeRecognitionTask(Paths.get(System.getProperty("user.dir"), "{YOUR_AUDIO_FILE}")));
        executorService.shutdown();

        // wait for all tasks to complete
        executorService.awaitTermination(1, TimeUnit.MINUTES);
        System.exit(0);
    }
}

class RealtimeRecognitionTask implements Runnable {
    private static final int SAMPLE_RATE = 16000;
    private static final int CHUNK_MS = 100;
    private static final int CHUNK_BYTES = SAMPLE_RATE * CHUNK_MS / 1000 * 2; // 单声道 PCM16

    private Path filepath;

    public RealtimeRecognitionTask(Path filepath) {
        this.filepath = filepath;
    }

    @Override
    public void run() {
        String threadName = Thread.currentThread().getName();

        try (DashScopeClient client = DashScopeClient.builder()
                // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                // 若没有将API Key配置到环境变量中，需将apiKey替换为自己的API Key
                // .apiKey("yourApikey")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build();
            RecognitionSession session = client.audio().asr().createSession(
                AsrSessionParams.builder()
                        .model("paraformer-realtime-v2")
                        .format("wav")
                        .sampleRate(SAMPLE_RATE)
                        // “language_hints”只支持paraformer-realtime-v2模型
                        .parameters(Collections.singletonMap("language_hints", new String[]{"zh", "en"}))
                        .build())) {
            // 注册回调接口，须在 session.start() 之前设置
            session.setListener(new RecognitionListener() {
                @Override
                public void onResult(AsrResult result) {
                    AsrResult.Sentence sentence = result.getSentence();
                    if (sentence == null) {
                        return;
                    }
                    if (Boolean.TRUE.equals(sentence.getSentenceEnd())) {
                        System.out.println(TimeUtils.getTimestamp()+" "+
                                "[process " + threadName + "] Final Result:" + sentence.getText());
                    } else {
                        System.out.println(TimeUtils.getTimestamp()+" "+
                                "[process " + threadName + "] Intermediate Result: " + sentence.getText());
                    }
                }

                @Override
                public void onComplete() {
                    System.out.println(TimeUtils.getTimestamp()+" "+"[" + threadName + "] Recognition complete");
                }

                @Override
                public void onError(Throwable e) {
                    System.out.println(TimeUtils.getTimestamp()+" "+
                            "[" + threadName + "] RecognitionListener error: " + e.getMessage());
                }
            });

            try {
                // 发送 run-task 并阻塞等待 task-started
                session.start();
                // Please replace the path with your audio file path
                System.out.println(TimeUtils.getTimestamp()+" "+"[" + threadName + "] Input file_path is: " + this.filepath);
                // Read file and send audio by chunks
                FileInputStream fis = new FileInputStream(this.filepath.toFile());
                byte[] allData = new byte[fis.available()];
                int ret = fis.read(allData);
                fis.close();

                for (int i = 0; i * CHUNK_BYTES < allData.length; i ++) {
                    int start = i * CHUNK_BYTES;
                    int end = Math.min(start + CHUNK_BYTES, allData.length);
                    ByteBuffer byteBuffer = ByteBuffer.wrap(allData, start, end - start);
                    session.sendAudioFrame(byteBuffer);
                    Thread.sleep(CHUNK_MS);
                }

                System.out.println(TimeUtils.getTimestamp()+" "+LocalDateTime.now());
                // 结束音频输入：发送 finish-task 并阻塞等待 task-finished
                session.stop();
            } catch (Exception e) {
                e.printStackTrace();
            }
            // 等待回调数据排空
            session.awaitCompletion(Duration.ofSeconds(30));

            Duration firstPackageDelay = session.getFirstPackageDelay();
            Duration lastPackageDelay = session.getLastPackageDelay();
            System.out.println(
                    "["
                            + threadName
                            + "][Metric] requestId: "
                            + session.getRequestId()
                            + ", first package delay ms: "
                            + (firstPackageDelay == null ? -1 : firstPackageDelay.toMillis())
                            + ", last package delay ms: "
                            + (lastPackageDelay == null ? -1 : lastPackageDelay.toMillis()));
        } catch (Exception e) {
            e.printStackTrace();
        }
        // try-with-resources 结束时自动关闭 Websocket 连接
    }
}
```

<a id="双向流式调用-基于拉取"></a>

<a id="6734e006bc0gp"></a>

### 双向流式调用：基于拉取

提交单个语音实时转写任务，不注册回调接口，由单个接收线程遍历`results()`拉取实时识别结果。

<a id="accordion-点击查看完整示例-3"></a>

点击查看完整示例

直接调用[RecognitionSession](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#adcb5e9bddbyq)的`results()`方法开始消费识别结果。

`results()`方法返回一个`Iterable<AsrResult>`实例，您可以像遍历集合一样逐条处理识别结果。识别结果封装在`AsrResult`中，通过`getSentence()`读取单句信息。

`results()`拉取模式与`RecognitionListener`回调模式互斥，同一会话只能选择其一。需要边发音频边收结果时，可在独立线程发送音频、当前线程遍历`results()`。

<a id="code-block-2"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.RecognitionSession;
import com.alibaba.dashscope.types.audio.AsrResult;
import com.alibaba.dashscope.types.audio.AsrSessionParams;

import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.TargetDataLine;
import java.nio.ByteBuffer;
import java.time.Duration;
import java.util.Map;
import java.util.Collections;

public class Main {
    public static void main(String[] args) {
        try (DashScopeClient client = DashScopeClient.builder()
                // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                // 若没有将API Key配置到环境变量中，需将apiKey替换为自己的API Key
                // .apiKey("yourApikey")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build();
            RecognitionSession session = client.audio().asr().createSession(
                AsrSessionParams.builder()
                        .model("paraformer-realtime-v2")
                        .format("pcm")
                        .sampleRate(16000)
                        // “language_hints”只支持paraformer-realtime-v2模型
                        .parameters(Collections.singletonMap("language_hints", new String[]{"zh", "en"}))
                        .build())) {
            // 发送 run-task 并阻塞等待 task-started
            session.start();
            // 发送线程：从麦克风采集音频并发送给识别服务
            Thread sender =
                    new Thread(
                            () -> {
                                try {
                                    // 创建音频格式
                                    AudioFormat audioFormat = new AudioFormat(16000, 16, 1, true, false);
                                    // 根据格式匹配默认录音设备
                                    TargetDataLine targetDataLine =
                                            AudioSystem.getTargetDataLine(audioFormat);
                                    targetDataLine.open(audioFormat);
                                    // 开始录音
                                    targetDataLine.start();
                                    ByteBuffer buffer = ByteBuffer.allocate(1024);
                                    long start = System.currentTimeMillis();
                                    // 录音50s并进行实时转写
                                    while (System.currentTimeMillis() - start < 50000) {
                                        int read = targetDataLine.read(buffer.array(), 0, buffer.capacity());
                                        if (read > 0) {
                                            buffer.limit(read);
                                            // 将录音音频数据发送给流式识别服务
                                            session.sendAudioFrame(buffer);
                                            buffer = ByteBuffer.allocate(1024);
                                            // 录音速率有限，防止cpu占用过高，休眠一小会儿
                                            Thread.sleep(20);
                                        }
                                    }
                                    // 结束音频输入：发送 finish-task 并阻塞等待 task-finished
                                    session.stop();
                                } catch (Exception e) {
                                    e.printStackTrace();
                                }
                            });
            sender.start();
            // 接收线程（当前线程）：遍历 results() 实时拉取识别结果
            for (AsrResult result : session.results()) {
                AsrResult.Sentence sentence = result.getSentence();
                if (sentence == null) {
                    continue;
                }
                if (Boolean.TRUE.equals(sentence.getSentenceEnd())) {
                    System.out.println("Final Result: " + sentence.getText());
                } else {
                    System.out.println("Intermediate Result: " + sentence.getText());
                }
            }
            try {
                sender.join();
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
            Duration firstPackageDelay = session.getFirstPackageDelay();
            Duration lastPackageDelay = session.getLastPackageDelay();
            System.out.println(
                    "[Metric] requestId: "
                            + session.getRequestId()
                            + ", first package delay ms: "
                            + (firstPackageDelay == null ? -1 : firstPackageDelay.toMillis())
                            + ", last package delay ms: "
                            + (lastPackageDelay == null ? -1 : lastPackageDelay.toMillis()));
        } catch (Exception e) {
            e.printStackTrace();
        }
        // try-with-resources 结束时自动关闭 WebSocket 连接
        System.exit(0);
    }
}
```

<a id="高并发调用"></a>

<a id="ea8503736dlf7"></a>

### 高并发调用

在DashScope Java SDK中，采用了OkHttp3的连接池技术，以减少重复建立连接的开销。详情请参见[实时语音识别用户指南](../model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md)。

<a id="请求参数"></a>

<a id="d72d661a1brzp"></a>

## 请求参数

通过`AsrSessionParams`的链式方法配置模型、采样率、音频格式等参数。配置完成的参数对象传入[核心会话（createSession）](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#adcb5e9bddbyq)创建识别会话。其中`model`、`format`、`sampleRate`、`vocabularyId`、`disfluencyRemovalEnabled`有对应的链式方法，其余服务参数通过`parameters`方法透传。

<a id="accordion-点击查看示例"></a>

点击查看示例

<a id="code-block-3"></a>

```java
AsrSessionParams param = AsrSessionParams.builder()
  .model("paraformer-realtime-v2")
  .format("pcm")
  .sampleRate(16000)
  // “language_hints”只支持paraformer-realtime-v2模型
  .parameters(Collections.singletonMap("language_hints", new String[]{"zh", "en"}))
  .build();
```

<table><thead><tr><th><strong>参数</strong></th><th><strong>类型</strong></th><th><strong>默认值</strong></th><th><strong>是否必须</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><p>model</p></td><td><p>String</p></td><td><ul><li></li></ul></td><td><p>是</p></td><td><p>用于实时语音识别的模型。详情请参见<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#1e173d999c1th">模型列表</a>。</p></td></tr><tr><td><p>sampleRate</p></td><td><p>Integer</p></td><td><ul><li></li></ul></td><td><p>是</p></td><td><p>设置待识别音频采样率（单位Hz）。</p><p>因模型而异：</p><ul><li>paraformer-realtime-v2支持任意采样率。</li><li>paraformer-realtime-8k-v2仅支持8000Hz采样率。</li></ul></td></tr><tr><td><p>format</p></td><td><p>String</p></td><td><ul><li></li></ul></td><td><p>是</p></td><td><p>设置待识别音频格式。</p><p>支持的音频格式：pcm、wav、mp3、opus、speex、aac、amr。</p><div><div><p><strong>重要</strong>opus/speex：必须使用Ogg封装；</p><p>wav：必须为PCM编码；</p><p>amr：仅支持AMR-NB类型。</p></div></div></td></tr><tr><td><p>vocabularyId</p></td><td><p>String</p></td><td><ul><li></li></ul></td><td><p>否</p></td><td><p>设置热词ID，若未设置则不生效。v2及更高版本模型设置热词ID时使用该字段。</p><p>在本次语音识别中，将应用与该热词ID对应的热词信息。具体使用方法请参见<a href="../model-api-reference/audio-api-directory/speech-recognition-api-reference/custom-hot-words.md">定制热词</a>。</p></td></tr><tr><td><p>disfluencyRemovalEnabled</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>设置是否过滤语气词：</p><ul><li>true：过滤语气词</li><li>false（默认）：不过滤语气词</li></ul></td></tr><tr><td><p>language_hints</p></td><td><p>String[]</p></td><td><p>[&quot;zh&quot;, &quot;en&quot;]</p></td><td><p>否</p></td><td><p>设置待识别语言代码。如果无法提前确定语种，可不设置，模型会自动识别语种。</p><p>目前支持的语言代码：</p><ul><li>zh: 中文</li><li>en: 英文</li><li>ja: 日语</li><li>yue: 粤语</li><li>ko: 韩语</li><li>de：德语</li><li>fr：法语</li><li>ru：俄语</li></ul><p>该参数仅对支持多语言的模型生效（参见<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#1e173d999c1th">模型列表</a>）。</p><div><div><p><strong>说明</strong><code>language_hints</code>需要通过<code>AsrSessionParams</code>实例的<code>parameters</code>方法进行设置：</p><a id="code-block-4"></a><pre class="language-java"><code>AsrSessionParams param = AsrSessionParams.builder()
 .model(&quot;paraformer-realtime-v2&quot;)
 .format(&quot;pcm&quot;)
 .sampleRate(16000)
 .parameters(Collections.singletonMap(&quot;language_hints&quot;, new String[]{&quot;zh&quot;, &quot;en&quot;}))
 .build();
</code></pre></div></div></td></tr><tr><td><p>semantic_punctuation_enabled</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>设置是否开启语义断句，默认关闭。</p><ul><li>true：开启语义断句，关闭VAD（Voice Activity Detection，语音活动检测）断句。</li><li>false（默认）：开启VAD（Voice Activity Detection，语音活动检测）断句，关闭语义断句。</li></ul><p>语义断句准确性更高，适合会议转写场景；VAD（Voice Activity Detection，语音活动检测）断句延迟较低，适合交互场景。</p><p>通过调整<code>semantic_punctuation_enabled</code>参数，可以灵活切换语音识别的断句方式以适应不同场景需求。</p><p>该参数仅在模型为v2及更高版本时生效。</p><div><div><p><strong>说明</strong><code>semantic_punctuation_enabled</code>需要通过<code>AsrSessionParams</code>实例的<code>parameters</code>方法进行设置：</p><a id="code-block-5"></a><pre class="language-java"><code>AsrSessionParams param = AsrSessionParams.builder()
 .model(&quot;paraformer-realtime-v2&quot;)
 .format(&quot;pcm&quot;)
 .sampleRate(16000)
 .parameters(Collections.singletonMap(&quot;semantic_punctuation_enabled&quot;, true))
 .build();
</code></pre></div></div></td></tr><tr><td><p>max_sentence_silence</p></td><td><p>Integer</p></td><td><p>800</p></td><td><p>否</p></td><td><p>设置VAD（Voice Activity Detection，语音活动检测）断句的静音时长阈值（单位为ms）。</p><p>当一段语音后的静音时长超过该阈值时，系统会判定该句子已结束。</p><p>参数范围为200ms至6000ms，默认值为800ms。</p><p>该参数仅在<code>semantic_punctuation_enabled</code>参数为false（VAD断句）且模型为v2及更高版本时生效。</p><div><div><p><strong>说明</strong><code>max_sentence_silence</code>需要通过<code>AsrSessionParams</code>实例的<code>parameters</code>方法进行设置：</p><a id="code-block-6"></a><pre class="language-java"><code>AsrSessionParams param = AsrSessionParams.builder()
 .model(&quot;paraformer-realtime-v2&quot;)
 .format(&quot;pcm&quot;)
 .sampleRate(16000)
 .parameters(Collections.singletonMap(&quot;max_sentence_silence&quot;, 800))
 .build();
</code></pre></div></div></td></tr><tr><td><p>multi_threshold_mode_enabled</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>该开关打开时（true）可以防止VAD断句切割过长。默认关闭。</p><p>该参数仅在<code>semantic_punctuation_enabled</code>参数为false（VAD断句）且模型为v2及更高版本时生效。</p><div><div><p><strong>说明</strong><code>multi_threshold_mode_enabled</code>需要通过<code>AsrSessionParams</code>实例的<code>parameters</code>方法进行设置：</p><a id="code-block-7"></a><pre class="language-java"><code>AsrSessionParams param = AsrSessionParams.builder()
 .model(&quot;paraformer-realtime-v2&quot;)
 .format(&quot;pcm&quot;)
 .sampleRate(16000)
 .parameters(Collections.singletonMap(&quot;multi_threshold_mode_enabled&quot;, true))
 .build();
</code></pre></div></div></td></tr><tr><td><p>punctuation_prediction_enabled</p></td><td><p>boolean</p></td><td><p>true</p></td><td><p>否</p></td><td><p>设置是否在识别结果中自动添加标点：</p><ul><li>true（默认）：是</li><li>false：否</li></ul><p>该参数仅在模型为v2及更高版本时生效。</p><div><div><p><strong>说明</strong><code>punctuation_prediction_enabled</code>需要通过<code>AsrSessionParams</code>实例的<code>parameters</code>方法进行设置：</p><a id="code-block-8"></a><pre class="language-java"><code>AsrSessionParams param = AsrSessionParams.builder()
 .model(&quot;paraformer-realtime-v2&quot;)
 .format(&quot;pcm&quot;)
 .sampleRate(16000)
 .parameters(Collections.singletonMap(&quot;punctuation_prediction_enabled&quot;, false))
 .build();
</code></pre></div></div></td></tr><tr><td><p>heartbeat</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>当需要与服务端保持长连接时，可通过该开关进行控制：</p><ul><li><p>true：在持续发送静音音频的情况下，可保持与服务端的连接不中断。</p></li><li><p>false（默认）：即使持续发送静音音频，连接也将在一定时间后因超时而断开。</p><p>静音音频指的是在音频文件或数据流中没有声音信号的内容。静音音频可以通过多种方法生成，例如使用音频编辑软件如Audacity或Adobe Audition，或者通过命令行工具如FFmpeg。</p></li></ul><p>该参数仅在模型为v2及更高版本时生效。</p><div><div><p><strong>说明</strong>使用该字段时，SDK版本不能低于3.0.0。</p><p><code>heartbeat</code>需要通过<code>AsrSessionParams</code>实例的<code>parameters</code>方法进行设置：</p><a id="code-block-9"></a><pre class="language-java"><code>AsrSessionParams param = AsrSessionParams.builder()
 .model(&quot;paraformer-realtime-v2&quot;)
 .format(&quot;pcm&quot;)
 .sampleRate(16000)
 .parameters(Collections.singletonMap(&quot;heartbeat&quot;, true))
 .build();
</code></pre></div></div></td></tr><tr><td><p>inverse_text_normalization_enabled</p></td><td><p>boolean</p></td><td><p>true</p></td><td><p>否</p></td><td><p>设置是否开启ITN（Inverse Text Normalization，逆文本正则化）。</p><p>默认开启（true）。开启后，中文数字将转换为阿拉伯数字。</p><p>该参数仅在模型为v2及更高版本时生效。</p><div><div><p><strong>说明</strong><code>inverse_text_normalization_enabled</code>需要通过<code>AsrSessionParams</code>实例的<code>parameters</code>方法进行设置：</p><a id="code-block-10"></a><pre class="language-java"><code>AsrSessionParams param = AsrSessionParams.builder()
 .model(&quot;paraformer-realtime-v2&quot;)
 .format(&quot;pcm&quot;)
 .sampleRate(16000)
 .parameters(Collections.singletonMap(&quot;inverse_text_normalization_enabled&quot;, false))
 .build();
</code></pre></div></div></td></tr><tr><td><p>apiKey</p></td><td><p>String</p></td><td><ul><li></li></ul></td><td><p>否</p></td><td><p>用户API Key。</p></td></tr></tbody></table>

<a id="接口参考"></a>

<a id="8b0d2507910sx"></a>

<a id="关键接口"></a>

## 接口参考

<a id="recognitionsession会话"></a>

<a id="adcb5e9bddbyq"></a>

### `RecognitionSession`会话

`RecognitionSession`通过`client.audio().asr().createSession(...)`创建（import路径为`com.alibaba.dashscope.resources.audio.RecognitionSession`）。它实现了`AutoCloseable`，推荐通过try-with-resources管理，任务结束后自动关闭连接。它的关键接口如下：

<table><thead><tr><th><strong>接口/方法</strong></th><th><strong>参数</strong></th><th><strong>返回值</strong></th><th><strong>描述</strong></th></tr></thead><tbody><tr><td><a id="code-block-11"></a><pre class="language-java"><code>public void setListener(RecognitionListener listener)
</code></pre></td><td><ul><li><code>listener</code>：<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#3639e1cb40mxi">回调接口（RecognitionListener）</a></li></ul></td><td><p>无</p></td><td><p>注册回调接口。须在首次调用<code>start</code>之前设置，且与<code>results()</code>拉取模式互斥，同一会话只能选择其一。</p></td></tr><tr><td><a id="code-block-12"></a><pre class="language-java"><code>public void start()
</code></pre></td><td><p>无</p></td><td><p>无</p></td><td><p>发送run-task并阻塞等待task-started，随后会话进入可发送音频的状态。</p></td></tr><tr><td><a id="code-block-13"></a><pre class="language-java"><code>public void updateContext(Map&lt;String, Object&gt; payloadInput)
</code></pre></td><td><ul><li><code>payloadInput</code>：上下文结构体，作为payload的input部分原样透传</li></ul></td><td><p>无</p></td><td><p>发送continue-task携带对话上下文，须在<code>start</code>之后、发送音频之前调用。</p></td></tr><tr><td><a id="code-block-14"></a><pre class="language-java"><code>public void sendAudioFrame(ByteBuffer audioFrame)
</code></pre></td><td><ul><li><code>audioFrame</code>：二进制音频流，为<code>ByteBuffer</code>类型（也支持<code>byte[]</code>重载）</li></ul></td><td><p>无</p></td><td><p>推送音频，每次推送的音频流不宜过大或过小，建议每包音频时长为100ms左右，大小在1KB~16KB之间。</p><p>识别结果通过<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#3639e1cb40mxi">回调接口（RecognitionListener）</a>的onResult方法获取，或通过results()拉取。</p></td></tr><tr><td><a id="code-block-15"></a><pre class="language-java"><code>public void stop()
</code></pre></td><td><p>无</p></td><td><p>无</p></td><td><p>停止实时识别：发送finish-task并阻塞当前线程，直到收到task-finished（收到task-failed会抛出异常）。</p><p>回调数据排空后，回调实例<code>RecognitionListener</code>的<code>onComplete</code>或者<code>onError</code>会被触发。</p></td></tr><tr><td><a id="code-block-16"></a><pre class="language-java"><code>public Iterable&lt;AsrResult&gt; results()
</code></pre></td><td><p>无</p></td><td><p><code>Iterable&amp;lt;AsrResult&amp;gt;</code></p></td><td><p>拉取识别结果。与<code>setListener</code>回调模式互斥；任务结束后仍可遍历缓冲的结果。</p></td></tr><tr><td><a id="code-block-17"></a><pre class="language-java"><code>public boolean awaitCompletion(Duration timeout)
</code></pre></td><td><ul><li><code>timeout</code>：等待时长</li></ul></td><td><p>是否在超时前完成</p></td><td><p>等待回调交付与连接清理结束（仅回调模式），不要在回调方法内调用。</p></td></tr><tr><td><a id="code-block-18"></a><pre class="language-java"><code>public void close()
</code></pre></td><td><p>无</p></td><td><p>无</p></td><td><p>关闭会话并释放WebSocket连接（幂等且为终态）。会话实现了<code>AutoCloseable</code>，推荐通过try-with-resources自动调用；也提供<code>forceClose()</code>立即中断当前连接。关于如何复用连接提升效率请参考<a href="../model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md">实时语音识别用户指南</a>。</p></td></tr><tr><td><a id="code-block-19"></a><pre class="language-java"><code>public String getRequestId()
</code></pre></td><td><p>无</p></td><td><p>requestId</p></td><td><p>获取当前任务的requestId，在调用<code>start</code>开始新任务之后可以使用。另有<code>getTaskId()</code>获取当前任务的任务ID。</p></td></tr><tr><td><a id="code-block-20"></a><pre class="language-java"><code>public Duration getFirstPackageDelay()
</code></pre></td><td><p>无</p></td><td><p>首包延迟（<code>java.time.Duration</code>，对应事件尚未发生时为null）</p></td><td><p>获取首包延迟，从发送第一包音频到收到首包识别结果延迟，在任务完成后使用。打印时可调用<code>toMillis()</code>转换为毫秒。</p></td></tr><tr><td><a id="code-block-21"></a><pre class="language-java"><code>public Duration getLastPackageDelay()
</code></pre></td><td><p>无</p></td><td><p>尾包延迟（<code>java.time.Duration</code>，对应事件尚未发生时为null）</p></td><td><p>获得尾包延迟，发送<code>stop</code>指令到最后一包识别结果下发耗时，在任务完成后使用。打印时可调用<code>toMillis()</code>转换为毫秒。</p></td></tr><tr><td><a id="code-block-22"></a><pre class="language-java"><code>public LastResponse getLastResponse()
</code></pre></td><td><p>无</p></td><td><p>最后一帧文本事件的header与最新用量信息</p></td><td><p>获取最近一次文本事件的信息（事件名、taskId、requestId、错误码等）。</p></td></tr><tr><td><a id="code-block-23"></a><pre class="language-java"><code>public Usage getUsage()
</code></pre></td><td><p>无</p></td><td><p>用量信息</p></td><td><p>获取最近一次非空的任务用量信息，在任务完成后使用。</p></td></tr></tbody></table>

<a id="回调接口-recognitionlistener"></a>

<a id="3639e1cb40mxi"></a>

### 回调接口（`RecognitionListener`）

[双向流式调用](paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#9d1e5f6852jr8)时，服务端会通过回调的方式，将识别结果和关键流程信息返回给客户端。您需要实现回调方法，处理服务端返回的信息或者数据。

回调方法的实现，通过实现接口`RecognitionListener`完成。识别结果封装在`AsrResult`中，通过`onResult`方法接收。

回调在独立的SDK工作线程上串行交付，回调方法应快速返回；`onConnected`表示WebSocket握手成功，不等于`task-started`。当前任务的requestId可通过`session.getRequestId()`获取。

<a id="accordion-示例"></a>

示例

<a id="code-block-24"></a>

```java
RecognitionListener listener = new RecognitionListener() {
    @Override
    public void onResult(AsrResult result) {
        System.out.println("识别文本为：" + result.getSentence().getText());
        // 在此实现处理语音识别结果的逻辑
    }

    @Override
    public void onComplete() {
        System.out.println("任务完成");
    }

    @Override
    public void onError(Throwable e) {
        System.out.println("任务失败：" + e.getMessage());
    }
};
```

<table><thead><tr><th><strong>接口/方法</strong></th><th><strong>参数</strong></th><th><strong>返回值</strong></th><th><strong>描述</strong></th></tr></thead><tbody><tr><td><a id="code-block-25"></a><pre class="language-java"><code>public void onResult(AsrResult result)
</code></pre></td><td><ul><li><code>result</code>：<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#11a082e1d9ijq">实时识别结果（AsrResult）</a></li></ul></td><td><p>无</p></td><td><p>当服务端返回识别结果时会被回调。</p></td></tr><tr><td><a id="code-block-26"></a><pre class="language-java"><code>public void onConnected(WsConnectionInfo info)
</code></pre></td><td><ul><li><code>info</code>：连接信息（requestId、connectionId、状态码等）</li></ul></td><td><p>无</p></td><td><p>WebSocket握手成功后被回调（默认方法，可不实现）。表示连接建立，不等于<code>task-started</code>。</p></td></tr><tr><td><a id="code-block-27"></a><pre class="language-java"><code>public void onComplete()
</code></pre></td><td><p>无</p></td><td><p>无</p></td><td><p>任务完成后该接口被回调。</p></td></tr><tr><td><a id="code-block-28"></a><pre class="language-java"><code>public void onError(Throwable e)
</code></pre></td><td><ul><li><code>e</code>：异常信息</li></ul></td><td><p>无</p></td><td><p>发生异常时该接口被回调。</p></td></tr></tbody></table>

<a id="响应结果"></a>

<a id="60280ef1ec77f"></a>

### 响应结果

<a id="实时识别结果-asrresult"></a>

<a id="11a082e1d9ijq"></a>

#### 实时识别结果（`AsrResult`）

`AsrResult`代表一次实时识别的结果。

<table><thead><tr><th><strong>接口/方法</strong></th><th><strong>参数</strong></th><th><strong>返回值</strong></th><th><strong>描述</strong></th></tr></thead><tbody><tr><td><a id="code-block-29"></a><pre class="language-java"><code>public Usage getUsage()
</code></pre></td><td><p>无</p></td><td><p>用量信息</p></td><td><p>获取本次结果的用量信息。</p></td></tr><tr><td><a id="code-block-30"></a><pre class="language-java"><code>public Sentence getSentence()
</code></pre></td><td><p>无</p></td><td><p><a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#e3e502b072h3a">单句信息（AsrResult.Sentence）</a></p></td><td><p>获取单句信息，包括时间戳和文本信息等。</p></td></tr></tbody></table>

<a id="单句信息-asrresult-sentence"></a>

<a id="e3e502b072h3a"></a>

#### 单句信息（`AsrResult.Sentence`）

<table><thead><tr><th><strong>接口/方法</strong></th><th><strong>参数</strong></th><th><strong>返回值</strong></th><th><strong>描述</strong></th></tr></thead><tbody><tr><td><a id="code-block-31"></a><pre class="language-java"><code>public Long getBeginTime()
</code></pre></td><td><p>无</p></td><td><p>句子开始时间，单位为ms</p></td><td><p>返回句子开始时间。</p></td></tr><tr><td><a id="code-block-32"></a><pre class="language-java"><code>public Long getEndTime()
</code></pre></td><td><p>无</p></td><td><p>句子结束时间，单位为ms</p></td><td><p>返回句子结束时间。</p></td></tr><tr><td><a id="code-block-33"></a><pre class="language-java"><code>public String getText()
</code></pre></td><td><p>无</p></td><td><p>识别文本</p></td><td><p>返回识别文本。</p></td></tr><tr><td><a id="code-block-34"></a><pre class="language-java"><code>public Boolean getSentenceEnd()
</code></pre></td><td><p>无</p></td><td><p>是否是完整句子，即产生断句</p></td><td><p>判断给定句子是否已经结束。</p></td></tr><tr><td><a id="code-block-35"></a><pre class="language-java"><code>public Map&lt;String, Object&gt; getExtra()
</code></pre></td><td><p>无</p></td><td><p>Map集合</p></td><td><p>返回服务端下发的其他单句字段，键为字段名。包括<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#125fb5faa3y7t">字时间戳信息</a>（<code>words</code>）与情感识别字段（<code>emo_tag</code>、<code>emo_confidence</code>，仅<code>paraformer-realtime-8k-v2</code>模型支持，且只有<code>getSentenceEnd</code>返回<code>true</code>时才显示，详见<a href="paraformer-real-time-speech-recognition-java-sdk-7a1a7974a8aacc5d.md#1e173d999c1th">模型列表</a>中的情感识别说明）。</p></td></tr></tbody></table>

<a id="字时间戳信息"></a>

<a id="125fb5faa3y7t"></a>

#### 字时间戳信息

3.x SDK 不再为字级时间戳提供类型化的`Word`类。服务端下发的`words`等未知单句字段会保留在`AsrResult.Sentence`的`getExtra()`返回的Map中，键为字段名；每个字的信息包含`begin_time`、`end_time`、`text`、`punctuation`等字段，可按需解析。

<a id="更多示例"></a>

<a id="a197604bf2kyv"></a>

## 更多示例

更多示例，请参见[GitHub](https://github.com/aliyun/alibabacloud-bailian-speech-demo)。

<a id="错误码"></a>

<a id="605d5ca873bnd"></a>

## 错误码

如遇报错问题，请参见[错误码](../model-api-reference/preparations/error-code.md)进行排查。

若问题仍未解决，请加入[开发者群](https://github.com/aliyun/alibabacloud-bailian-speech-demo)反馈遇到的问题，并提供Request ID，以便进一步排查问题。

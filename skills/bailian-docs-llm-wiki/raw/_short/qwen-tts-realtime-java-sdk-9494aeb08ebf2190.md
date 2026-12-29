---
source_url: https://help.aliyun.com/zh/model-studio/qwen-tts-realtime-java-sdk
---

# Qwen-TTS-Realtime Java SDK

本文介绍 DashScope Java SDK 调用 Qwen-TTS-Realtime 系列模型时的关键接口与请求参数。

<a id="前提条件"></a>

<a id="8779ce97deiou"></a>

<a id="前期准备"></a>

## 前提条件

DashScope Java SDK 版本需要不低于3.0.0。

<a id="快速开始"></a>

<a id="3dc1a29b077gt"></a>

## 快速开始

Java SDK 3.x 中，Qwen-TTS 系列模型统一通过 HTTP 接口调用：`client.audio().tts().stream(...)`（流式合成，边生成边返回音频块）或 `client.audio().tts().synthesize(...)`（一次性合成）。旧版 2.x 基于 WebSocket 双工会话的调用方式（`updateSession`/`appendText`/`commit`接口与`server_commit`/`commit`两种提交模式）已迁入 SDK 的 legacy 包，SDK 4.0 将移除，请按下述示例迁移。

与旧版 2.x 的语义差异：

-   文本输入：3.x 不再支持逐句`appendText`/`commit`（含 server\_commit 模式下的服务端自动断句），整段文本通过`text`参数一次性传入，音频流式返回；若业务必须使用 WebSocket 逐句输入语义，Qwen-TTS 家族在 3.x 暂无等价形态（`tts().createSession` 的 WebSocket 双工会话属于 CosyVoice 家族的任务协议，不能用作 Qwen-TTS 的替代）。
-   结果获取：3.x 无旧版的事件回调接口（`onEvent`/`onClose`等），流式结果通过`ResponseStream`迭代读取，一次性结果通过`TtsSynthesisResult`获取。
-   音频数据：`ResponseStream`直接返回原始音频字节，无需再对 Base64 字符串解码。

<a id="fig-code-group"></a>

<a id="fig-code-group-流式合成-tab"></a>

流式合成

<a id="code-code-group-流式合成"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;
import com.alibaba.dashscope.types.common.ResponseStream;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.LineUnavailableException;
import javax.sound.sampled.SourceDataLine;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;

public class Main {
    // 待合成的多句文本（3.x 中整段提交，SDK 流式返回音频）
    static String[] textToSynthesize = {
            "对吧~我就特别喜欢这种超市",
            "尤其是过年的时候",
            "去逛超市",
            "就会觉得",
            "超级超级开心！",
            "想买好多好多的东西呢！"
    };
    static int sampleRate = 24000;
    static String audioFormat = "pcm";

    // 实时PCM音频播放器：边接收音频块边播放，并累计音频用于保存完整文件
    public static class RealtimePcmPlayer {
        private final SourceDataLine line;
        private final ByteArrayOutputStream totalAudioStream = new ByteArrayOutputStream();

        // 构造函数初始化音频格式和音频线路
        public RealtimePcmPlayer(int sampleRate) throws LineUnavailableException {
            AudioFormat audioFormat = new AudioFormat(sampleRate, 16, 1, true, false);
            DataLine.Info info = new DataLine.Info(SourceDataLine.class, audioFormat);
            line = (SourceDataLine) AudioSystem.getLine(info);
            line.open(audioFormat);
            line.start();
        }

        // 播放一个音频块（stream 返回原始音频字节，无需 Base64 解码）
        public void write(byte[] chunk) {
            if (chunk == null || chunk.length == 0) {
                return;
            }
            line.write(chunk, 0, chunk.length);
            totalAudioStream.write(chunk, 0, chunk.length);
        }

        // 等待缓冲区中的音频播放完成
        public void waitForComplete() {
            line.drain();
        }

        // 关闭播放器并保存完整音频文件
        public void shutdown() throws IOException {
            line.close();
            File file = new File("TotalAudio_" + sampleRate + "." + audioFormat);
            try (FileOutputStream fos = new FileOutputStream(file)) {
                fos.write(totalAudioStream.toByteArray());
            }
        }
    }

    public static void main(String[] args) throws LineUnavailableException, IOException {
        // 创建实时音频播放器实例
        RealtimePcmPlayer audioPlayer = new RealtimePcmPlayer(sampleRate);

        // 多句文本拼接为整段输入（3.x 不再逐句 append/commit）
        String text = String.join("", textToSynthesize);

        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                // 默认为华北2（北京）地域，新加坡地域使用 .region("ap-southeast-1")
                .build();
             // 流式合成：边生成边返回音频块
             ResponseStream<byte[]> stream = client.audio().tts().stream(
                     TtsSynthesizeParams.builder()
                             .model("qwen3-tts-flash-realtime")
                             .voice("Cherry")
                             .text(text)
                             .format(audioFormat)
                             .sampleRate(sampleRate)
                             .build())) {
            for (byte[] chunk : stream) {
                // 实时播放音频
                audioPlayer.write(chunk);
            }
        }

        // 等待音频播放完成并关闭播放器
        audioPlayer.waitForComplete();
        audioPlayer.shutdown();
    }
}
```

<a id="fig-code-group-交互式合成-tab"></a>

交互式合成

<a id="code-code-group-交互式合成"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;
import com.alibaba.dashscope.types.common.ResponseStream;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.LineUnavailableException;
import javax.sound.sampled.SourceDataLine;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.Scanner;

public class Main {
    static int sampleRate = 24000;
    static String audioFormat = "pcm";

    // 实时PCM音频播放器（与“流式合成”示例相同）
    public static class RealtimePcmPlayer {
        private final SourceDataLine line;
        private final ByteArrayOutputStream totalAudioStream = new ByteArrayOutputStream();

        // 构造函数初始化音频格式和音频线路
        public RealtimePcmPlayer(int sampleRate) throws LineUnavailableException {
            AudioFormat audioFormat = new AudioFormat(sampleRate, 16, 1, true, false);
            DataLine.Info info = new DataLine.Info(SourceDataLine.class, audioFormat);
            line = (SourceDataLine) AudioSystem.getLine(info);
            line.open(audioFormat);
            line.start();
        }

        // 播放一个音频块（stream 返回原始音频字节，无需 Base64 解码）
        public void write(byte[] chunk) {
            if (chunk == null || chunk.length == 0) {
                return;
            }
            line.write(chunk, 0, chunk.length);
            totalAudioStream.write(chunk, 0, chunk.length);
        }

        // 等待缓冲区中的音频播放完成
        public void waitForComplete() {
            line.drain();
        }

        // 关闭播放器并保存完整音频文件
        public void shutdown() throws IOException {
            line.close();
            File file = new File("TotalAudio_" + sampleRate + "." + audioFormat);
            try (FileOutputStream fos = new FileOutputStream(file)) {
                fos.write(totalAudioStream.toByteArray());
            }
        }
    }

    public static void main(String[] args) throws LineUnavailableException, IOException {
        Scanner scanner = new Scanner(System.in);

        // 创建实时播放器实例
        RealtimePcmPlayer audioPlayer = new RealtimePcmPlayer(sampleRate);

        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY")).build()) {
            System.out.println("输入文本并按Enter发送，输入'quit'退出程序");

            // 循环读取用户输入：每行文本触发一次独立的流式合成
            // （旧版 commit 模式的逐句提交，在 3.x 中改为按请求整段合成）
            while (true) {
                System.out.print("请输入要合成的文本: ");
                String text = scanner.nextLine();

                // 如果用户输入quit，则退出程序
                if ("quit".equalsIgnoreCase(text.trim())) {
                    System.out.println("正在退出程序...");
                    break;
                }

                // 如果用户输入为空，跳过
                if (text.trim().isEmpty()) {
                    continue;
                }

                // 发送文本并流式合成
                try (ResponseStream<byte[]> stream = client.audio().tts().stream(
                        TtsSynthesizeParams.builder()
                                .model("qwen3-tts-flash-realtime")
                                .voice("Cherry")
                                .text(text)
                                .format(audioFormat)
                                .sampleRate(sampleRate)
                                .build())) {
                    for (byte[] chunk : stream) {
                        // 实时播放音频
                        audioPlayer.write(chunk);
                    }
                }
                System.out.println("response done");
                // 等待本次合成音频播放完成
                audioPlayer.waitForComplete();
            }
        }

        // 清理资源并保存完整音频
        audioPlayer.shutdown();
        scanner.close();
    }
}
```

访问[github](https://github.com/aliyun/alibabacloud-bailian-speech-demo/tree/master/samples/conversation/omni)下载更多示例代码。

<a id="请求参数"></a>

<a id="cb904fc48ck5u"></a>

## 请求参数

下述请求参数通过`TtsSynthesizeParams`对象的链式方法（builder）配置、之后作为参数传入`client.audio().tts()`的`synthesize`或`stream`接口完成配置。其中`model`和`text`为必填，缺失时`build()`会抛出`IllegalArgumentException`。

连接相关配置在`DashScopeClient.builder()`上设置：`apiKey(...)`指定API Key；`region(...)`指定地域，默认为`cn-beijing`（华北2/北京地域），新加坡地域使用`ap-southeast-1`。北京与新加坡地域的API Key不同，获取API Key：[https://help.aliyun.com/zh/model-studio/get-api-key](../model-api-reference/preparations/get-api-key.md)

<table><thead><tr><th><p><strong>参数</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>是否必须</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p>model</p></td><td><p>String</p></td><td><p>是</p></td><td><div><p>模型名称。参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/realtime-tts-user-guide.md#4a43cc1bb7kxg">支持的模型</a>。</p></div></td></tr><tr><td><p>text</p></td><td><p>String</p></td><td><p>是</p></td><td><div><p>待合成的文本。3.x 中文本整段传入，不支持旧版的逐句追加（appendText）与提交（commit）。</p></div></td></tr><tr><td><p>voice</p></td><td><p>String</p></td><td><p>是</p></td><td><div><p>语音合成所使用的音色。参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/qwen-tts-voice-list.md">Qwen-TTS音色列表</a>。</p></div></td></tr><tr><td><p>format</p></td><td><p>String</p></td><td><p>否</p></td><td><div><p>模型输出音频的格式。</p><p>支持的格式：</p><ul><li><p><code>pcm</code>（默认）</p></li><li><p><code>wav</code></p></li><li><p><code>mp3</code></p></li><li><p><code>opus</code></p></li></ul></div></td></tr><tr><td><p>sampleRate</p></td><td><p>int</p></td><td><p>否</p></td><td><div><p>模型输出音频的采样率（Hz）。</p><p>支持的采样率：</p><ul><li><p>8000</p></li><li><p>16000</p></li><li><p>24000（默认）</p></li><li><p>48000</p></li></ul></div></td></tr><tr><td><p>volume</p></td><td><p>int</p></td><td><p>否</p></td><td><div><p>音频的音量。</p><p>取值范围：[0, 100]。</p></div></td></tr><tr><td><p>rate</p></td><td><p>float</p></td><td><p>否</p></td><td><div><p>音频的语速（对应旧版参数speechRate）。1.0为正常语速，小于1.0为慢速，大于1.0为快速。</p><p>默认值：1.0。</p><p>取值范围：[0.5, 2.0]。</p></div></td></tr><tr><td><p>pitch</p></td><td><p>float</p></td><td><p>否</p></td><td><div><p>合成音频的语调（对应旧版参数pitchRate）。</p><p>默认值：1.0。</p><p>取值范围：[0.5, 2.0]。</p></div></td></tr><tr><td><p>parameters</p></td><td><p>Map&lt;String, Object&gt;</p></td><td><p>否</p></td><td><div><p>服务端扩展参数，键值对会合并进请求的<code>parameters</code>透传（run-task 载荷），可用键以服务端支持为准，例如：</p><ul><li><p><code>language_type</code>：指定合成音频的语种，默认为<code>Auto</code>。文本为单一语种时，指定具体语种能显著提升合成质量，可选值：<code>Chinese</code>、<code>English</code>、<code>German</code>、<code>Italian</code>、<code>Portuguese</code>、<code>Spanish</code>、<code>Japanese</code>、<code>Korean</code>、<code>French</code>、<code>Russian</code></p></li><li><p><code>bit_rate</code>：音频的<a href="https://opus-codec.org/">码率</a>（kbps）。仅在<code>format</code>为<code>opus</code>时可用。默认值：128。取值范围：[6, 510]。</p></li></ul></div></td></tr></tbody></table>

<a id="接口参考"></a>

<a id="e580668d035j6"></a>

<a id="关键接口"></a>

## 接口参考

<a id="dashscopeclient类"></a>

<a id="37a6cc33a7jk8"></a>

### DashScopeClient类

引入方法：

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
```

`DashScopeClient` 是 SDK 3.x 的同步客户端入口，实现了 `AutoCloseable`，建议配合 try-with-resources 使用。常用方法：

| 方法 | 说明 |
| --- | --- |
| apiKey(String apiKey) | 设置API Key；也可通过环境变量`DASHSCOPE_API_KEY`提供。 |
| region(String region) | 设置地域，默认为`cn-beijing`（华北2/北京地域），新加坡地域为`ap-southeast-1`。 |
| build() | 构建`DashScopeClient`实例。 |
| audio() | 获取音频能力入口，`audio().tts()`返回TtsService实例。 |

<a id="ttsservice类-通过client-audio-tts-获取"></a>

<a id="7d80f97d4fgc3"></a>

### TtsService类（通过client.audio().tts()获取）

Qwen-TTS系列模型的HTTP语音合成接口：

| 方法 | 方法签名 | 说明 |
| --- | --- | --- |
| synthesize | `public TtsSynthesisResult synthesize(TtsSynthesizeParams params)` | 一次性合成：阻塞至合成完成后整体返回，音频聚合在内存中，适合短文本。 |
| stream | `public ResponseStream<byte[]> stream(TtsSynthesizeParams params)` | 流式合成：基于HTTP SSE，边生成边返回音频块，适合长文本与边收边播场景。 |

一次性合成的用法示例：

<a id="code-block-2"></a>

```java
TtsSynthesisResult result = client.audio().tts().synthesize(
        TtsSynthesizeParams.builder()
                .model("qwen3-tts-flash-realtime")
                .voice("Cherry")
                .text("你好，欢迎使用语音合成。")
                .format("pcm")
                .sampleRate(24000)
                .build());
byte[] audio = result.getAudioData();
```

<a id="ttssynthesizeparams类"></a>

<a id="a3f8c2d6e4gh9"></a>

### TtsSynthesizeParams类

引入方法：

<a id="code-block-3"></a>

```java
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;
```

通过`TtsSynthesizeParams.builder()`链式配置，可配置参数与《请求参数》章节一一对应（`model`和`text`为必填）。

<a id="ttssynthesisresult类"></a>

<a id="b6e1d4f8c2gi5"></a>

### TtsSynthesisResult类

引入方法：

<a id="code-block-4"></a>

```java
import com.alibaba.dashscope.types.audio.TtsSynthesisResult;
```

`synthesize`接口的返回结果：

| 方法 | 返回值 | 说明 |
| --- | --- | --- |
| getAudioData() | byte\[\] | 合成的音频数据。服务端以JSON返回音频下载链接的形态下为空，此时请使用`getUrl()`。 |
| getRequestId() | String | 请求ID。 |
| getFinishReason() | String | 结束原因，正常结束为`stop`。 |
| getUsage() | Usage | 用量统计。 |
| getUrl() | String | 音频文件的下载URL，仅在服务端以JSON形态返回时非空。 |

<a id="responsestream类"></a>

<a id="c9d2a7f5e3hk6"></a>

### ResponseStream类

引入方法：

<a id="code-block-5"></a>

```java
import com.alibaba.dashscope.types.common.ResponseStream;
```

`stream`接口的返回结果，实现了`Iterable`与`AutoCloseable`，音频以`byte[]`块迭代读取：

| 方法 | 返回值 | 说明 |
| --- | --- | --- |
| iterator() | Iterator<byte\[\]> | 获取迭代器逐块读取音频。流为单次使用（single-use），重复获取迭代器会抛出`IllegalStateException`。 |
| close() | void | 关闭并释放底层连接。必须通过try-with-resources或finally确保调用。 |

迭代过程中收到服务端错误帧时，默认抛出对应的异常。

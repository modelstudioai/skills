---
source_url: https://help.aliyun.com/zh/model-studio/qwen-asr-realtime-java-sdk
---

# Qwen-ASR-Realtime Java SDK

本文档介绍如何使用 DashScope Java SDK 调用实时语音识别（Qwen-ASR-Realtime）模型。

> **重要**
>
> 阿里云百炼为华北2（北京）、新加坡地域推出了业务空间专属域名，能够为推理请求提供卓越的性能和更高的稳定性，建议迁移至新域名：
>
> -   华北2（北京）地域：从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
> -   新加坡地域：从 `dashscope-intl.aliyuncs.com` 迁移至 `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
>
> `{WorkspaceId}`需要替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。现有域名仍可正常使用。

<a id="前提条件"></a>

<a id="b0c7b4e349rvj"></a>

## 前提条件

1.  [安装SDK](../model-api-reference/preparations/install-sdk.md)，确保DashScope Java SDK版本不低于3.0.0。
2.  [获取与配置 API Key](../model-api-reference/preparations/get-api-key.md)。
3.  了解[WebSocket API](qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md)。

<a id="快速开始"></a>

<a id="qwen-asr-complete-example"></a>

<a id="完整示例"></a>

## 快速开始

> **说明**
>
> 示例代码读取 `your_audio_file.pcm`（PCM16、16 kHz、单声道）。如仅有 MP3/WAV 等格式，可使用 ffmpeg 转换：
>
> <a id="code-block"></a>
>
> ```bash
> ffmpeg -i your_audio.mp3 -ar 16000 -ac 1 -f s16le your_audio_file.pcm
> ```

Java SDK 3.x 中，Qwen-ASR-Realtime 系列模型统一通过`client.audio().realtime()`创建的`RealtimeSession`调用：`RealtimeParams`指定模型，`UpdateSessionParams`配置会话。旧版 2.x 基于会话对象加回调的调用方式（2.x 的`audio.omni`包）已迁入 SDK 的`legacy_2x`包，SDK 4.0 将移除，请按下述示例迁移。

与旧版 2.x 的语义差异：

-   事件消费：3.x 将服务端事件映射为类型化的`RealtimeEvent`（如`INPUT_TRANSCRIPT_COMPLETED`，用`getTranscript()`取文本），不再回调原始 JSON 对象；未映射的事件（如 VAD 起止）可经`getWireType()`处理。
-   音频发送：`appendAudio`直接接收原始音频字节（也提供`appendAudioBase64`），无需再手动 Base64 编码。
-   会话结束：本模型在 3.x 中不支持`endSession()`（发送`session.finish`，仅部分实时翻译模型支持）；发送完音频并消费完识别事件后由`close()`关闭会话（try-with-resources 自动调用）。

<a id="code-block-2"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.RealtimeSession;
import com.alibaba.dashscope.types.audio.RealtimeEvent;
import com.alibaba.dashscope.types.audio.RealtimeParams;
import com.alibaba.dashscope.types.audio.UpdateSessionParams;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.io.File;
import java.io.FileInputStream;
import java.util.Arrays;
import java.util.Iterator;

public class Qwen3AsrRealtimeUsage {
    private static final int SAMPLE_RATE = 16000;
    private static final int CHUNK_MS = 100;
    private static final int CHUNK_BYTES = SAMPLE_RATE * CHUNK_MS / 1000 * 2; // 单声道 PCM16

    private static final Logger log = LoggerFactory.getLogger(Qwen3AsrRealtimeUsage.class);

    public static void main(String[] args) throws InterruptedException {
        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        // 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：.apiKey("sk-xxx")
        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .build();
             // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
             // 未显式指定url时，SDK会按客户端的workspace/region配置推导realtime服务地址。
             RealtimeSession session = client.audio().realtime().connect(
                     RealtimeParams.builder()
                             .model("qwen3-asr-flash-realtime")
                             .url("wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime")
                             .build())) {
            // 配置会话：输出模态固定为text；语言/音频格式/采样率等识别参数经transcription传入
            session.updateSession(UpdateSessionParams.builder()
                    .modalities(Arrays.asList("text"))
                    .transcription(UpdateSessionParams.Transcription.builder()
                            .language("zh")
                            .inputAudioFormat("pcm")
                            .sampleRate(SAMPLE_RATE)
                            .build())
                    .build());

            // 单一迭代器贯穿配置确认、音频上传与响应阶段；不要反复创建迭代器
            Iterator<RealtimeEvent> events = session.typedEvents().iterator();
            // 等待session.updated确认会话配置生效
            while (events.hasNext()) {
                RealtimeEvent event = events.next();
                if (event.getType() == RealtimeEvent.Type.SESSION_CREATED) {
                    System.out.println("start session: " + event.getSessionId());
                } else if (event.getType() == RealtimeEvent.Type.SESSION_UPDATED) {
                    break;
                } else if (event.getType() == RealtimeEvent.Type.ERROR) {
                    throw new RuntimeException("server error: " + event.getErrorCode()
                            + ", " + event.getErrorMessage());
                }
            }

            String filePath = "your_audio_file.pcm";
            File audioFile = new File(filePath);
            if (!audioFile.exists()) {
                log.error("Audio file not found: {}", filePath);
                return;
            }

            try (FileInputStream audioInputStream = new FileInputStream(audioFile)) {
                byte[] audioBuffer = new byte[CHUNK_BYTES];
                int bytesRead;
                int totalBytesRead = 0;

                log.info("Starting to send audio data from: {}", filePath);

                // Read and send audio data in chunks
                while ((bytesRead = audioInputStream.read(audioBuffer)) != -1) {
                    totalBytesRead += bytesRead;
                    byte[] chunk = new byte[bytesRead];
                    System.arraycopy(audioBuffer, 0, chunk, 0, bytesRead);
                    // 3.x直接发送原始字节，SDK内部完成Base64编码
                    session.appendAudio(chunk);

                    // Add small delay to simulate real-time audio streaming
                    Thread.sleep(CHUNK_MS);
                }

                log.info("Finished sending audio data. Total bytes sent: {}", totalBytesRead);

            } catch (Exception e) {
                log.error("Error sending audio from file: {}", filePath, e);
            }

            // 消费识别事件：常用事件已映射为RealtimeEvent.Type，未映射的按服务端事件名（getWireType）处理
            boolean transcriptDone = false;
            while (events.hasNext() && !transcriptDone) {
                RealtimeEvent event = events.next();
                switch (event.getType()) {
                    case ERROR:
                        // 服务端错误事件必须显式处理
                        log.error("server error: {} {}", event.getErrorCode(), event.getErrorMessage());
                        transcriptDone = true;
                        break;
                    case INPUT_TRANSCRIPT_COMPLETED:
                        // 完整转写结果（conversation.item.input_audio_transcription.completed）
                        System.out.println("transcription: " + event.getTranscript());
                        transcriptDone = true;
                        break;
                    case UNKNOWN:
                        switch (event.getWireType()) {
                            case "input_audio_buffer.speech_started":
                                System.out.println("======VAD Speech Start======");
                                break;
                            case "input_audio_buffer.speech_stopped":
                                System.out.println("======VAD Speech Stop======");
                                break;
                            case "conversation.item.input_audio_transcription.text":
                                // 增量转写：text为已确认片段，stash为暂存片段
                                System.out.println("transcription: "
                                        + event.getRaw().path("text").asText("")
                                        + event.getRaw().path("stash").asText(""));
                                break;
                            default:
                                break;
                        }
                        break;
                    default:
                        break;
                }
            }

            // 本模型不支持endSession()，识别事件消费完毕后由close()结束会话（try-with-resources自动调用）
            log.info("task finished");
        }

        // try-with-resources 退出时已自动关闭会话与客户端
        System.exit(0);
    }
}
```

<a id="请求参数"></a>

<a id="e80d6aab34svh"></a>

## 请求参数

-   以下参数通过`RealtimeParams`的链式方法设置；API Key通过`DashScopeClient.builder()`的`apiKey`方法设置。
    
    <a id="accordion-点击查看示例代码"></a>
    
    点击查看示例代码
    
    <a id="code-block-3"></a>
    
    ```java
    // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
    DashScopeClient client = DashScopeClient.builder()
                    .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                    .build();
    
    RealtimeParams param = RealtimeParams.builder()
                    .model("qwen3-asr-flash-realtime")
                    // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                    .url("wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime")
                    .build();
    ```
    
    <table><thead><tr><th><p><strong>参数</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>是否必须</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p><code>model</code></p></td><td><p><code>String</code></p></td><td><p>是</p></td><td><p>指定要使用的<a href="../model-user-guide/model-experience/speech-and-audio/speech-recognition/real-time-speech-recognition-user-guide.md">模型</a>名称。</p></td></tr><tr><td><p><code>url</code></p></td><td><p><code>String</code></p></td><td><p>否</p></td><td><p>语音识别服务地址，不设置时SDK将按客户端的workspace/region配置推导默认地址：</p><ul><li><p>华北2（北京）地域：<code>wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime</code>。调用时请将<code>{WorkspaceId}</code>替换为真实的<a href="../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain">Workspace ID</a>。</p></li><li><p>新加坡地域：<code>wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime</code>。调用时请将<code>{WorkspaceId}</code>替换为真实的<a href="../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain">业务空间ID</a>。</p></li></ul></td></tr></tbody></table>
    
-   以下参数通过`UpdateSessionParams`的链式方法设置，经`updateSession`方法下发。
    
    <a id="accordion-点击查看示例代码-2"></a>
    
    点击查看示例代码
    
    <a id="code-block-4"></a>
    
    ```java
    UpdateSessionParams config = UpdateSessionParams.builder()
                    .modalities(Arrays.asList("text"))
                    .enableTurnDetection( true)
                    .turnDetectionType("server_vad")
                    .turnDetectionThreshold(0.0f)
                    .turnDetectionSilenceDurationMs(400)
                    .transcription(UpdateSessionParams.Transcription.builder()
                            .language("zh")
                            .inputAudioFormat("pcm")
                            .sampleRate(16000)
                            .build())
                    .build();
    ```
    
    <table><thead><tr><th><p><strong>参数</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>是否必须</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p><code>modalities</code></p></td><td><p><code>List&lt;String&gt;</code></p></td><td><p>是</p></td><td><p>模型输出模态，固定为<code>[&quot;text&quot;]</code>。</p></td></tr><tr><td><p><code>enableTurnDetection</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否开启服务端语音活动检测（VAD）。关闭后，需手动调用<code>commit()</code>方法触发识别。</p><p>默认值：<code>true</code>。</p><p>取值范围：</p><ul><li><p><code>true</code>：开启</p></li><li><p><code>false</code>：关闭</p></li></ul></td></tr><tr><td><p><code>turnDetectionType</code></p></td><td><p><code>String</code></p></td><td><p>否</p></td><td><p>服务端VAD类型，固定为 <code>server_vad</code>。</p></td></tr><tr><td><p><code>turnDetectionThreshold</code></p></td><td><p><code>float</code></p></td><td><p>否</p></td><td><div><p>VAD检测阈值。推荐将该值设为<code>0.0</code>。</p><p>默认值：<code>0.2</code>。</p><p>取值范围：<code>[-1, 1]</code>。</p><p>较低的阈值会提高 VAD 的灵敏度，可能将背景噪音误判为语音。较高的阈值则降低灵敏度，有助于在嘈杂环境中减少误触发。</p></div></td></tr><tr><td><p><code>turnDetectionSilenceDurationMs</code></p></td><td><p><code>int</code></p></td><td><p>否</p></td><td><div><p>VAD断句检测阈值（ms）。静音持续时长超过该阈值将被认为是语句结束。推荐将该值设为<code>400</code>。</p><p>默认值：<code>800</code>。</p><p>取值范围：<code>[200, 6000]</code>。</p><p>较低的值（如 300ms）可使模型更快响应，但可能导致在自然停顿处发生不合理的断句。较高的值（如 1200ms）可更好地处理长句内的停顿，但会增加整体响应延迟。</p></div></td></tr><tr><td><p><code>transcription</code></p></td><td><p><code>UpdateSessionParams.Transcription</code></p></td><td><p>否</p></td><td><p>语音识别相关配置，参数见下表。</p></td></tr></tbody></table>
    
-   以下参数通过`UpdateSessionParams.Transcription`的链式方法设置，经`transcription`方法传入`UpdateSessionParams`。
    
    <a id="accordion-点击查看示例代码-3"></a>
    
    点击查看示例代码
    
    <a id="code-block-5"></a>
    
    ```java
    UpdateSessionParams.Transcription transcription = UpdateSessionParams.Transcription.builder()
            .language("zh")
            .inputAudioFormat("pcm")
            .sampleRate(16000)
            .build();
    ```
    
    <table><thead><tr><th><p><strong>参数</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>是否必须</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p><code>language</code></p></td><td><p><code>String</code></p></td><td><p>否</p></td><td><div><p>音频源语言。</p><ul><li><p>zh：中文（普通话、四川话、闽南语、吴语）</p></li><li><p>yue：粤语</p></li><li><p>en：英文</p></li><li><p>ja：日语</p></li><li><p>de：德语</p></li><li><p>ko：韩语</p></li><li><p>ru：俄语</p></li><li><p>fr：法语</p></li><li><p>pt：葡萄牙语</p></li><li><p>ar：阿拉伯语</p></li><li><p>it：意大利语</p></li><li><p>es：西班牙语</p></li><li><p>hi：印地语</p></li><li><p>id：印尼语</p></li><li><p>th：泰语</p></li><li><p>tr：土耳其语</p></li><li><p>uk：乌克兰语</p></li><li><p>vi：越南语</p></li><li><p>cs：捷克语</p></li><li><p>da：丹麦语</p></li><li><p>fil：菲律宾语</p></li><li><p>fi：芬兰语</p></li><li><p>is：冰岛语</p></li><li><p>ms：马来语</p></li><li><p>no：挪威语</p></li><li><p>pl：波兰语</p></li><li><p>sv：瑞典语</p></li></ul></div></td></tr><tr><td><p><code>sampleRate</code></p></td><td><p><code>Integer</code></p></td><td><p>否</p></td><td><div><p>音频采样率（Hz）。支持<code>16000</code>和<code>8000</code>。</p><p>默认值：<code>16000</code>。</p><p>设置为 <code>8000</code> 时，服务端会先升采样到16000Hz再进行识别，可能引入微小延迟。建议仅在源音频为8000Hz（如电话线路）时使用。</p></div></td></tr><tr><td><p><code>inputAudioFormat</code></p></td><td><p><code>String</code></p></td><td><p>否</p></td><td><div><p>音频格式。支持<code>pcm</code>和<code>opus</code>。</p><p>默认值：<code>pcm</code>。</p></div></td></tr></tbody></table>
    

<a id="接口参考"></a>

<a id="08096516dauq0"></a>

<a id="关键接口"></a>

## 接口参考

<a id="realtimesession类"></a>

<a id="4c4810ff87ofz"></a>

### RealtimeSession类

RealtimeSession通过`import com.alibaba.dashscope.resources.audio.RealtimeSession;`引入，实例由`client.audio().realtime()`的`connect`方法创建并完成连接。

<table><thead><tr><th><strong>方法签名</strong></th><th><strong>服务端响应事件</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><a id="code-block-6"></a><pre class="language-java"><code>public RealtimeSession connect(RealtimeParams params)
</code></pre></td><td><p><a href="qwen-asr-realtime-server-events-5dc40b9e8a313c98.md#2c04b24bc3wlo">session.created</a></p><blockquote><p>会话已创建</p></blockquote><p><a href="qwen-asr-realtime-server-events-5dc40b9e8a313c98.md#4d6ed9dd62vmj">session.updated</a></p><blockquote><p>会话配置已更新</p></blockquote></td><td><p>创建会话并和服务端建立连接（已完成WebSocket握手）。通过<code>client.audio().realtime()</code>调用；需要先注册<code>RealtimeListener</code>回调时，改用<code>createSession(...)</code>创建会话，先<code>setListener(...)</code>再<code>connect()</code>。</p></td></tr><tr><td><a id="code-block-7"></a><pre class="language-java"><code>public void updateSession(UpdateSessionParams update)
</code></pre></td><td><p><a href="qwen-asr-realtime-server-events-5dc40b9e8a313c98.md#4d6ed9dd62vmj">session.updated</a></p><blockquote><p>会话配置已更新</p></blockquote></td><td><p>用于更新会话配置，建议在连接建立后首先调用该方法进行设置。若未调用该方法，系统将使用默认配置。3.x中未设置的字段不再下发，保持服务端默认值。只需关注<a href="qwen-asr-realtime-java-sdk-d0faa50c48463b79.md">请求参数</a>中的涉及到的参数。</p></td></tr><tr><td><a id="code-block-8"></a><pre class="language-java"><code>public void appendAudio(byte[] audio)
</code></pre></td><td><p>无</p></td><td><p>将原始音频数据片段追加到云端输入音频缓冲区，SDK自动完成Base64编码（已有Base64编码数据时可用<code>appendAudioBase64(String audioBase64)</code>）。</p><ul><li><a href="qwen-asr-realtime-java-sdk-d0faa50c48463b79.md">请求参数</a><code>enableTurnDetection</code>设为<code>true</code>，音频缓冲区用于检测语音，服务端决定何时提交。</li><li><a href="qwen-asr-realtime-java-sdk-d0faa50c48463b79.md">请求参数</a><code>enableTurnDetection</code>设为<code>false</code>，客户端可以选择每个事件中放置多少音频量，最多放置 15 MiB。 例如，从客户端流式处理较小的数据块可以让 VAD 响应更迅速。</li></ul></td></tr><tr><td><a id="code-block-9"></a><pre class="language-java"><code>public void commit()
</code></pre></td><td><p><a href="qwen-asr-realtime-server-events-5dc40b9e8a313c98.md#1108a3764an0e">input_audio_buffer.committed</a></p><blockquote><p>服务端收到提交的音频</p></blockquote></td><td><p>提交之前通过append添加到云端缓冲区的音视频，如果输入的音频缓冲区为空将产生错误。</p><p><strong>禁用场景：</strong><a href="qwen-asr-realtime-java-sdk-d0faa50c48463b79.md">请求参数</a><code>enableTurnDetection</code>设为<code>true</code>时。</p></td></tr><tr><td><a id="code-block-10"></a><pre class="language-java"><code>public Iterable&lt;RealtimeEvent&gt; typedEvents()
</code></pre></td><td><p>全部<a href="qwen-asr-realtime-server-events-5dc40b9e8a313c98.md">服务端事件</a></p></td><td><p>获取类型化的服务端事件流。单一迭代器贯穿配置确认（等待<code>session.updated</code>）、音频上传与识别结果消费阶段，单次使用，不要反复创建迭代器。常用事件已映射为<code>RealtimeEvent.Type</code>（如<code>INPUT_TRANSCRIPT_COMPLETED</code>，用<code>getTranscript()</code>取文本），未映射的事件可经<code>getWireType()</code>处理；原始JSON帧可经<code>events()</code>获取。与<code>setListener</code>互斥。</p></td></tr><tr><td><a id="code-block-11"></a><pre class="language-java"><code>public void close()
</code></pre></td><td><p>无</p></td><td><p>关闭会话并终止任务（幂等，try-with-resources退出时自动调用）。3.x中本模型不再支持<code>endSession()</code>（发送<code>session.finish</code>，仅部分实时翻译模型支持），改为在识别事件消费完毕后调用本方法结束会话：</p><ul><li><a href="qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md#9b49887720jcw">VAD 模式（默认）</a>下，发送完音频并消费完转写结果后关闭</li><li><a href="qwen-asr-realtime-interaction-process-31afcd7f0ef186a0.md#ee09a3493fsuc">Manual 模式</a>下，<code>commit()</code>并消费完识别结果后关闭</li></ul></td></tr><tr><td><a id="code-block-12"></a><pre class="language-java"><code>public String getSessionId()
</code></pre></td><td><p>无</p></td><td><p>获取当前任务的session_id。</p></td></tr><tr><td><a id="code-block-13"></a><pre class="language-java"><code>public String getLastResponseId()
</code></pre></td><td><p>无</p></td><td><p>获取最近一次response的response_id。</p></td></tr><tr><td><a id="code-block-14"></a><pre class="language-java"><code>public void setListener(RealtimeListener listener)
</code></pre></td><td><p>无</p></td><td><p>注册事件回调监听，须在首次连接前调用（配合<code>createSession(...)</code>创建的会话使用），与<code>typedEvents()</code>事件流互斥。</p></td></tr></tbody></table>

<a id="回调接口-realtimelistener"></a>

<a id="9d08669109iwx"></a>

### 回调接口（RealtimeListener）

服务端也可以通过回调的方式，将服务端响应事件和数据返回给客户端。

实现`RealtimeListener`接口相应方法以处理服务端事件，须在首次连接前经`setListener`注册（与`typedEvents()`事件流互斥）。

通过`import com.alibaba.dashscope.resources.audio.RealtimeListener;`引入。

<table><thead><tr><th><strong>方法签名</strong></th><th><strong>参数</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><a id="code-block-15"></a><pre class="language-java"><code>default void onConnected(WsConnectionInfo info)
</code></pre></td><td><p>info：WebSocket连接信息</p></td><td><p>WebSocket连接成功建立（握手完成）时触发，不等于已收到<code>session.created</code>/<code>session.updated</code>。</p></td></tr><tr><td><a id="code-block-16"></a><pre class="language-java"><code>void onEvent(RealtimeEvent event)
</code></pre></td><td><p>event：<a href="qwen-asr-realtime-server-events-5dc40b9e8a313c98.md">服务端事件</a></p></td><td><p>收到服务端事件时触发。事件已类型化（<code>getType()</code>/<code>getTranscript()</code>等），未映射类型可经<code>getWireType()</code>/<code>getRaw()</code>处理；服务端错误事件也在本方法中交付，必须显式处理。</p></td></tr><tr><td><a id="code-block-17"></a><pre class="language-java"><code>default void onComplete()
</code></pre></td><td><p>无</p></td><td><p>会话正常终态且数据已交付时触发。主动<code>close()</code>不产生本回调。</p></td></tr><tr><td><a id="code-block-18"></a><pre class="language-java"><code>default void onError(Throwable error)
</code></pre></td><td><p>error：接收、传输或回调失败的错误信息</p></td><td><p>接收、传输或回调处理失败时触发。</p></td></tr></tbody></table>

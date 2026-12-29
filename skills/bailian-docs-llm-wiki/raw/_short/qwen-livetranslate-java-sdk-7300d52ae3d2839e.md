---
source_url: https://help.aliyun.com/zh/model-studio/qwen-livetranslate-java-sdk
---

# Qwen-LiveTranslate-Realtime Java SDK

本文档介绍如何使用 DashScope Java SDK 调用实时音视频翻译（Qwen-LiveTranslate-Realtime）模型。

连接与鉴权参见 [WebSocket 接入](livetranslate-realtime-websocket-access-c83c6ed44456849c.md)；事件字段与 JSON 示例参见[客户端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md)和[服务端事件](../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md)。

<a id="前提条件"></a>

<a id="lt002prereqh2"></a>

## 前提条件

1.  [安装SDK](../model-api-reference/preparations/install-sdk.md)，确保DashScope Java SDK版本不低于3.0.0。
2.  [获取与配置 API Key](../model-api-reference/preparations/get-api-key.md)。
3.  了解[实时语音/音视频翻译-千问](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md)。

> **重要**
>
> 阿里云百炼为华北2（北京）、新加坡地域推出了业务空间专属域名，**能够为推理请求提供卓越的性能和更高的稳定性**，建议迁移至新域名：
>
> -   华北2（北京）地域：从 `wss://dashscope.aliyuncs.com` 迁移至 `wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
> -   新加坡地域：从 `wss://dashscope-intl.aliyuncs.com` 迁移至 `wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
>
> 其中 `{WorkspaceId}` 为您的业务空间 ID，可在阿里云百炼控制台的**业务空间详情**页面查看。现有域名仍可正常使用。

<a id="快速开始"></a>

<a id="lt002exampleh2"></a>

<a id="完整示例"></a>

## 快速开始

以下示例展示如何从麦克风实时录音并进行翻译。

Java SDK 3.x 中，Qwen-LiveTranslate-Realtime 系列模型统一通过`client.audio().realtime()`创建的`RealtimeSession`调用：`RealtimeParams`指定模型与接入地址，`UpdateSessionParams`配置翻译等会话参数，音频输入使用`appendAudio`。旧版 2.x 基于会话对象加回调的调用方式（2.x 的`audio.omni`包）已迁入 SDK 的`legacy_2x`包，SDK 4.0 将移除，请按下述示例迁移；升级步骤与包路径对照参见[Java SDK 迁移指南](https://dashscope.github.io/dashscope-sdk-java/zh/migrating/)。

与旧版 2.x 的语义差异：

-   事件消费：3.x 将服务端事件映射为类型化的`RealtimeEvent`（如`INPUT_TRANSCRIPT_COMPLETED`，用`getTranscript()`取文本），不再回调原始 JSON 对象；未映射的事件（如 VAD 起止）可经`getWireType()`处理。
-   音频发送：`appendAudio`直接接收原始音频字节（也提供`appendAudioBase64`），无需再手动 Base64 编码。
-   会话结束：实时翻译模型在 3.x 中支持`endSession()`（发送`session.finish`并等待服务端完成最后的语音翻译，仅实时翻译模型支持）；结束后由`close()`关闭会话。

<a id="accordion-麦克风实时翻译示例代码"></a>

麦克风实时翻译示例代码

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.resources.audio.RealtimeListener;
import com.alibaba.dashscope.resources.audio.RealtimeSession;
import com.alibaba.dashscope.types.audio.RealtimeEvent;
import com.alibaba.dashscope.types.audio.RealtimeParams;
import com.alibaba.dashscope.types.audio.UpdateSessionParams;

import javax.sound.sampled.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * 实时音视频翻译模型麦克风示例
 */
public class Main {
    private static final int INPUT_CHUNK_SIZE = 3200;   // 100ms 的 16kHz 16bit 单声道音频
    private static final int OUTPUT_CHUNK_SIZE = 4800;  // 100ms 的 24kHz 16bit 单声道音频
    private static final AtomicBoolean running = new AtomicBoolean(true);
    private static SourceDataLine speaker;  // 扬声器

    public static void main(String[] args) throws Exception {
        String apiKey = System.getenv("DASHSCOPE_API_KEY");
        if (apiKey == null || apiKey.isEmpty()) {
            System.err.println("请设置环境变量 DASHSCOPE_API_KEY");
            System.exit(1);
        }

        // 初始化扬声器（用于播放翻译后的语音）
        AudioFormat speakerFormat = new AudioFormat(24000, 16, 1, true, false);
        DataLine.Info speakerInfo = new DataLine.Info(SourceDataLine.class, speakerFormat);
        speaker = (SourceDataLine) AudioSystem.getLine(speakerInfo);
        speaker.open(speakerFormat, OUTPUT_CHUNK_SIZE * 4);
        speaker.start();

        // 初始化麦克风（用于采集语音输入）
        AudioFormat micFormat = new AudioFormat(16000, 16, 1, true, false);
        DataLine.Info micInfo = new DataLine.Info(TargetDataLine.class, micFormat);
        if (!AudioSystem.isLineSupported(micInfo)) {
            System.err.println("麦克风不可用");
            System.exit(1);
        }
        TargetDataLine microphone = (TargetDataLine) AudioSystem.getLine(micInfo);
        microphone.open(micFormat);
        microphone.start();

        // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
        // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(apiKey).build()) {
            // 监听器形态：先 createSession 创建会话，注册监听器后再 connect 建立连接
            RealtimeSession session = client.audio().realtime().createSession(
                    RealtimeParams.builder()
                            .model("qwen3.5-livetranslate-flash-realtime")
                            // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
                            .url("wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime")
                            .build());

            // 创建回调处理：事件已类型化，未映射事件可按 getWireType() 处理
            session.setListener(new RealtimeListener() {
                @Override
                public void onEvent(RealtimeEvent event) {
                    switch (event.getType()) {
                        case INPUT_TRANSCRIPT_COMPLETED:
                            // 原文转录（conversation.item.input_audio_transcription.completed）
                            System.out.println("[原文] " + event.getTranscript());
                            break;
                        case TRANSCRIPT_DONE:
                            // 翻译结果（response.audio_transcript.done）
                            System.out.println("[翻译结果] " + event.getTranscript());
                            break;
                        case AUDIO_DELTA:
                            // 解码并播放翻译后的音频（getAudio() 已解码为原始 PCM 字节）
                            byte[] audioBytes = event.getAudio();
                            if (speaker != null && audioBytes != null) {
                                speaker.write(audioBytes, 0, audioBytes.length);
                            }
                            break;
                        case ERROR:
                            System.err.println("[错误] " + event.getErrorCode() + ": " + event.getErrorMessage());
                            break;
                        default:
                            switch (event.getWireType()) {
                                case "input_audio_buffer.speech_started":
                                    System.out.println("====== 检测到语音输入 ======");
                                    break;
                                case "input_audio_buffer.speech_stopped":
                                    System.out.println("====== 语音输入结束 ======");
                                    break;
                                default:
                                    break;
                            }
                            break;
                    }
                }

                @Override
                public void onComplete() {
                    System.out.println("[会话已结束]");
                }

                @Override
                public void onError(Throwable error) {
                    System.err.println("[连接异常] " + error.getMessage());
                }
            });

            // 连接服务端
            session.connect();

            // 配置翻译参数
            Map<String, Object> phrases = new HashMap<>();
            phrases.put("人工智能", "Artificial Intelligence");
            phrases.put("机器学习", "Machine Learning");
            Map<String, Object> corpus = new HashMap<>();
            corpus.put("phrases", phrases);

            session.updateSession(UpdateSessionParams.builder()
                    .modalities(Arrays.asList("audio", "text"))
                    .voice("Tina")
                    // 输入/输出音频格式（对应 2.x 的 PCM_16000HZ_MONO_16BIT / PCM_24000HZ_MONO_16BIT）
                    .inputAudioFormat("pcm16")
                    .outputAudioFormat("pcm24")
                    // 开启输入音频转写以输出原文转录
                    .enableInputAudioTranscription(true)
                    .inputAudioTranscriptionModel("qwen3-asr-flash-realtime")
                    .translation(UpdateSessionParams.Translation.of("en", corpus))
                    .build());

            // 注册退出信号处理
            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                System.out.println("\n[正在退出...]");
                running.set(false);
                microphone.stop();
                microphone.close();
                speaker.stop();
                speaker.close();
                // 实时翻译模型支持 endSession()：服务端完成最后的语音翻译后结束会话
                session.endSession();
                session.close(); // 幂等，终止任务并关闭连接
            }));

            System.out.println("[开始实时翻译] 请对着麦克风说话，按 Ctrl+C 退出");

            // 持续采集麦克风音频并发送（appendAudio 接收原始 PCM 字节，SDK 自动 Base64 编码）
            byte[] buffer = new byte[INPUT_CHUNK_SIZE];
            while (running.get()) {
                int bytesRead = microphone.read(buffer, 0, buffer.length);
                if (bytesRead > 0) {
                    byte[] chunk = new byte[bytesRead];
                    System.arraycopy(buffer, 0, chunk, 0, bytesRead);
                    session.appendAudio(chunk);
                }
            }

        }
    }
}
```

<a id="请求参数"></a>

<a id="lt002paramsh2"></a>

## 请求参数

WebSocket`wss://WorkspaceId.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime`

WebSocket`wss://WorkspaceId.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime`

-   以下参数通过`RealtimeParams`的链式方法设置；API Key通过`DashScopeClient.builder()`的`apiKey`方法设置。
    
    <a id="accordion-点击查看示例代码"></a>
    
    点击查看示例代码
    
    <a id="code-block-2"></a>
    
    ```java
    // 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
    DashScopeClient client = DashScopeClient.builder()
            .apiKey(System.getenv("DASHSCOPE_API_KEY"))
            .build();
    
    RealtimeParams param = RealtimeParams.builder()
            .model("qwen3.5-livetranslate-flash-realtime")
            // 使用请求地址所选地域和业务空间的 API Key。
            .url("wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime")
            .build();
    ```
    
    | 参数 | 类型 | 是否必须 | 说明 |
    | --- | --- | --- | --- |
    | `model` | `String` | 是 | 指定要使用的模型名称，推荐使用`qwen3.5-livetranslate-flash-realtime`。 |
    | `url` | `String` | 是 | 实时翻译服务的 WebSocket 地址。见[请求参数](#lt002paramsh2)中的连接地址。 |
    | `apikey` | `String` | 否 | 设置API Key。3.x 中改由`DashScopeClient.builder().apiKey(...)`统一设置。 |
    
-   以下参数通过`UpdateSessionParams`的链式方法设置，经`updateSession`方法下发。
    
    <a id="accordion-点击查看示例代码-2"></a>
    
    点击查看示例代码
    
    <a id="code-block-3"></a>
    
    ```java
    // 设置翻译热词
    Map<String, Object> phrases = new HashMap<>();
    phrases.put("人工智能", "Artificial Intelligence");
    phrases.put("机器学习", "Machine Learning");
    Map<String, Object> corpus = new HashMap<>();
    corpus.put("phrases", phrases);
    
    UpdateSessionParams config = UpdateSessionParams.builder()
            .modalities(Arrays.asList("audio", "text"))
            .voice("Tina")
            .inputAudioFormat("pcm16")
            .outputAudioFormat("pcm24")
            .enableInputAudioTranscription(true)
            .inputAudioTranscriptionModel("qwen3-asr-flash-realtime")
            .translation(UpdateSessionParams.Translation.of("en", corpus))
            .build();
    
    session.updateSession(config);
    ```
    
    <table><thead><tr><th><p><strong>参数</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>是否必须</strong></p></th><th><p><strong>说明</strong></p></th></tr></thead><tbody><tr><td><p><code>modalities</code></p></td><td><p><code>List&lt;String&gt;</code></p></td><td><p>否</p></td><td><p>模型输出模态。</p><p>默认值：<code>[&quot;audio&quot;, &quot;text&quot;]</code>。</p><p>取值范围：</p><ul><li><p><code>[&quot;text&quot;]</code>：仅输出文本</p></li><li><p><code>[&quot;audio&quot;, &quot;text&quot;]</code>：输出文本和音频</p></li></ul></td></tr><tr><td><p><code>voice</code></p></td><td><p><code>String</code></p></td><td><p>是</p></td><td><p>生成音频的音色。</p><p>默认值：</p><ul><li><p>Qwen3.5-LiveTranslate-Flash-Realtime默认音色为： <code>Tina</code></p></li></ul><p>可选值：参见<a href="../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#0a5bde7593gdk">支持的音色</a>。</p></td></tr><tr><td><p><code>inputAudioFormat</code></p></td><td><p><code>String</code></p></td><td><p>否</p></td><td><p>输入音频格式。</p><p>默认值：<code>pcm16</code>。</p></td></tr><tr><td><p><code>outputAudioFormat</code></p></td><td><p><code>String</code></p></td><td><p>否</p></td><td><p>输出音频格式。</p><p>默认值：<code>pcm24</code>。</p></td></tr><tr><td><p><code>enableInputAudioTranscription</code></p></td><td><p><code>Boolean</code></p></td><td><p>否</p></td><td><p>是否开启输入音频的语音识别。如需输出原文转录，则必须开启此参数。</p></td></tr><tr><td><p><code>inputAudioTranscriptionModel</code></p></td><td><p><code>String</code></p></td><td><p>否</p></td><td><p>输入音频转录模型。</p><p>可选值：<code>qwen3-asr-flash-realtime</code>。</p></td></tr><tr><td><p><code>translation</code></p></td><td><p><code>UpdateSessionParams.Translation</code></p></td><td><p>否</p></td><td><p>翻译相关配置，参数见下表。</p></td></tr><tr><td><p><code>enableTurnDetection</code></p></td><td><p><code>boolean</code></p></td><td><p>否</p></td><td><p>是否启用 VAD（语音活动检测）。</p><p>默认值：<code>true</code>，即启用 VAD 模式，服务端自动检测语音起止并自动触发翻译。</p><p>设为<code>false</code>可切换为 Manual 模式，由客户端通过<code>commit()</code>方法手动提交音频。详细参数说明参见<a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-client-events.md">turn_detection 参数</a>。</p></td></tr></tbody></table>
    
    **扩展会话参数**
    
    部分会话参数没有对应的 SDK 配置方法，可以通过 `UpdateSessionParams.builder().parameters(Map)` 传入。Map 中的键会直接写入 `session`。例如，开启实时声音复刻时，先构造以下参数：
    
    <a id="code-block-4"></a>
    
    ```java
    Map<String, Object> options = new HashMap<>();
    options.put("frequency", "once");
    
    Map<String, Object> parameters = new HashMap<>();
    parameters.put("enable_voice_clone", true);
    parameters.put("voice_clone_options", options);
    ```
    
    在已有配置构建链中，将音色设为 `.voice("default")`，并加入 `.parameters(parameters)`。保留原有语种和音频设置，构建后调用 `session.updateSession(config)`。复刻频率与音色的搭配见[声音复刻](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#8q75hr4eu55j0)。
    
-   以下参数通过`UpdateSessionParams.Translation`的`of`方法设置，经`translation`方法传入`UpdateSessionParams`。
    
    <a id="accordion-点击查看示例代码-3"></a>
    
    点击查看示例代码
    
    <a id="code-block-5"></a>
    
    ```java
    // 设置翻译热词
    Map<String, Object> phrases = new HashMap<>();
    phrases.put("人工智能", "Artificial Intelligence");  // 源语言词: 目标语言翻译
    phrases.put("机器学习", "Machine Learning");
    Map<String, Object> corpus = new HashMap<>();
    corpus.put("phrases", phrases);
    
    UpdateSessionParams.Translation translation = UpdateSessionParams.Translation.of(
            "en",  // 翻译目标语言代码
            corpus);
    ```
    
    | 参数 | 类型 | 是否必须 | 说明 |
    | --- | --- | --- | --- |
    | `language` | `String` | 否 | 翻译目标语言代码。<br><br>默认值：`en`。<br><br>可选值：参见[支持的语种](../model-user-guide/model-experience/omni-modal/qwen3-5-livetranslate-flash-realtime.md#4ffd192226f0s)。 |
    | `corpus` | `Map<String, Object>` | 否 | 热词配置，用于提升特定词汇的翻译准确性。键固定为`phrases`，值为热词映射表。 |
    | `corpus.phrases` | `Map<String, Object>` | 否 | 热词映射表。key 为源语言词汇，value 为目标语言对应翻译。<br><br>示例：`{"人工智能": "Artificial Intelligence"}` |
    

<a id="接口参考"></a>

<a id="lt002interfacesh2"></a>

<a id="关键接口"></a>

## 接口参考

<a id="realtimesession类"></a>

<a id="lt002conversationh3"></a>

### RealtimeSession类

RealtimeSession通过`import com.alibaba.dashscope.resources.audio.RealtimeSession;`引入，实例由`client.audio().realtime()`的`connect`或`createSession`接口获取：`connect(RealtimeParams)`返回的会话已完成 WebSocket 握手（推荐）；`createSession(RealtimeParams)`只创建会话对象，需在首次`connect()`之前注册`RealtimeListener`。

<table><thead><tr><th><strong>方法签名</strong></th><th><strong>服务端响应事件（通过回调下发）</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><a id="code-block-6"></a><pre class="language-java"><code>public RealtimeSession connect(RealtimeParams params)
</code></pre></td><td><p><a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md">服务端事件</a></p><blockquote><p>会话已创建</p></blockquote><p><a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md">服务端事件</a></p><blockquote><p>会话配置已更新</p></blockquote></td><td><p>创建会话并和服务端建立连接（已完成WebSocket握手）。通过<code>client.audio().realtime()</code>调用；需要先注册<code>RealtimeListener</code>回调时，改用<code>createSession(...)</code>创建会话，先<code>setListener(...)</code>再<code>connect()</code>。</p></td></tr><tr><td><a id="code-block-7"></a><pre class="language-java"><code>public void connect()
</code></pre></td><td><p><a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md">服务端事件</a></p><blockquote><p>会话已创建</p></blockquote><p><a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md">服务端事件</a></p><blockquote><p>会话配置已更新</p></blockquote></td><td><p>和服务端创建连接。<code>connect(RealtimeParams)</code>返回的会话已完成握手；本方法用于会话重连（<code>close()</code>之后可再次调用，旧连接未消费的事件会被丢弃）。</p></td></tr><tr><td><a id="code-block-8"></a><pre class="language-java"><code>public void updateSession(UpdateSessionParams update)
</code></pre></td><td><p><a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md">服务端事件</a></p><blockquote><p>会话配置已更新</p></blockquote></td><td><p>用于更新会话配置，建议在连接建立后首先调用该方法进行设置。若未调用该方法，系统将使用默认配置。3.x中未设置的字段不再下发，保持服务端默认值。只需关注<code>UpdateSessionParams</code>中涉及的参数。</p></td></tr><tr><td><a id="code-block-9"></a><pre class="language-java"><code>public void appendAudio(byte[] audio)
</code></pre></td><td><p>无</p></td><td><p>将原始音频数据片段追加到云端输入音频缓冲区，SDK自动完成Base64编码（已有Base64编码数据时可用<code>appendAudioBase64(String audioBase64)</code>）。服务端会自动检测语音起止并触发翻译。</p></td></tr><tr><td><a id="code-block-10"></a><pre class="language-java"><code>public void commit()
</code></pre></td><td><p><a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#ltcommitted001h2">input_audio_buffer.committed</a></p><blockquote><p>输入音频缓冲区已提交</p></blockquote></td><td><p>Manual 模式下，提交之前通过<code>appendAudio</code>方法追加到云端缓冲区的音频，服务端收到后自动开始生成翻译响应。VAD 模式下无需调用此方法，服务端会自动提交。</p></td></tr><tr><td><a id="code-block-11"></a><pre class="language-java"><code>public void clearAppendedAudio()
</code></pre></td><td><p><a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#ltcleared001h2">input_audio_buffer.cleared</a></p><blockquote><p>输入音频缓冲区已清空</p></blockquote></td><td><p>清空当前云端缓冲区中尚未提交的音频数据。</p></td></tr><tr><td><a id="code-block-12"></a><pre class="language-java"><code>public void endSession()
</code></pre></td><td><p><a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md#5369266402pgb">session.finished</a></p><blockquote><p>服务端完成语音翻译，结束会话</p></blockquote></td><td><p>通知服务端结束会话，服务端收到会话结束通知后将完成最后的语音翻译。仅实时翻译模型支持本方法（Omni 等其他实时模型需用<code>close()</code>结束会话）。</p></td></tr><tr><td><a id="code-block-13"></a><pre class="language-java"><code>public void close()
</code></pre></td><td><p>无</p></td><td><p>终止任务，并关闭连接（幂等，try-with-resources退出时自动调用）。</p></td></tr><tr><td><a id="code-block-14"></a><pre class="language-java"><code>public String getSessionId()
</code></pre></td><td><p>无</p></td><td><p>获取当前任务的session_id。</p></td></tr><tr><td><a id="code-block-15"></a><pre class="language-java"><code>public String getLastResponseId()
</code></pre></td><td><p>无</p></td><td><p>获取最近一次response的response_id。</p></td></tr><tr><td><a id="code-block-16"></a><pre class="language-java"><code>public Duration getFirstTextDelay()
</code></pre></td><td><p>无</p></td><td><p>获取最近一次响应的首个文本延迟（毫秒）。</p></td></tr><tr><td><a id="code-block-17"></a><pre class="language-java"><code>public Duration getFirstAudioDelay()
</code></pre></td><td><p>无</p></td><td><p>获取最近一次响应的首个音频延迟（毫秒）。</p></td></tr><tr><td><a id="code-block-18"></a><pre class="language-java"><code>public Iterable&lt;RealtimeEvent&gt; typedEvents()
</code></pre></td><td><p>全部<a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md">服务端事件</a></p></td><td><p>获取类型化的服务端事件流（拉取形态，与<code>setListener</code>互斥）。单一迭代器贯穿配置确认、音频上传与翻译结果消费阶段，单次使用，不要反复创建迭代器。常用事件已映射为<code>RealtimeEvent.Type</code>（如<code>INPUT_TRANSCRIPT_COMPLETED</code>，用<code>getTranscript()</code>取文本），未映射的事件可经<code>getWireType()</code>处理。</p></td></tr><tr><td><a id="code-block-19"></a><pre class="language-java"><code>public void setListener(RealtimeListener listener)
</code></pre></td><td><p>无</p></td><td><p>注册事件回调监听，须在首次连接前调用（配合<code>createSession(...)</code>创建的会话使用），与<code>typedEvents()</code>事件流互斥。</p></td></tr></tbody></table>

<a id="回调接口-realtimelistener"></a>

<a id="lt002callback"></a>

### 回调接口（RealtimeListener）

服务端会通过回调的方式，将服务端响应事件和数据返回给客户端。

实现`RealtimeListener`接口相应方法以处理服务端事件，须在首次连接前经`setListener`注册（与`typedEvents()`事件流互斥）。

通过`import com.alibaba.dashscope.resources.audio.RealtimeListener;`引入。

<table><thead><tr><th><strong>方法签名</strong></th><th><strong>参数</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><a id="code-block-20"></a><pre class="language-java"><code>default void onConnected(WsConnectionInfo info)
</code></pre></td><td><p>info：WebSocket连接信息</p></td><td><p>WebSocket连接成功建立（握手完成）时触发，不等于已收到<code>session.created</code>/<code>session.updated</code>。</p></td></tr><tr><td><a id="code-block-21"></a><pre class="language-java"><code>void onEvent(RealtimeEvent event)
</code></pre></td><td><p>event：<a href="../model-api-reference/realtime-api-directory/livetranslate-realtime-api-directory/live-translator-server-events.md">服务端事件</a></p></td><td><p>收到服务端事件时触发。事件已类型化（<code>getType()</code>/<code>getTranscript()</code>等），未映射类型可经<code>getWireType()</code>/<code>getRaw()</code>处理；服务端错误事件也在本方法中交付，必须显式处理。</p></td></tr><tr><td><a id="code-block-22"></a><pre class="language-java"><code>default void onComplete()
</code></pre></td><td><p>无</p></td><td><p>会话正常终态且数据已交付时触发。主动<code>close()</code>不产生本回调。</p></td></tr><tr><td><a id="code-block-23"></a><pre class="language-java"><code>default void onError(Throwable error)
</code></pre></td><td><p>error：接收、传输或回调失败的错误信息</p></td><td><p>接收、传输或回调处理失败时触发。</p></td></tr></tbody></table>

![](data:image/png;base64,)

---
source_url: https://help.aliyun.com/zh/model-studio/cosyvoice-tts-java-sdk
---

# CosyVoice Java SDK

本文介绍非实时语音合成CosyVoice的Java SDK调用方法，支持非流式和流式两种调用模式。

> **重要**
>
> 本文描述的功能仅在华北2（北京）地域可用。

> **重要**
>
> 阿里云百炼为华北2（北京）地域推出了业务空间专属域名，能够为推理请求提供卓越的性能和更高的稳定性，建议从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。

<a id="前提条件"></a>

<a id="h2-cv1a2b3d"></a>

## 前提条件

-   已[获取与配置 API Key](../model-api-reference/preparations/get-api-key.md)并将其配置到环境变量
-   已安装符合版本要求的DashScope Java SDK，建议[安装最新版](../model-api-reference/preparations/install-sdk.md)，SDK版本需≥3.0.0

<a id="ttsservice-类"></a>

<a id="h2-cv2a3b4d"></a>

## TtsService 类

**获取方式**：通过`DashScopeClient`实例的`audio().tts()`方法获取

**功能**：基于HTTP的语音合成，支持非流式和流式两种调用方式。

<a id="客户端创建"></a>

<a id="h3-cv2a3b5b"></a>

### 客户端创建

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;

// 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
DashScopeClient client = DashScopeClient.builder()
    .apiKey(System.getenv("DASHSCOPE_API_KEY"))
    .region("cn-beijing")
    .build();
```

`DashScopeClient` 是 SDK 3.x 的同步客户端入口，实现了 `AutoCloseable`，建议配合 try-with-resources 使用。SDK会自动从环境变量`DASHSCOPE_API_KEY`获取API Key，也可通过`apiKey(...)`显式指定。`region(...)`指定地域，默认为`cn-beijing`（华北2/北京地域）；使用`{WorkspaceId}.cn-beijing.maas.aliyuncs.com`业务空间专属域名时，通过`workspace("{WorkspaceId}")`指定业务空间ID。

通过`client.audio().tts()`获取`TtsService`实例后，即可调用`synthesize`（非流式）或`stream`（流式）接口。

<a id="synthesize-非流式调用-返回音频数据"></a>

<a id="h3-cv2a3b6b"></a>

### synthesize() - 非流式调用（返回音频数据）

**方法签名**：

<a id="code-block-2"></a>

```java
public TtsSynthesisResult synthesize(TtsSynthesizeParams params)
```

**参数说明**：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `param` | [TtsSynthesizeParams](#h2-cv3a4b5c) | 语音合成参数对象，包含模型、文本、音色等配置。 |

**返回值**：`TtsSynthesisResult`对象，阻塞等待合成完成后返回。服务端以流式聚合形态返回时，音频数据通过`getAudioData()`获取（`byte[]`），可通过`getAudioDataSize()`获取音频大小（字节）。

<a id="synthesize-非流式调用-返回音频url"></a>

<a id="h3-cv2a3b7b"></a>

### synthesize() - 非流式调用（返回音频URL）

**方法签名**：

<a id="code-block-3"></a>

```java
public TtsSynthesisResult synthesize(TtsSynthesizeParams params)
```

**参数说明**：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `param` | `TtsSynthesizeParams` | 语音合成参数对象。 |

**返回值**：`TtsSynthesisResult`对象。服务端以JSON形态返回时，结果携带音频下载URL：通过`hasAudioUrl()`判断是否包含URL，通过`getUrl()`获取音频下载URL，URL有效期有限，可通过`getExpiresAt()`获取过期时间。

<a id="stream-流式调用"></a>

<a id="h3-cv2a3b8b"></a>

### stream() - 流式调用

**方法签名**：

<a id="code-block-4"></a>

```java
public ResponseStream<byte[]> stream(TtsSynthesizeParams params)
```

**参数说明**：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `param` | `TtsSynthesizeParams` | 语音合成参数对象。 |

该方法基于HTTP SSE流式合成，边生成边返回音频块，无需等待合成完成即可开始处理，适用于对首包延迟有要求的场景。

**ResponseStream 迭代方法**：

`stream`接口的返回结果，实现了`Iterable`与`AutoCloseable`，音频以`byte[]`块迭代读取：

| 方法 | 返回值 | 说明 |
| --- | --- | --- |
| `iterator()` | `Iterator<byte[]>` | 获取迭代器逐块读取音频。流为单次使用（single-use），重复获取迭代器会抛出`IllegalStateException`。 |
| `close()` | `void` | 关闭并释放底层连接。必须通过try-with-resources或finally确保调用。 |

迭代过程中收到服务端错误帧时，默认抛出对应的异常。

<a id="ttssynthesizeparams-类"></a>

<a id="h2-cv3a4b5c"></a>

## TtsSynthesizeParams 类

**引入方法**：

<a id="code-block-5"></a>

```java
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;
```

通过`TtsSynthesizeParams.builder()`链式配置参数对象，`model`和`text`为必填，缺失时`build()`会抛出`IllegalArgumentException`。

部分参数没有专用的Builder方法，需要通过`parameters(Map<String, Object>)`方法进行设置（键值对会合并进请求的`input`透传），详见下表中的说明。

<table><thead><tr><th><strong>方法</strong></th><th><strong>类型</strong></th><th><strong>必填</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td>model(String)</td><td><code>String</code></td><td>是</td><td>语音合成模型。<p>取值范围：</p><ul><li>cosyvoice-v3.5-plus</li><li>cosyvoice-v3.5-flash</li><li>cosyvoice-v3-plus</li><li>cosyvoice-v3-flash</li><li>cosyvoice-v2</li></ul></td></tr><tr><td>text(String)</td><td><code>String</code></td><td>是</td><td>待合成文本。<p>支持 SSML 和 LaTeX 格式输入。将待合成文本替换为对应格式即可。</p><ul><li>使用 SSML 时，需同时将 <code>enable_ssml</code> 设置为 <code>true</code>。支持的 SSML 标签及用法，请参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md">SSML 与 LaTeX</a>。</li><li>使用 LaTeX 时，将待合成文本替换为 LaTeX 格式即可，无需额外配置。支持的 LaTeX 语法及用法，请参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md">LaTeX 公式转语音</a>。</li></ul></td></tr><tr><td>voice(String)</td><td><code>String</code></td><td>是</td><td>音色。<p>取值范围：</p><ul><li>系统音色：参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md">CosyVoice音色列表</a></li><li>声音复刻音色：如何创建音色请参见<a href="voice-clone-design-http-api-b6a5abbe2d5d2730.md">声音复刻HTTP API参考</a></li><li>声音设计音色：如何创建音色请参见<a href="../model-api-reference/voice-customization-api-directory/voice-design-api-references.md">声音设计API参考</a></li></ul></td></tr><tr><td>format(String)</td><td><code>String</code></td><td>否</td><td>音频编码格式。<p>默认值：mp3。</p><p>取值范围：</p><ul><li>mp3</li><li>pcm</li><li>wav</li><li>opus</li></ul></td></tr><tr><td>sampleRate(int)</td><td><code>int</code></td><td>否</td><td>音频采样率（Hz）。<p>取值范围：8000, 16000, 22050（默认）, 24000, 44100, 48000。</p></td></tr><tr><td>volume(int)</td><td><code>int</code></td><td>否</td><td>音量。<p>默认值：50。</p><p>取值范围：[0, 100]。</p></td></tr><tr><td>rate(float)</td><td><code>float</code></td><td>否</td><td>语速。<p>默认值：1.0。</p><p>取值范围：[0.5, 2.0]。</p></td></tr><tr><td>pitch(float)</td><td><code>float</code></td><td>否</td><td>音调。<p>默认值：1.0。</p><p>取值范围：[0.5, 2.0]。</p></td></tr><tr><td><code>enable_ssml</code></td><td><code>boolean</code></td><td>否</td><td>是否开启SSML功能。设置为<code>true</code>时，<code>text</code>参数需传入SSML格式文本。支持的SSML标签及用法，请参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md">SSML 与 LaTeX</a>。SSML 的使用限制（支持的模型、音色和接口），请参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/ssml-latex-user-guide.md#sl01_constraint_h3">使用限制</a>。<p>默认值：false。</p><p><code>enable_ssml</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-6"></a><pre class="language-java"><code>TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;&lt;speak&gt;你好&lt;/speak&gt;&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(Collections.singletonMap(&quot;enable_ssml&quot;, true))
    .build();
</code></pre></td></tr><tr><td><code>word_timestamp_enabled</code></td><td><code>boolean</code></td><td>否</td><td>是否开启字级别时间戳。<p>默认值：false。</p><p>仅在流式输出模式下可用。支持的音色范围：cosyvoice-v3.5-plus、cosyvoice-v3.5-flash、cosyvoice-v3-flash、cosyvoice-v3-plus、cosyvoice-v2模型的复刻音色，以及<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md">CosyVoice音色列表</a>中标记为支持的系统音色。其他模型的复刻音色不支持此功能。</p><p><code>word_timestamp_enabled</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-7"></a><pre class="language-java"><code>TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;我家的后面有一个很大的花园。&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(Collections.singletonMap(&quot;word_timestamp_enabled&quot;, true))
    .build();
</code></pre></td></tr><tr><td><code>seed</code></td><td><code>int</code></td><td>否</td><td>生成时使用的随机数种子，使合成的效果产生变化。在模型版本、文本、音色及其他参数均相同的前提下，使用相同的seed可复现相同的合成结果。<p>默认值0。</p><p>取值范围：[0, 65535]。</p><p><code>seed</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-8"></a><pre class="language-java"><code>TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;我家的后面有一个很大的花园。&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(Collections.singletonMap(&quot;seed&quot;, 1234))
    .build();
</code></pre></td></tr><tr><td><code>language_hints</code></td><td><code>List</code></td><td>否</td><td><div><div><p><strong>重要</strong></p><ul><li>此参数为数组，但当前版本仅处理第一个元素，因此建议只传入一个值。</li><li>此参数用于指定语音合成的目标语言，该设置与声音复刻时的样本音频的语种无关。如需设置复刻任务的源语言，请参见<a href="voice-clone-design-http-api-b6a5abbe2d5d2730.md#h2-create">声音复刻API参考</a>。</li></ul></div></div><p>指定语音合成的目标语言，提升合成效果。</p><p>当数字、缩写、符号等朗读方式或者小语种合成效果不符合预期时使用，例如：</p><ul><li>数字朗读方式不符合预期，“hello, this is 110”读成“hello, this is one one zero”而非“hello, this is 幺幺零”</li><li>符号朗读不准确，“@”读成“艾特”而非“at”</li><li>小语种合成效果差，合成不自然</li></ul><a id="accordion-取值范围"></a><section><p>取值范围</p><div><ul><li>zh：中文</li><li>en：英语</li><li>fr：法语</li><li>de：德语</li><li>ja：日语</li><li>ko：韩语</li><li>ru：俄语</li><li>pt：葡萄牙语</li><li>th：泰语</li><li>id：印尼语</li><li>vi：越南语</li><li>es：西班牙语</li><li>it：意大利语</li><li>ms：马来西亚语</li><li>fil：菲律宾语</li><li>ar：阿拉伯语</li></ul></div></section><p><code>language_hints</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-9"></a><pre class="language-java"><code>TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;我家的后面有一个很大的花园。&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(Collections.singletonMap(&quot;language_hints&quot;, Arrays.asList(&quot;zh&quot;)))
    .build();
</code></pre></td></tr><tr><td><code>instruction</code></td><td><code>String</code></td><td>否</td><td>设置指令，用于控制方言、情感或角色等合成效果。<p>具体用法请参见<a href="../model-user-guide/model-experience/speech-and-audio/speech-synthesis/non-realtime-tts-user-guide.md">非实时语音合成</a>。</p><p><code>instruction</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-10"></a><pre class="language-java"><code>TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;我家的后面有一个很大的花园。&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(Collections.singletonMap(&quot;instruction&quot;, &quot;你说话的情感是happy。&quot;))
    .build();
</code></pre></td></tr><tr><td><code>bit_rate</code></td><td><code>int</code></td><td>否</td><td>音频码率（单位：kbps）。<p>默认值：32。</p><p>取值范围：[6, 510]。</p><div><div><p><strong>重要</strong>仅在<code>format</code>为<code>opus</code>时支持使用该参数。</p></div></div><p><code>bit_rate</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-11"></a><pre class="language-java"><code>TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;我家的后面有一个很大的花园。&quot;)
    .voice(&quot;longanyang&quot;)
    .format(&quot;opus&quot;)
    .parameters(Collections.singletonMap(&quot;bit_rate&quot;, 32))
    .build();
</code></pre></td></tr><tr><td><code>enable_aigc_tag</code></td><td><code>boolean</code></td><td>否</td><td>是否在生成的音频中添加AIGC隐性标识。设置为true时，会将隐性标识嵌入到支持格式（wav/mp3/opus）的音频中。<p>默认值：false。</p><div><div><p><strong>说明</strong>仅cosyvoice-v3-flash、cosyvoice-v3-plus、cosyvoice-v2支持该功能。</p></div></div><p><code>enable_aigc_tag</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-12"></a><pre class="language-java"><code>TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;我家的后面有一个很大的花园。&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(Collections.singletonMap(&quot;enable_aigc_tag&quot;, true))
    .build();
</code></pre></td></tr><tr><td><code>aigc_propagator</code></td><td><code>String</code></td><td>否</td><td>设置AIGC隐性标识中的 <code>ContentPropagator</code> 字段，用于标识内容的传播者。仅在 <code>enable_aigc_tag</code> 为 <code>true</code> 时生效。<p>默认值：阿里云UID。</p><div><div><p><strong>说明</strong>仅cosyvoice-v3-flash、cosyvoice-v3-plus、cosyvoice-v2支持该功能。</p></div></div><p><code>aigc_propagator</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-13"></a><pre class="language-java"><code>Map&lt;String, Object&gt; map = new HashMap&lt;&gt;();
map.put(&quot;enable_aigc_tag&quot;, true);
map.put(&quot;aigc_propagator&quot;, &quot;xxxx&quot;);

TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;我家的后面有一个很大的花园。&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(map)
    .build();
</code></pre></td></tr><tr><td><code>aigc_propagate_id</code></td><td><code>String</code></td><td>否</td><td>设置AIGC隐性标识中的 <code>PropagateID</code> 字段，用于唯一标识一次具体的传播行为。仅在 <code>enable_aigc_tag</code> 为 <code>true</code> 时生效。<p>默认值：本次语音合成请求Request ID。</p><div><div><p><strong>说明</strong>仅cosyvoice-v3-flash、cosyvoice-v3-plus、cosyvoice-v2支持该功能。</p></div></div><p><code>aigc_propagate_id</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-14"></a><pre class="language-java"><code>Map&lt;String, Object&gt; map = new HashMap&lt;&gt;();
map.put(&quot;enable_aigc_tag&quot;, true);
map.put(&quot;aigc_propagate_id&quot;, &quot;xxxx&quot;);

TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;我家的后面有一个很大的花园。&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(map)
    .build();
</code></pre></td></tr><tr><td><code>enable_markdown_filter</code></td><td><code>boolean</code></td><td>否</td><td><div><div><p><strong>说明</strong>cosyvoice-v2 不支持此功能。</p></div></div><p>是否启用 Markdown 过滤。启用后，服务会在合成前将 Markdown 转换成适合朗读的文本。</p><p>默认值：false。</p><p>取值范围：</p><ul><li>true：启用Markdown过滤</li><li>false：禁用Markdown过滤</li></ul><p><code>enable_markdown_filter</code>需要通过<code>TtsSynthesizeParams</code>的<code>parameters</code>方法进行设置：</p><a id="code-block-15"></a><pre class="language-java"><code>TtsSynthesizeParams param = TtsSynthesizeParams.builder()
    .model(&quot;cosyvoice-v3-plus&quot;)
    .text(&quot;# 标题\n正文内容&quot;)
    .voice(&quot;longanyang&quot;)
    .parameters(Collections.singletonMap(&quot;enable_markdown_filter&quot;, true))
    .build();
</code></pre></td></tr></tbody></table>

<a id="示例代码"></a>

<a id="h2-cv4a5b6b"></a>

## 示例代码

以下示例展示CosyVoice语音合成的非流式和流式调用方式。运行前请确保已设置环境变量`DASHSCOPE_API_KEY`。

> **说明**
>
> 不同模型版本需使用对应版本的音色。例如`cosyvoice-v3-flash`和`cosyvoice-v3-plus`使用`longanyang`等音色，`cosyvoice-v2`使用`longxiaochun_v2`等音色。更换模型时请同步更换为对应版本的音色。此外，每个音色支持的语言不同，合成非中文语言时，需选择支持对应语言的音色。具体的模型与音色对应关系，请参见[CosyVoice音色列表](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-voice-list/cosyvoice-voice-list.md)。

<a id="sec-tabs"></a>

<a id="非流式调用"></a>

<a id="非流式调用-h4"></a>

#### 非流式调用

<a id="h3-cv4a5b7b"></a>

非流式调用会等待服务端合成完成后一次性返回结果，统一通过`synthesize()`方法调用。根据服务端返回形态的不同，结果分为两种：

-   音频数据形态：通过`result.getAudioData()`返回音频二进制数据（`byte[]`），适用于直接保存或处理音频的场景。
-   音频URL形态：通过`result.getUrl()`返回音频URL，适用于需要通过URL下载音频的场景。

<a id="code-block-16"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.TtsSynthesisResult;
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;

import java.io.FileOutputStream;
import java.io.IOException;

public class CosyVoiceSyncExample {

    /**
     * 非流式调用示例一：返回音频数据
     * 调用synthesize方法，阻塞等待合成完成后返回完整音频数据。
     */
    public static void syncCallReturnAudio() {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        try (DashScopeClient client = DashScopeClient.builder()
                // 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {

            TtsSynthesizeParams param =
                TtsSynthesizeParams.builder()
                    .model("cosyvoice-v3-plus")  // 更换模型时，需同步更换为对应版本的音色
                    .text("我家的后面有一个很大的花园。")
                    .voice("longanyang")
                    .format("wav")
                    .sampleRate(24000)
                    // 通过parameters方法设置额外参数
                    // .parameters(Collections.singletonMap("seed", 1234))
                    // .parameters(Collections.singletonMap("enable_ssml", true))
                    .build();

            // 非流式调用：阻塞等待合成完成后返回完整结果
            TtsSynthesisResult result = client.audio().tts().synthesize(param);
            System.out.println("Request ID: " + result.getRequestId());

            if (result.hasAudioData()) {
                byte[] bytes = result.getAudioData();

                try (FileOutputStream fos = new FileOutputStream("sync_output.wav")) {
                    fos.write(bytes);
                    System.out.println("Audio saved to sync_output.wav, size: " + bytes.length + " bytes");
                } catch (IOException e) {
                    System.err.println("Failed to save audio: " + e.getMessage());
                }
            }
        } catch (Exception e) {
            System.err.println("Synthesis failed: " + e.getMessage());
        }
    }

    /**
     * 非流式调用示例二：返回音频URL
     * 调用synthesize方法，服务端以JSON形态返回时，结果携带音频下载URL，可通过URL下载音频文件。
     */
    public static void syncCallReturnUrl() {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        try (DashScopeClient client = DashScopeClient.builder()
                // 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {

            TtsSynthesizeParams param =
                TtsSynthesizeParams.builder()
                    .model("cosyvoice-v3-plus")  // 更换模型时，需同步更换为对应版本的音色
                    .text("我家的后面有一个很大的花园。")
                    .voice("longanyang")
                    .format("wav")
                    .sampleRate(24000)
                    .build();

            // 非流式调用：阻塞等待合成完成后返回完整结果
            TtsSynthesisResult result = client.audio().tts().synthesize(param);
            System.out.println("Request ID: " + result.getRequestId());

            if (result.hasAudioUrl()) {
                System.out.println("Audio URL: " + result.getUrl());
                System.out.println("Expires At: " + result.getExpiresAt());
            }
        } catch (Exception e) {
            System.err.println("Synthesis failed: " + e.getMessage());
        }
    }

    public static void main(String[] args) {
        // 非流式调用示例一：返回音频数据
        // syncCallReturnAudio();
        // 非流式调用示例二：返回音频URL
        syncCallReturnUrl();
    }
}
```

<a id="流式调用"></a>

<a id="流式调用-h4"></a>

#### 流式调用

<a id="h3-cv4a5b8b"></a>

流式调用通过`ResponseStream`逐块返回音频数据，无需等待合成完成即可开始处理，适用于对首包延迟有要求的实时播放场景。

<a id="code-block-17"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;
import com.alibaba.dashscope.types.common.ResponseStream;

import java.io.FileOutputStream;
import java.io.IOException;

public class CosyVoiceStreamExample {

    public static void streamSynthesize() {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        try (DashScopeClient client = DashScopeClient.builder()
                // 未配置环境变量时，将下行替换为：.apiKey("sk-xxx")，即替换为实际的API Key
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build();
             // 流式调用：基于HTTP SSE，边生成边返回音频块
             ResponseStream<byte[]> stream = client.audio().tts().stream(
                     TtsSynthesizeParams.builder()
                             .model("cosyvoice-v3-plus")  // 更换模型时，需同步更换为对应版本的音色
                             .text("今天天气真好，适合出去玩。")
                             .voice("longanyang")
                             .format("wav")
                             .sampleRate(24000)
                             .build())) {

            int chunkCount = 0;
            // 创建输出文件流，逐块写入音频
            try (FileOutputStream fos = new FileOutputStream("output.wav")) {
                // 迭代读取音频块（stream为单次使用，重复获取迭代器会抛出IllegalStateException）
                for (byte[] chunk : stream) {
                    if (chunk == null || chunk.length == 0) {
                        continue;
                    }
                    chunkCount++;
                    System.out.println("Received chunk #" + chunkCount
                            + ", size: " + chunk.length + " bytes");
                    fos.write(chunk);
                }
                System.out.println("Synthesis completed, total chunks: " + chunkCount);
                System.out.println("Audio saved to output.wav");
            } catch (IOException e) {
                System.err.println("Failed to write audio data: " + e.getMessage());
            }
        } catch (Exception e) {
            System.err.println("Error during synthesis: " + e.getMessage());
        }
    }

    public static void main(String[] args) {
        streamSynthesize();
        System.exit(0);
    }
}
```

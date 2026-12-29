---
source_url: https://help.aliyun.com/zh/model-studio/sambert-java-sdk
---

# Sambert Java SDK

本文介绍语音合成Sambert Java SDK的参数和接口细节。

<a id="7640d5d455ayp"></a>

**用户指南：**关于模型介绍和选型建议请参见[实时语音合成-CosyVoice /Sambert](https://help.aliyun.com/zh/model-studio/text-to-speech)。

**在线体验：**暂不支持。

<a id="前提条件"></a>

<a id="48aab93a6fe63"></a>

## 前提条件

已开通服务并[获取与配置 API Key](../model-api-reference/preparations/get-api-key.md)。请[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)，而非硬编码在代码中，防范因代码泄露导致的安全风险。

-   [安装最新版DashScope SDK](../model-api-reference/preparations/install-sdk.md)。

<a id="接口地址"></a>

<a id="5505671-h2-service-endpoint"></a>

### 接口地址

Java SDK 3.x 中，Sambert 通过 HTTP 接口调用，接入地址由 `DashScopeClient` 的 `workspace` 与 `region` 配置决定，无需再设置全局 URL。

Sambert仅支持在北京地域使用。

请求发送至 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/audio/tts/SpeechSynthesizer`，调用时请将`{WorkspaceId}`替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。

**设置方式**：

<a id="code-block"></a>

```java
import com.alibaba.dashscope.DashScopeClient;

// 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
DashScopeClient client = DashScopeClient.builder()
        // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
        .apiKey(System.getenv("DASHSCOPE_API_KEY"))
        .workspace("{WorkspaceId}")
        .region("cn-beijing")
        .build();
```

> **重要**
>
> 阿里云百炼为华北2（北京）地域推出了业务空间专属域名，能够为推理请求提供卓越的性能和更高的稳定性，建议从 `dashscope.aliyuncs.com` 迁移至 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。
>
> `{WorkspaceId}`需要替换为真实的[Workspace ID](../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)。现有域名仍可正常使用。

<a id="模型列表"></a>

<a id="57d33631f7doi"></a>

### 模型列表

> **说明**
>
> 默认采样率代表当前模型的最佳采样率，缺省条件下默认按照该采样率输出，同时支持降采样或升采样。如知妙音色，默认采样率16 kHz，使用时可以降采样到8 kHz，但升采样到48 kHz时不会有额外效果提升。

| 音色 | 音频试听（右键保存音频） | model参数 | 时间戳支持 | 适用场景 | 特色 | 语言 | 默认采样率（Hz） |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 知楠 |  | sambert-zhinan-v1 | 是 | 通用场景 | 广告男声 | 中文+英文 | 48k |
| 知琪 |  | sambert-zhiqi-v1 | 是 | 通用场景 | 温柔女声 | 中文+英文 | 48k |
| 知厨 |  | sambert-zhichu-v1 | 是 | 新闻播报 | 舌尖男声 | 中文+英文 | 48k |
| 知德 |  | sambert-zhide-v1 | 是 | 新闻播报 | 新闻男声 | 中文+英文 | 48k |
| 知佳 |  | sambert-zhijia-v1 | 是 | 新闻播报 | 标准女声 | 中文+英文 | 48k |
| 知茹 |  | sambert-zhiru-v1 | 是 | 新闻播报 | 新闻女声 | 中文+英文 | 48k |
| 知倩 |  | sambert-zhiqian-v1 | 是 | 配音解说、新闻播报 | 资讯女声 | 中文+英文 | 48k |
| 知祥 |  | sambert-zhixiang-v1 | 是 | 配音解说 | 磁性男声 | 中文+英文 | 48k |
| 知薇 |  | sambert-zhiwei-v1 | 是 | 阅读产品简介 | 萝莉女声 | 中文+英文 | 48k |
| 知浩 |  | sambert-zhihao-v1 | 是 | 通用场景 | 咨询男声 | 中文+英文 | 16k |
| 知婧 |  | sambert-zhijing-v1 | 是 | 通用场景 | 严厉女声 | 中文+英文 | 16k |
| 知茗 |  | sambert-zhiming-v1 | 是 | 通用场景 | 诙谐男声 | 中文+英文 | 16k |
| 知墨 |  | sambert-zhimo-v1 | 是 | 通用场景 | 情感男声 | 中文+英文 | 16k |
| 知娜 |  | sambert-zhina-v1 | 是 | 通用场景 | 浙普女声 | 中文+英文 | 16k |
| 知树 |  | sambert-zhishu-v1 | 是 | 通用场景 | 资讯男声 | 中文+英文 | 16k |
| 知莎 |  | sambert-zhistella-v1 | 是 | 通用场景 | 知性女声 | 中文+英文 | 16k |
| 知婷 |  | sambert-zhiting-v1 | 是 | 通用场景 | 电台女声 | 中文+英文 | 16k |
| 知笑 |  | sambert-zhixiao-v1 | 是 | 通用场景 | 资讯女声 | 中文+英文 | 16k |
| 知雅 |  | sambert-zhiya-v1 | 是 | 通用场景 | 严厉女声 | 中文+英文 | 16k |
| 知晔 |  | sambert-zhiye-v1 | 是 | 通用场景 | 青年男声 | 中文+英文 | 16k |
| 知颖 |  | sambert-zhiying-v1 | 是 | 通用场景 | 软萌童声 | 中文+英文 | 16k |
| 知媛 |  | sambert-zhiyuan-v1 | 是 | 通用场景 | 知心姐姐 | 中文+英文 | 16k |
| 知悦 |  | sambert-zhiyue-v1 | 是 | 客服 | 温柔女声 | 中文+英文 | 16k |
| 知柜 |  | sambert-zhigui-v1 | 是 | 阅读产品简介 | 直播女声 | 中文+英文 | 16k |
| 知硕 |  | sambert-zhishuo-v1 | 是 | 数字人 | 自然男声 | 中文+英文 | 16k |
| 知妙（多情感） |  | sambert-zhimiao-emo-v1 | 是 | 阅读产品简介、数字人、直播 | 多种情感女声 | 中文+英文 | 16k |
| 知猫 |  | sambert-zhimao-v1 | 是 | 阅读产品简介、配音解说、数字人、直播 | 直播女声 | 中文+英文 | 16k |
| 知伦 |  | sambert-zhilun-v1 | 是 | 配音解说 | 悬疑解说 | 中文+英文 | 16k |
| 知飞 |  | sambert-zhifei-v1 | 是 | 配音解说 | 激昂解说 | 中文+英文 | 16k |
| 知达 |  | sambert-zhida-v1 | 是 | 新闻播报 | 标准男声 | 中文+英文 | 16k |
| Camila |  | sambert-camila-v1 | 否 | 通用场景 | 西班牙语女声 | 西班牙语 | 16k |
| Perla |  | sambert-perla-v1 | 否 | 通用场景 | 意大利语女声 | 意大利语 | 16k |
| Indah |  | sambert-indah-v1 | 否 | 通用场景 | 印尼语女声 | 印尼语 | 16k |
| Clara |  | sambert-clara-v1 | 否 | 通用场景 | 法语女声 | 法语 | 16k |
| Hanna |  | sambert-hanna-v1 | 否 | 通用场景 | 德语女声 | 德语 | 16k |
| Beth |  | sambert-beth-v1 | 是 | 通用场景 | 咨询女声 | 美式英文 | 16k |
| Betty |  | sambert-betty-v1 | 是 | 通用场景 | 客服女声 | 美式英文 | 16k |
| Cally |  | sambert-cally-v1 | 是 | 通用场景 | 自然女声 | 美式英文 | 16k |
| Cindy |  | sambert-cindy-v1 | 是 | 通用场景 | 对话女声 | 美式英文 | 16k |
| Eva |  | sambert-eva-v1 | 是 | 通用场景 | 陪伴女声 | 美式英文 | 16k |
| Donna |  | sambert-donna-v1 | 是 | 通用场景 | 教育女声 | 美式英文 | 16k |
| Brian |  | sambert-brian-v1 | 是 | 通用场景 | 客服男声 | 美式英文 | 16k |
| Waan |  | sambert-waan-v1 | 否 | 通用场景 | 泰语女声 | 泰语 | 16k |

<a id="快速开始"></a>

<a id="97fdd5c2aft1r"></a>

## 快速开始

通过`DashScopeClient`的`audio().tts()`获取[TtsService类](sambert-java-sdk-79ed7a3fed2f3f90.md#adcb5e9bddbyq)实例，提供非流式调用（`synthesize`）和流式调用（`stream`）两种接口。请根据业务场景选择合适的调用方式：

-   非流式调用：提交文本后，服务端立即处理并返回完整的语音合成结果。整个过程是阻塞式的，客户端需要等待服务端完成处理后才能继续下一步操作。适合短文本合成场景。
-   单向流式调用：将文本一次发送至服务端并实时接收语音合成结果，不允许将文本分段发送。适用于对实时性要求高的场景。

<a id="非流式调用"></a>

<a id="8341058094tc3"></a>

### 非流式调用

提交单个语音合成任务，无需调用回调方法，进行语音合成（无流式输出中间结果），最终一次性获取完整结果。

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6772835871/CAEQURiBgIDHpsn4phkiIDQ0ZGE2OTk3NmY5NTRhNDVhZDQwNWE3ZGZiMzk4Yjk54709861_20241015153444.149.svg)

实例化[TtsService类](sambert-java-sdk-79ed7a3fed2f3f90.md#adcb5e9bddbyq)（`client.audio().tts()`），调用`synthesize`方法传入[请求参数](sambert-java-sdk-79ed7a3fed2f3f90.md#a96bfa6340jdd)，阻塞等待合成完成后通过`TtsSynthesisResult`的`getAudioData`方法获取二进制音频数据。

<a id="accordion-点击查看完整示例"></a>

点击查看完整示例

以下示例展示了如何使用同步接口调用发音人模型知厨（sambert-zhichu-v1），将文案”今天天气怎么样”合成采样率为48kHz，音频格式为wav的音频，并保存到名为output.wav的文件中。

<a id="code-block-2"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.TtsSynthesisResult;
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;

public class Main {
    public static void syncAudioDataToFile() {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        try (DashScopeClient client = DashScopeClient.builder()
                // 若没有将API Key配置到环境变量中，需将下面这行代码注释放开，并将apiKey替换为自己的API Key
                // .apiKey("yourApikey")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            TtsSynthesizeParams param = TtsSynthesizeParams.builder()
                    .model("sambert-zhichu-v1")
                    .text("今天天气怎么样")
                    .sampleRate(48000)
                    .format("wav")
                    .build();

            File file = new File("output.wav");
            // 提交同步合成任务，阻塞等待完成后获取完整的音频数据
            TtsSynthesisResult result = client.audio().tts().synthesize(param);
            byte[] audio = result.getAudioData();
            try (FileOutputStream fos = new FileOutputStream(file)) {
                fos.write(audio);
                System.out.println("synthesis done!");
            } catch (IOException e) {
                throw new RuntimeException(e);
            }
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }

    public static void main(String[] args) {
        syncAudioDataToFile();
        System.exit(0);
    }
}
```

<a id="单向流式调用"></a>

<a id="ba023aacfbr84"></a>

### 单向流式调用

提交单个语音合成任务，调用`stream`方法基于 HTTP SSE 流式返回音频，通过迭代[ResponseStream类](sambert-java-sdk-79ed7a3fed2f3f90.md#3639e1cb40mxi)逐块获取合成结果。

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6872835871/CAEQVRiBgMDN2_qhrBkiIGJlMTQ5MDY4YWJlZTQxYWY5ZWEzOTZiNTVjOGEwZjZh4709861_20241015153444.149.svg)

实例化[TtsService类](sambert-java-sdk-79ed7a3fed2f3f90.md#adcb5e9bddbyq)（`client.audio().tts()`），调用`stream`方法传入[请求参数](sambert-java-sdk-79ed7a3fed2f3f90.md#a96bfa6340jdd)并开始语音合成，返回`ResponseStream<byte[]>`，逐块迭代实时获取音频数据；流迭代完毕即合成结束。时间戳开关通过`parameters`透传，时间戳信息随服务端文本事件返回，字段结构参见[响应结果](sambert-java-sdk-79ed7a3fed2f3f90.md#7157e59867m4x)。

<a id="accordion-点击查看完整示例-2"></a>

点击查看完整示例

以下示例展示了如何使用流式接口调用发音人模型知厨（sambert-zhichu-v1）将文案”今天天气怎么样”合成采样率为48kHz，默认音频格式（wav）的流式音频，并开启字级别与音素级别时间戳。

<a id="code-block-3"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;
import com.alibaba.dashscope.types.common.ResponseStream;

import java.util.Map;
import java.util.HashMap;

public class Main {
    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        try (DashScopeClient client = DashScopeClient.builder()
                // 若没有将API Key配置到环境变量中，需将下面这行代码注释放开，并将apiKey替换为自己的API Key
                // .apiKey("yourApikey")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            // 时间戳开关通过parameters透传
            Map<String, Object> parameters = new HashMap<>();
            parameters.put("word_timestamp_enabled", true);
            parameters.put("phoneme_timestamp_enabled", true);
            TtsSynthesizeParams param = TtsSynthesizeParams.builder()
                    .model("sambert-zhichu-v1")
                    .text("今天天气怎么样")
                    .sampleRate(48000)
                    .parameters(parameters)
                    .build();

            // 流式调用：基于HTTP SSE，边生成边返回音频块
            try (ResponseStream<byte[]> stream = client.audio().tts().stream(param)) {
                for (byte[] chunk : stream) {
                    if (chunk == null || chunk.length == 0) {
                        continue;
                    }
                    // do something with the audio chunk
                    System.out.println("audio result length: " + chunk.length);
                }
                // do something when the synthesis is done
                System.out.println("onComplete!");
            }
        } catch (Exception e) {
            // do something when an error occurs
            System.out.println("onError:" + e);
        }
        System.exit(0);
    }
}
```

<a id="拉取模式调用"></a>

<a id="b0f81fef83ojo"></a>

### 拉取模式调用

3.x 中流式结果通过`ResponseStream`迭代读取（拉取模式），无独立的回调接口，也不再需要`Flowable`桥接。

<a id="accordion-点击查看完整示例-3"></a>

点击查看完整示例

以下示例展示了通过`ResponseStream`迭代器阻塞式地逐块拉取每次流式返回的二进制音频数据，并保存到本地文件output.wav中。

<a id="code-block-4"></a>

```java
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.audio.TtsSynthesizeParams;
import com.alibaba.dashscope.types.common.ResponseStream;

import java.io.FileOutputStream;
import java.io.IOException;

public class Main {
    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID，各地域的配置不同。
        try (DashScopeClient client = DashScopeClient.builder()
                // 若没有将API Key配置到环境变量中，需将下面这行代码注释放开，并将apiKey替换为自己的API Key
                // .apiKey("yourApikey")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            TtsSynthesizeParams param = TtsSynthesizeParams.builder()
                    .model("sambert-zhichu-v1")
                    .text("今天天气怎么样")
                    .sampleRate(48000)
                    .build();

            // 流式调用：拉取模式逐块读取音频数据
            try (ResponseStream<byte[]> stream = client.audio().tts().stream(param);
                 FileOutputStream audio = new FileOutputStream("output.wav")) {
                for (byte[] chunk : stream) {
                    if (chunk == null || chunk.length == 0) {
                        continue;
                    }
                    // do something with the audio chunk
                    System.out.println("收到音频块，大小：" + chunk.length);
                    audio.write(chunk);
                }
                System.out.println("音频已保存到 output.wav 文件中");
            } catch (IOException e) {
                throw new RuntimeException(e);
            }
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
        System.exit(0);
    }
}
```

<a id="高并发调用"></a>

<a id="e8c4348a9f53z"></a>

### 高并发调用

对象池配置、并发调用完整示例及异常处理请参见[语音合成最佳实践](../model-user-guide/model-experience/speech-and-audio/speech-synthesis/tts-high-concurrency-best-practices.md#sambert-java)。

<a id="请求参数"></a>

<a id="a96bfa6340jdd"></a>

## 请求参数

通过`TtsSynthesizeParams`的链式方法（builder）配置模型、待合成文本等参数，之后作为参数传入`client.audio().tts()`的`synthesize`或`stream`接口。其中`model`和`text`为必填。部分参数（如时间戳开关）无专用Builder方法，需通过`parameters(Map<String, Object>)`设置。

<a id="accordion-点击查看示例"></a>

点击查看示例

<a id="code-block-5"></a>

```java
TtsSynthesizeParams param = TtsSynthesizeParams.builder()
                .model("sambert-zhichu-v1")
                .text("今天天气怎么样")
                .sampleRate(48000)
                .parameters(Collections.singletonMap("word_timestamp_enabled", true))
                .build();
```

<table><thead><tr><th><strong>参数</strong></th><th><strong>类型</strong></th><th><strong>默认值</strong></th><th><strong>是否必须</strong></th><th><strong>说明</strong></th></tr></thead><tbody><tr><td><p>model</p></td><td><p>String</p></td><td><ul><li></li></ul></td><td><p>是</p></td><td><p>指定用于语音合成的音色模型名，完整列表请参见<a href="sambert-java-sdk-79ed7a3fed2f3f90.md#57d33631f7doi">模型列表</a>。</p></td></tr><tr><td><p>text</p></td><td><p>String</p></td><td><ul><li></li></ul></td><td><p>是</p></td><td><p>指定待合成文本，要求采用UTF-8编码且不能为空。</p><p>最高字符限制：1万字符。</p><blockquote><p>字符计算规则：1个汉字、1个英文字母、1个标点或1个句子中间空格均算作1个字符。</p></blockquote><p>支持SSML格式。SSML标记语言的使用请参见<a href="https://help.aliyun.com/zh/isi/developer-reference/ssml-overview">SSML标记语言介绍</a>。</p></td></tr><tr><td><p>format</p></td><td><p>String</p></td><td><p>wav</p></td><td><p>否</p></td><td><p>指定合成音频的编码格式，通过<code>format(String)</code>设置，支持下列取值：</p><ul><li>pcm</li><li>wav</li><li>mp3</li></ul></td></tr><tr><td><p>sampleRate</p></td><td><p>int</p></td><td><p>16000</p></td><td><p>否</p></td><td><p>指定合成音频的采样率（单位：Hz），建议使用模型默认采样率（参见<a href="sambert-java-sdk-79ed7a3fed2f3f90.md#57d33631f7doi">模型列表</a>），如果不匹配，服务会进行必要的升降采样处理。</p></td></tr><tr><td><p>volume</p></td><td><p>int</p></td><td><p>50</p></td><td><p>否</p></td><td><p>指定合成音频的音量，取值范围是0~100。</p></td></tr><tr><td><p>rate</p></td><td><p>float</p></td><td><p>1.0</p></td><td><p>否</p></td><td><p>指定合成音频的语速，取值范围：0.5~2。</p><ul><li>0.5：表示默认语速的0.5倍速。</li><li>1：表示默认语速。默认语速是指模型默认输出的合成语速，语速会因发音人不同而略有不同。约每秒钟4个字。</li><li>2：表示默认语速的2倍速。</li></ul></td></tr><tr><td><p>pitch</p></td><td><p>float</p></td><td><p>1.0</p></td><td><p>否</p></td><td><p>指定合成音频的语调，取值范围：0.5~2。</p></td></tr><tr><td><p>word_timestamp_enabled（通过<code>parameters</code>设置）</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>是否开启字级别时间戳。默认不开启。</p><p>3.x中无独立的builder方法，需通过扩展参数开启：<code>.parameters(Collections.singletonMap(&quot;word_timestamp_enabled&quot;, true))</code>。时间戳信息随服务端文本事件返回，字段结构参见<a href="sambert-java-sdk-79ed7a3fed2f3f90.md#7157e59867m4x">响应结果</a>。</p></td></tr><tr><td><p>phoneme_timestamp_enabled（通过<code>parameters</code>设置）</p></td><td><p>boolean</p></td><td><p>false</p></td><td><p>否</p></td><td><p>是否在开启字级别时间戳（<code>word_timestamp_enabled</code>为<code>true</code>）的基础上，进一步显示音素级别时间戳。默认不开启。</p><p>3.x中无独立的builder方法，需通过扩展参数开启：<code>.parameters(Collections.singletonMap(&quot;phoneme_timestamp_enabled&quot;, true))</code>。</p></td></tr><tr><td><p>apiKey</p></td><td><p>String</p></td><td><ul><li></li></ul></td><td><p>否</p></td><td><p>用户API Key。3.x中不再作为请求参数，通过<code>DashScopeClient.builder()</code>的<code>apiKey(...)</code>统一设置。</p></td></tr></tbody></table>

<a id="接口参考"></a>

<a id="843fb17087zct"></a>

<a id="关键接口"></a>

## 接口参考

<a id="ttsservice类-通过client-audio-tts-获取"></a>

<a id="adcb5e9bddbyq"></a>

### TtsService类（通过client.audio().tts()获取）

Sambert的HTTP语音合成接口，通过`DashScopeClient`的`audio().tts()`方法获取实例。它的关键接口如下：

<table><thead><tr><th><strong>接口/方法</strong></th><th><strong>方法签名</strong></th><th><strong>描述</strong></th></tr></thead><tbody><tr><td><p>synthesize</p></td><td><a id="code-block-6"></a><pre class="language-java"><code>public TtsSynthesisResult synthesize(TtsSynthesizeParams params)
</code></pre></td><td><p>非流式调用：阻塞至合成完成后整体返回，音频聚合在内存中，适合短文本。结果通过<a href="sambert-java-sdk-79ed7a3fed2f3f90.md#a727da82951p6">getAudioData()获取二进制音频数据</a>。</p></td></tr><tr><td><p>stream</p></td><td><a id="code-block-7"></a><pre class="language-java"><code>public ResponseStream&lt;byte[]&gt; stream(TtsSynthesizeParams params)
</code></pre></td><td><p>单向流式调用：基于HTTP SSE，边生成边返回音频块，通过<a href="sambert-java-sdk-79ed7a3fed2f3f90.md#3639e1cb40mxi">ResponseStream类</a>逐块拉取，适合对实时性要求高的场景。</p></td></tr></tbody></table>

<a id="responsestream类-流式结果"></a>

<a id="3639e1cb40mxi"></a>

### ResponseStream类（流式结果）

[单向流式调用](sambert-java-sdk-79ed7a3fed2f3f90.md#ba023aacfbr84)时，通过`stream`接口返回的`ResponseStream`拉取音频数据。它实现了`Iterable`与`AutoCloseable`，音频以`byte[]`块迭代读取（拉取模式）：

<table><thead><tr><th><strong>接口/方法</strong></th><th><strong>返回值</strong></th><th><strong>描述</strong></th></tr></thead><tbody><tr><td><a id="code-block-8"></a><pre class="language-java"><code>Iterator&lt;byte[]&gt; iterator()
</code></pre></td><td><p><code>Iterator&lt;byte[]&gt;</code></p></td><td><p>获取迭代器逐块读取音频。流为单次使用（single-use），重复获取迭代器会抛出<code>IllegalStateException</code>。</p></td></tr><tr><td><a id="code-block-9"></a><pre class="language-java"><code>void close()
</code></pre></td><td><p>无</p></td><td><p>关闭并释放底层连接。必须通过try-with-resources或finally确保调用。</p></td></tr></tbody></table>

迭代过程中收到服务端错误帧时，默认抛出对应的异常。

<a id="响应结果"></a>

<a id="7157e59867m4x"></a>

### 响应结果

[非流式调用](sambert-java-sdk-79ed7a3fed2f3f90.md#8341058094tc3)：响应结果为[音频数据（TtsSynthesisResult）](sambert-java-sdk-79ed7a3fed2f3f90.md#a727da82951p6)。

[单向流式调用](sambert-java-sdk-79ed7a3fed2f3f90.md#ba023aacfbr84)：响应结果为[ResponseStream类](sambert-java-sdk-79ed7a3fed2f3f90.md#3639e1cb40mxi)，逐块返回二进制音频数据。

<a id="音频数据-ttssynthesisresult"></a>

<a id="a727da82951p6"></a>

#### 音频数据（`TtsSynthesisResult`）

`TtsSynthesisResult`封装了`synthesize`接口的合成结果，常用的接口为`getAudioData`。

<table><thead><tr><th><strong>接口/方法</strong></th><th><strong>参数</strong></th><th><strong>返回值</strong></th><th><strong>描述</strong></th></tr></thead><tbody><tr><td><a id="code-block-10"></a><pre class="language-java"><code>public byte[] getAudioData()
</code></pre></td><td><p>无</p></td><td><p>二进制音频数据</p></td><td><p>获取完整的二进制音频数据。服务端以JSON形态返回音频下载链接时为空，此时请使用<code>getUrl()</code>。</p></td></tr><tr><td><a id="code-block-11"></a><pre class="language-java"><code>public int getAudioDataSize()
</code></pre></td><td><p>无</p></td><td><p>int</p></td><td><p>获取音频数据的大小（字节）。</p></td></tr><tr><td><a id="code-block-12"></a><pre class="language-java"><code>public String getRequestId()
</code></pre></td><td><p>无</p></td><td><p>String</p></td><td><p>获取本次请求的request ID。</p></td></tr><tr><td><a id="code-block-13"></a><pre class="language-java"><code>public String getUrl()
</code></pre></td><td><p>无</p></td><td><p>String</p></td><td><p>音频文件的下载URL，仅在服务端以JSON形态返回时非空。</p></td></tr></tbody></table>

<a id="时间戳信息-json字段"></a>

#### 时间戳信息（JSON字段）

3.x 中时间戳不再通过`Sentence`、`Word`、`Phoneme`等独立类型暴露：开启`word_timestamp_enabled`与`phoneme_timestamp_enabled`后，时间戳随服务端文本事件以JSON字段形式返回（`payload.output.sentence`）。HTTP流式接口仅返回音频数据；需要解析时间戳时，请通过WebSocket接入并处理服务端事件，字段结构与[Sambert服务端事件](sambert-server-events-f5ea1a6346a23743.md)一致，如下所示。

<a id="句子级别时间戳信息-sentence"></a>

<a id="6a6d7363490w6"></a>

#### 句子级别时间戳信息（`sentence`）

`sentence`对象封装句子级别时间戳信息。

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| `begin_time` | `int` | 句子开始时间，单位为 ms。 |
| `end_time` | `int` | 句子结束时间，单位为 ms。 |
| `words` | `array` | [字级别时间戳信息（word）](sambert-java-sdk-79ed7a3fed2f3f90.md#216af8dfafag2)对象的数组，可能为空。 |

<a id="字级别时间戳信息-word"></a>

<a id="216af8dfafag2"></a>

#### 字级别时间戳信息（`word`）

`word`对象封装字级别时间戳信息。

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| `begin_time` | `int` | 词开始时间，单位为 ms。 |
| `end_time` | `int` | 词结束时间，单位为 ms。 |
| `text` | `String` | 文本信息。 |
| `phonemes` | `array` | [音素级别时间戳信息（phoneme）](sambert-java-sdk-79ed7a3fed2f3f90.md#05e7893c08and)对象的数组，可能为空。 |

<a id="音素级别时间戳信息-phoneme"></a>

<a id="05e7893c08and"></a>

#### 音素级别时间戳信息（`phoneme`）

`phoneme`对象封装音素级别时间戳信息。

| 字段 | 类型 | 描述 |
| --- | --- | --- |
| `begin_time` | `int` | 音素开始时间，单位为 ms。 |
| `end_time` | `int` | 音素结束时间，单位为 ms。 |
| `text` | `String` | 文本信息。 |
| `tone` | `String` | 音调。英文中，0、1、2 分别代表轻音、重音和次重音；拼音中，1、2、3、4、5 分别代表一声、二声、三声、四声和轻声。 |

<a id="更多示例"></a>

<a id="4b46ba65680pp"></a>

## 更多示例

更多示例，请参见[GitHub](https://github.com/aliyun/alibabacloud-bailian-speech-demo)。

<a id="错误码"></a>

<a id="a370386972oa4"></a>

## 错误码

在使用API过程中，如果调用失败并返回错误信息，请参见[错误码](../model-api-reference/preparations/error-code.md)进行解决。

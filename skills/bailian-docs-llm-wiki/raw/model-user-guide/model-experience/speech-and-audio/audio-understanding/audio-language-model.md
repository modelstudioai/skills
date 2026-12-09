---
source_url: https://help.aliyun.com/zh/model-studio/audio-language-model
---

# 音频理解（Qwen-Audio）

千问Audio是阿里云研发的大规模音频语言模型，能够理解多种音频（包括说话人语音、自然声音、音乐、歌声等）。模型的核心能力包括音频转录、提取内容摘要、情感分析、音频事件检测及语音聊天等。

> **Important**
>
> -   **适用地域：**本文档仅支持[中国内地部署模式](../../../get-started-with-models/regions.md)。接入点与数据存储均位于**北京地域**，推理计算资源仅限于中国内地。如需使用模型，需使用北京地域的[API Key](https://bailian.console.aliyun.com/?tab=model#/api-key)。
> -   **仅供免费体验：**千问 Audio 模型当前仅提供免费体验，**免费额度用完后不可调用且不支持付费**，对于生产级应用，推荐使用[千问Omni](../../omni-modal/qwen-omni.md)作为替代模型。

<a id="效果示例"></a>

<a id="f6b26846f38nm"></a>

<a id="12240c8ca7f23"></a>

## 效果示例

<table><thead><tr><th><strong>应用场景</strong></th><th><strong>输入示例</strong></th><th><strong>输出结果</strong></th></tr></thead><tbody><tr><td><strong>语音识别与分析</strong><ul><li>识别人类语音<strong>：</strong>除了语音转文本，还能分析说话人的性别、年龄段、口音、情绪、意图等。</li><li>识别自然声音<strong>：</strong>例如汽车喇叭声、钟声、雷声、破碎玻璃声等。</li><li>识别音乐<strong>：</strong>分许音乐，识别音乐中的乐器、节奏、调性、风格等。</li></ul></td><td><p><code>这段音频里说了什么？说话者是男是女？大致什么年龄？用的是什么语言或方言？听起来什么情绪？</code></p></td><td><p><code>这段音频的原始内容是:'这是一封来自四川攀枝花钢铁厂的信'，说话者为男性，年龄大约30岁，使用西南官话-重庆话。听起来情绪平静。</code></p></td></tr><tr><td><strong>音频问答</strong><p>基于音频内容进行提问和回答，例如定位特定信息在音频中出现的时间点。</p></td><td><p><code>&quot;阿里&quot;出现在这段音频中的什么位置?</code></p></td><td><p><code>&quot; 阿里&quot; 从第1.53秒开始出现，至第1.87秒结束。</code></p></td></tr><tr><td><strong>语音聊天</strong><p>在不提供任何文本指令的情况下，模型可以直接对语音内容做出回应。</p></td><td></td><td><p><code>你可以尝试使用耳塞或者寻找一个相对安静的工作环境来帮助你集中注意力。</code></p></td></tr></tbody></table>

<a id="支持的模型"></a>

<a id="6607614b1ffjf"></a>

<a id="4b4cf1cd38wyq"></a>

## 支持的模型

<table><thead><tr><th rowspan="2"><strong>模型名称</strong></th><th rowspan="2"><strong>版本</strong></th><th><strong>上下文长度</strong></th><th><strong>最大输入</strong></th><th><strong>最大输出</strong></th><th><strong>输入成本</strong></th><th><strong>输出成本</strong></th><th rowspan="2"><strong>免费额度</strong><p><a href="../../../test-1/new-free-quota.md">（注）</a></p></th></tr><tr><th colspan="3"><strong>（Token数）</strong></th><th colspan="2"><strong>（每百万Token）</strong></th></tr></thead><tbody><tr><td><p>qwen-audio-turbo</p></td><td><p>稳定版</p></td><td><p>8,000</p></td><td><p>6,000</p></td><td><p>1,500</p></td><td rowspan="2" colspan="2"><p>目前仅供免费体验。</p><blockquote><p>免费额度用完后不可调用，推荐使用<a href="../../omni-modal/qwen-omni.md">Qwen-Omni</a>作为替代模型</p></blockquote></td><td rowspan="2"><p>10万Token</p><p>有效期：阿里云百炼开通后90天内</p></td></tr><tr><td><p>qwen-audio-turbo-latest</p></td><td><p>最新版</p></td><td><p>8,192</p></td><td><p>6,144</p></td><td><p>2,048</p></td></tr></tbody></table>

<a id="accordion-音频转换为token的规则"></a>

音频转换为Token的规则

每一秒钟的音频对应25个Token。若音频时长不足1秒，则按 25 个Token计算。

<a id="快速开始"></a>

<a id="934ac4662ctnd"></a>

<a id="1a3e0e1237857"></a>

## 快速开始

**前提条件**

-   您需要已[获取与配置 API Key](../../../../model-api-reference/preparations/get-api-key.md)并[配置API Key到环境变量](../../../../model-api-reference/preparations/get-api-key.md)。
-   如果通过DashScope SDK进行调用，需要[安装最新版SDK](../../../../model-api-reference/preparations/install-sdk.md)。

千问Audio模型仅支持通过API调用，暂不支持在阿里云百炼的控制台在线体验。

以下是理解在线音频（通过URL指定，非本地音频）的示例代码。了解[如何传入本地文件](audio-language-model.md#572995b8e2hmp)和[音频文件的限制](audio-language-model.md#b6409a628enjc)。

<a id="sec-tabs"></a>

<a id="python"></a>

<a id="python-h4"></a>

#### Python

<a id="code-block"></a>

```python
import dashscope
import os

client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    api_key=os.getenv('DASHSCOPE_API_KEY'),
)

messages = [
    {
        "role": "user",
        "content": [
            {"audio": "https://dashscope.oss-cn-beijing.aliyuncs.com/audios/welcome.mp3"},
            {"text": "这段音频在说什么?"}
        ]
    }
]

response = client.multimodal.chat.create(
    model="qwen3.5-omni-plus",
    messages=messages,
    )
print("输出结果为：")
print(response.output_text)
```

**响应示例**

<a id="code-block-2"></a>

```json
输出结果为：
这段音频说的是:'欢迎使用阿里云'
```

<a id="java"></a>

<a id="java-h4"></a>

#### Java

<a id="code-block-3"></a>

```java
import java.util.Arrays;
import java.util.Collections;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;
import com.alibaba.dashscope.utils.JsonUtils;

public class Main {
    public static void simpleMultiModalConversationCall()
            throws ApiException, NoApiKeyException, UploadFileException {
        MultiModalConversation conv = new MultiModalConversation();
        MultiModalMessage userMessage = MultiModalMessage.builder()
                .role(Role.USER.getValue())
                .content(Arrays.asList(
                        Collections.singletonMap("audio", "https://dashscope.oss-cn-beijing.aliyuncs.com/audios/welcome.mp3"),
                        Collections.singletonMap("text", "这段音频在说什么?")))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                 // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen3.5-omni-plus")
                .message(userMessage)
                .build();
        MultiModalConversationResult result = conv.call(param);
        System.out.println("输出结果为：\n" + result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
    public static void main(String[] args) {
        try {
            simpleMultiModalConversationCall();
        } catch (ApiException | NoApiKeyException | UploadFileException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

**响应示例**

<a id="code-block-4"></a>

```json
输出结果为：
这段音频说的是:'欢迎使用阿里云'
```

<a id="curl"></a>

<a id="curl-h4"></a>

#### curl

<a id="code-block-5"></a>

```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "qwen3.5-omni-plus",
    "input":{
        "messages":[
            {
                "role": "user",
                "content": [
                    {"audio": "https://dashscope.oss-cn-beijing.aliyuncs.com/audios/welcome.mp3"},
                    {"text": "这段音频在说什么?"}
                ]
            }
        ]
    }
}'
```

**响应示例**

<a id="code-block-6"></a>

```json
{
    "output": {
        "choices": [
            {
                "finish_reason": "stop",
                "message": {
                    "role": "assistant",
                    "content": [
                        {
                            "text": "这段音频说的是:'欢迎使用阿里云'"
                        }
                    ]
                }
            }
        ]
    },
    "usage": {
        "audio_tokens": 85,
        "output_tokens": 10,
        "input_tokens": 33
    },
    "request_id": "1341c517-71bf-94f5-862a-18fbddb332e9"
}
```

<a id="核心能力"></a>

<a id="e42b90e7754oe"></a>

<a id="a78bd7546c4v4"></a>

## 核心能力

<a id="语音对话"></a>

<a id="9b8f58f3bfvyl"></a>

### 语音对话

在不提供任何文本指令的情况下，模型可以直接对语音内容做出回应。例如：如果音频中包含内容“这种环境下适合做什么”，模型会回复适合做的事情。

> 目前`qwen-audio-turbo-latest、qwen2-audio-instruct`模型支持语音聊天。

<a id="sec-tabs-2"></a>

<a id="python-2"></a>

<a id="python-2-h4"></a>

#### Python

<a id="code-block-7"></a>

```python
import dashscope
import os

client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    api_key=os.getenv('DASHSCOPE_API_KEY'),
)

messages = [
    {
        "role": "user",
        "content": [
            {"audio": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20240916/kvkadk/%E6%8E%A8%E8%8D%90%E4%B9%A6.wav"}
        ]
    }
]

response = client.multimodal.chat.create(
    model='qwen3.5-omni-plus',
    messages=messages)
print("输出结果为：")
print(response.output_text)
```

**响应示例**

<a id="code-block-8"></a>

```json
输出结果为：
当然可以，文学类的书籍种类繁多，根据你的兴趣和偏好，我可以给你一些建议。你喜欢哪种类型的文学作品呢？比如是 现代文学、古典文学、科幻小说、历史小说、诗歌、散文等等。
```

<a id="java-2"></a>

<a id="java-2-h4"></a>

#### Java

<a id="code-block-9"></a>

```java
import java.util.Arrays;
import java.util.Collections;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;
import com.alibaba.dashscope.utils.JsonUtils;

public class Main {
    public static void simpleMultiModalConversationCall()
            throws ApiException, NoApiKeyException, UploadFileException {
        MultiModalConversation conv = new MultiModalConversation();
        MultiModalMessage userMessage = MultiModalMessage.builder()
                .role(Role.USER.getValue())
                .content(Arrays.asList(Collections.singletonMap("audio","https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20240916/kvkadk/%E6%8E%A8%E8%8D%90%E4%B9%A6.wav")))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                 // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen3.5-omni-plus")
                .message(userMessage)
                .build();
        MultiModalConversationResult result = conv.call(param);
        System.out.println("输出结果为：\n" + result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
    public static void main(String[] args) {
        try {
            simpleMultiModalConversationCall();
        } catch (ApiException | NoApiKeyException | UploadFileException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

**响应示例**

<a id="code-block-10"></a>

```json
输出结果为：
当然可以，文学类的书籍种类繁多，根据你的兴趣和偏好，我可以给你一些建议。你喜欢哪种类型的文学作品呢？比如是 现代文学、古典文学、科幻小说、历史小说、侦探小说、小说、诗歌、散文、戏剧等等。
```

<a id="curl-2"></a>

<a id="curl-2-h4"></a>

#### curl

<a id="code-block-11"></a>

```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "qwen3.5-omni-plus",
    "input":{
        "messages":[
            {
                "role": "system",
                "content": [
                    {"text": "You are a helpful assistant."}
                ]
            },
            {
                "role": "user",
                "content": [
                    {"audio": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20240916/kvkadk/%E6%8E%A8%E8%8D%90%E4%B9%A6.wav"}                ]
            }
        ]
    }
}'
```

**响应示例**

<a id="code-block-12"></a>

```json
{
    "output": {
        "choices": [
            {
                "finish_reason": "stop",
                "message": {
                    "role": "assistant",
                    "content": [
                        {
                            "text": "当然可以，不过需要先了解你的兴趣方向。你更喜欢哪种类型的文学作品呢？比如小说、散文、诗歌等。"
                        }
                    ]
                }
            }
        ]
    },
    "usage": {
        "audio_tokens": 237,
        "output_tokens": 29,
        "input_tokens": 28
    },
    "request_id": "ae407255-2fed-9e5a-90e6-6dab3178e913"
}
```

<a id="传入本地文件-base64-编码或文件路径"></a>

<a id="572995b8e2hmp"></a>

<a id="d3c86b47f8ora"></a>

### 传入本地文件（Base64 编码或文件路径）

千问 Audio 提供两种本地文件上传方式：Base64 编码上传和文件路径直接上传。可根据文件大小、SDK类型选择上传方式，具体建议请参见[如何选择文件上传方式](audio-language-model.md)。

<a id="sec-tabs-3"></a>

<a id="文件路径传入"></a>

<a id="文件路径传入-h4"></a>

#### 文件路径传入

直接向模型传入文件路径。仅 DashScope Python 和 Java SDK 支持，不支持 HTTP 方式。请您参考下表，结合您的编程语言与操作系统指定文件的路径。两种方式均需满足[支持的音频文件](audio-language-model.md#f1a704e20bxby)中的要求。

<a id="accordion-指定文件的路径"></a>

指定文件的路径

<table><thead><tr><th><p><strong>系统</strong></p></th><th><p><strong>SDK</strong></p></th><th><p><strong>传入的文件路径</strong></p></th><th><p><strong>示例</strong></p></th></tr></thead><tbody><tr><td rowspan="2"><p>Linux或macOS系统</p></td><td><p>Python SDK</p></td><td rowspan="2"><p>file://{文件的绝对路径}</p></td><td rowspan="2"><p>file:///home/images/test.mp3</p></td></tr><tr><td><p>Java SDK</p></td></tr><tr><td rowspan="2"><p>Windows系统</p></td><td><p>Python SDK</p></td><td><p>file://{文件的绝对路径}</p></td><td><p>file://D:/images/test.mp3</p></td></tr><tr><td><p>Java SDK</p></td><td><p>file:///{文件的绝对路径}</p></td><td><p>file:///D:/images/test.mp3</p></td></tr></tbody></table>

<a id="base64-编码传入"></a>

<a id="base64-编码传入-h4"></a>

#### Base64 编码传入

Base64 编码，将文件转换为 Base64 编码字符串，再传入模型。

<a id="accordion-传入-base64-编码字符串的步骤"></a>

传入 Base64 编码字符串的步骤

1.  文件编码：将本地音频文件转换为 Base64 编码；
2.  构建[Data URL](https://www.rfc-editor.org/rfc/rfc2397)，格式如下：`data:;base64,{base64_audio}`。`base64_audio`为上一步生成的 Base64 字符串；
3.  调用模型：通过`audio`参数传递`Data URL`并调用模型。

<a id="sec-tabs-4"></a>

<a id="文件路径传入-2"></a>

<a id="文件路径传入-2-h4"></a>

#### 文件路径传入

> 传入文件路径仅支持 DashScope Python 和 Java SDK方式调用，不支持 HTTP 方式。

<a id="sec-tabs-5"></a>

<a id="python-3"></a>

<a id="python-3-h4"></a>

#### Python

<a id="code-block-13"></a>

```python
import os
import dashscope

client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    api_key=os.getenv('DASHSCOPE_API_KEY'),
)

# 将 ABSOLUTE_PATH/welcome.mp3 替换为本地音频的绝对路径，
# 本地文件的完整路径必须以 file:// 为前缀，以保证路径的合法性，例如：file:///home/images/test.mp3
audio_file_path = "file://ABSOLUTE_PATH/welcome.mp3"
messages = [
    {
        "role": "system",
        "content": [{"text": "You are a helpful assistant."}]},
    {
        "role": "user",
        # 在 audio 参数中传入以 file:// 为前缀的文件路径
        "content": [{"audio": audio_file_path}, {"text": "音频里在说什么?"}],
    }
]

response = client.multimodal.chat.create(
    model="qwen3.5-omni-plus",
    messages=messages)

print("输出结果为：")
print(response.output_text)
```

**响应示例**

<a id="code-block-14"></a>

```json
输出结果为：
这段音频说的是:'欢迎使用阿里云'。
```

<a id="java-3"></a>

<a id="java-3-h4"></a>

#### Java

<a id="code-block-15"></a>

```java
import java.util.Arrays;
import java.util.HashMap;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;
import com.alibaba.dashscope.utils.JsonUtils;

public class Main {
    public static void callWithLocalFile()
            throws ApiException, NoApiKeyException, UploadFileException {

        // 请将 ABSOLUTE_PATH/welcome.mp3 替换为本地音频文件的绝对路径
        // 本地文件的完整路径必须以 file:// 为前缀，以保证路径的合法性，例如：file:///home/images/test.mp3
        // 当前测试系统为macOS。如果您使用Windows系统，请用"file:///ABSOLUTE_PATH/welcome.mp3"代替

        String localFilePath = "file://ABSOLUTE_PATH/welcome.mp3";
        MultiModalConversation conv = new MultiModalConversation();
        MultiModalMessage userMessage = MultiModalMessage.builder().role(Role.USER.getValue())
                .content(Arrays.asList(new HashMap<String, Object>(){{put("audio", localFilePath);}},
                        new HashMap<String, Object>(){{put("text", "音频里在说什么?");}}))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen3.5-omni-plus")
                .message(userMessage)
                .build();
        MultiModalConversationResult result = conv.call(param);
        System.out.println("输出结果为：\n" + result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
    public static void main(String[] args) {
        try {
            callWithLocalFile();
        } catch (ApiException | NoApiKeyException | UploadFileException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

**响应示例**

<a id="code-block-16"></a>

```json
输出结果为：
音频中说的是：'欢迎使用阿里云'
```

<a id="base64-编码传入-2"></a>

<a id="base64-编码传入-2-h4"></a>

#### Base64 编码传入

<a id="sec-tabs-6"></a>

<a id="python-4"></a>

<a id="python-4-h4"></a>

#### Python

<a id="code-block-17"></a>

```python
import os
import base64
import dashscope

client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    api_key=os.getenv('DASHSCOPE_API_KEY'),
)

# 编码函数： 将本地文件转换为 Base64 编码的字符串
def encode_audio(audio_file_path):
    with open(audio_file_path, "rb") as audio_file:
        return base64.b64encode(audio_file.read()).decode("utf-8")

# 请将 ABSOLUTE_PATH/welcome.mp3 替换为本地音频的绝对路径
audio_file_path = "ABSOLUTE_PATH/welcome.mp3"
base64_audio = encode_audio(audio_file_path)

messages = [
    {
        "role": "system",
        "content": [{"text": "You are a helpful assistant."}]},
    {
        "role": "user",
        # 以 Base64 编码方式传入本地文件时，必须要以data:为前缀，以保证文件 URL 的合法性。
        # 在 Base64 编码数据（base64_audio）前需要包含"base64"，否则也会报错。
        "content": [{"audio":f"data:;base64,{base64_audio}"},
                    {"text": "音频里在说什么? "}],
    }
]

response = client.multimodal.chat.create(
    model="qwen3.5-omni-plus",
    messages=messages
    )

print(response.output_text)
```

**响应示例**

<a id="code-block-18"></a>

```json
输出结果为：
这段音频说的是:'欢迎使用阿里云'。
```

<a id="java-4"></a>

<a id="java-4-h4"></a>

#### Java

<a id="code-block-19"></a>

```java
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

import java.util.Arrays;
import java.util.Base64;
import java.util.HashMap;

import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationResult;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.alibaba.dashscope.exception.UploadFileException;

public class Main {

    private static String encodeAudioToBase64(String audioPath) throws IOException {
        Path path = Paths.get(audioPath);
        byte[] audioBytes = Files.readAllBytes(path);
        return Base64.getEncoder().encodeToString(audioBytes);
    }

    public static void callWithLocalFile()
            throws ApiException, NoApiKeyException, UploadFileException,IOException{
        // 请将 ABSOLUTE_PATH/welcome.mp3 替换为本地文件的实际路径
        String localFilePath = "ABSOLUTE_PATH/welcome.mp3";
        String base64Audio = encodeAudioToBase64(localFilePath);

        MultiModalConversation conv = new MultiModalConversation();
        MultiModalMessage userMessage = MultiModalMessage.builder().role(Role.USER.getValue())
                 // 以 Base64 编码方式传入本地文件时，必须要以data:为前缀，以保证文件 URL 的合法性。
                 // 在 Base64 编码数据（base64_audio）前需要包含"base64"，否则也会报错。
                .content(Arrays.asList(new HashMap<String, Object>(){{put("audio", "data:;base64," + base64Audio);}},
                        new HashMap<String, Object>(){{put("text", "音频里在说什么?");}}))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                 // 若没有配置环境变量，请用百炼API Key将下行替换为：.apiKey("sk-xxx")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen3.5-omni-plus")
                .message(userMessage)
                .build();
        MultiModalConversationResult result = conv.call(param);
        System.out.println("输出结果为：\n" + result.getOutput().getChoices().get(0).getMessage().getContent().get(0).get("text"));
    }
    public static void main(String[] args) {
        try {
            callWithLocalFile();
        } catch (ApiException | NoApiKeyException | UploadFileException | IOException e) {
            System.out.println(e.getMessage());
        }
        System.exit(0);
    }
}
```

**响应示例**

<a id="code-block-20"></a>

```json
输出结果为：
音频中说的是：'欢迎使用阿里云'
```

<a id="curl-3"></a>

<a id="curl-3-h4"></a>

#### curl

-   将文件转换为 Base64 编码的字符串的方法可参见[示例代码](audio-language-model.md)；
-   为了便于展示，代码中的`"data:;base64,SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4LjI5...."` ，该Base64 编码字符串是截断的。在实际使用中，请务必传入完整的编码字符串。

<a id="code-block-21"></a>

```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "qwen3.5-omni-plus",
    "input":{
        "messages":[
            {
                "role": "system",
                "content": [
                    {"text": "You are a helpful assistant."}
                ]
            },
            {
                "role": "user",
                "content": [
                    {"audio": "data:;base64,SUQzBAAAAAAAI1RTU0UAAAAPAAADTGF2ZjU4LjI5...."},
                    {"text": "这段音频在说什么?"}
                ]
            }
        ]
    }
}'
```

<a id="更多用法"></a>

<a id="5dcd9e6082ou3"></a>

<a id="21490bda9bjvf"></a>

### 更多用法

-   [多轮对话](../../text-generation-model/multi-round-conversation.md)
-   [流式输出](../../text-generation-model/stream.md)

<a id="使用限制"></a>

<a id="b6409a628enjc"></a>

<a id="a061ab81a096u"></a>

## 使用限制

<a id="支持的音频文件"></a>

<a id="060b421a79arz"></a>

<a id="f1a704e20bxby"></a>

### 支持的音频文件

-   **文件大小：**
    -   以公网 URL 和本地路径传入时：音频文件大小不超过10 MB
    -   以 Base64 编码传入时，编码后的字符串大小不超过 10MB。
-   **音频时长：**音频的时长限制为不超过30秒，如果超过30秒，模型仅处理前30秒的内容。
    
-   **文件格式：**支持常见编码的音频格式，例如AMR、WAV（CodecID: GSM\_MS）、WAV（PCM）、3GP、3GPP、AAC、MP3等。
    
-   **支持的语言：**中文、英语、粤语、法语、意大利语、西班牙语、德语和日语。
    

<a id="音频文件输入方式"></a>

<a id="339312ad4bwhb"></a>

<a id="2d801b1b49l5f"></a>

### 音频文件输入方式

-   **公网URL**：提供一个公网可访问的文件地址，支持 HTTP 或 HTTPS 协议。可将本地文件[上传至OSS](https://help.aliyun.com/zh/oss/user-guide/console-quick-start)或[上传文件获取临时URL](../../../../model-api-reference/more-about-models/get-temporary-file-url.md)，获取公网 URL。
-   **Base64编码传入：**将文件转换为 Base64 编码字符串。
-   **本地文件路径传入：**直接传入本地文件的路径。

<a id="应用于生产环境"></a>

<a id="6874b5c5dd99d"></a>

## 应用于生产环境

因千问 Audio 模型仅供免费体验，存在调用额度限制且不提供付费选项，若计划在生产环境中使用音频理解功能，建议迁移至[千问Omni](../../omni-modal/qwen-omni.md) 模型。

-   **迁移优势**
    
    | 对比项 | 千问 Audio | 千问Omni |
    | --- | --- | --- |
    | **商业支持** | 仅**免费体验**，无付费选项 | **支持付费**，可用于生产环境 |
    | **功能** | 音频理解能力 | 包含音频在内的全模态能力 |
    | **地域限制** | 仅支持北京地域 | 支持国际版（新加坡）和中国大陆版（北京）地域 |
    
-   **迁移方法**
    
    千问Omni模型的使用方法与千问 Audio不同，请参见操作指南[非实时（Qwen-Omni）](../../omni-modal/qwen-omni.md)。
    

<a id="api参考"></a>

<a id="3c38b405a6uh4"></a>

<a id="26c5bcc076igv"></a>

## API参考

关于千问Audio 模型的输入输出参数，请参见[文本生成](../../../../model-api-reference/qwen-api-reference.md)。

<a id="错误码"></a>

<a id="efc117f59a2gm"></a>

<a id="017eabed69a93"></a>

## 错误码

如果模型调用失败（Python SDK 会抛出 `DashScopeError` 异常，HTTP 调用返回报错信息），请参见[错误码](../../../../model-api-reference/preparations/error-code.md)进行解决。

<a id="常见问题"></a>

<a id="dcf220e86cdxz"></a>

<a id="ceba6a82dd9h7"></a>

## 常见问题

<a id="accordion-如何选择文件上传方式"></a>

如何选择文件上传方式？

推荐综合考虑SDK 类型、文件大小以及网络稳定性来选择最合适的上传方式。

| 音频文件规格 | DashScope SDK（Python、Java） | DashScope HTTP |
| --- | --- | --- |
| 大于 7MB 小于 10 MB | 传入本地路径 | 仅支持公网 URL，建议使用[阿里云对象存储服务](https://www.aliyun.com/product/oss) |
| 小于 7MB | 传入本地路径 | Base64 编码 |

<a id="accordion-如何压缩音频文件到满足要求的大小"></a>

如何压缩音频文件到满足要求的大小？

-   在线工具：使用 [Compresss](https://www.compresss.com/cn/compress-audio.html) 等在线工具压缩音频文件。
-   代码实现：使用FFmpeg工具，更多用法请参见[FFmpeg官网](https://ffmpeg.org/download.html)。

<a id="code-block-22"></a>

```bash
# 基础转换命令示例
# -i，作用：输入文件路径，常用值示例：input.mp3

# -b:a，作用： 设置音频比特率 ，
  # 一般取值有64kbps(低质量，适合语音、低带宽流媒体)、128k（中等质量，适合日常音频、播客）、192kbps（高质量，适合音乐、广播）
  # 比特率越高，音质越好，文件体积越大

# -ar，作用：设置音频采样率，表示每秒采样的次数，
 # 一般取值为8000Hz、22050Hz、44100 Hz(标准采样率)
 # 采样率越高，文件体积越大

# -ac，作用：设置音频通道数。一般取值有 1（单声道），2（立体声），单声道文件体积更小

# -y，作用：覆盖已存在文件(无需值)# output.mp4，作用：输出文件路径

ffmpeg -i input.mp3 -b:a 128k -ar 44100 -ac 1 output.mp3 -y
```

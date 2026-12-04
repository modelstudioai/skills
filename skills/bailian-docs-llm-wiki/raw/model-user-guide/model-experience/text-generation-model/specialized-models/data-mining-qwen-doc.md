---
source_url: https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc
---

# 数据挖掘（Qwen-Doc-Turbo）

数据挖掘模型专门针对信息抽取、内容审核、分类打标和摘要生成任务进行设计。相比通用对话模型，该模型能够快速且精确地输出规范的结构化数据（如JSON格式），解决通用对话模型返回不规范回复结构或提取信息不够准确的问题。 此外，该模型还支持基于文档内容生成PPT，提供模板模式和创意模式两种方式。

> **说明**
>
> 本文档仅适用于华北2（北京）地域。如需使用模型，需使用华北2（北京）地域的[API Key](https://bailian.console.aliyun.com/model/settings/api-key)。

<a id="使用方式"></a>

<a id="a88486d062d1c"></a>

## 使用方式

Qwen-Doc-Turbo 支持通过以下三种方式从文件中提取信息，具体文件大小与类型限制请参考[限制](data-mining-qwen-doc.md#4798ba361eox3)：

| 特性 | 文件URL (推荐) | 文件ID | 纯文本 |
| --- | --- | --- | --- |
| **文件来源** | 公网 URL | 本地文件 (需先上传) | 字符串传入 |
| **输入长度限制** | 最多10个文件<br>支持大文件 (最大输入253k Token) | 1个文件<br>支持大文件 (最大输入253k Token) | 9,000 Token以内 |
| **SDK 兼容性** | 仅限 `DashScope` | 上传: `OpenAI`<br>调用: `OpenAI` 和 `DashScope` | `OpenAI` 和 `DashScope` |
| **核心优点** | 无需上传至百炼，支持指定文件的解析方式 | 避免重复上传，适合复用 | 无需文件管理 |
| **PPT生成** | 仅创意模式支持（1个文件） | 仅创意模式支持（1个文件） | 创意和模板模式均支持 |

<a id="前提条件"></a>

<a id="2d555a4dd61ev"></a>

## 前提条件

-   已[获取与配置 API Key](../../../../model-api-reference/preparations/get-api-key.md)，并[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。
-   如果通过SDK调用，还需要安装[OpenAI SDK](../../../../model-api-reference/preparations/install-sdk.md)或[DashScope SDK](../../../../model-api-reference/preparations/install-sdk.md)。

<a id="通过文件url传入"></a>

<a id="eeb6290cabqgg"></a>

## 通过文件URL传入

通过文件URL直接提取结构化数据，支持最多10个文件同时处理。此处以传入[示例产品手册A](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251107/jockge/%E7%A4%BA%E4%BE%8B%E4%BA%A7%E5%93%81%E6%89%8B%E5%86%8CA.docx)与[示例产品手册B](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251107/ztwxzr/%E7%A4%BA%E4%BE%8B%E4%BA%A7%E5%93%81%E6%89%8B%E5%86%8CB.docx)文件并通过提示词约束模型以JSON格式返回所提取信息为例。

> 文件URL方式当前仅支持DashScope协议，可以选择使用DashScope Python SDK或者HTTP方式调用（如curl）

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

python

<a id="code-code-group-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的URL，各地域的URL不同。
dashscope.base_http_api_url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1'

response = dashscope.Generation.call(
    api_key=os.getenv('DASHSCOPE_API_KEY'), # 如果您没有配置环境变量，请在此处替换您的API-KEY
    model='qwen-doc-turbo',
    messages=[
    {"role": "system","content": "You are a helpful assistant."},
    {
        "role": "user",
        "content": [
            {
                "type": "text",
                "text": "从这两份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)"
            },
            {
                "type": "doc_url",
                "doc_url": [
                    "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251107/jockge/%E7%A4%BA%E4%BE%8B%E4%BA%A7%E5%93%81%E6%89%8B%E5%86%8CA.docx",
                    "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251107/ztwxzr/%E7%A4%BA%E4%BE%8B%E4%BA%A7%E5%93%81%E6%89%8B%E5%86%8CB.docx"
                ],
                "file_parsing_strategy": "auto"
            }
        ]
    }]
)
try:
    if response.status_code == 200:
        print(response.output.choices[0].message.content)
    else:
        print(f"请求失败，状态码: {response.status_code}")
        print(f"错误代码: {response.code}")
        print(f"错误信息: {response.message}")
        print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
except Exception as e:
    print(f"发生错误: {e}")
    print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
```

<a id="fig-code-group-bash-tab"></a>

bash

<a id="code-code-group-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer $DASHSCOPE_API_KEY' \
--header 'X-DashScope-SSE: enable' \
--data '{
    "model": "qwen-doc-turbo",
    "input": {
        "messages": [
                {
                    "role": "system",
                    "content": "you are a helpful assistant."
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "从这两份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)"
                        },
                        {
                            "type": "doc_url",
                            "doc_url": [
                                "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251107/jockge/%E7%A4%BA%E4%BE%8B%E4%BA%A7%E5%93%81%E6%89%8B%E5%86%8CA.docx",
                                "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251107/ztwxzr/%E7%A4%BA%E4%BE%8B%E4%BA%A7%E5%93%81%E6%89%8B%E5%86%8CB.docx"
                            ],
                            "file_parsing_strategy": "auto"
                        }
                    ]
                }
            ]
    }
}'
```

<a id="accordion-响应示例"></a>

响应示例

模型返回的 `response.output.choices[0].message.content` 字段可能包含 Markdown 代码块标记（如 ```` ```json ```` 和 ```` ``` ```` 包裹）。在使用 `json.loads()` 解析前，需先去除 Markdown 标记。示例处理方式：

<a id="code-block"></a>

````python
content = response.output.choices[0].message.content
# 去除可能的 markdown 代码块标记
if content.startswith("```"):
    lines = content.split("\n")
    content = "\n".join(lines[1:-1])  # 去掉首尾的 ``` 行
data = json.loads(content)
````

<a id="code-block-2"></a>

```json
[
  {
    "model": "PRO-100",
    "name": "智能打印机",
    "price": "8999"
  },
  {
    "model": "PRO-200",
    "name": "智能扫描仪",
    "price": "12999"
  },
  ...
  {
    "model": "SEC-400",
    "name": "智能访客系统",
    "price": "9999"
  },
  {
    "model": "SEC-500",
    "name": "智能停车管理",
    "price": "22999"
  }
]
```

<a id="通过文件id传入"></a>

<a id="2f84224814ytl"></a>

## 通过文件ID传入

<a id="上传文件"></a>

<a id="d0e6237e75mu6"></a>

### 上传文件

在运行以下代码前，请先点击[示例产品手册A](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20251107/jockge/%E7%A4%BA%E4%BE%8B%E4%BA%A7%E5%93%81%E6%89%8B%E5%86%8CA.docx)下载文件，并将其放置在项目代码所在的目录中。通过OpenAI兼容接口上传到阿里云百炼平台的安全存储空间，获取返回的`file-id`。有关文件上传接口的详细参数解释及调用方式，请参考[API文档](../../../../model-api-reference/toolkits-and-frameworks/openai-file-interface.md)页面进行了解。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import os
from pathlib import Path
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),  # 如果您没有配置环境变量，请在此处替换您的API-KEY
    # 以下为华北2（北京）地域的URL，各地域的URL不同。
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",  # 填写DashScope服务base_url
)

file_object = client.files.create(file=Path("示例产品手册A.docx"), purpose="file-extract")
# 打印file-id用于后续模型对话
print(file_object.id)
```

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.models.files.*;

import java.nio.file.Paths;

public class Main {
    public static void main(String[] args) {
        // 创建客户端，使用环境变量中的API密钥
        OpenAIClient client = OpenAIOkHttpClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                // 以下为华北2（北京）地域的URL，各地域的URL不同。
                .baseUrl("https://dashscope.aliyuncs.com/compatible-mode/v1")
                .build();
        // 设置文件路径,请根据实际需求修改路径与文件名
        Path filePath = Paths.get("src/main/java/org/example/示例产品手册A.docx");
        // 创建文件上传参数
        FileCreateParams fileParams = FileCreateParams.builder()
                .file(filePath)
                .purpose(FilePurpose.of("file-extract"))
                .build();

        // 上传文件打印fileid
        FileObject fileObject = client.files().create(fileParams);
        // # 打印file-id用于后续模型对话
        System.out.println(fileObject.id());
    }
}
```

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
curl --location --request POST 'https://dashscope.aliyuncs.com/compatible-mode/v1/files' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --form 'file=@"示例产品手册A.docx"' \
  --form 'purpose="file-extract"'
```

运行以上代码，您可以得到本次上传文件对应的`file-id`。

<a id="通过文件id传入信息并对话"></a>

<a id="1e35988bf3mqe"></a>

### 通过文件ID传入信息并对话

将获取的 `file-id` 嵌入到System Message 中。第一条System Message用于设定角色向模型提问，后续的System Message用于传入 `file-id`，User Message包含针对文件的具体问题。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

python

<a id="code-code-group-3-python"></a>

```python
import os
from openai import OpenAI, BadRequestError

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"), # 如果您没有配置环境变量，请在此处替换您的API-KEY
    # 以下为华北2（北京）地域的URL，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

try:
    completion = client.chat.completions.create(
        model="qwen-doc-turbo",
        messages=[
            {'role': 'system', 'content': 'You are a helpful assistant.'},
            # 请将 '{FILE_ID}'替换为您实际对话场景所使用的 fileid
            {'role': 'system', 'content': 'fileid://{FILE_ID}'},
            {'role': 'user', 'content': '从这份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）) '}
        ],
        # 本代码示例采用流式输出，以清晰和直观地展示模型输出过程。如果您希望查看非流式输出的案例，请参见https://help.aliyun.com/zh/model-studio/text-generation
        stream=True,
        stream_options={"include_usage": True}
    )

    full_content = ""
    for chunk in completion:
        if chunk.choices and chunk.choices[0].delta.content:
            full_content += chunk.choices[0].delta.content
            print(chunk.model_dump())

    print(full_content)

except BadRequestError as e:
    print(f"错误信息：{e}")
    print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
```

<a id="fig-code-group-3-java-tab"></a>

java

<a id="code-code-group-3-java"></a>

```java
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.core.http.StreamResponse;
import com.openai.models.chat.completions.*;

public class Main {
    public static void main(String[] args) {
        // 创建客户端，使用环境变量中的API密钥
        OpenAIClient client = OpenAIOkHttpClient.builder()
                // 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：.apiKey("sk-xxx");
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                // 以下为华北2（北京）地域的URL，各地域的URL不同。
                .baseUrl("https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1")
                .build();

        ChatCompletionCreateParams chatParams = ChatCompletionCreateParams.builder()
                .addSystemMessage("You are a helpful assistant.")
                // 请将 '{FILE_ID}'替换为您实际对话场景所使用的 fileid
                .addSystemMessage("fileid://{FILE_ID}")
                .addUserMessage("从这份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)")
                .model("qwen-doc-turbo")
                .build();

        try (StreamResponse<ChatCompletionChunk> streamResponse = client.chat().completions().createStreaming(chatParams)) {
            streamResponse.stream().forEach(chunk -> {
                String content = chunk.choices().get(0).delta().content().orElse("");
                if (!content.isEmpty()) {
                    System.out.print(content);
                }
            });
        } catch (Exception e) {
            System.err.println("错误信息：" + e.getMessage());
        }
    }
# 以下为华北2（北京）地域的URL，各地域的URL不同。
}
```

<a id="fig-code-group-3-bash-tab"></a>

bash

<a id="code-code-group-3-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header "Content-Type: application/json" \
--data '{
    "model": "qwen-doc-turbo",
    "messages": [
        {"role": "system","content": "You are a helpful assistant."},
        {"role": "system","content": "fileid://{FILE_ID}"},
        {"role": "user","content": "从这份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)"}
    ],
    "stream": true,
    "stream_options": {
        "include_usage": true
    }
}'
```

<a id="accordion-完整示例-上传文件并调用模型"></a>

完整示例：上传文件并调用模型

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

python

<a id="code-code-group-4-python"></a>

```python
import os
import time
from pathlib import Path
from openai import OpenAI, BadRequestError

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),  # 如果您没有配置环境变量，请在此处替换您的API-KEY
    # 以下为华北2（北京）地域的URL，各地域的URL不同。
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

try:
    # 步骤1：上传文件
    file_object = client.files.create(file=Path("示例产品手册A.docx"), purpose="file-extract")
    file_id = file_object.id
    print(f"文件上传成功，file-id: {file_id}")

    # 步骤2：等待文件解析完成（可选，如果文件较大可能需要等待）
    # 如果文件仍在解析中，API会返回错误提示，此时需要重试
    max_retries = 10
    retry_count = 0

    while retry_count < max_retries:
        try:
            # 步骤3：使用file-id调用模型
            completion = client.chat.completions.create(
                model="qwen-doc-turbo",
                messages=[
                    {'role': 'system', 'content': 'You are a helpful assistant.'},
                    {'role': 'system', 'content': f'fileid://{file_id}'},
                    {'role': 'user', 'content': '从这份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)'}
                ],
                stream=True,
                stream_options={"include_usage": True}
            )

            # 步骤4：处理模型输出
            full_content = ""
            for chunk in completion:
                if chunk.choices and chunk.choices[0].delta.content:
                    full_content += chunk.choices[0].delta.content
                    print(chunk.choices[0].delta.content, end='', flush=True)

            print(f"\n\n完整输出：\n{full_content}")
            break

        except BadRequestError as e:
            if "File parsing in progress" in str(e):
                retry_count += 1
                print(f"文件解析中，等待后重试 ({retry_count}/{max_retries})...")
                time.sleep(2)  # 等待2秒后重试
            else:
                raise e

    if retry_count >= max_retries:
        print("文件解析超时，请稍后重试")

except BadRequestError as e:
    print(f"错误信息：{e}")
    print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
except Exception as e:
    print(f"发生错误：{e}")
```

<a id="fig-code-group-4-java-tab"></a>

java

<a id="code-code-group-4-java"></a>

```java
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.core.http.StreamResponse;
import com.openai.models.chat.completions.*;
import com.openai.models.files.*;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.concurrent.TimeUnit;

public class Main {
    public static void main(String[] args) {
        // 创建客户端
        OpenAIClient client = OpenAIOkHttpClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                // 以下为华北2（北京）地域的URL，各地域的URL不同。
                .baseUrl("https://dashscope.aliyuncs.com/compatible-mode/v1")
                .build();

        try {
            // 步骤1：上传文件
            Path filePath = Paths.get("src/main/java/org/example/示例产品手册A.docx");
            FileCreateParams fileParams = FileCreateParams.builder()
                    .file(filePath)
                    .purpose(FilePurpose.of("file-extract"))
                    .build();

            FileObject fileObject = client.files().create(fileParams);
            String fileId = fileObject.id();
            System.out.println("文件上传成功，file-id: " + fileId);

            // 步骤2：等待文件解析并调用模型（最多重试10次）
            int maxRetries = 10;
            int retryCount = 0;
            boolean success = false;

            while (retryCount < maxRetries && !success) {
                try {
                    // 步骤3：使用file-id调用模型
                    ChatCompletionCreateParams chatParams = ChatCompletionCreateParams.builder()
                            .addSystemMessage("You are a helpful assistant.")
                            .addSystemMessage("fileid://" + fileId)
                            .addUserMessage("从这份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)")
                            .model("qwen-doc-turbo")
                            .build();

                    // 步骤4：处理模型输出
                    try (StreamResponse<ChatCompletionChunk> streamResponse =
                            client.chat().completions().createStreaming(chatParams)) {
                        streamResponse.stream().forEach(chunk -> {
                            String content = chunk.choices().get(0).delta().content().orElse("");
                            if (!content.isEmpty()) {
                                System.out.print(content);
                            }
                        });
                        System.out.println();
                        success = true;
                    }

                } catch (Exception e) {
                    if (e.getMessage() != null && e.getMessage().contains("File parsing in progress")) {
                        retryCount++;
                        System.out.println("文件解析中，等待后重试 (" + retryCount + "/" + maxRetries + ")...");
                        TimeUnit.SECONDS.sleep(2);  // 等待2秒后重试
                    } else {
                        throw e;
                    }
                }
            }

            if (!success) {
                System.out.println("文件解析超时，请稍后重试");
            }

        } catch (Exception e) {
            System.err.println("错误信息：" + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

<a id="accordion-响应示例-2"></a>

响应示例

模型返回的内容（Python 示例中流式拼接后的 `full_content` 变量）可能包含 Markdown 代码块标记（如 ```` ```json ```` 和 ```` ``` ```` 包裹）。在使用 `json.loads()` 解析前，需先去除 Markdown 标记。示例处理方式：

<a id="code-block-3"></a>

````python
content = full_content
# 去除可能的 markdown 代码块标记
if content.startswith("```"):
    lines = content.split("\n")
    content = "\n".join(lines[1:-1])  # 去掉首尾的 ``` 行
data = json.loads(content)
````

<a id="code-block-4"></a>

```json
[
  {
    "model": "PRO-100",
    "name": "智能打印机",
    "price": "8999"
  },
  {
    "model": "PRO-200",
    "name": "智能扫描仪",
    "price": "12999"
  },
  ...
  {
    "model": "SEC-400",
    "name": "智能访客系统",
    "price": "9999"
  },
  {
    "model": "SEC-500",
    "name": "智能停车管理",
    "price": "22999"
  }
]
```

<a id="通过纯文本传入"></a>

<a id="5e5ece4be56s3"></a>

## 通过纯文本传入

除了通过 `file-id` 传入文件信息外，您还可以直接使用字符串传入文件内容。在此方法下，为避免模型混淆角色设定与文件内容，请确保在 `messages` 的第一条消息中添加用于角色设定的信息。

> 受限于API调用请求体大小，如果您的文本内容长度超过9,000Token，请通过文件URL或文件ID传入信息对话。

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-python-tab"></a>

python

<a id="code-code-group-5-python"></a>

```python
import os
from openai import OpenAI, BadRequestError

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"), # 如果您没有配置环境变量，请在此处替换您的API-KEY
    # 以下为华北2（北京）地域的URL，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

try:
    completion = client.chat.completions.create(
        model="qwen-doc-turbo",
        messages=[
            {'role': 'system', 'content': 'You are a helpful assistant.'},
            {'role': 'system', 'content': '智能办公产品手册 版本：V2.0 发布日期：2024年1月 目录 1.1 产品概述...'},
            {'role': 'user', 'content': '从这份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)'}
        ],
        # 本代码示例均采用流式输出，以清晰和直观地展示模型输出过程。如果您希望查看非流式输出的案例，请参见https://help.aliyun.com/zh/model-studio/text-generation
        stream=True,
        stream_options={"include_usage": True}
    )

    full_content = ""
    for chunk in completion:
        if chunk.choices and chunk.choices[0].delta.content:
            full_content += chunk.choices[0].delta.content
            print(chunk.model_dump())

    print(full_content)

except BadRequestError as e:
    print(f"错误信息：{e}")
    print("请参考文档：https://help.aliyun.com/zh/model-studio/developer-reference/error-code")
```

<a id="fig-code-group-5-java-tab"></a>

java

<a id="code-code-group-5-java"></a>

```java
import com.openai.client.OpenAIClient;
import com.openai.client.okhttp.OpenAIOkHttpClient;
import com.openai.core.http.StreamResponse;
import com.openai.models.chat.completions.*;

public class Main {
    public static void main(String[] args) {
        // 创建客户端，使用环境变量中的API密钥
        OpenAIClient client = OpenAIOkHttpClient.builder()
                // 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：.apiKey("sk-xxx");
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                // 以下为华北2（北京）地域的URL，各地域的URL不同。
                .baseUrl("https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1")
                .build();

        ChatCompletionCreateParams chatParams = ChatCompletionCreateParams.builder()
                .addSystemMessage("You are a helpful assistant.")
                .addSystemMessage("智能办公产品手册 版本：V2.0 发布日期：2024年1月 目录 1.1 产品概述...")
                .addUserMessage("从这份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)")
                .model("qwen-doc-turbo")
                .build();

        try (StreamResponse<ChatCompletionChunk> streamResponse = client.chat().completions().createStreaming(chatParams)) {
            streamResponse.stream().forEach(chunk -> {
                String content = chunk.choices().get(0).delta().content().orElse("");
                if (!content.isEmpty()) {
                    System.out.print(content);
                }
            });
        } catch (Exception e) {
            System.err.println("错误信息：" + e.getMessage());
        }
    }
# 以下为华北2（北京）地域的URL，各地域的URL不同。
}
```

<a id="fig-code-group-5-bash-tab"></a>

bash

<a id="code-code-group-5-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header "Content-Type: application/json" \
--data '{
    "model": "qwen-doc-turbo",
    "messages": [
        {"role": "system","content": "You are a helpful assistant."},
        {"role": "system","content": "智能办公产品手册 版本：V2.0 发布日期：2024年1月 目录 1.1 产品概述..."},
        {"role": "user","content": "从这份产品手册中，提取所有产品信息，并整理成一个标准的JSON数组。每个对象需要包含：model(产品的型号)、name(产品的名称)、price(价格（去除货币符号和逗号）)"}
    ],
    "stream": true,
    "stream_options": {
        "include_usage": true
    }
}'
```

<a id="accordion-响应示例-3"></a>

响应示例

模型返回的内容（Python 示例中流式拼接后的 `full_content` 变量）可能包含 Markdown 代码块标记（如 ```` ```json ```` 和 ```` ``` ```` 包裹）。在使用 `json.loads()` 解析前，需先去除 Markdown 标记。示例处理方式：

<a id="code-block-5"></a>

````python
content = full_content
# 去除可能的 markdown 代码块标记
if content.startswith("```"):
    lines = content.split("\n")
    content = "\n".join(lines[1:-1])  # 去掉首尾的 ``` 行
data = json.loads(content)
````

<a id="code-block-6"></a>

```json
[
  {
    "model": "PRO-100",
    "name": "智能打印机",
    "price": "8999"
  },
  {
    "model": "PRO-200",
    "name": "智能扫描仪",
    "price": "12999"
  },
  ...
  {
    "model": "SEC-400",
    "name": "智能访客系统",
    "price": "9999"
  },
  {
    "model": "SEC-500",
    "name": "智能停车管理",
    "price": "22999"
  }
]
```

<a id="生成ppt"></a>

<a id="f6a7b8c9d0pp1"></a>

## 生成PPT

Qwen-Doc-Turbo支持基于文档内容生成PPT，提供以下两种模式：

-   **模板模式**（general，默认）：基于预设模板生成PPT，适用于结构化报告、新闻资讯等场景。不传`mode`参数时默认使用该模式。
    
    仅支持通过system message传入文档内容。
    
-   **创意模式**（creative）：无需模板，自动设计排版并生成图版PPT（每页为图片），适用于需要丰富视觉效果的场景。
    
    支持system message、doc\_url和file\_id三种输入方式，每次仅支持传入单个文档。
    

> **说明**
>
> PPT生成功能仅在流式输出时有效，非流式调用会报错 `The parameter skill is only supported in stream mode`。

<a id="sec-tabs"></a>

<a id="模板模式"></a>

<a id="模板模式-h4"></a>

#### 模板模式

可选的PPT模板如下：

-   `news_01`：新闻模板
-   `summary_01`：总结模板
-   `internet_01`：互联网模板
-   `thesis_01`：论文模板

通过`skill`指定`type`为`ppt`和`template_id`。模板模式支持OpenAI兼容和DashScope两种SDK。

<a id="sec-tabs-2"></a>

<a id="openai兼容"></a>

<a id="openai兼容-h4"></a>

#### OpenAI兼容

<a id="fig-code-group-6"></a>

<a id="fig-code-group-6-python-tab"></a>

python

<a id="code-code-group-6-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-doc-turbo",
    messages=[
        {"role": "system", "content": "you are a helpful assistant."},
        {"role": "system", "content": "您的文档内容"},
        {"role": "user", "content": "生成一个10到20页的ppt"}
    ],
    extra_body={"skill": [{"type": "ppt", "mode": "general", "template_id": "news_01"}]},
    stream=True,
    stream_options={"include_usage": True}
)

for chunk in completion:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end='', flush=True)
```

<a id="fig-code-group-6-bash-tab"></a>

bash

<a id="code-code-group-6-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header "Content-Type: application/json" \
--data '{
    "model": "qwen-doc-turbo",
    "messages": [
        {
            "role": "system",
            "content": "you are a helpful assistant."
        },
        {
            "role": "system",
            "content": "您的文档内容"
        },
        {
            "role": "user",
            "content": "生成一个10到20页的ppt"
        }
    ],
    "skill": [
        {
            "type": "ppt",
            "mode": "general",
            "template_id": "news_01"
        }
    ],
    "stream": true,
    "stream_options": {
        "include_usage": true
    }
}'
```

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

<a id="fig-code-group-7"></a>

<a id="fig-code-group-7-python-tab"></a>

python

<a id="code-code-group-7-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将WorkspaceId替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

stream = client.chat.completions.create(
    model='qwen-doc-turbo',
    messages=[
        {"role": "system", "content": "you are a helpful assistant."},
        {"role": "system", "content": "您的文档内容"},
        {"role": "user", "content": "生成一个10到20页的ppt"}
    ],
    parameters={"skill": [{"type": "ppt", "mode": "general", "template_id": "news_01"}]},
    stream=True,
)
for chunk in stream:
    content = chunk.choices[0].delta.content
    if content:
        print(content, end='', flush=True)
```

<a id="fig-code-group-7-bash-tab"></a>

bash

<a id="code-code-group-7-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer $DASHSCOPE_API_KEY' \
--header 'X-DashScope-SSE: enable' \
--data '{
    "model": "qwen-doc-turbo",
    "input": {
        "messages": [
            {
                "role": "system",
                "content": "you are a helpful assistant."
            },
            {
                "role": "system",
                "content": "您的文档内容"
            },
            {
                "role": "user",
                "content": "生成一个10到20页的ppt"
            }
        ]
    },
    "parameters": {
        "skill": [
            {
                "type": "ppt",
                "mode": "general",
                "template_id": "news_01"
            }
        ]
    }
}'
```

<a id="42b8ac2dadvb2"></a>

#### 输出说明

流式输出，分为以下三个阶段：

-   **大纲生成**：模型根据文档内容生成PPT大纲，输出在`reasoning_content`字段中。
-   **页面HTML生成**：模型逐页生成HTML格式的页面，每页为一个完整的HTML文档，输出在`reasoning_content`字段。
-   **最终PPT文件**：生成完成后，PPT文件的下载链接输出在`content`字段中。

<a id="创意模式"></a>

<a id="创意模式-h4"></a>

#### 创意模式

设置`mode`为`creative`。创意模式支持doc\_url、file\_id和纯文本三种输入方式，其中doc\_url仅支持DashScope SDK，file\_id和纯文本支持OpenAI兼容和DashScope两种SDK。

<a id="sec-tabs-3"></a>

<a id="doc-url"></a>

<a id="doc-url-h4"></a>

#### doc\_url

> doc\_url方式仅支持DashScope SDK。

<a id="fig-code-group-8"></a>

<a id="fig-code-group-8-python-tab"></a>

python

<a id="code-code-group-8-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的URL，各地域的URL不同。
dashscope.base_http_api_url = 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1'

response = dashscope.Generation.call(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    model='qwen-doc-turbo',
    messages=[
        {"role": "system", "content": "you are a helpful assistant."},
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "生成一个ppt"},
                {"type": "doc_url", "doc_url": ["https://example.com/your-document.docx"]}
            ]
        }
    ],
    skill=[{"type": "ppt", "mode": "creative"}],
    stream=True
)
for chunk in response:
    if chunk.output is not None and chunk.output.choices:
        content = chunk.output.choices[0].message.content
        if content:
            print(content, end='', flush=True)
```

<a id="fig-code-group-8-bash-tab"></a>

bash

<a id="code-code-group-8-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer $DASHSCOPE_API_KEY' \
--header 'X-DashScope-SSE: enable' \
--data '{
    "model": "qwen-doc-turbo",
    "input": {
        "messages": [
            {
                "role": "system",
                "content": "you are a helpful assistant."
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "生成一个ppt"
                    },
                    {
                        "type": "doc_url",
                        "doc_url": ["https://example.com/your-document.docx"]
                    }
                ]
            }
        ]
    },
    "parameters": {
        "skill": [
            {
                "type": "ppt",
                "mode": "creative"
            }
        ]
    }
}'
```

<a id="file-id"></a>

<a id="file-id-h4"></a>

#### file\_id

<a id="sec-tabs-4"></a>

<a id="openai兼容-2"></a>

<a id="openai兼容-2-h4"></a>

#### OpenAI兼容

<a id="fig-code-group-9"></a>

<a id="fig-code-group-9-python-tab"></a>

python

<a id="code-code-group-9-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-doc-turbo",
    messages=[
        {"role": "system", "content": "you are a helpful assistant."},
        {"role": "system", "content": "fileid://{FILE_ID}"},
        {"role": "user", "content": "生成一个ppt"}
    ],
    extra_body={"skill": [{"type": "ppt", "mode": "creative"}]},
    stream=True,
    stream_options={"include_usage": True}
)

for chunk in completion:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end='', flush=True)
```

<a id="fig-code-group-9-bash-tab"></a>

bash

<a id="code-code-group-9-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header "Content-Type: application/json" \
--data '{
    "model": "qwen-doc-turbo",
    "messages": [
        {
            "role": "system",
            "content": "you are a helpful assistant."
        },
        {
            "role": "system",
            "content": "fileid://{FILE_ID}"
        },
        {
            "role": "user",
            "content": "生成一个ppt"
        }
    ],
    "skill": [
        {
            "type": "ppt",
            "mode": "creative"
        }
    ],
    "stream": true,
    "stream_options": {
        "include_usage": true
    }
}'
```

<a id="dashscope-2"></a>

<a id="dashscope-2-h4"></a>

#### DashScope

<a id="fig-code-group-10"></a>

<a id="fig-code-group-10-python-tab"></a>

python

<a id="code-code-group-10-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将WorkspaceId替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

stream = client.chat.completions.create(
    model='qwen-doc-turbo',
    messages=[
        {"role": "system", "content": "you are a helpful assistant."},
        {"role": "system", "content": "fileid://{FILE_ID}"},
        {"role": "user", "content": "生成一个ppt"}
    ],
    parameters={"skill": [{"type": "ppt", "mode": "creative"}]},
    stream=True,
)
for chunk in stream:
    content = chunk.choices[0].delta.content
    if content:
        print(content, end='', flush=True)
```

<a id="fig-code-group-10-bash-tab"></a>

bash

<a id="code-code-group-10-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer $DASHSCOPE_API_KEY' \
--header 'X-DashScope-SSE: enable' \
--data '{
    "model": "qwen-doc-turbo",
    "input": {
        "messages": [
            {
                "role": "system",
                "content": "you are a helpful assistant."
            },
            {
                "role": "system",
                "content": "fileid://{FILE_ID}"
            },
            {
                "role": "user",
                "content": "生成一个ppt"
            }
        ]
    },
    "parameters": {
        "skill": [
            {
                "type": "ppt",
                "mode": "creative"
            }
        ]
    }
}'
```

<a id="纯文本"></a>

<a id="纯文本-h4"></a>

#### 纯文本

<a id="sec-tabs-5"></a>

<a id="openai兼容-3"></a>

<a id="openai兼容-3-h4"></a>

#### OpenAI兼容

<a id="fig-code-group-11"></a>

<a id="fig-code-group-11-python-tab"></a>

python

<a id="code-code-group-11-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-doc-turbo",
    messages=[
        {"role": "system", "content": "you are a helpful assistant."},
        {"role": "system", "content": "您的文档内容"},
        {"role": "user", "content": "生成一个ppt"}
    ],
    extra_body={"skill": [{"type": "ppt", "mode": "creative"}]},
    stream=True,
    stream_options={"include_usage": True}
)

for chunk in completion:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end='', flush=True)
```

<a id="fig-code-group-11-bash-tab"></a>

bash

<a id="code-code-group-11-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header "Content-Type: application/json" \
--data '{
    "model": "qwen-doc-turbo",
    "messages": [
        {
            "role": "system",
            "content": "you are a helpful assistant."
        },
        {
            "role": "system",
            "content": "您的文档内容"
        },
        {
            "role": "user",
            "content": "生成一个ppt"
        }
    ],
    "skill": [
        {
            "type": "ppt",
            "mode": "creative"
        }
    ],
    "stream": true,
    "stream_options": {
        "include_usage": true
    }
}'
```

<a id="dashscope-3"></a>

<a id="dashscope-3-h4"></a>

#### DashScope

<a id="fig-code-group-12"></a>

<a id="fig-code-group-12-python-tab"></a>

python

<a id="code-code-group-12-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将WorkspaceId替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

stream = client.chat.completions.create(
    model='qwen-doc-turbo',
    messages=[
        {"role": "system", "content": "you are a helpful assistant."},
        {"role": "system", "content": "您的文档内容"},
        {"role": "user", "content": "生成一个ppt"}
    ],
    parameters={"skill": [{"type": "ppt", "mode": "creative"}]},
    stream=True,
)
for chunk in stream:
    content = chunk.choices[0].delta.content
    if content:
        print(content, end='', flush=True)
```

<a id="fig-code-group-12-bash-tab"></a>

bash

<a id="code-code-group-12-bash"></a>

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer $DASHSCOPE_API_KEY' \
--header 'X-DashScope-SSE: enable' \
--data '{
    "model": "qwen-doc-turbo",
    "input": {
        "messages": [
            {
                "role": "system",
                "content": "you are a helpful assistant."
            },
            {
                "role": "system",
                "content": "您的文档内容"
            },
            {
                "role": "user",
                "content": "生成一个ppt"
            }
        ]
    },
    "parameters": {
        "skill": [
            {
                "type": "ppt",
                "mode": "creative"
            }
        ]
    }
}'
```

<a id="a6b7c8d9e0pqk"></a>

#### 输出说明

流式输出，分为以下三个阶段：

-   **大纲生成**：模型根据文档内容生成PPT大纲，输出在`reasoning_content`字段中。
-   **页面图片生成**：模型逐页生成PPT图片，每页图片的URL输出在`reasoning_content`字段中，格式为`<page-N>图片URL</page-N>`。
-   **最终PPT文件**：生成完成后，PPT文件的下载链接输出在`content`字段中。

<a id="模型定价"></a>

<a id="08aa06c026u55"></a>

## 模型定价

<table><thead><tr><th rowspan="2"><p><strong>模型名称</strong></p></th><th><p><strong>上下文长度</strong></p></th><th><p><strong>最大输入</strong></p></th><th><p><strong>最大输出</strong></p></th><th><p><strong>输入成本</strong></p></th><th><p><strong>输出成本</strong></p></th><th rowspan="2"><p><strong>免费额度</strong></p></th></tr><tr><th colspan="3"><p><strong>（Token数）</strong></p></th><th colspan="2"><p><strong>（每千Token）</strong></p></th></tr></thead><tbody><tr><td><p>qwen-doc-turbo</p></td><td><p>262,144</p></td><td><p>253,952</p></td><td><p>32,768</p></td><td><p>0.0006元</p></td><td><p>0.001元</p></td><td><p>无免费额度</p></td></tr></tbody></table>

<a id="ppt生成计量方式"></a>

<a id="c0d1e2f3a4pqy"></a>

### PPT生成计量方式

PPT生成功能的Token计量方式如下：

-   **input\_tokens**：用户输入Token数 + 大纲生成的输入Token数。
-   **output\_tokens**：大纲生成的输出Token数。
-   **total\_tokens**：input\_tokens + output\_tokens。

<a id="常见问题"></a>

<a id="43e63b66b2i5s"></a>

## 常见问题

1.  通过OpenAI文件兼容接口上传文件后，文件将被保存在何处？
    
    所有通过OpenAI文件兼容接口上传的文件均将被保存在当前阿里云账号下的阿里云百炼存储空间且不会产生任何费用，关于所上传文件的信息查询与管理请参考[OpenAI文件接口](../../../../model-api-reference/toolkits-and-frameworks/openai-file-interface.md)。
    
2.  文件ID是否可以用于其他模型对话或功能调用？
    
    文件ID目前仅能用于Qwen-Long、Qwen-Doc-Turbo模型对话以及[Batch接口批量调用](../../../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)。
    
3.  通过文件URL方式上传时，文件解析策略（file\_parsing\_strategy）参数有什么不同？
    
    当解析策略设置为 "auto" 时，系统会根据文件内容自动进行解析；当解析策略设置为 "text\_only" 时，系统将仅解析文字类内容；当解析策略设置为“text\_and\_images”时，系统将会解析所有图片与文本类内容，解析所需时间也会相应增加。
    
4.  如何确定文件已经解析完成？
    
    获取 file-id 后，您可以直接尝试使用该ID与模型进行对话。如果文件仍在解析中，API会返回相应的错误提示`File parsing in progress, please try again later.`，此时请稍后重试。如果模型调用成功并返回了回复，则表示文件已解析完成，可以正常使用。
    
5.  文件上传后的解析过程是否会产生任何额外费用？
    
    文档解析并不会产生任何额外费用。
    
6.  生成PPT是否会产生额外费用？
    
    PPT生成不会产生额外费用。费用按Token用量计算：输入Token数为您传入的文档内容Token数与模型生成大纲消耗的输入Token数之和，输出Token数为模型生成大纲的输出Token数，图片渲染和PPT文件生成不计费。
    

<a id="api参考"></a>

<a id="7e9866a3cd2d7"></a>

## API参考

关于Qwen-Doc-Turbo的输入与输出参数，请参考[OpenAI 兼容API详情](../../../../model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)或[DashScope API详情](../../../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md)

<a id="错误码"></a>

<a id="3e8eb683f5chk"></a>

## 错误码

如果模型调用失败并返回报错信息，请参见[错误码](../../../../model-api-reference/preparations/error-code.md)进行解决。

<a id="限制"></a>

<a id="4798ba361eox3"></a>

## 限制

-   **SDK 依赖：**
    -   **文件URL (doc\_url)**: 文件URL方式当前仅支持DashScope协议，可以选择使用`DashScope Python SDK`或者HTTP方式调用（如curl）
    -   **上传文件 (file-id)**: 文件上传与管理操作 **必须** 使用 `OpenAI` 兼容 SDK。
-   **文件上传与引用：**
    -   **文件URL (**`doc_url`**)**: 单次请求最多支持 10 个文件URL，且传入的URL需确保公网可访问。
        
    -   **上传文件 (**`file-id`**)**: 单个文件不超过 150MB。单个阿里云账号最多可上传 1 万个文件，总大小不超过 100GB，当前暂无有效期限制。单次请求最多引用 1 个文件。
        
        > 使用文件ID传入时，当文件数量或总大小达到任一上限时，新的文件上传请求将会失败。请参考[OpenAI兼容-File](../../../../model-api-reference/toolkits-and-frameworks/openai-file-interface.md)，及时删除不再需要的文件以释放配额，然后才能继续上传。
        
    -   **支持格式**：TXT, DOC, DOCX, PDF, XLS, XLSX, MD, PPT, PPTX, JPG, JPEG, PNG, GIF, BMP。
        
-   **API 输入：**
    -   通过`doc_url`或 `file-id` 引入信息时，上下文长度上限为 262,144 Token。
    -   直接在 `user` 或 `system` 消息中输入纯文本时，单条消息内容限制在 9,000 Token 以内。
-   **API 输出：**
    -   最大输出长度为 32,768 Token。
-   **文件共享：**
    -   `file-id` 仅在生成它的阿里云主账号内有效，不支持跨账号或通过 RAM 用户 API Key 调用。
-   **限流**：关于模型的限流条件，请参见[限流](../../../get-started-with-models/rate-limit.md)。

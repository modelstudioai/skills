---
source_url: https://help.aliyun.com/zh/model-studio/context-cache
---

# 上下文缓存（Context Cache）

调用大模型时，不同推理请求可能出现输入内容的重叠（例如多轮对话或对同一本书的多次提问）。上下文缓存（Context Cache）技术可以缓存这些请求的公共前缀，减少推理时的重复计算。这能提升响应速度，并在不影响回复效果的前提下降低您的使用成本。

`qwen4-max`: [Prompt Cache](explicit-cache-qwen4.md).

为满足不同场景的需求，上下文缓存提供两种工作模式，可以根据对便捷性、确定性及成本的需求进行选择：

-   [显式缓存](context-cache.md#825f201c5fy6o)：需要**主动开启**的缓存模式。需要主动为指定内容创建缓存，以在有效期（默认 5 分钟）内实现确定性命中。除了输入 Token 计费，用于创建缓存的 Token 通常按输入 Token 标准单价的 125% 计费，后续命中通常仅需支付 10% 的费用，具体价格见[如何计费](context-cache.md#904e3da8aatwp)。 `qwen4-max` 的显式缓存用法请参见 [显式缓存](explicit-cache-qwen4.md)。
-   [隐式缓存](context-cache.md#2317ea09cfxok)：此为自动模式，无需额外配置，且无法关闭，适合追求便捷的通用场景。系统会**自动识别**请求内容的**公共前缀**并进行缓存，但缓存**命中率不确定**。对命中缓存的部分，通常按输入 Token 标准单价的 20% 计费，具体价格见[如何计费](context-cache.md#7768a4362ailr)。

| 项目 | 显式缓存 | 隐式缓存 |
| --- | --- | --- |
| 是否影响回复效果 | 不影响 | 不影响 |
| 用于创建缓存Token计费 | 通常为输入 Token 单价的125% | 输入 Token 单价的100% |
| 命中缓存的输入 Token 计费 | 通常为输入 Token 单价的10%（[详见计费说明](context-cache.md#904e3da8aatwp)） | 通常为输入 Token 单价的20%（[详见计费说明](context-cache.md#7768a4362ailr)） |
| 缓存最少 Token 数 | 1024 | 1024 |
| 缓存有效期 | 默认 5 分钟（命中后重置）；kimi-k3.1-pro、kimi-k3 可选 1 小时 | 不确定，系统会定期清理长期未使用的缓存数据 |

两者的最小 Token 数虽然相同，但含义不同：显式缓存由用户主动创建和管理；隐式缓存由系统自动创建和管理，达到 1,024 Token 仅代表具备命中条件，不保证实际命中。

> **说明**
>
> 显式缓存、隐式缓存两者互斥，单个请求只能应用其中一种模式。

> **说明**
>
> 预置吞吐（PTU）部署同样支持上下文缓存。命中缓存时，PTU 额度消耗按缓存折扣系数折算。详见[预置吞吐长输入与缓存](context-cache.md)。

> **说明**
>
> 下方示例使用 Chat Completions、DashScope 和 Anthropic 兼容接口。Responses API 另有 [Session 缓存](../../../model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md#example-session-cache-title)配置。

<a id="显式缓存"></a>

<a id="825f201c5fy6o"></a>

## 显式缓存

与隐式缓存相比，显式缓存需要显式创建并承担相应开销，但能实现更高的缓存命中率和更低的访问延迟。

<a id="使用方式"></a>

<a id="d041c165d4wi3"></a>

### 使用方式

在 messages 中加入`"cache_control": {"type": "ephemeral"}`标记，系统将以每个`cache_control`标记位置为终点，向前回溯最多 20 个 `content` 块，尝试命中缓存。

> 单次请求最多支持加入4 个缓存标记。

-   **未命中缓存**
    
    系统将从messages数组开头到 `cache_control`标记之间的内容创建为新的缓存块，有效期为 5 分钟。
    
    > 缓存创建发生在模型响应之后，建议在创建请求完成后再尝试命中该缓存。
    
    > 缓存块的内容最少为 1024 Token。
    
-   **命中缓存**
    
    选取最长的匹配前缀作为命中的缓存块，并将该缓存块的有效期重置为5分钟。
    

以下示例说明其使用方式：

1.  **发起第一个请求**：发送包含超 1024 Token 文本 A 的系统消息，并加入缓存标记：

<a id="code-block"></a>

```json
[{"role": "system", "content": [{"type": "text", "text": A, "cache_control": {"type": "ephemeral"}}]}]
```

系统将创建首个缓存块，记为 A 缓存块。 2. **发起第二个请求：**发送以下结构的请求：

<a id="code-block-2"></a>

```json
[
    {"role": "system", "content": A},
    <其他 message>
    {"role": "user","content": [{"type": "text", "text": B, "cache_control": {"type": "ephemeral"}}]}
]
```

-   若“其他message”不超过 20 条，则命中 A 缓存块，并将其有效期重置为 5 分钟；同时，系统会基于 A、其他message和 B 创建一个新的缓存块。
-   若“其他message”超过 20 条，则无法命中 A 缓存块，系统仍会基于完整上下文（A + 其他message + B）创建新缓存块。

<a id="支持的模型"></a>

<a id="29f4500309mmr"></a>

### 支持的模型

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08

千问开源：qwen4-35b-a3b、qwen3.8-2.4t-a95b、qwen3.8-27b

千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen3.6-plus、qwen3.5-plus、qwen3.5-plus-2026-04-20、qwen-plus

千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen3.6-flash、qwen3.5-flash、qwen-flash

千问 Coder：qwen3-coder-flash

千问 VL：qwen3-vl-plus

千问 Character：qwen-plus-character

千问 Doc：qwen-doc-turbo

Kimi：kimi-k3.1-pro、kimi-k3、kimi-k2.6、kimi-k2.5、kimi-k2.7-code

GLM：glm-5.1

<a id="美国-弗吉尼亚"></a>

<a id="美国-弗吉尼亚-h4"></a>

#### 美国（弗吉尼亚）

不同服务部署范围支持的模型不同。

-   **美国部署范围：**
    -   千问 Max: qwen4-max、qwen3.8-max、qwen3.7-max
    -   千问 Plus: qwen3.7-plus
    -   千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.6-flash
    -   Kimi：kimi-k3
-   **全球服务部署范围：**
    
    千问开源：qwen4-35b-a3b
    
    千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08
    
    千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen3.6-plus、qwen3.5-plus、qwen-plus
    
    千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen3.6-flash、qwen3.5-flash、qwen-flash
    
    千问 Coder：qwen3-coder-flash
    
    千问 VL：qwen3-vl-plus
    
    Kimi：kimi-k3.1-pro、kimi-k3、kimi-k2.5、kimi-k2.7-code
    
    GLM：glm-5.1
    

<a id="新加坡"></a>

<a id="新加坡-h4"></a>

#### 新加坡

> 以下模型均为国际部署范围。

千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08

千问开源：qwen4-35b-a3b、qwen3.8-2.4t-a95b、qwen3.8-27b

千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen3.6-plus、qwen3.5-plus、qwen3.5-plus-2026-04-20、qwen-plus

千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen3.6-flash、qwen3.5-flash、qwen-flash

千问 Coder：qwen3-coder-flash

千问 VL：qwen3-vl-plus

Kimi：kimi-k3.1-pro、kimi-k3

<a id="德国-法兰克福"></a>

<a id="德国-法兰克福-h4"></a>

#### 德国（法兰克福）

不同服务部署范围支持的模型不同。

-   **全球服务部署范围：**
    
    千问开源：qwen4-35b-a3b
    
    千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08
    
    千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen3.6-plus、qwen3.5-plus、qwen-plus
    
    千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen3.6-flash、qwen3.5-flash、qwen-flash
    
    千问 VL：qwen3-vl-plus
    
    千问 Coder：qwen3-coder-flash
    
    Kimi：kimi-k3.1-pro、kimi-k3、kimi-k2.5、kimi-k2.7-code
    
    GLM：glm-5.1
    
-   **欧盟服务部署范围：**
    
    千问 Plus：qwen-plus
    
    千问 Flash：qwen3.8-flash、qwen3.5-flash
    
    千问 VL：qwen3-vl-plus
    

<a id="日本-东京"></a>

<a id="日本-东京-h4"></a>

#### 日本（东京）

不同服务部署范围支持的模型不同。

-   **日本服务部署范围：**
    
    千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26
    
-   **全球服务部署范围：**
    
    千问开源：qwen4-35b-a3b
    
    千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20
    
    千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen3.6-plus
    
    千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen3.6-flash
    
    Kimi：kimi-k3.1-pro、kimi-k3、kimi-k2.5、kimi-k2.7-code
    
    GLM：glm-5.1
    

<a id="中国香港"></a>

<a id="中国香港-h4"></a>

#### 中国香港

不同服务部署范围支持的模型不同。

-   **全球服务部署范围：**
    
    千问开源：qwen4-35b-a3b
    
    千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08
    
    千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen3.6-plus
    
    千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen3.6-flash
    
    Kimi：kimi-k3.1-pro、kimi-k2.7-code
    
-   **中国香港服务部署范围：**
    
    千问 Plus：qwen-plus
    
    千问 Flash：qwen3.8-flash、qwen3.5-flash
    
    千问 VL：qwen3-vl-plus
    

<a id="快速开始"></a>

<a id="7fc35587e9byq"></a>

### 快速开始

以下示例展示了在 OpenAI 兼容、DashScope 和 Anthropic 兼容协议中，缓存块的创建与命中机制。

<a id="sec-tabs-2"></a>

<a id="openai-兼容"></a>

<a id="openai-兼容-h4"></a>

#### OpenAI 兼容

<a id="code-block-3"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    # 若没有配置环境变量，请将下行替换为：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，调用时请将WorkspaceId替换为真实的业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 模拟的代码仓库内容，最小可缓存提示词长度为 1024 Token
long_text_content = "<Your Code Here>" * 400

# 发起请求的函数
def get_completion(user_input):
    messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": long_text_content,
                    # 在此处放置 cache_control 标记，将创建从 messages 数组的开头到当前 content 所在位置的所有内容作为缓存块。
                    "cache_control": {"type": "ephemeral"},
                }
            ],
        },
        # 每次的提问内容不同
        {
            "role": "user",
            "content": user_input,
        },
    ]
    completion = client.chat.completions.create(
        # 选择支持显式缓存的模型
        model="qwen3.8-max",
        messages=messages,
    )
    return completion

# 第一次请求
first_completion = get_completion("这段代码的内容是什么")
print(f"第一次请求创建缓存 Token：{first_completion.usage.prompt_tokens_details.cache_creation_input_tokens}")
print(f"第一次请求命中缓存 Token：{first_completion.usage.prompt_tokens_details['cached_tokens']}")
print("=" * 20)
# 第二次请求，代码内容一致，只修改了提问问题
second_completion = get_completion("这段代码可以怎么优化")
print(f"第二次请求创建缓存 Token：{second_completion.usage.prompt_tokens_details.cache_creation_input_tokens}")
print(f"第二次请求命中缓存 Token：{second_completion.usage.prompt_tokens_details['cached_tokens']}")
```

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

python

<a id="code-code-group-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将{WorkspaceId}替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：api_key = "sk-xxx",
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# 模拟的代码仓库内容，最小可缓存提示词长度为 1024 Token
long_text_content = "<Your Code Here>" * 400

# 发起请求的函数
def get_completion(user_input):
    messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": long_text_content,
                    # 在此处放置 cache_control 标记，将创建从 messages 数组的开头到当前 content 所在位置的所有内容作为缓存块。
                    "cache_control": {"type": "ephemeral"},
                }
            ],
        },
        # 每次的提问内容不同
        {
            "role": "user",
            "content": [{"text": user_input}],
        },
    ]
    response = client.multimodal.chat.create(
        model="qwen3.8-max",
        messages=messages,
    )
    return response

# 第一次请求
first_completion = get_completion("这段代码的内容是什么")
print(f"第一次请求创建缓存 Token：{first_completion.usage.prompt_tokens_details['cache_creation_input_tokens']}")
print(f"第一次请求命中缓存 Token：{first_completion.usage.prompt_tokens_details['cached_tokens']}")
print("=" * 20)
# 第二次请求，代码内容一致，只修改了提问问题
second_completion = get_completion("这段代码可以怎么优化")
print(f"第二次请求创建缓存 Token：{second_completion.usage.prompt_tokens_details['cache_creation_input_tokens']}")
print(f"第二次请求命中缓存 Token：{second_completion.usage.prompt_tokens_details['cached_tokens']}")
```

<a id="fig-code-group-java-tab"></a>

java

<a id="code-code-group-java"></a>

```java
// Java SDK 最低版本为 2.21.6
import com.alibaba.dashscope.aigc.generation.Generation;
import com.alibaba.dashscope.aigc.generation.GenerationParam;
import com.alibaba.dashscope.aigc.generation.GenerationResult;
import com.alibaba.dashscope.common.Message;
import com.alibaba.dashscope.common.MessageContentText;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.exception.ApiException;
import com.alibaba.dashscope.exception.InputRequiredException;
import com.alibaba.dashscope.exception.NoApiKeyException;

import java.util.Arrays;
import java.util.Collections;

public class Main {
    private static final String MODEL = "qwen3.7-max";
    // 模拟代码仓库内容（400次重复确保超过1024 Token）
    private static final String LONG_TEXT_CONTENT = generateLongText(400);
    private static String generateLongText(int repeatCount) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < repeatCount; i++) {
            sb.append("<Your Code Here>");
        }
        return sb.toString();
    }
    private static GenerationResult getCompletion(String userQuestion)
            throws NoApiKeyException, ApiException, InputRequiredException {
        // 以下为华北2（北京）地域的URL，调用时请将WorkspaceId替换为真实的业务空间ID，各地域的URL不同。
        Generation gen = new Generation("http", "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1");

        // 构建带缓存控制的系统消息
        MessageContentText systemContent = MessageContentText.builder()
                .type("text")
                .text(LONG_TEXT_CONTENT)
                .cacheControl(MessageContentText.CacheControl.builder()
                        .type("ephemeral") // 设置缓存类型
                        .build())
                .build();

        Message systemMsg = Message.builder()
                .role(Role.SYSTEM.getValue())
                .contents(Collections.singletonList(systemContent))
                .build();
        Message userMsg = Message.builder()
                .role(Role.USER.getValue())
                .content(userQuestion)
                .build();

        // 构建请求参数
        GenerationParam param = GenerationParam.builder()
                .model(MODEL)
                .messages(Arrays.asList(systemMsg, userMsg))
                .resultFormat(GenerationParam.ResultFormat.MESSAGE)
                .build();
        return gen.call(param);
    }

    private static void printCacheInfo(GenerationResult result, String requestLabel) {
        System.out.printf("%s创建缓存 Token: %d%n", requestLabel, result.getUsage().getPromptTokensDetails().getCacheCreationInputTokens());
        System.out.printf("%s命中缓存 Token: %d%n", requestLabel, result.getUsage().getPromptTokensDetails().getCachedTokens());
    }

    public static void main(String[] args) {
        try {
            // 第一次请求
            GenerationResult firstResult = getCompletion("这段代码的内容是什么");
            printCacheInfo(firstResult, "第一次请求");
            System.out.println(new String(new char[20]).replace('\0', '='));            // 第二次请求
            GenerationResult secondResult = getCompletion("这段代码可以怎么优化");
            printCacheInfo(secondResult, "第二次请求");
        } catch (NoApiKeyException | ApiException | InputRequiredException e) {
            System.err.println("API调用失败: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

<a id="anthropic-兼容"></a>

<a id="anthropic-兼容-h4"></a>

#### Anthropic 兼容

<a id="code-block-4"></a>

```python
import anthropic
import os

api_key = os.getenv("DASHSCOPE_API_KEY")
client = anthropic.Anthropic(
    # 若没有配置环境变量，请将下行替换为：api_key="sk-xxx"
    api_key=api_key,
    # 以下为华北2（北京）地域的URL，调用时请将WorkspaceId替换为真实的业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
    default_headers={"Authorization": f"Bearer {api_key}"},
)

# 模拟的代码仓库内容，最小可缓存提示词长度为 1024 Token
long_text_content = "<Your Code Here>" * 400

# 发起请求的函数
def get_completion(user_input):
    response = client.messages.create(
        # 选择支持显式缓存的模型
        model="qwen3.8-max",
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": long_text_content,
                # 在此处放置 cache_control 标记，将创建 system text内容作为缓存块，也可放置在messages消息中
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            # 每次的提问内容不同
            {"role": "user", "content": user_input},
        ],
    )
    return response

# 第一次请求
first_completion = get_completion("这段代码的内容是什么")
print(f"第一次请求创建缓存 Token：{first_completion.usage.cache_creation_input_tokens}")
print(f"第一次请求命中缓存 Token：{first_completion.usage.cache_read_input_tokens}")
print("=" * 20)
# 第二次请求，代码内容一致，只修改了提问问题
second_completion = get_completion("这段代码可以怎么优化")
print(f"第二次请求创建缓存 Token：{second_completion.usage.cache_creation_input_tokens}")
print(f"第二次请求命中缓存 Token：{second_completion.usage.cache_read_input_tokens}")
```

模拟的代码仓库内容通过添加 `cache_control`标记启用显式缓存。后续针对该代码仓库的提问请求，系统可复用该缓存块，无需重新计算，可获得比创建缓存前更快的响应与更低的成本。

<a id="code-block-5"></a>

```text
第一次请求创建缓存 Token：1605
第一次请求命中缓存 Token：0
====================
第二次请求创建缓存 Token：0
第二次请求命中缓存 Token：1605
```

<a id="使用多个缓存标记实现精细控制"></a>

<a id="2bb8a2e7desl2"></a>

### 使用多个缓存标记实现精细控制

在复杂场景中，提示词通常由多个重用频率不同的部分组成。使用多个缓存标记可实现精细控制。

例如，智能客服的提示词通常包括：

-   **系统人设：**高度稳定，几乎不变。
-   **外部知识：**半稳定，通过知识库检索或工具查询获得，可能在连续对话中保持不变。
-   **对话历史：**动态增长。
-   **当前问题：**每次不同。

如果将整个提示词作为一个整体缓存，任何微小变化（如外部知识改变）都可能导致无法命中缓存。

在请求中最多可设置四个缓存标记，为提示词的不同部分分别创建缓存块，从而提升命中率并实现精细控制。

<a id="设置缓存有效期-ttl"></a>

<a id="explicit-cache-ttl"></a>

### 设置缓存有效期（TTL）

显式缓存默认有效期为 5 分钟，命中后重置。kimi-k3.1-pro、kimi-k3 支持将有效期设置为 5 分钟（`5m`）或 1 小时（`1h`），默认为 `5m`。在 `cache_control` 标记中添加 `ttl` 字段即可设置：

<a id="code-block-6"></a>

```json
{
  "type": "text",
  "text": "<指定的提示词>",
  "cache_control": {"type": "ephemeral", "ttl": "1h"}
}
```

未设置 `ttl` 时默认为 `5m`。缓存在有效期内被命中时，按本次请求的 TTL 续期。kimi-k3.1-pro、kimi-k3 不同 TTL 的计费比例见[如何计费](context-cache.md#904e3da8aatwp)中的例外说明。

<a id="如何计费"></a>

<a id="904e3da8aatwp"></a>

### 如何计费

显式缓存仅影响输入 Token 的计费方式。规则如下：

-   **创建缓存**：新创建的缓存内容按标准输入单价的 125% 计费。若新请求的缓存内容包含已有缓存作为前缀，则仅对新增部分计费（即新缓存 Token 数减去已有缓存 Token 数）。
    
    例如：若已有 1200 Token 的缓存 A，新请求需缓存 1500 Token 的内容 AB，则前 1200 Token 按缓存命中计费（标准单价的 10%），新增的 300 Token 按创建缓存计费（标准单价的 125%）。
    
    > 创建缓存所用的 Token数通过`cache_creation_input_tokens` 参数查看。
    
-   **命中缓存**：按标准输入单价的 10% 计费。
    
    > 命中缓存的 Token数通过 `cached_tokens` 参数查看。
    
-   **其他 Token**：未命中且未创建缓存的 Token 按原价计费。
    
-   **例外**：以下模型的显式缓存单价不适用上述通用比例，具体价格请参见百炼控制台。
    
    -   qwen4-max、qwen4-35b-a3b：显式缓存创建和命中价格不适用上述通用比例。 具体价格请参见百炼控制台。
    -   qwen3.8-max、qwen3.8-max-0902、qwen3.8-2.4t-a95b：创建缓存按标准输入单价的 125% 计费，但命中缓存的价格不是标准输入单价的 10%。
    -   qwen3.8-flash：**创建缓存的价格不是标准输入单价的 125%**，命中缓存的价格也不是标准输入单价的 10%，且不同地域的比例不同。
    -   kimi-k3.1-pro、kimi-k3：缓存有效期可选 5min 或 1h。命中缓存按标准输入单价的 10% 计费；创建缓存 5min 按标准输入单价的 100% 计费，1h 按 200% 计费。

<a id="可缓存内容"></a>

<a id="6b2bbf688a3dl"></a>

### 可缓存内容

仅 `messages` 数组中的以下消息类型支持添加缓存标记：

-   系统消息（System Message）
    
    > **说明**
    >
    > 若请求包含 `tools` 参数（Function Calling 场景），工具定义会作为系统消息的一部分参与缓存计算。工具定义不支持独立缓存，在工具定义中添加缓存标记会被忽略，缓存标记只能添加在 messages 的 content 中。
    
-   用户消息（User Message）
    
    > 使用`qwen3-vl-plus`模型创建缓存时，`cache_control`标记可放置在多模态内容或文本之后，其位置不影响缓存整个用户消息的效果。
    
-   助手消息（Assistant Message）
    
-   工具消息（Tool Message，即工具执行后的结果）
    

以系统消息为例，需将 `content` 字段改为数组形式，并添加 `cache_control` 字段：

<a id="code-block-7"></a>

```json
{
  "role": "system",
  "content": [
    {
      "type": "text",
      "text": "<指定的提示词>",
      "cache_control": {
        "type": "ephemeral"
      }
    }
  ]
}
```

此结构同样适用于 `messages` 数组中的其他消息类型。

<a id="缓存限制"></a>

<a id="3ac7cbab7fzz0"></a>

### 缓存限制

-   最小可缓存提示词长度为 **1024**Token。
    
-   缓存采用从后向前的前缀匹配策略，系统会自动检查最近的 20 个 content 块。若待匹配内容与带有 `cache_control` 标记的消息之间间隔超过 20 个 content 块，则无法命中缓存。
    
-   仅支持将 `type` 设置为 `ephemeral`。缓存默认有效期为 5 分钟；kimi-k3.1-pro、kimi-k3 可通过 `ttl` 字段设置为 5 分钟（`5m`）或 1 小时（`1h`），详见[设置缓存有效期（TTL）](context-cache.md#explicit-cache-ttl)。
    
-   单次请求最多可添加 4 个缓存标记。
    
    > 若缓存标记个数大于4，则最后四个缓存标记生效。
    

<a id="提高-function-calling-缓存命中率"></a>

<a id="a7c4e9f21bn6q"></a>

### 提高 Function Calling 缓存命中率

由于工具定义会被序列化为 JSON 字符串参与缓存计算，请确保每次请求的工具定义完全一致，以避免缓存失效。具体需注意：

-   **工具列表顺序一致**：tools 数组中各工具的排列顺序需保持一致；
-   **字段顺序一致**：同一个 tool 的 JSON 字段顺序需保持一致；
-   **字段结构一致**：不要遗漏或新增字段，即使该字段为空或可选。

<a id="并行工具调用场景下的消息结构优化"></a>

<a id="h3-parallel-tool-opt"></a>

### 并行工具调用场景下的消息结构优化

在并行工具调用场景下，模型会一次返回多个 `tool_calls`，需逐一执行这些工具并将结果回传。如果将每个工具结果作为独立的 `tool` 消息传入，多条连续同角色消息会在消息数组中各自占据一个 `content` 块位置。当待匹配内容（如系统消息上的缓存标记）与最后一条 `tool` 消息之间的 `content` 块数量超过 20，缓存将无法命中。

**优化方案**：在发送请求前，将连续同角色的 `tool` 消息预先合并为一条消息 + 多个 `content` 块，减少消息数组中的块层级，降低超出 20 块回溯窗口的风险。

**合并前（分开传，不推荐）**

每个工具结果单独一条 `tool` 消息，多条消息分别占据独立的 `content` 块位置：

<a id="code-block-8"></a>

```python
# 并行工具调用后，逐条回传结果（不推荐）
# 若工具数量较多，连续tool消息可能使缓存标记超出20块回溯范围
messages.extend([
    {
        "role": "tool",
        "tool_call_id": "call_abc123",
        "content": "北京当前气温：25°C，晴"
    },
    {
        "role": "tool",
        "tool_call_id": "call_def456",
        "content": "当前时间：2024-01-15 14:30:00"
    },
    {
        "role": "tool",
        "tool_call_id": "call_ghi789",
        "content": "1 USD = 7.24 CNY"
    }
])
```

**合并后（合并传，推荐）**

将所有工具结果合并为一条消息 + 多个 `content` 块，并在最后一个 `content` 块添加 `cache_control` 标记：

<a id="code-block-9"></a>

```python
# 并行工具调用后，合并回传结果（推荐）
# 将所有tool结果收集为单条消息的content块，减少消息总量
tool_results = []
for tool_call in response.choices[0].message.tool_calls:
    # 执行各工具，获取返回结果
    result = execute_tool(tool_call.function.name, tool_call.function.arguments)
    tool_results.append({
        "type": "text",
        "text": result,
        "tool_call_id": tool_call.id
    })

# 在最后一个content块添加cache_control标记（稳定位置）
if tool_results:
    tool_results[-1]["cache_control"] = {"type": "ephemeral"}

# 合并为单条消息追加到消息数组
messages.append({
    "role": "tool",
    "content": tool_results
})
```

在消息数组的其他稳定位置（如系统消息末尾）可设置额外的 `cache_control` 标记，单次请求最多支持 4 个标记，合理分布可进一步提升缓存命中率。

<a id="使用示例"></a>

<a id="e6a07a16d4o9z"></a>

### 使用示例

<a id="accordion-针对长文本的不同提问"></a>

针对长文本的不同提问

<a id="code-block-10"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）base_url，新加坡地域的base_url为https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 模拟的代码仓库内容
long_text_content = "<Your Code Here>" * 400

# 发起请求的函数
def get_completion(user_input):
    messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": long_text_content,
                    # 在此处放置 cache_control 标记，将创建从messages数组开始，到本content结束位置（即模拟的代码仓库内容）的缓存。
                    "cache_control": {"type": "ephemeral"},
                }
            ],
        },
        {
            "role": "user",
            "content": user_input,
        },
    ]
    completion = client.chat.completions.create(
        # 选择支持显式缓存的模型
        model="qwen3.8-max",
        messages=messages,
    )
    return completion

# 第一次请求
first_completion = get_completion("这段代码的内容是什么")
created_cache_tokens = first_completion.usage.prompt_tokens_details.cache_creation_input_tokens
print(f"第一次请求创建缓存 Token：{created_cache_tokens}")
hit_cached_tokens = first_completion.usage.prompt_tokens_details['cached_tokens']
print(f"第一次请求命中缓存 Token：{hit_cached_tokens}")
print(f"第一次请求未命中也未创建缓存的 Token：{first_completion.usage.prompt_tokens-created_cache_tokens-hit_cached_tokens}")
print("=" * 20)
# 第二次请求，代码内容一致，只修改了提问问题
second_completion = get_completion("这段代码有哪些可以优化的地方")
created_cache_tokens = second_completion.usage.prompt_tokens_details.cache_creation_input_tokens
print(f"第二次请求创建缓存 Token：{created_cache_tokens}")
hit_cached_tokens = second_completion.usage.prompt_tokens_details['cached_tokens']
print(f"第二次请求命中缓存 Token：{hit_cached_tokens}")
print(f"第二次请求未命中也未创建缓存的 Token：{second_completion.usage.prompt_tokens-created_cache_tokens-hit_cached_tokens}")
```

此示例缓存代码仓库内容作为前缀。后续针对该仓库进行不同提问。

<a id="code-block-11"></a>

```text
第一次请求创建缓存 Token：1605
第一次请求命中缓存 Token：0
第一次请求未命中也未创建缓存的 Token：13
====================
第二次请求创建缓存 Token：0
第二次请求命中缓存 Token：1605
第二次请求未命中也未创建缓存的 Token：15
```

> 系统为保证模型效果，会追加少量内部Token，这部分Token按标准输入价格计费，请参见[常见问题](context-cache.md#b728b718d5dxf)。

<a id="accordion-function-calling-时缓存工具列表"></a>

Function Calling 时缓存工具列表

在使用 Function Calling 场景下缓存系统消息时，`tools` 参数会作为系统消息的一部分参与缓存。需确保每次请求的工具定义完全一致（包括工具顺序、字段顺序、字段结构），并在 messages 的最后一个 content 上添加 `cache_control` 标记。

以下为完整流程：第一次请求创建缓存，第二次请求命中缓存。

<a id="code-block-12"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 模拟的代码仓库内容，确保超过显式缓存最小 1024 Token 阈值
long_text_content = "<Your Code Here>" * 400

# 工具定义：确保每次请求完全一致（工具顺序、字段顺序、字段结构）
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询指定城市的当前天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称，如北京、上海、纽约等"
                    },
                    "unit": {
                        "type": "string",
                        "description": "温度单位，celsius（摄氏度）或 fahrenheit（华氏度），默认为 celsius",
                        "enum": ["celsius", "fahrenheit"]
                    }
                },
                "required": ["city"],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "查询指定时区的当前日期和时间",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "IANA 时区名称，如 Asia/Shanghai、America/New_York 等，默认为 Asia/Shanghai"
                    }
                },
                "required": [],
                "additionalProperties": False
            },
            "strict": True
        }
    },
    {
        "type": "function",
        "function": {
            "name": "convert_currency",
            "description": "按照实时汇率进行货币金额的单位转换",
            "parameters": {
                "type": "object",
                "properties": {
                    "from_currency": {
                        "type": "string",
                        "description": "源货币的 ISO 4217 代码，如 CNY、USD、EUR 等"
                    },
                    "to_currency": {
                        "type": "string",
                        "description": "目标货币的 ISO 4217 代码"
                    },
                    "amount": {
                        "type": "number",
                        "description": "需要转换的金额"
                    }
                },
                "required": ["from_currency", "to_currency", "amount"],
                "additionalProperties": False
            },
            "strict": True
        }
    }
]

def get_completion(user_input, messages=None):
    if messages is None:
        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": long_text_content,
                        # 在此处放置 cache_control 标记，将创建从 messages 数组的开头到当前 content 所在位置的所有内容作为缓存块。
                        # cache_control 只能加在 messages 的 content 上，不能加在 tools 上
                        "cache_control": {"type": "ephemeral"},
                    }
                ],
            }
        ]

    messages.append({"role": "user", "content": user_input})

    completion = client.chat.completions.create(
        # 选择支持显式缓存的模型
        model="qwen3.7-plus",
        messages=messages,
        tools=tools,
        # 关闭深度思考模式
        extra_body={"enable_thinking": False},
    )
    return completion

# 第一次请求：创建缓存
print("=== 第一次请求（创建缓存）===")
first_completion = get_completion("北京现在天气怎么样？")
usage = first_completion.usage
print(f"Prompt Tokens: {usage.prompt_tokens}")
print(f"创建缓存 Token: {usage.prompt_tokens_details.cache_creation_input_tokens}")
print(f"命中缓存 Token: {usage.prompt_tokens_details['cached_tokens']}")
print(f"模型选择了工具: {[t.function.name for t in first_completion.choices[0].message.tool_calls or []]}")
print()

# 第二次请求：相同 system message，只修改提问内容，命中缓存
print("=== 第二次请求（命中缓存）===")
messages = [
    {
        "role": "system",
        "content": [
            {
                "type": "text",
                "text": long_text_content,
                "cache_control": {"type": "ephemeral"},
            }
        ],
    }
]
second_completion = get_completion("上海现在天气怎么样？", messages=messages)
usage = second_completion.usage
print(f"Prompt Tokens: {usage.prompt_tokens}")
print(f"创建缓存 Token: {usage.prompt_tokens_details.cache_creation_input_tokens}")
print(f"命中缓存 Token: {usage.prompt_tokens_details['cached_tokens']}")
print(f"模型选择了工具: {[t.function.name for t in second_completion.choices[0].message.tool_calls or []]}")
```

运行代码得到类似如下输出：

<a id="code-block-13"></a>

```text
=== 第一次请求（创建缓存）===
 Prompt Tokens: 2174
 创建缓存 Token: 2156
 命中缓存 Token: 0
 模型选择了工具: ['get_weather']

 === 第二次请求（命中缓存）===
 Prompt Tokens: 2174
 创建缓存 Token: 0
 命中缓存 Token: 2156
 模型选择了工具: ['get_weather']
```

<a id="accordion-持续多轮对话"></a>

持续多轮对话

在日常聊天的多轮对话场景，可将每一次请求的 messages 数组中最后一个 content 添加缓存标记。从第二轮对话开始，每次请求都将命中并刷新前一轮对话创建的缓存块，且创建新的缓存块。

<a id="code-block-14"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）base_url，新加坡base_url为https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

system_prompt = "你是说话风趣的人。" * 400
messages = [{"role": "system", "content": system_prompt}]

def get_completion(messages):
    completion = client.chat.completions.create(
        model="qwen3.8-max",
        messages=messages,
    )
    return completion

while True:
    user_input = input("请输入：")
    messages.append({"role": "user", "content": [{"type": "text", "text": user_input, "cache_control": {"type": "ephemeral"}}]})
    completion = get_completion(messages)
    print(f"[AI Response] {completion.choices[0].message.content}")
    messages.append(completion.choices[0].message)
    created_cache_tokens = completion.usage.prompt_tokens_details.cache_creation_input_tokens
    hit_cached_tokens = completion.usage.prompt_tokens_details['cached_tokens']
    uncached_tokens = completion.usage.prompt_tokens - created_cache_tokens - hit_cached_tokens
    print(f"[Cache Info] 创建缓存 Token：{created_cache_tokens}")
    print(f"[Cache Info] 命中缓存 Token：{hit_cached_tokens}")
    print(f"[Cache Info] 未命中也未创建缓存的 Token：{uncached_tokens}")
```

运行以上代码，输入问题与大模型沟通，每次提问都会命中前一轮创建的缓存块。

<a id="隐式缓存"></a>

<a id="2317ea09cfxok"></a>

## 隐式缓存

deepseek-v4.1-flash 仅支持隐式缓存。传入 `cache_control` 不会创建显式缓存。使用 Chat Completions 时，可通过 `usage.prompt_tokens_details.cached_tokens` 查看命中的 Token 数。

<a id="支持的模型-2"></a>

<a id="05160254d97rg"></a>

### 支持的模型

<a id="sec-tabs-3"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

-   **全模态模型**
    -   千问 Omni：`qwen3.8-omni-flash`
-   **文本生成模型**
    -   千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08、qwen-max
    -   千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen-plus
    -   千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen-flash
    -   千问 Coder：qwen3-coder-flash
    -   千问 Character：qwen-plus-character、qwen-flash-character、qwen-flash-character-2026-02-26
    -   千问开源：qwen4-35b-a3b、qwen3.8-2.4t-a95b、qwen3.8-27b
    -   DeepSeek（阿里云百炼部署）：deepseek-v4.1-flash、deepseek-v4.1-flash-1017、deepseek-v4.1-flash-1214、deepseek-v4-pro、deepseek-v4-pro-0813、deepseek-v4-flash-0731
    -   DeepSeek（快手万擎部署）：vanchin/deepseek-v4.1-flash、vanchin/deepseek-v4.1-flash-1017、vanchin/deepseek-v4.1-flash-1214、vanchin/deepseek-v4-pro、vanchin/deepseek-v4-pro-0813、vanchin/deepseek-v3.2-think、vanchin/deepseek-v3.1-terminus、vanchin/deepseek-r1、vanchin/deepseek-v3
    -   Kimi（阿里云百炼部署）：kimi-k3.1-pro、kimi-k3.1-pro-prime、kimi-k3、kimi-k2.7-code、kimi-k2.6、kimi-k2.5
    -   Kimi（月之暗面部署）：kimi/kimi-k3.1-pro、kimi/kimi-k3.1-pro-highspeed、kimi/kimi-k3、kimi/kimi-k2.8-preview、kimi/kimi-k2.7-code-highspeed、kimi/kimi-k2.7-code、kimi/kimi-k2.6
    -   GLM（阿里云百炼部署）：glm-5.4、glm-5.3、glm-5.3-prime、glm-5.2、glm-5.2-fast-preview、glm-5.1、glm-5
    -   GLM（智谱部署）：ZHIPU/GLM-5.4、ZHIPU/GLM-5.3-FlashX、ZHIPU/GLM-5.3-Flash、ZHIPU/GLM-5.3、ZHIPU/GLM-5.2、ZHIPU/GLM-5.1、ZHIPU/GLM-5
    -   MiniMax（阿里云百炼部署）：MiniMax-M2.5
    -   MiniMax（稀宇科技部署）：MiniMax/MiniMax-M4、MiniMax/MiniMax-M3.1-Flash、MiniMax/MiniMax-M3、MiniMax/MiniMax-M2.7、MiniMax/MiniMax-M2.5、MiniMax/MiniMax-M2.1
    -   MiMo（小米部署）：xiaomi/mimo-v2.6-pro-ultraspeed、xiaomi/mimo-v2.5-pro
    -   Stepfun（阶跃星辰部署）：stepfun/step-3.7-flash、stepfun/step-5、stepfun/step-5-preview
    -   Unisound（云知声部署）：unisound/unisound-u2
    -   Ling（蚂蚁数科部署）：antdigital/Ling-3.1-flash、antdigital/ling-3.2-air
    -   Xing（星辰大模型部署）：Xing/Xing4.1-Preview
-   **视觉理解模型**
    -   千问 VL：qwen3-vl-plus
-   **行业模型**
    -   [数据挖掘](specialized-models/data-mining-qwen-doc.md)：qwen-doc-turbo
    -   [对话分析](../../../_short/tongyi-xiaomi-analysis-pro-972391ee7b0391a7.md)：tongyi-xiaomi-analysis-pro、tongyi-xiaomi-analysis-flash

<a id="新加坡-2"></a>

<a id="新加坡-2-h4"></a>

#### 新加坡

> 以下模型均为国际部署范围。

-   **全模态模型**
    -   千问 Omni：`qwen3.8-omni-flash`
-   **文本生成模型**
    -   千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08、qwen-max
    -   千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen-plus
    -   千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen-flash
    -   千问 Coder：qwen3-coder-flash
    -   千问 Character：qwen-plus-character、qwen-flash-character、qwen-plus-character-ja
    -   千问开源：qwen4-35b-a3b、qwen3.8-2.4t-a95b、qwen3.8-27b
    -   DeepSeek：deepseek-v4.1-flash、deepseek-v4.1-flash-1017、deepseek-v4.1-flash-1214、deepseek-v4-pro、deepseek-v4-pro-0813、deepseek-v4-flash-0731
    -   GLM（阿里云百炼部署）：glm-5.4、glm-5.3、glm-5.3-prime、glm-5.2、glm-5.2-fast-preview、glm-5.1
    -   Kimi（阿里云百炼部署）：kimi-k3.1-pro、kimi-k3.1-pro-prime、kimi-k3、kimi-k2.7-code
-   **视觉理解模型**
    -   千问 VL：qwen3-vl-plus

<a id="美国-弗吉尼亚-2"></a>

<a id="美国-弗吉尼亚-2-h4"></a>

#### 美国（弗吉尼亚）

不同服务部署范围支持的模型不同。

-   **全球服务部署范围：**
    -   全模态模型
        
        -   千问 Omni：`qwen3.8-omni-flash`
    -   文本生成模型
        
        -   千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08
        -   千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen-plus
        -   千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen-flash
        -   千问 Coder：qwen3-coder-flash
        -   千问开源：qwen4-35b-a3b
        -   千问 Character：qwen-plus-character、qwen-flash-character
        -   DeepSeek（阿里云百炼部署）：deepseek-v4.1-flash、deepseek-v4.1-flash-1017、deepseek-v4.1-flash-1214、deepseek-v4-pro、deepseek-v4-pro-0813、deepseek-v4-flash-0731
        -   Kimi（阿里云百炼部署）：kimi-k3.1-pro、kimi-k3、kimi-k2.5、kimi-k2.7-code
        -   GLM（阿里云百炼部署）：glm-5.4、glm-5.3、glm-5.2、glm-5.1
    -   视觉理解模型
        
        -   千问 VL：qwen3-vl-plus
-   **美国服务部署范围：**
    -   文本生成模型
        
        -   千问 Max：qwen4-max、qwen3.8-max、qwen3.7-max
        -   千问 Plus：qwen3.7-plus
        -   千问 Flash：qwen3.8-flash、qwen3.7-flash
        -   DeepSeek（阿里云百炼部署）：deepseek-v4-pro、deepseek-v4-pro-0813、deepseek-v4-flash-0731
        -   GLM（阿里云百炼部署）：glm-5.3、glm-5.2

<a id="德国-法兰克福-2"></a>

<a id="德国-法兰克福-2-h4"></a>

#### 德国（法兰克福）

不同服务部署范围支持的模型不同。

-   **全球服务部署范围：**
    -   全模态模型
        
        -   千问 Omni：`qwen3.8-omni-flash`
    -   文本生成模型
        
        -   千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08
        -   千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen-plus
        -   千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen-flash
        -   千问 Coder：qwen3-coder-flash
        -   千问开源：qwen4-35b-a3b
        -   千问 Character：qwen-plus-character
        -   DeepSeek（阿里云百炼部署）：deepseek-v4.1-flash、deepseek-v4.1-flash-1017、deepseek-v4.1-flash-1214、deepseek-v4-pro、deepseek-v4-pro-0813、deepseek-v4-flash-0731
        -   Kimi（阿里云百炼部署）：kimi-k3.1-pro、kimi-k3、kimi-k2.5、kimi-k2.7-code
        -   GLM（阿里云百炼部署）：glm-5.4、glm-5.3、glm-5.2、glm-5.1
    -   视觉理解模型
        
        -   千问 VL：qwen3-vl-plus
-   **欧盟服务部署范围：**
    -   文本生成模型
        
        -   千问 Plus：qwen-plus
        -   千问 Flash：qwen3.8-flash
    -   视觉理解模型
        
        -   千问 VL：qwen3-vl-plus

<a id="日本-东京-2"></a>

<a id="日本-东京-2-h4"></a>

#### 日本（东京）

不同服务部署范围支持的模型不同。

-   **日本服务部署范围：**
    -   文本生成模型
        
        -   千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26
        -   DeepSeek（阿里云百炼部署）：deepseek-v4-pro
-   **全球服务部署范围：**
    -   全模态模型
        
        -   千问 Omni：`qwen3.8-omni-flash`
    -   文本生成模型
        
        -   千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20
        -   千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26
        -   千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15
        -   千问开源：qwen4-35b-a3b
        -   千问 Character：qwen-plus-character
        -   DeepSeek（阿里云百炼部署）：deepseek-v4.1-flash、deepseek-v4.1-flash-1017、deepseek-v4.1-flash-1214、deepseek-v4-pro、deepseek-v4-pro-0813、deepseek-v4-flash-0731
        -   GLM（阿里云百炼部署）：glm-5.4、glm-5.3、glm-5.2、glm-5.1
        -   Kimi（阿里云百炼部署）：kimi-k3.1-pro、kimi-k3、kimi-k2.5、kimi-k2.7-code

<a id="中国香港-2"></a>

<a id="中国香港-2-h4"></a>

#### 中国香港

不同服务部署范围支持的模型不同。

-   **全球服务部署范围：**
    -   千问 Omni：`qwen3.8-omni-flash`
        
    -   千问 Max：qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-05-20、qwen3.7-max-2026-06-08
        
    -   千问 Plus：qwen3.7-plus、qwen3.7-plus-2026-05-26
        
    -   千问 Flash：qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15
        
    -   千问开源：qwen4-35b-a3b
        
    -   千问 Character：qwen-plus-character
        
    -   DeepSeek（阿里云百炼部署）：deepseek-v4.1-flash、deepseek-v4.1-flash-1017、deepseek-v4.1-flash-1214、deepseek-v4-pro-0813、deepseek-v4-flash-0731
        
    -   GLM（阿里云百炼部署）：glm-5.4、glm-5.3、glm-5.2
        
    -   KIMI（阿里云百炼部署）：kimi-k3.1-pro、kimi-k2.7-code
        
-   **中国香港服务部署范围：**
    -   文本生成模型
        
        -   千问 Plus：qwen-plus
        -   千问 Flash：qwen3.8-flash
    -   视觉理解模型
        
        -   千问 VL：qwen3-vl-plus

<a id="工作方式"></a>

<a id="cf508f91cc3x4"></a>

### 工作方式

向支持隐式缓存的模型发送请求时，该功能会自动开启。系统的工作方式如下：

1.  **查找**：收到请求后，系统基于**前缀匹配**原则，检查缓存中是否存在请求中 `messages` 数组内容的公共前缀。
    
2.  **判断**：
    
    -   若命中缓存，系统直接使用缓存结果进行后续部分的推理。
    -   若未命中，系统按常规处理请求，并将本次提示词的前缀存入缓存，以备后续请求使用。

> 系统会定期清理长期未使用的缓存数据。上下文缓存命中概率并非100%，即使请求上下文完全一致，仍可能未命中，具体命中概率由系统判定。

> **说明**
>
> 对于阿里云百炼部署的支持隐式缓存的模型，当请求之间存在不少于 1024 Token 的相同前缀时，该公共前缀具备隐式缓存写入和命中的技术条件。智谱部署的GLM、稀宇科技部署的 MiniMax/MiniMax-M3、MiniMax/MiniMax-M2.7、MiniMax/MiniMax-M2.5 为 512。

达到最小 Token 数不代表请求必然命中缓存。实际是否命中还会受到缓存生成状态、缓存有效期及系统调度等因素影响，请以 API 响应中的缓存命中 Token 数为准。

<a id="提升命中缓存的概率"></a>

<a id="879d1c813epsv"></a>

### 提升命中缓存的概率

隐式缓存的命中逻辑是判断不同请求的**前缀**是否存在重复内容。为提高命中概率，**请将重复内容置于提示词开头，差异内容置于末尾。**

-   **文本模型**：假设系统已缓存"ABCD"，则请求"ABE"可能命中"AB"部分，而请求"BCD"则无法命中。
    
-   **视觉理解模型：**
    -   对**同一图像或视频**进行多次提问：将图像或视频放在文本信息前会提高命中概率。
    -   对**不同图像或视频**提问同一问题：将文本信息放在图像或视频前面会提高命中概率。

<a id="如何计费-2"></a>

<a id="7768a4362ailr"></a>

### 如何计费

开启隐式缓存模式无需额外付费。

当请求命中缓存时，命中的输入 Token 按 `cached_token` 计费，折扣比例因模型来源不同而有差异；未被命中的输入 Token 按标准 `input_token`计费。输出 Token 仍按原价计费。

-   阿里云百炼部署的模型（deepseek-v4.1-flash、deepseek-v4.1-flash-1017、deepseek-v4.1-flash-1214、deepseek-v4-pro、deepseek-v4-pro-0813、deepseek-v4-flash-0731、qwen4-max、qwen4-35b-a3b、qwen3.8-max、qwen3.8-max-0902、qwen3.8-flash、qwen3.8-2.4t-a95b、qwen3.8-omni-flash 除外）：`cached_token` 单价为 `input_token` 单价的 **20%**
-   qwen3.8-omni-flash：命中缓存的输入 Token 按固定单价计费，各地域单价见[模型价格](../../test-1/model-pricing.md#4c2e910ce4pcq)。
-   deepseek-v4-pro：`cached_token` 单价不是 `input_token` 单价的 20%，具体价格请参见百炼控制台
-   deepseek-v4.1-flash、deepseek-v4.1-flash-1017：`cached_token` 单价为 `input_token` 单价的 **2%**。在华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）和中国香港六个地域的繁忙、闲时时段均适用，按对应地域和时段的输入单价计算。
-   deepseek-v4.1-flash、deepseek-v4.1-flash-1214：`cached_token` 单价为 `input_token` 单价的 **2%**。在华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）和中国香港六个地域的繁忙、闲时时段均适用，按对应地域和时段的输入单价计算。
-   deepseek-v4-pro-0813、deepseek-v4-flash-0731：`cached_token` 单价为 `input_token` 单价的 **10%**
-   qwen4-max、qwen4-35b-a3b、qwen3.8-max、qwen3.8-max-0902、qwen3.8-flash、qwen3.8-2.4t-a95b：`cached_token` 单价不是 `input_token` 单价的 20%，具体价格请参见百炼控制台
-   DeepSeek（快手万擎部署）：vanchin/deepseek-v4.1-flash、vanchin/deepseek-v4.1-flash-1017、vanchin/deepseek-v4.1-flash-1214 为 **2%**；vanchin/deepseek-v4-pro-0813 为 **3.33%**；vanchin/deepseek-v4-pro 为 **8.33%**；vanchin/deepseek-v3.2-think 为 **10%**；vanchin/deepseek-v3.1-terminus、vanchin/deepseek-r1、vanchin/deepseek-v3 为 **40%**
-   Kimi（阿里云百炼部署）：kimi-k3 为 **10%**
-   Kimi（月之暗面部署）：kimi/kimi-k3.1-pro、kimi/kimi-k3 为 **10%**；kimi/kimi-k3.1-pro-highspeed 为 **5%**；kimi/kimi-k2.6 为 **16.9%**；kimi/kimi-k2.8-preview 为 **26.15%**
-   GLM（阿里云百炼部署）：`cached_token` 单价比例因地域而异，具体价格请参见百炼控制台。glm-5.3、glm-5.3-prime、glm-5.2、glm-5.2-fast-preview 在新加坡的国际部署范围和美国（弗吉尼亚）的美国部署范围为 **20%**，在全球部署范围及其他情况下为 **25%**；glm-5.1 在新加坡为 **18.57%**，在其他地域为 **20%**；glm-5 为 **20%**；glm-5.4 在新加坡为 **20%**，在其他地域为 **25%**
-   MiniMax（稀宇科技部署）：MiniMax/MiniMax-M4 为 **6%**，MiniMax/MiniMax-M3.1-Flash、MiniMax/MiniMax-M2.5、MiniMax/MiniMax-M2.1 为 **10%**，MiniMax/MiniMax-M3、MiniMax/MiniMax-M2.7 为 **20%**
-   GLM（智谱部署）：ZHIPU/GLM-5.4、ZHIPU/GLM-5.3、ZHIPU/GLM-5.2、ZHIPU/GLM-5.1、ZHIPU/GLM-5 均为 **25%**；ZHIPU/GLM-5.3-Flash 为 **28.75%**；ZHIPU/GLM-5.3-FlashX 为 **28.5%**
-   Stepfun（阶跃星辰部署）：stepfun/step-5 为 **10%**；stepfun/step-5-preview 为 **5%**
-   Ling（蚂蚁数科部署）：antdigital/Ling-3.1-flash、antdigital/ling-3.2-air 为 **20%**
-   Xing（星辰大模型部署）：Xing/Xing4.1-Preview 为 **2%**

示例：某请求包含 10,000 个输入 Token，其中 5,000 个命中缓存。费用计算如下：

-   未命中 Token (5,000)：按 100% 单价计费
-   命中 Token (5,000)：按 20% 单价计费

总输入费用相当于无缓存模式的 60%：(50% × 100%) + (50% × 20%) = 60%。

![image.png](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/1913916571/p893561.png)

可从[返回结果](context-cache.md#366ab5759d8ab)的`cached_tokens`属性获取命中缓存的 Token 数。

> [OpenAI兼容-Batch（文件输入）](../../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)方式调用无法享受缓存折扣。

<a id="命中缓存的案例"></a>

<a id="366ab5759d8ab"></a>

### 命中缓存的案例

<a id="sec-tabs-4"></a>

<a id="文本生成模型"></a>

<a id="文本生成模型-h4"></a>

#### 文本生成模型

<a id="sec-tabs-5"></a>

<a id="openai兼容"></a>

<a id="openai兼容-h4"></a>

#### OpenAI兼容

当您使用 OpenAI 兼容的方式调用模型并触发了隐式缓存后，可以得到如下的返回结果，在`usage.prompt_tokens_details['cached_tokens']`可以查看命中缓存的 Token 数（该数值为`usage.prompt_tokens`的一部分）。

<a id="code-block-15"></a>

```json
{
    "choices": [
        {
            "message": {
                "role": "assistant",
                "content": "我是阿里云开发的一款超大规模语言模型，我叫千问。"
            },
            "finish_reason": "stop",
            "index": 0,
            "logprobs": null
        }
    ],
    "object": "chat.completion",
    "usage": {
        "prompt_tokens": 3019,
        "completion_tokens": 104,
        "total_tokens": 3123,
        "prompt_tokens_details": {
            "cached_tokens": 2048
        }
    },
    "created": 1735120033,
    "system_fingerprint": null,
    "model": "qwen-plus",
    "id": "chatcmpl-6ada9ed2-7f33-9de2-8bb0-78bd4035025a"
}
```

<a id="dashscope-2"></a>

<a id="dashscope-2-h4"></a>

#### DashScope

当您通过 HTTP 方式调用模型并触发了隐式缓存后，可以得到如下的返回结果（HTTP 接口返回），在`usage.prompt_tokens_details['cached_tokens']`可以查看命中缓存的 Token 数（该数值是 `usage.input_tokens` 的一部分）。通过 DashScope Python SDK 2.0 调用时，返回的是扁平化后的响应对象，同样在 `response.usage.prompt_tokens_details['cached_tokens']` 查看命中缓存的 Token 数。

<a id="code-block-16"></a>

```json
{
    "request_id": "f3acaa33-e248-97bb-96d5-cbeed34699e1",
    "output": {
        "text": null,
        "finish_reason": null,
        "choices": [
            {
                "finish_reason": "stop",
                "message": {
                    "role": "assistant",
                    "content": "我是一个来自阿里云的大规模语言模型，我叫千问。我可以生成各种类型的文本，如文章、故事、诗歌、故事等，并能够根据不同的场景和需求进行变换和扩展。此外，我还能够回答各种问题，提供帮助和解决方案。如果您有任何问题或需要帮助，请随时告诉我，我会尽力提供支持。请注意，连续重复相同的内容可能无法获得更详细的答复，建议您提供更多具体信息或变化提问方式以便我更好地理解您的需求。"
                }
            }
        ]
    },
    "usage": {
        "input_tokens": 3019,
        "output_tokens": 101,
        "prompt_tokens_details": {
            "cached_tokens": 2048
        },
        "total_tokens": 3120
    }
}
```

<a id="anthropic-兼容-2"></a>

<a id="anthropic-兼容-2-h4"></a>

#### Anthropic 兼容

当您使用 Anthropic 兼容的方式调用模型并触发了隐式缓存后，命中缓存的 Token 数通过 `usage.cache_read_input_tokens` 查看（该数值不计入 `usage.input_tokens`，而是单独报告）。

<a id="code-block-17"></a>

```json
{
    "id": "msg_01XFDUDYJgAACzvnptvVoYEL",
    "type": "message",
    "role": "assistant",
    "content": [
        {
            "type": "text",
            "text": "这段内容是重复的占位文本"
        }
    ],
    "model": "qwen3.7-max",
    "stop_reason": "end_turn",
    "usage": {
        "input_tokens": 82,
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 1536,
        "output_tokens": 14
    }
}
```

<a id="视觉理解模型"></a>

<a id="视觉理解模型-h4"></a>

#### 视觉理解模型

<a id="sec-tabs-6"></a>

<a id="openai兼容-2"></a>

<a id="openai兼容-2-h4"></a>

#### OpenAI兼容

当您使用 OpenAI 兼容的方式调用模型并触发了隐式缓存后，可以得到如下的返回结果，在`usage.prompt_tokens_details['cached_tokens']`可以查看命中缓存的 Token 数（该 Token 数是`usage.prompt_tokens`的一部分）。

<a id="code-block-18"></a>

```json
{
  "id": "chatcmpl-3f3bf7d0-b168-9637-a245-dd0f946c700f",
  "choices": [
    {
      "finish_reason": "stop",
      "index": 0,
      "logprobs": null,
      "message": {
        "content": "这张图像展示了一位女性和一只狗在海滩上互动的温馨场景。女性穿着格子衬衫，坐在沙滩上，面带微笑地与狗进行互动。狗是一只大型的浅色犬种，戴着彩色的项圈，前爪抬起，似乎在与女性握手或击掌。背景是广阔的海洋和天空，阳光从画面的右侧照射过来，给整个场景增添了一种温暖而宁静的氛围。",
        "refusal": null,
        "role": "assistant",
        "audio": null,
        "function_call": null,
        "tool_calls": null
      }
    }
  ],
  "created": 1744956927,
  "model": "qwen3-vl-plus",
  "object": "chat.completion",
  "service_tier": null,
  "system_fingerprint": null,
  "usage": {
    "completion_tokens": 93,
    "prompt_tokens": 1316,
    "total_tokens": 1409,
    "completion_tokens_details": null,
    "prompt_tokens_details": {
      "audio_tokens": null,
      "cached_tokens": 1152
    }
  }
}
```

<a id="dashscope-3"></a>

<a id="dashscope-3-h4"></a>

#### DashScope

当您通过 HTTP 方式调用视觉理解模型并触发了隐式缓存后，命中缓存的Token数包含在总输入Token（usage.input\_tokens）中，具体查看位置因地域和模型而异（DashScope Python SDK 2.0 返回扁平化后的响应对象，查看位置相同，如 `response.usage.prompt_tokens_details['cached_tokens']`）：

-   北京地域：
    
    -   `qwen3-vl-plus`：在 `usage.prompt_tokens_details['cached_tokens']`查看
-   新加坡地域：所有模型均查看 `usage.cached_tokens`
    

> 目前使用`usage.cached_tokens`的模型，后续将升级至`usage.prompt_tokens_details['cached_tokens']`。

<a id="code-block-19"></a>

```json
{
  "request_id": "06a8f3bb-d871-9db4-857d-2c6eeac819bc",
  "output": {
    "text": null,
    "finish_reason": null,
    "choices": [
      {
        "finish_reason": "stop",
        "message": {
          "role": "assistant",
          "content": [
            {
              "text": "这张图像展示了一位女性和一只狗在海滩上互动的温馨场景。女性穿着格子衬衫，坐在沙滩上，面带微笑地与狗进行互动。狗是一只大型犬，戴着彩色项圈，前爪抬起，似乎在与女性握手或击掌。背景是广阔的海洋和天空，阳光从画面右侧照射过来，给整个场景增添了一种温暖而宁静的氛围。"
            }
          ]
        }
      }
    ]
  },
  "usage": {
    "input_tokens": 1292,
    "output_tokens": 87,
    "input_tokens_details": {
      "text_tokens": 43,
      "image_tokens": 1249
    },
    "total_tokens": 1379,
    "output_tokens_details": {
      "text_tokens": 87
    },
    "image_tokens": 1249,
    "prompt_tokens_details": {
      "cached_tokens": 1152
    }
  }
}
```

<a id="anthropic-兼容-3"></a>

<a id="anthropic-兼容-3-h4"></a>

#### Anthropic 兼容

当您使用 Anthropic兼容的方式调用视觉理解模型并触发了隐式缓存后，命中缓存的 Token 数会体现在 `usage.cache_read_input_tokens` 字段中（与文本生成模型一致）。

<a id="code-block-20"></a>

```json
{
  "id": "msg_01XFDUDYJgAACzvnptvVoYEL",
  "type": "message",
  "role": "assistant",
  "content": [
    {
      "type": "text",
      "text": "这张图片展示了一位女性和一只狗在海滩上互动的温馨场景。"
    }
  ],
  "model": "qwen3-vl-plus",
  "stop_reason": "end_turn",
  "usage": {
    "input_tokens": 369,
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 896,
    "output_tokens": 28
  }
}
```

<a id="典型场景"></a>

<a id="c54101d34fvj1"></a>

### 典型场景

如果您的不同请求有着相同的前缀信息，上下文缓存可以有效提升这些请求的推理速度，降低推理成本与首包延迟。以下是几个典型的应用场景：

1.  **基于长文本的问答**
    
    适用于需要针对固定的长文本（如小说、教材、法律文件等）发送多次请求的业务场景。
    
    **第一次请求的消息数组**

<a id="code-block-21"></a>

```python
messages = [{"role": "system","content": "你是一个语文老师，你可以帮助学生进行阅读理解。"},
          {"role": "user","content": "<文章内容> 这篇课文表达了作者怎样的思想感情？"}]
```

**之后请求的消息数组**

<a id="code-block-22"></a>

```python
messages = [{"role": "system","content": "你是一个语文老师，你可以帮助学生进行阅读理解。"},
          {"role": "user","content": "<文章内容> 请赏析这篇课文的第三自然段。"}]
```

虽然提问的问题不同，但都基于同一篇文章。相同的系统提示和文章内容构成了大量重复的前缀信息，有较大概率命中缓存。 2. **代码自动补全**

在代码自动补全场景，大模型会结合上下文中存在的代码进行代码自动补全。随着用户的持续编码，代码的前缀部分会保持不变。上下文缓存可以缓存之前的代码，提升补全速度。 3. **多轮对话**

实现多轮对话需要将每一轮的对话信息添加到 messages 数组中，因此每轮对话的请求都会存在与前轮对话前缀相同的情况，有较高概率命中缓存。

**第一轮对话的消息数组**

<a id="code-block-23"></a>

```python
messages=[{"role": "system","content": "You are a helpful assistant."},
          {"role": "user","content": "你是谁？"}]
```

**第二轮对话的消息数组**

<a id="code-block-24"></a>

```python
messages=[{"role": "system","content": "You are a helpful assistant."},
          {"role": "user","content": "你是谁？"},
          {"role": "assistant","content": "我是由阿里云开发的千问。"},
          {"role": "user","content": "你能干什么？"}]
```

随着对话轮数的增加，缓存带来的推理速度优势与成本优势会更明显。 4. **角色扮演或 Few Shot**

在角色扮演或 Few-shot 学习的场景中，您通常需要在提示词中加入大量信息来指引大模型的输出格式，这样不同的请求之间会有大量重复的前缀信息。

以让大模型扮演营销专家为例，System prompt包含有大量文本信息，以下是两次请求的消息示例：

<a id="code-block-25"></a>

```python
system_prompt = """你是一位经验丰富的营销专家。请针对不同产品提供详细的营销建议，格式如下：

1. 目标受众：xxx

2. 主要卖点：xxx

3. 营销渠道：xxx
...
12. 长期发展策略：xxx

请确保你的建议具体、可操作，并与产品特性高度相关。"""

# 第一次请求的user message 提问关于智能手表
messages_1=[
  {"role": "system", "content": system_prompt},
  {"role": "user", "content": "请为一款新上市的智能手表提供营销建议。"}
]

# 第二次请求的user message 提问关于笔记本电脑，由于system_prompt相同，有较大概率命中 Cache
messages_2=[
  {"role": "system", "content": system_prompt},
  {"role": "user", "content": "请为一款新上市的笔记本电脑提供营销建议。"}
]
```

使用上下文缓存后，即使用户频繁更换询问的产品类型（如从智能手表到笔记本电脑），系统也可以在触发缓存后快速响应。 5. **视频理解**

在视频理解场景中，如果对同一个视频提问多次，将`video`放在`text`前会提高命中缓存的概率；如果对不同的视频提问相同的问题，则将`text`放在`video`前面，会提高命中缓存的概率。以下是对同一个视频请求两次的消息示例：

<a id="code-block-26"></a>

````python
# 第一次请求的user message 提问这段视频的内容
messages1 = [
    {"role":"system","content":[{"text": "You are a helpful assistant."}]},
    {"role": "user",
        "content": [
            {"video": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250328/eepdcq/phase_change_480p.mov"},
            {"text": "这段视频的内容是什么?"}
        ]
    }
]

# 第二次请求的user message 提问关于视频时间戳相关的问题，由于基于同一个视频进行提问，将video放在text前面，有较大概率命中 Cache
messages2 = [
    {"role":"system","content":[{"text": "You are a helpful assistant."}]},
    {"role": "user",
        "content": [
            {"video": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20250328/eepdcq/phase_change_480p.mov"},
            {"text": "请你描述下视频中的一系列活动事件，以JSON格式输出开始时间（start_time）、结束时间（end_time）、事件（event），不要输出```json```代码段"}
        ]
    }
]
````

<a id="常见问题"></a>

<a id="b7552d704f6zp"></a>

## 常见问题

<a id="q-上下文缓存的有效期是多久-可以保留多长时间"></a>

<a id="faq-ttl-h3"></a>

### Q：上下文缓存的有效期是多久（可以保留多长时间）？

A：上下文缓存的有效期取决于缓存类型：

-   **显式缓存**：默认有效期为 5 分钟，且每次命中后会重新计时 5 分钟；若超过 5 分钟未被命中，系统将自动清理该缓存块。kimi-k3.1-pro、kimi-k3 可将有效期设置为 1 小时，详见[设置缓存有效期（TTL）](context-cache.md#explicit-cache-ttl)。
-   **隐式缓存**：由系统自动管理，无固定有效期，系统会定期清理长期未使用的缓存数据。

> **说明**
>
> 此处的有效期指通过 API 调用时上下文缓存的生命周期，与**体验中心**的**模型调试**面板中展示的历史对话记录不是同一功能。

<a id="q-如何关闭隐式缓存"></a>

<a id="c2021da48cz8w"></a>

### Q：如何关闭隐式缓存？

A：无法关闭。隐式缓存对所有适用模型请求开启的前提是对回复效果没有影响，且在命中缓存时降低使用成本，提升响应速度。

<a id="q-为什么创建显式缓存后没有命中"></a>

<a id="4192bc246bbsb"></a>

### Q：为什么创建显式缓存后没有命中？

A：有以下可能原因：

-   创建后 5 分钟内未被命中，超过有效期系统将清理该缓存块；
-   最后一个`content`与已存在的缓存块的间隔大于20个`content`块时，不会命中缓存，建议创建新的缓存块。

<a id="q-显式缓存命中后-是否会重置有效期"></a>

<a id="659b1eb4b88x0"></a>

### Q：显式缓存命中后，是否会重置有效期？

A：是的，每次命中都会将该缓存块的有效期重置为5分钟。

<a id="q-不同账号之间的显式缓存是否会共享"></a>

<a id="39c3701cb21ax"></a>

### Q：不同账号之间的显式缓存是否会共享？

A：不会。无论是隐式缓存还是显式缓存，数据都在账号级别隔离，不会共享。

<a id="q-相同账号使用不同模型显式缓存是否会共享"></a>

<a id="bf7bad26d5mry"></a>

### Q：相同账号使用不同模型显式缓存是否会共享？

A：不会。缓存数据存在模型间隔离，不会共享。

<a id="q-为什么usage的input-tokens不等于cache-creation-input-tokens和cached-tokens的总和"></a>

<a id="b728b718d5dxf"></a>

### Q：为什么`usage`的`input_tokens`不等于`cache_creation_input_tokens`和`cached_tokens`的总和？

A：为了确保模型输出效果，后端服务会在用户提供的提示词之后追加少量 Token（通常在10以内），这些 Token 在 `cache_control` 标记之后，因此不会被计入缓存的创建或读取，但会计入总的 `input_tokens`。

<a id="q-如何查看一段时间内-按天-按周-的缓存命中-token-数量"></a>

<a id="faq-cache-stats-by-day-h3"></a>

### Q：如何查看一段时间内（按天/按周）的缓存命中 Token 数量？

A：可通过以下方式获取指定时间段内的缓存命中数据：

-   **模型监控：**在百炼控制台“[模型监控](https://bailian.console.aliyun.com/cn-beijing/model/telemetry)”页面，选择目标模型和时间范围，查看 `cache_tokens` 指标（支持按分钟/按小时精度统计）。
-   **账单明细：**在百炼控制台“账单详情”页面导出账单明细，按计费类型筛选"缓存命中"（`cache`）相关记录，按日期分组汇总，可获取每日的缓存命中 Token 计量数据。详细操作请参见[账单查询与成本管理](../../test-1/bill-query-and-cost-management.md)。

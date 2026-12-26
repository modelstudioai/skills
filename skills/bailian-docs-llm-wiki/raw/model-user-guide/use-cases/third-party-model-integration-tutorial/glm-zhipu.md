---
source_url: https://help.aliyun.com/zh/model-studio/glm-zhipu
---

# GLM-智谱

本文档介绍如何在阿里云百炼平台调用 智谱 直供的模型推理服务。

> **重要**
>
> 本文档描述的功能仅在华北2（北京）地域可用，如需使用模型，需从华北2（北京）地域[获取与配置 API Key](../../../model-api-reference/preparations/get-api-key.md)。

> **重要**
>
> 阿里云百炼为华北2（北京）地域推出了业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，**能够为推理请求提供卓越的性能和更高的稳定性**，建议从 `https://dashscope.aliyuncs.com` 迁移至新域名。
>
> 其中 `{WorkspaceId}` 为您的业务空间 ID，可在阿里云百炼控制台的**业务空间详情**页面查看。现有域名仍可正常使用。

<a id="服务开通"></a>

<a id="305311640441x"></a>

## 服务开通

1.  前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)，搜索 ZHIPU/GLM，找到智谱GLM系列文本模型卡片，单击立即开通；
2.  在弹窗内确认开通及授权。

第三方推理服务由对应云市场服务商提供，使用前请查阅[云市场服务协议](https://help.aliyun.com/zh/marketplace/alibaba-cloud-marketplace-service-agreement)及对应商品页面展示的用户协议。

完成以上步骤即可调用智谱提供的 GLM 模型服务。

<a id="快速开始"></a>

<a id="61623d75547kl"></a>

## 快速开始

ZHIPU/GLM-5.3 是 GLM 系列模型，支持真正可用的 1M 上下文。运行以下代码快速调用思考模式的 ZHIPU/GLM-5.3 模型。

需要已[获取与配置 API Key](../../../model-api-reference/preparations/get-api-key.md)并完成[配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。如果通过SDK调用，需要[安装SDK](../../../model-api-reference/preparations/install-sdk.md)。

<a id="sec-tabs"></a>

<a id="openai兼容"></a>

<a id="openai兼容-h4"></a>

#### OpenAI兼容

> **说明**
>
> `enable_thinking`非 OpenAI 标准参数，OpenAI Python SDK 通过 `extra_body`传入，Node.js SDK 作为顶层参数传入。

<a id="sec-tabs-2"></a>

<a id="python"></a>

<a id="python-h4"></a>

#### Python

<a id="ddb5892c91y4c"></a>

### 示例代码

<a id="code-block"></a>

```python
from openai import OpenAI
import os

# 初始化OpenAI客户端
client = OpenAI(
    # 如果没有配置环境变量，请用阿里云百炼API Key替换：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

messages = [{"role": "user", "content": "你是谁"}]
completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",
    messages=messages,
    # 通过 extra_body 设置 enable_thinking 开启思考模式
    # reasoning_effort 控制思考深度，可选值：max（默认）、high、low
    extra_body={"enable_thinking": True},
    reasoning_effort="max",
    stream=True,
    stream_options={
        "include_usage": True
    },
)

reasoning_content = ""  # 完整思考过程
answer_content = ""  # 完整回复
is_answering = False  # 是否进入回复阶段
print("\n" + "=" * 20 + "思考过程" + "=" * 20 + "\n")

for chunk in completion:
    if not chunk.choices:
        print("\n" + "=" * 20 + "Token 消耗" + "=" * 20 + "\n")
        print(chunk.usage)
        continue

    delta = chunk.choices[0].delta

    # 只收集思考内容
    if hasattr(delta, "reasoning_content") and delta.reasoning_content is not None:
        if not is_answering:
            print(delta.reasoning_content, end="", flush=True)
        reasoning_content += delta.reasoning_content

    # 收到content，开始进行回复
    if hasattr(delta, "content") and delta.content:
        if not is_answering:
            print("\n" + "=" * 20 + "完整回复" + "=" * 20 + "\n")
            is_answering = True
        print(delta.content, end="", flush=True)
        answer_content += delta.content
```

<a id="f2828e7338ck1"></a>

### 返回结果

<a id="code-block-2"></a>

```text
====================思考过程====================

让我仔细思考用户提出的这个看似简单但实际上很有深度的问题。

从语言特点来看，用户使用的是中文，这意味着我应该用中文来回应。这是一个最基础的自我介绍问题，但背后可能包含着多层次的含义。

首先需要明确的是，作为一个语言模型，我应该诚实地说明自己的身份和本质。我既不是人类，也不具备真正的情感意识，而是一个由深度学习技术训练的AI助手。这是最基本的事实。

其次，考虑到用户可能的需求场景，他们或许想了解：
1. 我能提供什么样的服务
2. 我的专业领域是什么
3. 我的局限性在哪里
4. 如何与我更好地互动

在回答中，我应该既表达友好和开放的态度，又保持专业和准确。要说明自己擅长的主要领域，比如知识问答、写作辅助、创意支持等，但同时也要坦诚地指出自己的局限性，比如缺乏真实的情感体验。

此外，为了让回答更加完整，我还应该表达出愿意帮助用户解决问题的积极态度。可以适当引导用户提出更具体的问题，这样可以更好地展现自己的能力。

考虑到这是一个开放式的开场白，回答时既要简洁明了，又要包含足够的信息量，让用户对我的基本情况有一个清晰的认识，同时为后续的对话奠定良好的基础。

最后，语气应该保持谦逊和专业，既不过于技术化，也不显得过分随意，让用户感到舒适和自然。
====================完整回复====================

我是智谱AI训练的GLM大语言模型，旨在为用户提供信息和帮助解决问题。我被设计用来理解和生成人类语言，可以回答问题、提供解释或参与各类话题讨论。

我不会存储您的个人数据，我们的对话是匿名的。有什么我能帮您了解或探讨的话题吗？
====================Token 消耗====================

CompletionUsage(completion_tokens=344, prompt_tokens=7, total_tokens=351, completion_tokens_details=None, prompt_tokens_details=None)
```

<a id="node-js"></a>

<a id="node-js-h4"></a>

#### Node.js

<a id="25ed2818c5km2"></a>

### 示例代码

<a id="code-block-3"></a>

```javascript
import OpenAI from "openai";
import process from 'process';

// 初始化OpenAI客户端
const openai = new OpenAI({
    // 如果没有配置环境变量，请用阿里云百炼API Key替换：apiKey: "sk-xxx"
    apiKey: process.env.DASHSCOPE_API_KEY,
    // 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    baseURL: 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1'
});

let reasoningContent = ''; // 完整思考过程
let answerContent = ''; // 完整回复
let isAnswering = false; // 是否进入回复阶段

async function main() {
    try {
        const messages = [{ role: 'user', content: '你是谁' }];

        const stream = await openai.chat.completions.create({
            model: 'ZHIPU/GLM-5.3',
            messages,
            // 注意：在 Node.js SDK，enable_thinking 这样的非标准参数作为顶层属性传递，无需放在 extra_body 中
            enable_thinking: true,
            // reasoning_effort 控制思考深度，可选值：max（默认）、high、low
            reasoning_effort: 'max',
            stream: true,
            stream_options: {
                include_usage: true
            },
        });

        console.log('\n' + '='.repeat(20) + '思考过程' + '='.repeat(20) + '\n');

        for await (const chunk of stream) {
            if (!chunk.choices?.length) {
                console.log('\n' + '='.repeat(20) + 'Token 消耗' + '='.repeat(20) + '\n');
                console.log(chunk.usage);
                continue;
            }

            const delta = chunk.choices[0].delta;

            // 只收集思考内容
            if (delta.reasoning_content !== undefined && delta.reasoning_content !== null) {
                if (!isAnswering) {
                    process.stdout.write(delta.reasoning_content);
                }
                reasoningContent += delta.reasoning_content;
            }

            // 收到content，开始进行回复
            if (delta.content !== undefined && delta.content) {
                if (!isAnswering) {
                    console.log('\n' + '='.repeat(20) + '完整回复' + '='.repeat(20) + '\n');
                    isAnswering = true;
                }
                process.stdout.write(delta.content);
                answerContent += delta.content;
            }
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

main();
```

<a id="1f1fdf8de1624"></a>

### 返回结果

<a id="code-block-4"></a>

```text
====================思考过程====================

让我仔细思考用户的问题"你是谁"。这需要从多个角度来分析和回应。

首先，这是一个基础的身份认知问题。作为GLM大语言模型，需要准确表达自己的身份定位。应该清晰地说明自己是由智谱AI开发的AI助手。

其次，思考用户提出这个问题的可能意图。他们可能是初次接触，想了解基本功能；也可能想确认是否能提供特定帮助；或者只是想测试回应方式。因此需要给出一个开放且友好的回答。

还要考虑回答的完整性。除了身份介绍，也应该简要说明主要功能，如问答、创作、分析等，让用户了解可以如何使用这个助手。

最后，要确保语气友好亲和，表达出乐于帮助的态度。可以用"很高兴为您服务"这样的表达，让用户感受到交流的温暖。

基于这些思考，可以组织一个简洁明了的回答，既能回答用户问题，又能引导后续交流。
====================完整回复====================

我是GLM，由智谱AI训练的大语言模型。我通过大规模文本数据训练，能够理解和生成人类语言，帮助用户回答问题、提供信息和进行对话交流。

我会持续学习和改进，以提供更好的服务。很高兴能为您解答问题或提供帮助！有什么我能为您做的吗？
====================Token 消耗====================

{ prompt_tokens: 7, completion_tokens: 248, total_tokens: 255 }
```

<a id="http"></a>

<a id="http-h4"></a>

#### HTTP

<a id="bcaf8f53f8n2x"></a>

### 示例代码

<a id="sec-tabs-3"></a>

<a id="curl"></a>

<a id="curl-h4"></a>

#### curl

<a id="code-block-5"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "ZHIPU/GLM-5.3",
    "messages": [
        {
            "role": "user",
            "content": "你是谁"
        }
    ],
    "stream": true,
    "stream_options": {
        "include_usage": true
    },
    "enable_thinking": true,
    "reasoning_effort": "max"
}'
```

<a id="流式工具调用"></a>

<a id="h7i8j9k0l1m2n"></a>

## 流式工具调用

ZHIPU/GLM-5.4、ZHIPU/GLM-5.3-FlashX、ZHIPU/GLM-5.3-Flash、ZHIPU/GLM-5.3、ZHIPU/GLM-5.2、ZHIPU/GLM-5.1、ZHIPU/GLM-5支持`tool_stream`参数（boolean，默认`false`），仅在`stream`为`true`时生效。开启后，Function Calling 返回的 tool\_call 参数（arguments）会以流式增量方式逐步返回。

`stream`与`tool_stream`的组合行为如下：

| stream | tool\_stream | tool\_call 返回方式 |
| --- | --- | --- |
| true | true | arguments 以增量方式分多个 chunk 返回 |
| true | false（默认） | arguments 在一个 chunk 中完整返回 |
| false | true/false | tool\_stream 不生效，arguments 在完整响应中一次性返回 |

<a id="sec-tabs-4"></a>

<a id="openai兼容-2"></a>

<a id="openai兼容-2-h4"></a>

#### OpenAI兼容

<a id="sec-tabs-5"></a>

<a id="python-2"></a>

<a id="python-2-h4"></a>

#### Python

<a id="ts35o6p7q8r9s"></a>

### 示例代码

<a id="code-block-6"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称"}
                },
                "required": ["city"]
            }
        }
    }
]

messages = [{"role": "user", "content": "北京天气怎么样"}]

completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",
    tools=tools,
    messages=messages,
    extra_body={
        "tool_stream": True,
    },
    stream=True,
    stream_options={"include_usage": True},
)

for chunk in completion:
    if chunk.choices:
        delta = chunk.choices[0].delta
        if hasattr(delta, 'content') and delta.content:
            print(f"[content] {delta.content}")
        if hasattr(delta, 'tool_calls') and delta.tool_calls:
            for tc in delta.tool_calls:
                print(f"[tool_call] id={tc.id}, name={tc.function.name}, args={tc.function.arguments}")
        if chunk.choices[0].finish_reason:
            print(f"[finish_reason] {chunk.choices[0].finish_reason}")
    if not chunk.choices and chunk.usage:
        print(f"[usage] {chunk.usage}")
```

<a id="node-js-2"></a>

<a id="node-js-2-h4"></a>

#### Node.js

<a id="ts39i2j3k4l5m"></a>

### 示例代码

<a id="code-block-7"></a>

```javascript
import OpenAI from "openai";
import process from 'process';

const openai = new OpenAI({
    apiKey: process.env.DASHSCOPE_API_KEY,
    // 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    baseURL: 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1'
});

const tools = [
    {
        type: "function",
        function: {
            name: "get_weather",
            description: "获取指定城市的天气信息",
            parameters: {
                type: "object",
                properties: {
                    city: { type: "string", description: "城市名称" }
                },
                required: ["city"]
            }
        }
    }
];

async function main() {
    try {
        const stream = await openai.chat.completions.create({
            model: 'ZHIPU/GLM-5.3',
            messages: [{ role: 'user', content: '北京天气怎么样' }],
            tools: tools,
            tool_stream: true,
            stream: true,
            stream_options: {
                include_usage: true
            },
        });

        for await (const chunk of stream) {
            if (!chunk.choices?.length) {
                if (chunk.usage) {
                    console.log(`[usage] ${JSON.stringify(chunk.usage)}`);
                }
                continue;
            }

            const delta = chunk.choices[0].delta;

            if (delta.content) {
                console.log(`[content] ${delta.content}`);
            }

            if (delta.tool_calls) {
                for (const tc of delta.tool_calls) {
                    console.log(`[tool_call] id=${tc.id}, name=${tc.function.name}, args=${tc.function.arguments}`);
                }
            }

            if (chunk.choices[0].finish_reason) {
                console.log(`[finish_reason] ${chunk.choices[0].finish_reason}`);
            }
        }
    } catch (error) {
        console.error('Error:', error);
    }
}

main();
```

<a id="curl-2"></a>

<a id="curl-2-h4"></a>

#### curl

<a id="code-block-8"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "ZHIPU/GLM-5.3",
    "messages": [
        {
            "role": "user",
            "content": "北京天气怎么样"
        }
    ],
    "tools": [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "获取指定城市的天气信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {"type": "string", "description": "城市名称"}
                    },
                    "required": ["city"]
                }
            }
        }
    ],
    "stream": true,
    "stream_options": {"include_usage": true},
    "tool_stream": true
}'
```

<a id="思考控制-thinking-type-与-reasoning-effort"></a>

<a id="glm_tc_title"></a>

## 思考控制（thinking.type 与 reasoning\_effort）

ZHIPU/GLM-5.4、ZHIPU/GLM-5.3、ZHIPU/GLM-5.3-Flash 与 ZHIPU/GLM-5.3-FlashX 始终以思考模式运行，不支持关闭思考，请保持 `thinking.type` 为 `enabled`（使用 `enable_thinking` 时保持为 `true`），并通过 `reasoning_effort` 控制推理深度。

<table><thead><tr><th><p><strong>参数</strong></p></th><th><p><strong>说明</strong></p></th><th><p><strong>支持的值</strong></p></th></tr></thead><tbody><tr><td><p><code>thinking.type</code></p></td><td><p>控制是否开启思考，默认为 <code>enabled</code>。ZHIPU/GLM-5.4、ZHIPU/GLM-5.3、ZHIPU/GLM-5.3-Flash 与 ZHIPU/GLM-5.3-FlashX 不再支持 <code>disabled</code>，传入 <code>disabled</code> 会导致 API 请求失败。</p></td><td><p><code>enabled</code></p></td></tr><tr><td><p><code>reasoning_effort</code></p></td><td><p>控制模型的推理深度。未传入时默认为 <code>max</code>，推荐使用 <code>max</code>。</p></td><td><ul><li><p><code>max</code>（默认）：深度推理</p></li><li><p><code>high</code>：增强推理</p></li><li><p><code>low</code>：轻度推理</p></li></ul></td></tr></tbody></table>

<a id="清除历史思考-clear-thinking"></a>

<a id="glm_ct_section_title"></a>

## 清除历史思考（clear\_thinking）

`clear_thinking` 参数用于控制多轮对话中是否将历史轮次的 `reasoning_content`（思考过程）作为上下文输入给模型。仅 GLM 系列模型支持。

-   `true`：忽略历史轮次的 `reasoning_content`，仅使用可见文本、工具调用与结果等非推理内容作为上下文输入，可降低上下文长度与成本。
-   `false`（默认）：保留历史轮次的 `reasoning_content` 并随上下文一同提供给模型。若希望启用 Preserved Thinking，必须在 messages 中完整、未修改、按原顺序透传历史 `reasoning_content`，缺失、裁剪、改写或重排会导致效果下降或无法生效。

> **说明**
>
> 该参数只影响跨轮次的历史思考内容，不改变模型在当前轮次内是否产生/输出思考。

以下示例使用同一组多轮 messages（`assistant` 消息中携带 `reasoning_content`）。设置 `clear_thinking`\=`true` 后，历史思考内容不会被计入上下文，因此 `prompt_tokens` 少于 `false`（默认）的情况，实际数值取决于历史 `reasoning_content` 的长度。

<a id="sec-tabs-6"></a>

<a id="openai兼容-3"></a>

<a id="openai兼容-3-h4"></a>

#### OpenAI兼容

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 多轮对话，assistant 消息中携带 reasoning_content（历史思考过程）
messages = [
    {"role": "user", "content": "请计算 15 * 23 是多少？"},
    {"role": "assistant", "content": "15 乘以 23 等于 345。", "reasoning_content": "15 * 23 = 345"},
    {"role": "user", "content": "那再加上 55 呢？"},
    {"role": "assistant", "content": "345 加上 55 等于 400。", "reasoning_content": "345 + 55 = 400"},
    {"role": "user", "content": "刚才的中间结果是多少？"},
]

completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",
    messages=messages,
    extra_body={
    "thinking": {
        "type": "enabled",
        "clear_thinking": False  # False = 保留思考内容
      }
  }
)
print(completion.usage.prompt_tokens)  # true 时少于 false
```

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "ZHIPU/GLM-5.3",
    "messages": [
        {"role": "user", "content": "请计算 15 * 23 是多少？"},
        {"role": "assistant", "content": "15 乘以 23 等于 345。", "reasoning_content": "15 * 23 = 345"},
        {"role": "user", "content": "那再加上 55 呢？"},
        {"role": "assistant", "content": "345 加上 55 等于 400。", "reasoning_content": "345 + 55 = 400"},
        {"role": "user", "content": "刚才的中间结果是多少？"}
    ],
    "thinking": {
        "type": "enabled",
        "clear_thinking": false
    }
}'
```

<a id="多模态理解"></a>

<a id="glm_mm_title"></a>

## 多模态理解

ZHIPU/GLM-5.4、ZHIPU/GLM-5.3-Flash 与 ZHIPU/GLM-5.3-FlashX 原生支持图像、视频与文件输入，文本参数与 ZHIPU/GLM-5.3 一致。

<a id="图片输入"></a>

### 图片输入

传入图片时，在 `messages[].content` 数组中添加 `type` 为 `image_url` 的内容块，通过 `image_url.url` 传入公网图片 URL（推荐）或 Base64 Data URL；传入多张图片时添加多个 `image_url` 内容块。

输入限制：支持 `jpg`、`jpeg`、`png` 格式，单张图片小于 5 MB，分辨率不超过 6000 × 6000 像素，最多支持 50 张图片。

<a id="sec-tabs-7"></a>

<a id="openai兼容-4"></a>

<a id="openai兼容-4-h4"></a>

#### OpenAI兼容

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    # 如果没有配置环境变量，请用阿里云百炼API Key替换：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3-Flash",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/ctdzex/biaozhun.jpg"
                    },
                },
                {"type": "text", "text": "请仅输出图像中的文本内容。"},
            ],
        }
    ],
)
print(completion.choices[0].message.content)
```

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "ZHIPU/GLM-5.3-Flash",
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241108/ctdzex/biaozhun.jpg"
                    }
                },
                {
                    "type": "text",
                    "text": "请仅输出图像中的文本内容。"
                }
            ]
        }
    ]
}'
```

<a id="视频输入"></a>

### 视频输入

在 `messages[].content` 数组中添加 `type` 为 `video_url` 的内容块，通过 `video_url.url` 传入公网视频 URL。支持 `mp4`、`mkv`、`mov` 格式，单个视频不超过 200 MB。

<a id="sec-tabs-8"></a>

<a id="openai兼容-5"></a>

<a id="openai兼容-5-h4"></a>

#### OpenAI兼容

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    # 如果没有配置环境变量，请用阿里云百炼API Key替换：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.4",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "video_url",
                    "video_url": {
                        "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241115/cqqkru/1.mp4"
                    },
                },
                {"type": "text", "text": "请描述视频中的内容。"},
            ],
        }
    ],
)
print(completion.choices[0].message.content)
```

<a id="fig-code-group-3-curl-tab"></a>

curl

<a id="code-code-group-3-curl"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "ZHIPU/GLM-5.4",
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "video_url",
                    "video_url": {
                        "url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20241115/cqqkru/1.mp4"
                    }
                },
                {
                    "type": "text",
                    "text": "请描述视频中的内容。"
                }
            ]
        }
    ]
}'
```

<a id="文件输入"></a>

### 文件输入

推荐在 `messages[].content` 数组中添加 `type` 为 `file` 的内容块，在 `file` 对象中通过以下任一字段传入文件：

-   `file_url`：公网文件 URL。
-   `file_data`：Base64 编码的文件内容，格式为 `data:<MIME>;base64,<BASE64_DATA>`。

兼容历史 `type: "file_url"` 写法，新接入场景建议使用 `type: "file"`。支持 `pdf`、`txt`、`word`、`jsonl`、`xlsx`、`pptx` 等格式，单个文件不超过 50 MB，最多支持 50 个文件。

<a id="sec-tabs-9"></a>

<a id="openai兼容-6"></a>

<a id="openai兼容-6-h4"></a>

#### OpenAI兼容

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
from openai import OpenAI
import os

client = OpenAI(
    # 如果没有配置环境变量，请用阿里云百炼API Key替换：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.4",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "file",
                    "file": {
                        "file_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260616/qmycjl/1506.02640v5.pdf"
                    },
                },
                {"type": "text", "text": "请总结文件的主要内容。"},
            ],
        }
    ],
)
print(completion.choices[0].message.content)
```

<a id="fig-code-group-4-curl-tab"></a>

curl

<a id="code-code-group-4-curl"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "ZHIPU/GLM-5.4",
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "file",
                    "file": {
                        "file_url": "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20260616/qmycjl/1506.02640v5.pdf"
                    }
                },
                {
                    "type": "text",
                    "text": "请总结文件的主要内容。"
                }
            ]
        }
    ]
}'
```

<a id="结构化输出"></a>

<a id="glm_so_title"></a>

## 结构化输出

结构化输出（JSON 模式）确保模型返回标准格式的 JSON 字符串，便于程序直接解析，适用于信息抽取、结构化数据生成等场景。

ZHIPU/GLM-5.4、ZHIPU/GLM-5.3、ZHIPU/GLM-5.3-Flash 与 ZHIPU/GLM-5.3-FlashX 支持结构化输出；ZHIPU/GLM-5.2、ZHIPU/GLM-5.1 与 ZHIPU/GLM-5 仅在非思考模式下支持，调用时需设置 `enable_thinking` 为 `false`。

ZHIPU/GLM 系列仅支持 JSON Object 模式：将 `response_format` 设置为 `{"type": "json_object"}` 后，模型保证输出合法 JSON，但不保证严格符合指定结构，不支持 JSON Schema 模式（`json_schema`）。两种模式的差异请参见[结构化输出](../../model-experience/text-generation-model/qwen-structured-output.md)。

以下示例以情感分析为例，在 System Message 中定义期望的 JSON 结构，并通过 `response_format` 开启 JSON 模式。未说明结构时，仅保证输出为合法 JSON。

<a id="sec-tabs-10"></a>

<a id="openai兼容-7"></a>

<a id="openai兼容-7-h4"></a>

#### OpenAI兼容

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```python
from openai import OpenAI
import os
import json

client = OpenAI(
    # 如果没有配置环境变量，请用阿里云百炼API Key替换：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",
    messages=[
        {
            "role": "system",
            "content": """你是一个情感分析专家。请按照以下 JSON 格式返回分析结果：
{
    "sentiment": "positive/negative/neutral",
    "confidence": 0.95,
    "emotions": ["joy", "excitement"],
    "keywords": ["天气", "心情"],
    "analysis": "详细分析说明"
}"""
        },
        {
            "role": "user",
            "content": "请分析这句话的情感：'今天天气真好，心情很愉快！'"
        }
    ],
    response_format={"type": "json_object"}
)

result = json.loads(completion.choices[0].message.content)
print(f"情感: {result['sentiment']}")
print(f"置信度: {result['confidence']}")
print(f"情绪: {result['emotions']}")
```

<a id="fig-code-group-5-curl-tab"></a>

curl

<a id="code-code-group-5-curl"></a>

```bash
# 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "ZHIPU/GLM-5.3",
    "messages": [
        {
            "role": "system",
            "content": "你是一个情感分析专家。请按照以下 JSON 格式返回分析结果：{\"sentiment\": \"positive/negative/neutral\", \"confidence\": 0.95, \"emotions\": [\"joy\", \"excitement\"], \"keywords\": [\"天气\", \"心情\"], \"analysis\": \"详细分析说明\"}"
        },
        {
            "role": "user",
            "content": "请分析这句话的情感：'今天天气真好，心情很愉快！'"
        }
    ],
    "response_format": {"type": "json_object"}
}'
```

<a id="使用-json-schema-校验"></a>

<a id="glm_so_schema"></a>

### 使用 JSON Schema 校验

JSON Object 模式不保证输出严格符合指定结构。您可以在客户端使用 `jsonschema` 库（`pip install jsonschema`）校验返回结果：将 Schema 写入提示词，调用后校验解析结果。校验失败时抛出异常，可据此重试或降级处理。

<a id="code-block-9"></a>

```python
from openai import OpenAI
import os
import json
from jsonschema import validate

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

schema = {
    "type": "object",
    "properties": {
        "sentiment": {"type": "string", "enum": ["positive", "negative", "neutral"]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "emotions": {"type": "array", "items": {"type": "string"}}
    },
    "required": ["sentiment", "confidence"]
}

completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",
    messages=[
        {
            "role": "system",
            "content": f"请按照以下 JSON Schema 返回情感分析结果：{json.dumps(schema, ensure_ascii=False)}"
        },
        {
            "role": "user",
            "content": "请分析这句话的情感：'今天天气真好，心情很愉快！'"
        }
    ],
    response_format={"type": "json_object"}
)

result = json.loads(completion.choices[0].message.content)
validate(instance=result, schema=schema)  # 校验失败时抛出 ValidationError
print(result)
```

<a id="信息抽取示例"></a>

<a id="glm_so_extract"></a>

### 信息抽取示例

以下示例从文本中抽取联系人信息，演示嵌套数组结构的约定方式。输入文本的质量与格式会影响抽取效果。

<a id="code-block-10"></a>

```python
from openai import OpenAI
import os
import json

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL。请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

schema = {
    "type": "object",
    "properties": {
        "contacts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "phone": {"type": "string"},
                    "email": {"type": "string"},
                    "company": {"type": "string"},
                    "position": {"type": "string"}
                },
                "required": ["name"]
            }
        },
        "total_count": {"type": "integer"}
    },
    "required": ["contacts", "total_count"]
}

text = """张三，手机：13800138000，邮箱：zhangsan@example.com，在北京科技有限公司担任技术总监。
李四，电话：010-12345678，工作邮箱：lisi@company.com，是上海创新公司的产品经理。"""

completion = client.chat.completions.create(
    model="ZHIPU/GLM-5.3",
    messages=[
        {
            "role": "system",
            "content": f"""你是一个信息提取专家。请从文本中提取所有联系信息，按照以下 JSON 格式返回：
{json.dumps(schema, ensure_ascii=False)}

注意：
- 如果某个字段没有信息，不要包含该字段
- phone 字段应该是标准化的电话号码格式
- email 字段应该是有效的邮箱地址"""
        },
        {
            "role": "user",
            "content": f"请从以下文本中提取联系信息：\n\n{text}"
        }
    ],
    response_format={"type": "json_object"}
)

result = json.loads(completion.choices[0].message.content)
print(f"提取到 {result['total_count']} 个联系人")
for contact in result["contacts"]:
    print(f"姓名: {contact['name']}")
    if "phone" in contact:
        print(f"电话: {contact['phone']}")
```

<a id="实践建议"></a>

<a id="glm_so_tips"></a>

### 实践建议

-   Schema 设计：字段名称和类型清晰明确，包含必要的验证规则，并考虑后续扩展。从简单结构开始逐步增加复杂度，为关键字段提供详细描述和示例。
-   错误处理：结合 Schema 校验与业务逻辑校验，准备简化的备用 Schema 作为降级方案，并记录详细错误日志。
-   输出自然性：JSON 模式要求模型严格按格式输出，复杂场景下可能影响回答的自然性，请在功能性与用户体验之间取得平衡。

<a id="其它功能"></a>

<a id="d062ed0e4d5fe"></a>

## 其它功能

<table><thead><tr><th><strong>模型</strong></th><th><p><a href="../../model-experience/text-generation-model/multi-round-conversation.md">多轮对话</a></p></th><th><p><a href="../../model-experience/text-generation-model/tool-calls/qwen-function-calling.md#dd5a3dca390k9">Function Calling</a></p></th><th><p><a href="#glm_so_title">结构化输出</a></p></th><th><p><a href="../../model-experience/text-generation-model/tool-calls/web-search.md">联网搜索</a></p></th><th><p><a href="../../model-experience/text-generation-model/partial-mode.md">前缀续写</a></p></th><th><p><a href="../../model-experience/text-generation-model/context-cache.md">上下文缓存</a></p></th><th><p><a href="https://docs.bigmodel.cn/cn/guide/start/concept-param#reasoning_effort"><strong>思考深度控制</strong></a></p></th></tr></thead><tbody><tr><td><p>ZHIPU/GLM-5.4</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p><blockquote><p>reasoning_effort</p></blockquote></td></tr><tr><td><p>ZHIPU/GLM-5.3</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p><blockquote><p>reasoning_effort</p></blockquote></td></tr><tr><td><p>ZHIPU/GLM-5.3-Flash</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p><blockquote><p>reasoning_effort</p></blockquote></td></tr><tr><td><p>ZHIPU/GLM-5.3-FlashX</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p><blockquote><p>reasoning_effort</p></blockquote></td></tr><tr><td><p>ZHIPU/GLM-5.2</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p><blockquote><p>仅非思考模式</p></blockquote></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p><blockquote><p>reasoning_effort</p></blockquote></td></tr><tr><td><p>ZHIPU/GLM-5.1</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p><blockquote><p>仅非思考模式</p></blockquote></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>不支持</p></td></tr><tr><td><p>ZHIPU/GLM-5</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>支持</p><blockquote><p>仅非思考模式</p></blockquote></td><td><p>不支持</p></td><td><p>支持</p></td><td><p>支持</p></td><td><p>不支持</p></td></tr></tbody></table>

上下文缓存类型为隐式缓存，自动开启，与阿里云百炼的[隐式缓存](../../model-experience/text-generation-model/context-cache.md)服务有以下不同：

-   缓存最少 Token 数为 512（百炼为 1024）。

<a id="参数默认值"></a>

<a id="5c21b5ebd7so8"></a>

## 参数默认值

| 模型 | enable\_thinking | temperature | top\_p | top\_k | repetition\_penalty |
| --- | --- | --- | --- | --- | --- |
| ZHIPU/GLM-5.4 | true（不可关闭） | 1.0 | 0.95 | \- | \- |
| ZHIPU/GLM-5.3 | true（不可关闭） | 1.0 | 0.95 | \- | \- |
| ZHIPU/GLM-5.3-Flash | true（不可关闭） | 1.0 | 0.95 | \- | \- |
| ZHIPU/GLM-5.3-FlashX | true（不可关闭） | 1.0 | 0.95 | \- | \- |
| ZHIPU/GLM-5.2 | true | 1.0 | 0.95 | \- | \- |
| ZHIPU/GLM-5.1 | true | 1.0 | 0.95 | \- | \- |
| ZHIPU/GLM-5 | true | 1.0 | 0.95 | \- | \- |

\-表示没有默认值，也不支持设置。

<a id="模型列表与计费"></a>

<a id="a1208aad3d0k8"></a>

## 模型列表与计费

GLM 系列模型是智谱AI专为智能体设计的混合推理模型，提供思考与非思考两种模式，其中 ZHIPU/GLM-5.4、ZHIPU/GLM-5.3、ZHIPU/GLM-5.3-Flash 与 ZHIPU/GLM-5.3-FlashX 仅支持思考模式，ZHIPU/GLM-5.4、ZHIPU/GLM-5.3-Flash 与 ZHIPU/GLM-5.3-FlashX 还原生支持图像、视频与文件输入。

模型上下文长度与价格信息请参见[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)。

按照模型的输入与输出 Token 计费。

> 思考模式下，思维链按照输出 Token 计费。

<a id="错误码"></a>

<a id="2048aa1f92x46"></a>

## 错误码

如果执行报错，请参见[错误码](../../../model-api-reference/preparations/error-code.md)进行解决。

以下为智谱独有的业务错误码。HTTP 错误码与百炼通用错误码一致，请参见上述链接。

<table><thead><tr><th><p><strong>错误分类</strong></p></th><th><p><strong>错误码</strong></p></th><th><p><strong>错误信息</strong></p></th></tr></thead><tbody><tr><td><p>基础错误</p></td><td><p>500</p></td><td><p>内部错误</p></td></tr><tr><td rowspan="6"><p>身份验证错误</p></td><td><p>1000</p></td><td><p>身份验证失败</p></td></tr><tr><td><p>1001</p></td><td><p>Header 中未收到 Authentication 参数，无法进行身份验证</p></td></tr><tr><td><p>1002</p></td><td><p>Authentication Token 非法，请确认 Authentication Token 正确传递</p></td></tr><tr><td><p>1003</p></td><td><p>Authentication Token 已过期，请重新生成/获取</p></td></tr><tr><td><p>1004</p></td><td><p>通过 Authentication Token 的验证失败</p></td></tr><tr><td><p>1100</p></td><td><p>账户读写</p></td></tr><tr><td rowspan="6"><p>账户错误</p></td><td><p>1110</p></td><td><p>您的账户当前处于非活动状态。请检查账户信息</p></td></tr><tr><td><p>1111</p></td><td><p>您的账户不存在</p></td></tr><tr><td><p>1112</p></td><td><p>您的账户已被锁定，请联系客服解锁</p></td></tr><tr><td><p>1113</p></td><td><p>您的账户已欠费，请充值后重试</p></td></tr><tr><td><p>1120</p></td><td><p>无法成功访问您的账户，请稍后重试</p></td></tr><tr><td><p>1121</p></td><td><p>账户存违规行为，账号已被锁定</p></td></tr><tr><td rowspan="14"><p>API 调用错误</p></td><td><p>1200</p></td><td><p>API 调用错误</p></td></tr><tr><td><p>1210</p></td><td><p>API 调用参数有误，请检查文档</p></td></tr><tr><td><p>1211</p></td><td><p>模型不存在，请检查模型代码</p></td></tr><tr><td><p>1212</p></td><td><p>当前模型不支持 <code>${method}</code> 调用方式</p></td></tr><tr><td><p>1213</p></td><td><p>未正常接收到 <code>${field}</code> 参数</p></td></tr><tr><td><p>1214</p></td><td><p><code>${field}</code> 参数非法。请检查文档</p></td></tr><tr><td><p>1215</p></td><td><p><code>${field1}</code> 与 <code>${field2}</code> 不能同时设置，请检查文档</p></td></tr><tr><td><p>1220</p></td><td><p>您无权访问 <code>${API_name}</code></p></td></tr><tr><td><p>1221</p></td><td><p>API <code>${API_name}</code> 已下线</p></td></tr><tr><td><p>1222</p></td><td><p>API <code>${API_name}</code> 不存在</p></td></tr><tr><td><p>1230</p></td><td><p>API 调用流程出错</p></td></tr><tr><td><p>1231</p></td><td><p>您已有请求：<code>${request_id}</code></p></td></tr><tr><td><p>1234</p></td><td><p>网络错误，错误id：<code>${error_id}</code>，请联系客服</p></td></tr><tr><td><p>1261</p></td><td><p>Prompt 超长</p></td></tr><tr><td rowspan="12"><p>API 策略阻止错误</p></td><td><p>1300</p></td><td><p>API 调用被策略阻止</p></td></tr><tr><td><p>1301</p></td><td><p>系统检测到输入或生成内容可能包含不安全或敏感内容，请您避免输入易产生敏感内容的提示语，感谢您的配合</p></td></tr><tr><td><p>1302</p></td><td><p>您当前使用该 API 的并发数过高，请降低并发，或联系客服增加限额</p></td></tr><tr><td><p>1303</p></td><td><p>您当前使用该 API 的频率过高，请降低频率，或联系客服增加限额</p></td></tr><tr><td><p>1304</p></td><td><p>该 API 已达今日调用次数限额，如有更多需求，请联系客服购买</p></td></tr><tr><td><p>1305</p></td><td><p>该 API 已触发流量限制</p></td></tr><tr><td><p>1308</p></td><td><p>已达到 <code>${number}</code> <code>${unit}</code> 的使用上限。您的限额将在 <code>${next_flush_time}</code> 重置</p></td></tr><tr><td><p>1309</p></td><td><p>您的 GLM Coding Plan 套餐已到期，暂无法使用，前往官方续订后即可恢复 <a href="https://bigmodel.cn/claude-code"><strong></strong></a><strong><a href="https://bigmodel.cn/claude-code">https://bigmodel.cn/claude-code</a></strong></p></td></tr><tr><td><p>1310</p></td><td><p>您已达到每周/每月使用上限，您的限额将在 <code>${next_flush_time}</code> 重置</p></td></tr><tr><td><p>1311</p></td><td><p>当前订阅套餐暂未开放<code>${model_name}</code>权限</p></td></tr><tr><td><p>1312</p></td><td><p>该模型当前访问量过大，请您稍后再试，或切换其他模型如 <code>${model_name}</code> 等</p></td></tr><tr><td><p>1313</p></td><td><p>您的账户当前使用模式不符合公平使用策略，请求频率已受到限制。详情请参阅《条款与协议-订阅及自动续费协议》，如需恢复请前往个人中心-编程套餐总览-顶部申请解除限制</p></td></tr></tbody></table>

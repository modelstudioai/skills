---
source_url: https://help.aliyun.com/zh/model-studio/partial-mode
---

# 指定前缀续写（Partial Mode）

在代码补全、文本续写等场景中，需要模型从已有的文本片段（前缀）开始继续生成。Partial Mode 可提供精确控制能力，确保模型输出的内容紧密衔接提供的前缀，提升生成结果的准确性与可控性。

<a id="使用方式"></a>

<a id="58ebaacdab084"></a>

## 使用方式

需在`messages` 数组中将最后一条消息的 `role` 设置为 `assistant`，并在其 `content` 中提供前缀，在此消息中设置参数 `"partial": true`。`messages`格式如下：

<a id="code-block"></a>

```json
[
    {
        "role": "user",
        "content": "请补全这个斐波那契函数，勿添加其它内容"
    },
    {
        "role": "assistant",
        "content": "def calculate_fibonacci(n):\n    if n <= 1:\n        return n\n    else:\n",
        "partial": true
    }
]
```

模型会以前缀内容为起点开始生成。

<a id="支持的模型"></a>

<a id="328f4c1bcblbq"></a>

## 支持的模型

-   **文本生成模型**
    -   Qwen4-Max 系列：`qwen4-max`
    -   千问Max（非思考模式）：Qwen3.8-Max系列、Qwen3.7-Max系列、Qwen3.6-Max系列、Qwen3-Max系列、Qwen-Max系列
    -   千问Plus（非思考模式）：Qwen3.7-Plus系列、Qwen3.6-Plus系列、Qwen3.5-Plus系列、Qwen-Plus系列
    -   千问Flash（非思考模式）：Qwen3.7-Flash系列、Qwen3.6-Flash系列、Qwen3.5-Flash系列、Qwen-Flash系列
    -   千问Coder：Qwen3-Coder系列、Qwen2.5-Coder系列、Qwen-Coder系列
    -   千问Turbo（非思考模式）：Qwen-Turbo系列
    -   Qwen3.6开源系列（非思考模式）
    -   Qwen3.5开源系列（非思考模式）
    -   Qwen3开源系列（非思考模式）
    -   Qwen2.5开源系列
    -   千问Math：Qwen-Math系列、Qwen2.5-Math系列
    -   DeepSeek（硅基流动部署）：siliconflow/deepseek-v3.1-terminus（非思考模式）、siliconflow/deepseek-v3-0324
    -   DeepSeek（快手万擎部署）：vanchin/deepseek-v3.2-think
    -   Ling（蚂蚁数科部署）：antdigital/Ling-3.1-flash、antdigital/ling-3.2-air
-   **多模态模型**
    -   千问VL：Qwen3-VL-Plus系列、Qwen3-VL-Flash系列、Qwen-VL-Max系列、Qwen-VL-Plus系列
    -   Qwen3-VL 开源系列（非思考模式）
    -   Kimi（月之暗面部署）：kimi/kimi-k3.1-pro、kimi/kimi-k3.1-pro-highspeed、kimi/kimi-k3、kimi/kimi-k2.6、kimi/kimi-k2.5

kimi/kimi-k2.6 将于 2027 年 1 月 1 日下线。[查看迁移建议](../../../product-updates/release-notes/model-depreciation.md#cn2027jan01h)

<a id="快速开始"></a>

<a id="60fff25d07fxh"></a>

## 快速开始

<a id="前提条件"></a>

<a id="c2bea40642i3t"></a>

### 前提条件

已[获取与配置 API Key](../../../model-api-reference/preparations/get-api-key.md)并 [配置API Key到环境变量](https://help.aliyun.com/zh/model-studio/configure-api-key-through-environment-variables)。如果通过 OpenAI SDK 或 DashScope SDK 进行调用，需要[安装SDK](../../../model-api-reference/preparations/install-sdk.md)。如果您是子业务空间的成员，请确保超级管理员已为该业务空间进行 [模型授权操作](https://help.aliyun.com/zh/model-studio/model-authentication-instructions)。

> **说明**
>
> 暂不支持 DashScope Java SDK。

<a id="示例代码"></a>

<a id="a541527c04net"></a>

### 示例代码

代码补全是 Partial Mode 的核心应用场景。以下示例演示如何补全一个 Python 函数。

<a id="sec-tabs"></a>

<a id="openai兼容"></a>

<a id="openai兼容-h4"></a>

#### OpenAI兼容

<a id="sec-tabs-2"></a>

<a id="python"></a>

<a id="python-h4"></a>

#### Python

<a id="code-block-2"></a>

```python
import os
from openai import OpenAI

# 1. 初始化客户端
client = OpenAI(
    # 若没有配置环境变量，请将下行替换为：api_key="sk-xxx"
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 2. 定义需要补全的代码前缀
prefix = """def calculate_fibonacci(n):
    if n <= 1:
        return n
    else:
"""

# 3. 发起 Partial Mode 请求
# 注意：messages 数组的最后一条消息 role 为 "assistant"，并包含 "partial": True
completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[
        {"role": "user", "content": "请补全这个斐波那契函数，勿添加其它内容"},
        {"role": "assistant", "content": prefix, "partial": True},
    ],
)

# 4. 手动拼接前缀和模型生成的内容
generated_code = completion.choices[0].message.content
complete_code = prefix + generated_code

print(complete_code)
```

<a id="6ed0327d83m2l"></a>

### 返回结果

<a id="code-block-3"></a>

```text
def calculate_fibonacci(n):
    if n <= 1:
        return n
    else:
        return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)
```

<a id="node-js"></a>

<a id="node-js-h4"></a>

#### Node.js

<a id="code-block-4"></a>

```javascript
import OpenAI from "openai";

const openai = new OpenAI({
    // 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：apiKey: "sk-xxx",
    // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    apiKey: process.env.DASHSCOPE_API_KEY,
    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
});

// 定义需要补全的代码前缀
const prefix = `def calculate_fibonacci(n):
    if n <= 1:
        return n
    else:
`;

const completion = await openai.chat.completions.create({
    model: "qwen4-max",  // 使用代码模型
    messages: [
        { role: "user", content: "请补全这个斐波那契函数，勿添加其它内容" },
        { role: "assistant", content: prefix, partial: true }
    ],
});

// 手动拼接前缀和模型生成的内容
const generatedCode = completion.choices[0].message.content;
const completeCode = prefix + generatedCode;

console.log(completeCode);
```

<a id="curl"></a>

<a id="curl-h4"></a>

#### curl

<a id="code-block-5"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "qwen4-max",
    "messages": [
        {
            "role": "user",
            "content": "请补全这个斐波那契函数，勿添加其它内容"
        },
        {
            "role": "assistant",
            "content": "def calculate_fibonacci(n):\n    if n <= 1:\n        return n\n    else:\n",
            "partial": true
        }
    ]
}'
```

<a id="ab26bb18419lu"></a>

### 返回结果

以下为 `qwen3.8-max` 的返回示例，用于说明响应字段。

<a id="code-block-6"></a>

```json
{
    "choices": [
        {
            "message": {
                "content": "        return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)",
                "role": "assistant"
            },
            "finish_reason": "stop",
            "index": 0,
            "logprobs": null
        }
    ],
    "object": "chat.completion",
    "usage": {
        "prompt_tokens": 48,
        "completion_tokens": 19,
        "total_tokens": 67,
        "prompt_tokens_details": {
            "cached_tokens": 0,
            "text_tokens": 48
        },
        "completion_tokens_details": {
            "reasoning_tokens": 0,
            "text_tokens": 19
        }
    },
    "created": 1756800231,
    "system_fingerprint": null,
    "model": "qwen3.8-max",
    "id": "chatcmpl-d103b1cf-4bda-942f-92d6-d7ecabfeeccb"
}
```

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

<a id="sec-tabs-3"></a>

<a id="python-2"></a>

<a id="python-2-h4"></a>

#### Python

<a id="code-block-7"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：api_key="sk-xxx",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
messages = [
    {
        "role": "user",
        "content": "请补全这个斐波那契函数，勿添加其它内容"
    },
    {
        "role": "assistant",
        "content": "def calculate_fibonacci(n):\n    if n <= 1:\n        return n\n    else:\n",
        "partial": True
    }
]
response = client.chat.completions.create(
    model='qwen4-max',
    messages=messages,
)

# 手动拼接前缀和模型生成的内容
prefix = "def calculate_fibonacci(n):\n    if n <= 1:\n        return n\n    else:\n"
generated_code = response.choices[0].message.content
complete_code = prefix + generated_code

print(complete_code)
```

<a id="f33d94def6wpi"></a>

### 返回结果

<a id="code-block-8"></a>

```text
def calculate_fibonacci(n):
    if n <= 1:
        return n
    else:
        return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)
```

<a id="curl-2"></a>

<a id="curl-2-h4"></a>

#### curl

<a id="code-block-9"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/text-generation/generation" \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "qwen-max",
    "input":{
        "messages":[
            {
                "role": "user",
                "content": "请补全这个斐波那契函数，勿添加其它内容"
            },
            {
                "role": "assistant",
                "content": "def calculate_fibonacci(n):\n    if n <= 1:\n        return n\n    else:\n",
                "partial": true
            }
        ]
    },
    "parameters": {
        "result_format": "message"
    }
}'
```

<a id="a1861c4e9fbnf"></a>

### 返回结果

<a id="code-block-10"></a>

```json
{
    "output": {
        "choices": [
            {
                "message": {
                    "content": "        return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)",
                    "role": "assistant"
                },
                "finish_reason": "stop"
            }
        ]
    },
    "usage": {
        "total_tokens": 62,
        "output_tokens": 19,
        "input_tokens": 43,
        "prompt_tokens_details": {
            "cached_tokens": 0
        }
    },
    "request_id": "9bcaa365-95f7-945b-8857-ea530fc45620"
}
```

<a id="使用示例"></a>

<a id="f14bb4bec2zrb"></a>

## 使用示例

<a id="传入图片或视频"></a>

<a id="e536774f1fifw"></a>

### 传入图片或视频

千问VL模型支持在输入图像、视频数据时进行前缀续写，可应用于产品介绍、社交媒体内容创作、新闻稿生成、创意文案等场景。

<a id="sec-tabs-4"></a>

<a id="openai兼容-2"></a>

<a id="openai兼容-2-h4"></a>

#### OpenAI兼容

<a id="sec-tabs-5"></a>

<a id="python-3"></a>

<a id="python-3-h4"></a>

#### Python

<a id="code-block-11"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    # 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：api_key="sk-xxx",
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen3-vl-plus",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": {
                        "url": "https://img.alicdn.com/imgextra/i3/O1CN01zFX2Bs1Q0f9pESgPC_!!6000000001914-2-tps-450-450.png"
                    },
                },
                {"type": "text", "text": "我要发社交媒体，请帮我想一下文案。"},
            ],
        },
        {
            "role": "assistant",
            "content": "今天发现了一家宝藏咖啡馆",
            "partial": True,
        },
    ],
)
print(completion.choices[0].message.content)
```

<a id="45f0f80297qx0"></a>

### 返回结果

<a id="code-block-12"></a>

```text
，这款提拉米苏简直是味蕾的享受！每一口都能感受到咖啡与奶油的完美融合，幸福感爆棚～ #美食分享 #提拉米苏 #咖啡时光

希望你喜欢这个文案！如果有任何修改需求，请随时告诉我。
```

<a id="node-js-2"></a>

<a id="node-js-2-h4"></a>

#### Node.js

<a id="code-block-13"></a>

```javascript
import OpenAI from "openai";

const openai = new OpenAI({
    // 若没有配置环境变量，请用百炼API Key将下行替换为：apiKey: "sk-xxx"
    // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    apiKey: process.env.DASHSCOPE_API_KEY,
    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
});

async function main() {
    const response = await openai.chat.completions.create({
        model: "qwen3-vl-plus",
        messages: [
            {
                role: "user",
                content: [
                    {
                        type: "image_url",
                        image_url: {
                            "url": "https://img.alicdn.com/imgextra/i3/O1CN01zFX2Bs1Q0f9pESgPC_!!6000000001914-2-tps-450-450.png"
                        }
                    },
                    {
                        type: "text",
                        text: "我要发社交媒体，请帮我想一下文案。"
                    }
                ]
            },
            {
                role: "assistant",
                content: "今天发现了一家宝藏咖啡馆",
                "partial": true
            }
        ]
    });
    console.log(response.choices[0].message.content);
}

main();
```

<a id="curl-3"></a>

<a id="curl-3-h4"></a>

#### curl

<a id="code-block-14"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions' \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
  "model": "qwen3-vl-plus",
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "image_url",
          "image_url": {
            "url": "https://img.alicdn.com/imgextra/i3/O1CN01zFX2Bs1Q0f9pESgPC_!!6000000001914-2-tps-450-450.png"
          }
        },
        {
          "type": "text",
          "text": "我要发社交媒体，请帮我想一下文案。"
        }
      ]
    },
    {
      "role": "assistant",
      "content": "今天发现了一家宝藏咖啡馆",
      "partial": true
    }
  ]
}'
```

<a id="fd4d32e17fm9x"></a>

### 返回结果

<a id="code-block-15"></a>

```json
{
    "choices": [
        {
            "message": {
                "content": "，这款提拉米苏简直是味蕾的享受！每一口都是咖啡与奶油的完美融合，幸福感爆棚～ #美食分享 #提拉米苏 #咖啡时光\n\n希望你喜欢这个文案！如果有任何修改需求，请随时告诉我。",
                "role": "assistant"
            },
            "finish_reason": "stop",
            "index": 0,
            "logprobs": null
        }
    ],
    "object": "chat.completion",
    "usage": {
        "prompt_tokens": 282,
        "completion_tokens": 56,
        "total_tokens": 338,
        "prompt_tokens_details": {
            "cached_tokens": 0
        }
    },
    "created": 1756802933,
    "system_fingerprint": null,
    "model": "qwen3-vl-plus",
    "id": "chatcmpl-5780cbb7-ebae-9c63-b098-f8cc49e321f0"
}
```

<a id="dashscope-2"></a>

<a id="dashscope-2-h4"></a>

#### DashScope

<a id="sec-tabs-6"></a>

<a id="python-4"></a>

<a id="python-4-h4"></a>

#### Python

<a id="code-block-16"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = [
    {
        "role": "user",
        "content": [
            {
                "image": "https://img.alicdn.com/imgextra/i3/O1CN01zFX2Bs1Q0f9pESgPC_!!6000000001914-2-tps-450-450.png"
            },
            {"text": "我要发社交媒体，请帮我想一下文案。"},
        ],
    },
    {"role": "assistant", "content": "今天发现了一家宝藏咖啡馆", "partial": True},
]

response = client.multimodal.chat.create(
    model="qwen3-vl-plus",
    messages=messages
)

print(response.choices[0].message.content)
```

<a id="dd04b869f5evu"></a>

### 返回结果

<a id="code-block-17"></a>

```text
，这款提拉米苏简直是味蕾的享受！每一口都能感受到咖啡与奶油的完美融合，幸福感爆棚～ #美食分享 #提拉米苏 #咖啡时光

希望你喜欢这个文案！如果有任何修改需求，请随时告诉我。
```

<a id="curl-4"></a>

<a id="curl-4-h4"></a>

#### curl

<a id="code-block-18"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
# === 执行时请删除该注释 ===
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H 'Content-Type: application/json' \
-d '{
    "model": "qwen3-vl-plus",
    "input":{
        "messages":[
            {"role": "user",
             "content": [
               {"image": "https://img.alicdn.com/imgextra/i3/O1CN01zFX2Bs1Q0f9pESgPC_!!6000000001914-2-tps-450-450.png"},
               {"text": "我要发社交媒体，请帮我想一下文案。"}]
            },
            {"role": "assistant",
             "content": "今天发现了一家宝藏咖啡馆",
             "partial": true
            }
        ]
    }
}'
```

<a id="ca2efa6dc0p3t"></a>

### 返回结果

<a id="code-block-19"></a>

```json
{
    "output": {
        "choices": [
            {
                "message": {
                    "content": [
                        {
                            "text": "，这款提拉米苏简直是味蕾的享受！每一口都能感受到咖啡与奶油的完美融合，幸福感爆棚～ #美食分享 #提拉米苏 #咖啡时光\n\n希望你喜欢这个文案！如果有任何修改需求，请随时告诉我。"
                        }
                    ],
                    "role": "assistant"
                },
                "finish_reason": "stop"
            }
        ]
    },
    "usage": {
        "total_tokens": 339,
        "input_tokens_details": {
            "image_tokens": 258,
            "text_tokens": 24
        },
        "output_tokens": 57,
        "input_tokens": 282,
        "output_tokens_details": {
            "text_tokens": 57
        },
        "image_tokens": 258
    },
    "request_id": "c741328c-23dc-9286-bfa7-626a4092ca09"
}
```

<a id="基于不完整输出进行续写"></a>

<a id="8cc28acfd7a91"></a>

### 基于不完整输出进行续写

如果大模型返回不完整的内容，可使用 Partial Mode 对不完整的内容续写，使其语义完整。大模型可能返回不完整内容的情况：

-   `max_tokens`参数设置过小，使模型返回被截断的内容。
    
-   非流式输出触发超时，已生成的内容不完整。
    
    > 超时不再报错，而是将已生成内容返回，详情参见[如何处理模型超时的情况](text-generation.md#11241147efwpm)。
    

<a id="sec-tabs-7"></a>

<a id="openai兼容-3"></a>

<a id="openai兼容-3-h4"></a>

#### OpenAI兼容

<a id="sec-tabs-8"></a>

<a id="python-5"></a>

<a id="python-5-h4"></a>

#### Python

<a id="code-block-20"></a>

```python
import os
from openai import OpenAI

# 初始化客户端
client = OpenAI(
    # 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：api_key="sk-xxx",
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

def chat_completion(messages,max_tokens=None):
    response = client.chat.completions.create(
        model="qwen-plus",
        messages=messages,
        max_tokens=max_tokens
    )
    print(f"###停止生成原因：{response.choices[0].finish_reason}")

    return response.choices[0].message.content

# 使用示例
messages = [{"role": "user", "content": "请写一个短篇科幻故事"}]

# 第一轮调用，设置max_tokens为40
first_content = chat_completion(messages, max_tokens=40)
print(first_content)
# 将第一轮的响应加入到assistant message，并设置partial=True
messages.append({"role": "assistant", "content": first_content, "partial": True})

# 第二轮调用
second_content = chat_completion(messages)
print("###完整内容：")
print(first_content+second_content)
```

<a id="90746617c1jlw"></a>

### 返回结果

停止生成原因为`length`表示触发了`max_tokens`的限制；停止生成原因为`stop`表示大模型生成自然结束，或触发了`stop`参数。

<a id="code-block-21"></a>

```text
###停止生成原因：length
**《记忆的尽头》**

在遥远的未来，地球早已不再适合人类居住。大气层被污染，海洋干涸，城市变成了废墟。人类被迫迁移到一颗名为“
###停止生成原因：stop
###完整内容：
**《记忆的尽头》**

在遥远的未来，地球早已不再适合人类居住。大气层被污染，海洋干涸，城市变成了废墟。人类被迫迁移到一颗名为“伊甸星”的宜居星球，那里有蔚蓝的天空、清新的空气和无尽的资源。

然而，伊甸星并非真正的天堂。它没有人类的历史，没有过去，也没有记忆。

......

**“如果我们忘记了自己是谁，我们还算是人类吗？”**

——完——
```

<a id="node-js-3"></a>

<a id="node-js-3-h4"></a>

#### Node.js

<a id="code-block-22"></a>

```javascript
import OpenAI from "openai";

const openai = new OpenAI({
    // 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：apiKey: "sk-xxx",
    // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    apiKey: process.env.DASHSCOPE_API_KEY,
    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的URL不同。
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
});

async function chatCompletion(messages, maxTokens = null) {
    const completion = await openai.chat.completions.create({
        model: "qwen-plus",
        messages: messages,
        max_tokens: maxTokens
    });

    console.log(`###停止生成原因：${completion.choices[0].finish_reason}`);
    return completion.choices[0].message.content;
}

// 使用示例
async function main() {
    let messages = [{"role": "user", "content": "请写一个短篇科幻故事"}];

    try {
        // 第一轮调用，设置max_tokens为40
        const firstContent = await chatCompletion(messages, 40);
        console.log(firstContent);

        // 将第一轮的响应加入到assistant message，并设置partial=true
        messages.push({"role": "assistant", "content": firstContent, "partial": true});

        // 第二轮调用
        const secondContent = await chatCompletion(messages);
        console.log("###完整内容：");
        console.log(firstContent + secondContent);

    } catch (error) {
        console.error('执行出错:', error);
    }
}

// 运行示例
main();
```

<a id="dashscope-3"></a>

<a id="dashscope-3-h4"></a>

#### DashScope

<a id="sec-tabs-9"></a>

<a id="python-6"></a>

<a id="python-6-h4"></a>

#### Python

<a id="e18d14fdf27jh"></a>

### 示例代码

<a id="code-block-23"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将 {WorkspaceId} 替换为您的百炼业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：api_key="sk-xxx",
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

def chat_completion(messages, max_tokens=None):
    response = client.chat.completions.create(
        model='qwen-plus',
        messages=messages,
        max_tokens=max_tokens,
    )

    print(f"###停止生成原因：{response.choices[0].finish_reason}")
    return response.choices[0].message.content

# 使用示例
messages = [{"role": "user", "content": "请写一个短篇科幻故事"}]

# 第一轮调用，设置max_tokens为40
first_content = chat_completion(messages, max_tokens=40)
print(first_content)

# 将第一轮的响应加入到assistant message，并设置partial=True
messages.append({"role": "assistant", "content": first_content, "partial": True})

# 第二轮调用
second_content = chat_completion(messages)
print("###完整内容：")
print(first_content + second_content)
```

<a id="b5c72ffd2538t"></a>

### 返回结果

<a id="code-block-24"></a>

```text
###停止生成原因：length
标题：**《时间折纸》**

---

公元2179年，人类终于掌握了时间旅行的技术。但这项技术并不是通过庞大的机器或复杂的能量场实现的，而是一
###停止生成原因：stop
###完整内容：
标题：**《时间折纸》**

---

公元2179年，人类终于掌握了时间旅行的技术。但这项技术并不是通过庞大的机器或复杂的能量场实现的，而是一张纸。

一张能折叠时间的纸。

它被称为“时间折纸”，由一种来自外星文明的未知物质制成。科学家们无法解释它的原理，只知道，只要在纸上画出某个场景，再进行特定的折叠方式，就能打开一扇通往过去或未来的门。

......

“你不是时间的钥匙，只是提醒我们，未来，始终掌握在我们手中。”

然后，我把它撕成了碎片。

---

**（完）**
```

<a id="计费说明"></a>

<a id="cb47a9c60265k"></a>

## 计费说明

根据请求的输入 Token 和输出 Token 计费。前缀部分作为输入 Token。

<a id="错误码"></a>

<a id="e592dd2ca4qfl"></a>

## 错误码

如果模型调用失败并返回报错信息，请参见[错误码](../../../model-api-reference/preparations/error-code.md)进行解决。

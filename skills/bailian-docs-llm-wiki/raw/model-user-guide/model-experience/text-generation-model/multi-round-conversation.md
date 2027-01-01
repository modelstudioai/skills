---
source_url: https://help.aliyun.com/zh/model-studio/multi-round-conversation
---

# 多轮对话

在多轮对话中，模型可以结合上下文理解用户的追问，并根据补充的信息调整回答。

<a id="在服务端管理对话状态"></a>

<a id="manage-conversation-state"></a>

## 在服务端管理对话状态

调用 **Responses API** 生成回复时，可以传入上一轮的响应 ID 继续对话。也可以先用 **Conversations API** 创建会话，由服务端自动保存对话历史。之后每轮都用同一个会话 ID，无需记录最新的响应 ID。

用 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 设置 `DASHSCOPE_API_KEY` 环境变量，用同地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。

<a id="用响应-id-继续对话"></a>

<a id="393ed51341wq3"></a>

### 用响应 ID 继续对话

把上一轮的 `response.id` 传给 `previous_response_id`，本轮的 `input` 只传新问题。

previous\_response\_id

<a id="multi-turn-by-id-language"></a>

PythonNode.jscurl

<a id="code-block"></a>

```python
import os
import time
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

first = client.responses.create(
    model="qwen4-max", input="上衣 55 元，背带裤 119 元，一共多少钱？"
)
print(first.output_text)

time.sleep(0.3)
second = client.responses.create(
    model="qwen4-max",
    previous_response_id=first.id,
    input="再加一双 69 元的鞋呢？",
)
print(second.output_text)
```

<a id="code-block-2"></a>

```javascript
// multi-turn.mjs
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

const first = await client.responses.create({
  model: "qwen4-max",
  input: "上衣 55 元，背带裤 119 元，一共多少钱？",
});
console.log(first.output_text);

await new Promise(resolve => setTimeout(resolve, 300));
const second = await client.responses.create({
  model: "qwen4-max",
  previous_response_id: first.id,
  input: "再加一双 69 元的鞋呢？",
});
console.log(second.output_text);
```

<a id="code-block-3"></a>

```bash
# 使用 jq 提取响应 ID 和回复正文。
url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses"
answer='.output[] | select(.type == "message") | .content[] | .text'

first=$(curl -fsS "$url" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "input": "上衣 55 元，背带裤 119 元，一共多少钱？"
  }')
printf '%s' "$first" | jq -r "$answer"
id=$(printf '%s' "$first" | jq -er '.id')

sleep 0.3
curl -fsS "$url" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d @- <<EOF | jq -r "$answer"
{
  "model": "qwen4-max",
  "previous_response_id": "$id",
  "input": "再加一双 69 元的鞋呢？"
}
EOF
```

第一轮合计 174 元。第二轮只提供鞋价，模型就能算出三件商品共 243 元。

-   每次追问都使用**最近一轮响应的顶层 `id`**。使用[流式输出](stream.md)时，从 `response.completed` 事件中读取 `response.id`。
-   要让同一条规则在后续各轮生效，请在首轮的 `input` 中加入 `developer` 消息。顶层 `instructions` 只对本轮生效。
-   <a id="36eaa79f55dz7"></a>
    
    <a id="async-aio-multimodal-py-title"></a>
    
    如果首轮[传入了图片](vision.md#239ad42477toq)，用响应 ID 追问时无需重发图片。

<a id="用会话-id-继续对话"></a>

<a id="conversation-id"></a>

### 用会话 ID 继续对话

先通过 [Conversations API](../../../model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md#8c6069bd19h5p) 创建会话。之后每次调用 Responses API 时，将同一个 `conversation.id` 传给 `conversation`。服务端会将每轮的输入和输出追加到会话中。`conversation` 和 `previous_response_id` 不能同时传入。

conversation

<a id="multi-turn-conversation-language"></a>

PythonNode.js

<a id="code-block-4"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

conversation = client.conversations.create()
questions = [
    "上衣 55 元，背带裤 119 元，一共多少钱？",
    "再加一双 69 元的鞋呢？",
]
for question in questions:
    response = client.responses.create(
        model="qwen4-max",
        conversation=conversation.id,
        input=question,
    )
    print(response.output_text)
```

<a id="code-block-5"></a>

```javascript
// conversation.mjs
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

const conversation = await client.conversations.create();
const questions = [
  "上衣 55 元，背带裤 119 元，一共多少钱？",
  "再加一双 69 元的鞋呢？",
];
for (const question of questions) {
  const response = await client.responses.create({
    model: "qwen4-max",
    conversation: conversation.id,
    input: question,
  });
  console.log(response.output_text);
}
```

每个会话只保留[过去 7 天内最新的 100 个条目](../../../model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md#h2-limits)。

<a id="自行管理对话历史"></a>

<a id="5b03a2da4d9lz"></a>

## 自行管理对话历史

需要筛选或压缩历史消息时，可以自行构建下一轮的输入。追问图片内容时，请保留包含原图的用户消息。

<a id="sec-tabs"></a>

<a id="responses"></a>

<a id="responses-h4"></a>

#### Responses

将每轮的用户消息和模型返回的全部 `output` 条目依次追加到历史列表，下一轮通过 `input` 传入。示例设置了 `store=false`，服务端不保存响应。

response.output

<a id="multi-turn-history-language"></a>

PythonNode.js

<a id="code-block-6"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

history = []
questions = [
    "上衣 55 元，背带裤 119 元，一共多少钱？",
    "再加一双 69 元的鞋呢？",
]
for question in questions:
    history.append({"role": "user", "content": question})
    response = client.responses.create(
        model="qwen4-max",
        input=history,
        store=False,
    )
    history.extend(response.output)
    print(response.output_text)
```

<a id="code-block-7"></a>

```javascript
// multi-turn.mjs
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

const history = [];
const questions = [
  "上衣 55 元，背带裤 119 元，一共多少钱？",
  "再加一双 69 元的鞋呢？",
];
for (const question of questions) {
  history.push({ role: "user", content: question });
  const response = await client.responses.create({
    model: "qwen4-max",
    input: history,
    store: false,
  });
  history.push(...response.output);
  console.log(response.output_text);
}
```

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

在 `messages` 中依次保留用户的 `user` 消息和模型的 `assistant` 消息，再追加新问题。

messages

<a id="multi-turn-messages-language"></a>

PythonJavacurl

<a id="code-block-8"></a>

```python
import os
import dashscope  # DashScope Python SDK 2.x

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = []
questions = [
    "上衣 55 元，背带裤 119 元，一共多少钱？",
    "再加一双 69 元的鞋呢？",
]
for question in questions:
    messages.append({"role": "user", "content": [{"text": question}]})
    response = client.multimodal.chat.create(
        model="qwen4-max",
        messages=messages,
    )
    messages.append({"role": "assistant", "content": [{"text": response.output_text}]})
    print(response.output_text)
```

<a id="code-block-9"></a>

```java
// Main.java (DashScope Java SDK 3.x)
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.multimodal.ContentPart;
import com.alibaba.dashscope.types.multimodal.MultimodalChatCreateParams;
import com.alibaba.dashscope.types.multimodal.MultimodalMessage;
import java.util.ArrayList;
import java.util.List;
import static java.util.Collections.singletonList;

public class Main {
    public static void main(String[] args) {
        try (DashScopeClient client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            List<MultimodalMessage> messages = new ArrayList<>();
            String[] questions = {
                "上衣 55 元，背带裤 119 元，一共多少钱？",
                "再加一双 69 元的鞋呢？"
            };
            for (String question : questions) {
                messages.add(MultimodalMessage.user(singletonList(ContentPart.text(question))));
                MultimodalChatCreateParams params = MultimodalChatCreateParams.builder()
                        .model("qwen4-max")
                        .messages(messages)
                        .build();
                String answer = client.multimodal().chat().create(params).outputText();
                messages.add(MultimodalMessage.assistant(singletonList(ContentPart.text(answer))));
                System.out.println(answer);
            }
        }
    }
}
```

<a id="code-block-10"></a>

```bash
# 第二轮请求。将示例中的 174 元替换为第一轮的实际回复。
curl -fsS "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "input": {
      "messages": [
        {"role": "user", "content": [{"text": "上衣 55 元，背带裤 119 元，一共多少钱？"}]},
        {"role": "assistant", "content": [{"text": "174 元。"}]},
        {"role": "user", "content": [{"text": "再加一双 69 元的鞋呢？"}]}
      ]
    }
  }'
```

<a id="传递思考过程"></a>

<a id="9c315c95a8omt"></a>

<a id="dc6474fd70932"></a>

<a id="99842877e06av"></a>

<a id="da82a7bab1qkm"></a>

### 传递思考过程

仅传 `previous_response_id` 不会自动传递上一轮的明文思考过程。

-   使用 **Responses** 时，像上例一样保留完整的 `output`，包括其中的 `reasoning` 条目。
-   <a id="be19bb7b31t0q"></a>
    
    <a id="95245adc47m0x"></a>
    
    <a id="28a1adbca3uxu"></a>
    
    使用 **DashScope** 时，开启 `preserve_thinking`，将 `reasoning_content` 原样保留在 `assistant` 消息中，不要拼入 `content`。

模型读取的历史思考会计入输入 Token。详见[传递思考过程](deep-thinking.md#jln7docdq5et5)。

<a id="管理上下文窗口"></a>

<a id="b45721fe6484z"></a>

<a id="4e96dbe7fa5br"></a>

<a id="9703598cafzpi"></a>

## 管理上下文窗口

上下文窗口决定模型一次请求最多能处理多少个 Token。历史消息、本轮输入、模型的思考过程和最终回复都占用这个窗口。

Responses API 会为内置工具调用和推理预留空间，[输入上限约为模型上下文窗口的 80%](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#0a0bff578cg0f)。超出上限的内容会被自动截断，模型可能读不到会话中已保存的部分消息。

-   通过 `usage.input_tokens` 和 `usage.output_tokens` 查看本轮用量。通过 ID 关联的历史消息也计入输入 Token。
-   <a id="d51b7eec063kr"></a>
    
    <a id="a822cbf3deamb"></a>
    
    <a id="25bf933d7d9ix"></a>
    
    <a id="5c7f2030d560e"></a>
    
    接近输入上限时，省略 `previous_response_id` 和 `conversation`，改为[自行传入历史](#5b03a2da4d9lz)。保留最近几轮对话，将更早的内容压缩成摘要，或只检索与当前问题相关的记录。
-   <a id="46262816d855v"></a>
    
    多轮请求共用较长的前缀时，可利用[上下文缓存](context-cache.md)降低重复输入的费用。

<a id="响应-id-不可用时怎么办"></a>

<a id="efc117f59a2gm"></a>

## 响应 ID 不可用时怎么办？

-   确认传入的是响应的顶层 `id`，而非 `output` 中的消息 ID。连续发送请求时，可间隔约 300 毫秒，等待服务端保存响应。
-   响应 ID 的有效期为 7 天。如果 ID 已过期，或上一轮设置了 `store=false`，请用本地保留的历史重新发起请求，省略 `previous_response_id`。
-   如果一次请求主动传入的 `input` 超过 1,000 个条目，即使开启存储，服务端也只返回结果，不保存响应。自动关联的历史不计入此限制。详见[创建响应](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md)和[错误码](../../../model-api-reference/preparations/error-code.md)。

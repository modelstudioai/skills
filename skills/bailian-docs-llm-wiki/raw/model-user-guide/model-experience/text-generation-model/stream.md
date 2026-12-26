---
source_url: https://help.aliyun.com/zh/model-studio/stream
---

# 流式输出

应用可以逐段显示模型的回复，用户无需等待全文生成完毕。

<a id="4880e0d360hlk"></a>

回复如何逐段显示本次新增的文字

01阳光经雨滴折射和反射，

02阳光经雨滴折射和反射，分散成不同颜色，

03阳光经雨滴折射和反射，分散成不同颜色，形成彩虹。

<a id="开启流式输出"></a>

<a id="c494533e4cot6"></a>

<a id="c9d7f901b4l4q"></a>

<a id="e265f9c0b3e82"></a>

## 开启流式输出

将 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 存入环境变量 `DASHSCOPE_API_KEY`，用同一地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。

<a id="sec-tabs"></a>

<a id="openai-responses"></a>

<a id="openai-responses-h4"></a>

#### OpenAI Responses

stream=Truestream: true"stream": true

<a id="stream-responses-language"></a>

PythonNode.jscurl

<a id="code-block"></a>

```python
import os
from openai import OpenAI

url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
client = OpenAI(api_key=os.environ["DASHSCOPE_API_KEY"], base_url=url)

stream = client.responses.create(
    model="qwen4-max",
    stream=True,
    input="用一句话解释彩虹是怎么形成的。",
)

for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        print(f"\nTokens: {event.response.usage.total_tokens}")
    elif event.type in ("response.incomplete", "response.failed", "error"):
        raise RuntimeError(event.type)
```

[安装 SDK](../../../model-api-reference/preparations/install-sdk.md)

<a id="code-block-2"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

const stream = await client.responses.create({
    model: "qwen4-max",
    stream: true,
    input: "用一句话解释彩虹是怎么形成的。",
});

for await (const event of stream) {
    if (event.type === "response.output_text.delta") {
        process.stdout.write(event.delta);
    } else if (event.type === "response.completed") {
        console.log("\nTokens:", event.response.usage.total_tokens);
    } else if (["response.incomplete", "response.failed", "error"].includes(event.type)) {
        throw new Error(event.type);
    }
}
```

stream.mjs · [安装 SDK](../../../model-api-reference/preparations/install-sdk.md)

<a id="code-block-3"></a>

```bash
curl --no-buffer "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "stream": true,
    "input": "用一句话解释彩虹是怎么形成的。"
  }'
```

**返回片段 01**（仅展示正文字段）

<a id="code-block-4"></a>

```json
{
  "type": "response.output_text.delta",
  "delta": "阳光经雨滴折射和反射，"
}
```

只追加 `response.output_text.delta` 事件中的 `delta`。`response.reasoning_text.delta` 返回思考摘要片段，`response.output_text.done` 包含完整文本。

收到 `response.completed` 后，从 `event.response.usage` 读取用量。详见[流式事件](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#94ea60632am5g)。

<a id="openai-chat-completions"></a>

<a id="openai-chat-completions-h4"></a>

#### OpenAI Chat Completions

stream=Truestream: true"stream": true

<a id="stream-chat-language"></a>

PythonNode.jscurl

<a id="code-block-5"></a>

```python
import os
from openai import OpenAI

url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
client = OpenAI(api_key=os.environ["DASHSCOPE_API_KEY"], base_url=url)

stream = client.chat.completions.create(
    model="qwen4-max",
    stream=True,
    messages=[{"role": "user", "content": "用一句话解释彩虹是怎么形成的。"}],
    stream_options={"include_usage": True},
)

parts = []
for chunk in stream:
    if chunk.usage:
        print(f"\nTokens: {chunk.usage.total_tokens}")
    if not chunk.choices:
        continue
    text = chunk.choices[0].delta.content
    if text:
        parts.append(text)
        print(text, end="", flush=True)

answer = "".join(parts)
```

[安装 SDK](../../../model-api-reference/preparations/install-sdk.md)

<a id="code-block-6"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

const stream = await client.chat.completions.create({
    model: "qwen4-max",
    stream: true,
    messages: [{ role: "user", content: "用一句话解释彩虹是怎么形成的。" }],
    stream_options: { include_usage: true },
});

const parts = [];
for await (const chunk of stream) {
    const text = chunk.choices[0]?.delta?.content;
    if (text) {
        parts.push(text);
        process.stdout.write(text);
    }
    if (chunk.usage) console.log("\nTokens:", chunk.usage.total_tokens);
}
const answer = parts.join("");
```

stream.mjs · [安装 SDK](../../../model-api-reference/preparations/install-sdk.md)

<a id="code-block-7"></a>

```bash
curl --no-buffer "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "stream": true,
    "messages": [{"role": "user", "content": "用一句话解释彩虹是怎么形成的。"}],
    "stream_options": {"include_usage": true}
  }'
```

**返回片段 01**（仅展示正文字段）

<a id="code-block-8"></a>

```json
{"choices": [{"delta": {"content": "阳光经雨滴折射和反射，"}}]}
```

<a id="a041ab55bem9e"></a>

<a id="476b0d8764uct"></a>

<a id="aa3379a8a8m8l"></a>

<a id="8a6ac5c012uov"></a>

<a id="4f654e5617rk4"></a>

<a id="87c3604546cju"></a>

<a id="ea5bf1cf2e473"></a>

非流式调用从 `choices[0].message.content` 读取完整正文。开启流式输出后，按顺序拼接各数据块中的 `choices[0].delta.content`。如需显示思考内容，请单独拼接 `delta.reasoning_content`。

设置 `stream_options.include_usage=true` 后，最后一个数据块包含用量。此时 `choices` 为空数组，请直接读取 `usage`。使用 curl 时，`data: [DONE]` 表示流结束。详见[响应字段](../../../model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md#e98e6b7aa5nb2)。

<a id="anthropic-messages"></a>

<a id="anthropic-messages-h4"></a>

#### Anthropic Messages

stream=Truestream: true"stream": true

<a id="stream-messages-language"></a>

PythonNode.jscurl

<a id="code-block-9"></a>

```python
import os
from anthropic import Anthropic

url = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic"
client = Anthropic(api_key=os.environ["DASHSCOPE_API_KEY"], base_url=url)

stream = client.messages.create(
    model="qwen4-max",
    stream=True,
    max_tokens=4096,
    messages=[{"role": "user", "content": "用一句话解释彩虹是怎么形成的。"}],
)

for event in stream:
    if event.type == "content_block_delta" and event.delta.type == "text_delta":
        print(event.delta.text, end="", flush=True)
    elif event.type == "message_delta":
        print(f"\nOutput tokens: {event.usage.output_tokens}")
        print(f"Stop reason: {event.delta.stop_reason}")
```

`python -m pip install anthropic`

<a id="code-block-10"></a>

```javascript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
});

const stream = await client.messages.create({
    model: "qwen4-max",
    stream: true,
    max_tokens: 4096,
    messages: [{ role: "user", content: "用一句话解释彩虹是怎么形成的。" }],
});

for await (const event of stream) {
    if (event.type === "content_block_delta" && event.delta.type === "text_delta") {
        process.stdout.write(event.delta.text);
    } else if (event.type === "message_delta") {
        console.log("\nOutput tokens:", event.usage.output_tokens);
        console.log("Stop reason:", event.delta.stop_reason);
    }
}
```

stream.mjs · `npm install @anthropic-ai/sdk`

<a id="code-block-11"></a>

```bash
curl --no-buffer "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic/v1/messages" \
  -H "x-api-key: $DASHSCOPE_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "stream": true,
    "max_tokens": 4096,
    "messages": [{"role": "user", "content": "用一句话解释彩虹是怎么形成的。"}]
  }'
```

**返回片段 01**（仅展示正文字段）

<a id="code-block-12"></a>

```json
{
  "type": "content_block_delta",
  "delta": {"type": "text_delta", "text": "阳光经雨滴折射和反射，"}
}
```

收到 `content_block_delta` 时，检查 `delta.type`。仅当值为 `text_delta` 时追加 `delta.text`。`thinking_delta` 的 `delta.thinking` 是思考内容，`input_json_delta` 的 `delta.partial_json` 是工具参数片段。

从 `message_delta` 读取 `delta.stop_reason` 和 `usage.output_tokens`。本例的 `max_tokens` 包含思考和正文。`message_stop` 表示消息流结束。详见[流式事件](../../../model-api-reference/qwen-api-reference/anthropic-api-messages.md#ah1a2b3c4d5e8)。

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

stream=TruestreamCallX-DashScope-SSE: enable

<a id="stream-dash-language"></a>

PythonJavacurl

<a id="code-block-13"></a>

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

stream = client.multimodal.chat.create(
    model="qwen4-max",
    stream=True,
    messages=[{"role": "user", "content": [{"text": "用一句话解释彩虹是怎么形成的。"}]}],
)

parts = []
usage = None
for chunk in stream:
    if chunk.usage:
        usage = chunk.usage
    if not chunk.choices:
        continue
    text = chunk.choices[0].delta.content
    if text:
        parts.append(text)
        print(text, end="", flush=True)

answer = "".join(parts)
if usage:
    print(f"\nTokens: {usage.total_tokens}")
```

[安装 SDK 2.x](../../../model-api-reference/preparations/install-sdk.md)

<a id="code-block-14"></a>

```java
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversation;
import com.alibaba.dashscope.aigc.multimodalconversation.MultiModalConversationParam;
import com.alibaba.dashscope.common.MultiModalMessage;
import com.alibaba.dashscope.common.Role;
import com.alibaba.dashscope.utils.Constants;
import java.util.Collections;
import java.util.List;
import java.util.Map;

public class Main {
    public static void main(String[] args) throws Exception {
        Constants.baseHttpApiUrl = "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1";
        MultiModalMessage user = MultiModalMessage.builder()
                .role(Role.USER.getValue())
                .content(Collections.singletonList(Collections.singletonMap("text", "用一句话解释彩虹是怎么形成的。")))
                .build();
        MultiModalConversationParam param = MultiModalConversationParam.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .model("qwen4-max")
                .messages(Collections.singletonList(user))
                .incrementalOutput(true)
                .build();

        MultiModalConversation client = new MultiModalConversation();
        client.streamCall(param).blockingForEach(chunk -> {
            if (chunk.getOutput() == null || chunk.getOutput().getChoices() == null
                    || chunk.getOutput().getChoices().isEmpty()) return;
            List<Map<String, Object>> parts =
                    chunk.getOutput().getChoices().get(0).getMessage().getContent();
            if (parts == null) return;
            for (Map<String, Object> part : parts) {
                if (part.get("text") != null) System.out.print(part.get("text"));
            }
        });
    }
}
```

[安装 SDK 2.x](../../../model-api-reference/preparations/install-sdk.md)

<a id="code-block-15"></a>

```bash
curl --no-buffer "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: enable" \
  -d '{
    "model": "qwen4-max",
    "input": {
      "messages": [{"role": "user", "content": [{"text": "用一句话解释彩虹是怎么形成的。"}]}]
    },
    "parameters": {"result_format": "message", "incremental_output": true}
  }'
```

**HTTP 返回片段 01**（仅展示正文字段）

<a id="code-block-16"></a>

```json
{
  "output": {"choices": [{"message": {
    "content": [{"text": "阳光经雨滴折射和反射，"}]
  }}]}
}
```

<a id="a76aa6f5d4pzb"></a>

<a id="ed8257af27xad"></a>

<a id="4ac031f0676c1"></a>

<a id="e93608c894qfe"></a>

本例通过多模态接口发送文本。Python SDK 2.x 设置 `stream=True`，从 `choices[0].delta.content` 读取正文，从 `delta.reasoning_content` 读取思考内容。

<a id="5bf7669c0esuw"></a>

<a id="ddd53209dbzc3"></a>

Java SDK 2.x 调用 `streamCall`，HTTP 请求设置 `X-DashScope-SSE: enable`。从 `output.choices[0].message.content` 数组逐项读取 `text`。`usage` 是累计用量，取最后一次即可。详见[响应字段](../../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md#0e1c44902ea1e)。

<a id="e98db795e87q9"></a>

输入[图片或视频](vision.md#239ad42477toq)时，只要模型返回的是文本，就可以沿用上面的代码处理回复。

<a id="判断回复是否完整"></a>

## 判断回复是否完整

收到“形成彩虹。”后，继续读取数据，检查接口返回的结束原因或事件。

| API | 正常完成 | 未完成或被截断 |
| --- | --- | --- |
| OpenAI Responses | `response.completed` | `response.incomplete` |
| OpenAI Chat Completions / DashScope | `finish_reason: stop` | `finish_reason: length` |
| Anthropic Messages | `stop_reason: end_turn` | `stop_reason: max_tokens` |

-   **启用[工具调用](tool-calls/qwen-function-calling.md#953d0d7b1ahuk)时**，还要检查模型是否请求调用自定义函数。如果参数分段返回，按调用索引分别拼接，收齐后再解析 JSON。
    -   使用 OpenAI Responses 时，收到 `response.completed` 后，检查 `event.response.output` 中是否有 `type` 为 `function_call` 的项。
    -   使用 OpenAI Chat Completions 或 DashScope 时，检查 `finish_reason` 是否为 `tool_calls`。
    -   使用 Anthropic Messages 时，检查 `stop_reason` 是否为 `tool_use`。
-   <a id="efc117f59a2gm"></a>
    
    **请求被拒绝时**，根据接口返回的[错误码](../../../model-api-reference/preparations/error-code.md)排查。使用 DashScope Python SDK 2.x 时，可从 `DashScopeError` 中获取 `code` 和 `request_id`。
-   <a id="c2968a93bfqzh"></a>
    
    **连接中断时**，如果还没收到结束信号，请保留已显示的文字并标记为“回复未完成”。重试时单独显示新回复，以免重复拼接。

<a id="accordion-查看原始-sse-事件示例"></a>

查看原始 SSE 事件示例

服务端通过同一个 HTTP 连接发送一系列服务器发送事件（SSE）。SDK 示例直接显示正文，curl 通过 `--no-buffer` 逐条显示原始事件。

以下为 qwen-plus 的响应节选，省略了重复的中间事件。事件之间用空行分隔。SDK 会解析这些事件。

<a id="3434f14720siq"></a>

**OpenAI Chat Completions**

Chat Completions 先返回角色和正文，再返回结束原因。如果请求包含 `stream_options.include_usage=true`，用量块会出现在 `[DONE]` 之前。

<a id="fig-code-group"></a>

<a id="fig-code-group-普通回复-tab"></a>

普通回复

<a id="code-code-group-普通回复"></a>

```text
data: {"choices":[{"delta":{"content":"","role":"assistant"},"index":0,"logprobs":null,"finish_reason":null}],"object":"chat.completion.chunk","usage":null,"created":1726132850,"system_fingerprint":null,"model":"qwen-plus","id":"chatcmpl-428b414f-fdd4-94c6-b179-8f576ad653a8"}

data: {"choices":[{"finish_reason":null,"delta":{"content":"我是"},"index":0,"logprobs":null}],"object":"chat.completion.chunk","usage":null,"created":1726132850,"system_fingerprint":null,"model":"qwen-plus","id":"chatcmpl-428b414f-fdd4-94c6-b179-8f576ad653a8"}

...

data: {"choices":[{"finish_reason":"stop","delta":{"content":""},"index":0,"logprobs":null}],"object":"chat.completion.chunk","usage":null,"created":1726132850,"system_fingerprint":null,"model":"qwen-plus","id":"chatcmpl-428b414f-fdd4-94c6-b179-8f576ad653a8"}

data: {"choices":[],"object":"chat.completion.chunk","usage":{"prompt_tokens":22,"completion_tokens":17,"total_tokens":39},"created":1726132850,"system_fingerprint":null,"model":"qwen-plus","id":"chatcmpl-428b414f-fdd4-94c6-b179-8f576ad653a8"}

data: [DONE]
```

<a id="fig-code-group-思考模式-tab"></a>

思考模式

<a id="code-code-group-思考模式"></a>

```text
data: {"choices":[{"delta":{"content":null,"role":"assistant","reasoning_content":""},"index":0,"logprobs":null,"finish_reason":null}],"object":"chat.completion.chunk","usage":null,"created":1745485391,"system_fingerprint":null,"model":"qwen-plus","id":"chatcmpl-e2edaf2c-8aaf-9e54-90e2-b21dd5045503"}

...

data: {"choices":[{"finish_reason":"stop","delta":{"content":"","reasoning_content":null},"index":0,"logprobs":null}],"object":"chat.completion.chunk","usage":null,"created":1745485391,"system_fingerprint":null,"model":"qwen-plus","id":"chatcmpl-e2edaf2c-8aaf-9e54-90e2-b21dd5045503"}

data: {"choices":[],"object":"chat.completion.chunk","usage":{"prompt_tokens":10,"completion_tokens":360,"total_tokens":370},"created":1745485391,"system_fingerprint":null,"model":"qwen-plus","id":"chatcmpl-e2edaf2c-8aaf-9e54-90e2-b21dd5045503"}

data: [DONE]
```

在 Chat Completions 多轮对话中[保留思考过程](deep-thinking.md#jln7docdq5et5)时，将拼接好的 `reasoning_content` 写回对应的 `assistant` 消息。启用[思维链摘要与加密](cot-summary.md#streaming)后，即使正文为空，也要保存单独返回的 `encrypted_content`，下一轮原样回传。

<a id="1e0bfae0c9vk1"></a>

**DashScope**

DashScope 文本生成接口的 `id` 标识事件，`event:result` 表示结果，`:HTTP_STATUS/200` 表示 HTTP 状态，`data` 包含 JSON 数据。思考和正文分别出现在 `reasoning_content` 和 `content` 中。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-普通回复-tab"></a>

普通回复

<a id="code-code-group-2-普通回复"></a>

```text
id:1
event:result
:HTTP_STATUS/200
data:{"output":{"choices":[{"message":{"content":"我是","role":"assistant"},"finish_reason":"null"}]},"usage":{"total_tokens":27,"output_tokens":1,"input_tokens":26,"prompt_tokens_details":{"cached_tokens":0}},"request_id":"d30a9914-ac97-9102-b746-ce0cb35e3fa2"}

...

id:14
event:result
:HTTP_STATUS/200
data:{"output":{"choices":[{"message":{"content":"告诉我！","role":"assistant"},"finish_reason":"null"}]},"usage":{"total_tokens":92,"output_tokens":66,"input_tokens":26,"prompt_tokens_details":{"cached_tokens":0}},"request_id":"d30a9914-ac97-9102-b746-ce0cb35e3fa2"}

id:15
event:result
:HTTP_STATUS/200
data:{"output":{"choices":[{"message":{"content":"","role":"assistant"},"finish_reason":"stop"}]},"usage":{"total_tokens":92,"output_tokens":66,"input_tokens":26,"prompt_tokens_details":{"cached_tokens":0}},"request_id":"d30a9914-ac97-9102-b746-ce0cb35e3fa2"}
```

<a id="fig-code-group-2-思考模式-tab"></a>

思考模式

<a id="code-code-group-2-思考模式"></a>

```text
id:1
event:result
:HTTP_STATUS/200
data:{"output":{"choices":[{"message":{"content":"","reasoning_content":"嗯","role":"assistant"},"finish_reason":"null"}]},"usage":{"total_tokens":14,"input_tokens":11,"output_tokens":3},"request_id":"25d58c29-c47b-9e8d-a0f1-d6c309ec58b1"}

...

id:358
event:result
:HTTP_STATUS/200
data:{"output":{"choices":[{"message":{"content":"帮助","reasoning_content":"","role":"assistant"},"finish_reason":"null"}]},"usage":{"total_tokens":373,"input_tokens":11,"output_tokens":362},"request_id":"25d58c29-c47b-9e8d-a0f1-d6c309ec58b1"}

...

id:364
event:result
:HTTP_STATUS/200
data:{"output":{"choices":[{"message":{"content":"","reasoning_content":"","role":"assistant"},"finish_reason":"stop"}]},"usage":{"total_tokens":378,"input_tokens":11,"output_tokens":367},"request_id":"25d58c29-c47b-9e8d-a0f1-d6c309ec58b1"}
```

<a id="常见问题"></a>

<a id="5a8695c365uu1"></a>

## 常见问题

<a id="收到数据却没有正文"></a>

<a id="ae5fd8099d208"></a>

<a id="0a46d1b6d1jwu"></a>

<a id="ea1e31951foc2"></a>

<a id="为什么收到了数据却没有正文"></a>

### 收到数据却没有正文？

模型可能正在思考。只需显示答案时，等正文片段到达再更新界面。隐藏思考内容不会关闭[思考模式](deep-thinking.md#bf233b1632s0l)。

<a id="ba3b8246a48qv"></a>

<a id="24452535a8371"></a>

如果模型支持关闭思考，可在 Chat Completions 请求体中设置 `enable_thinking=false`。使用 Python 时，OpenAI SDK 传入 `extra_body={"enable_thinking": False}`，DashScope SDK 传入 `enable_thinking=False`。

<a id="为什么回复会一次性显示"></a>

### 为什么回复会一次性显示？

用示例中的 `curl --no-buffer` 直连 API。如果 curl 能逐段显示正文，请检查应用是否及时刷新输出、代理是否缓冲响应。

使用 Nginx 时，在对应的 `location` 中设置 `proxy_buffering off;`。浏览器端可以使用 `ReadableStream` 和 `TextDecoderStream` 解码数据，按 SSE 事件边界解析。

<a id="为什么回复内容会重复"></a>

<a id="为什么回复中会出现重复的内容"></a>

### 为什么回复内容会重复？

只追加新返回的正文，保留原有的空格和换行。使用 Responses 时，跳过已包含完整文本的 `response.output_text.done` 事件。

DashScope Python SDK 2.x 默认增量返回。Java SDK 使用 `incrementalOutput(true)`，HTTP 请求设置 `parameters.incremental_output=true`。如果模型支持非增量输出，且将该参数设为 `false`，每块都包含截至当前的完整文本，请用新内容替换旧内容。

<a id="为什么没有收到-token-用量"></a>

<a id="cd86a6b989bf2"></a>

### 为什么没有收到 Token 用量？

如果收到最后一段正文就断开连接，可能会漏掉用量数据。使用 OpenAI Responses 时，收到 `response.completed` 事件后再读取 `event.response.usage`。

OpenAI Chat Completions 默认不返回用量。请在请求中设置 `stream_options={"include_usage": true}`，收到 `finish_reason` 后继续读取，直到拿到 `usage`。

<a id="中途停止生成-如何计费"></a>

<a id="602f9a76a45wc"></a>

### 中途停止生成，如何计费？

流式和非流式调用均按输入和输出 Token 计费。请求中断时，输出 Token 只计算服务端收到终止请求前已生成的部分。

<a id="可以流式返回-json-吗"></a>

<a id="m9o5l2q678xi5"></a>

### 可以流式返回 JSON 吗？

可以。使用支持 [JSON Mode](qwen-structured-output.md) 的模型调用 Chat Completions 时，在提示词中要求输出 JSON，同时设置 `stream=true` 和 `response_format={"type": "json_object"}`。单个片段可能不是有效的 JSON，请在回复正常结束后解析拼接好的正文。

<a id="切换到流式输出要改哪些代码"></a>

<a id="b8d4a1f567rt4"></a>

<a id="从非流式切换到流式-需要改哪些代码"></a>

### 切换到流式输出要改哪些代码？

1.  **发送请求时**，按接口要求开启流式输出，例如设置 `stream=true` 或调用 SDK 的流式方法。
2.  **处理响应时**，循环读取事件或数据块。每收到一段正文，就把它追加到已有回复后。最后根据结束信号判断回复是否完整。

<a id="流式输出会影响回复质量吗"></a>

<a id="f2185a957fff8"></a>

### 流式输出会影响回复质量吗？

不会。流式输出只改变接收回复的方式。部分模型[仅支持流式输出](deep-thinking.md#78286fdc35hlw)。

回复较长时，建议使用流式输出。非流式调用的超时上限因地域和模型而异，至少为 300 秒。

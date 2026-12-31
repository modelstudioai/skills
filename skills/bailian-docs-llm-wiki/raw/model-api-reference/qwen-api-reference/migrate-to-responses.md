---
source_url: https://help.aliyun.com/zh/model-studio/migrate-to-responses
---

# 迁移到 Responses API

对照请求和响应示例，迁移多轮对话、函数调用、结构化输出和流式处理。

已有的 Chat Completions 应用可以按功能[逐步迁移](#migration-steps)到 [Responses API](../toolkits-and-frameworks/compatibility-with-openai-responses-api.md)。

<a id="responses-api-的优势"></a>

<a id="benefits"></a>

## Responses API 的优势

-   **简化多轮对话。** 传入已保存的响应 ID 即可继续对话，无需重复上传历史消息中的[音频或视频](../../model-user-guide/model-experience/omni-modal/qwen-omni.md#qwen38-responses)。
-   **输入灵活。** `input` 支持字符串和消息列表。可用 `developer` 消息设置[多轮对话](#conversation)的通用规则，用 `instructions` 指定本轮要求。
-   **组合内置工具。** 同时启用联网搜索和网页抓取，模型可以先搜索再阅读原文，应用无需下载和解析网页。
-   **降低重复输入的成本。** 多轮对话命中 [Session 缓存](../toolkits-and-frameworks/compatibility-with-openai-responses-api.md#example-session-cache-title)时，可降低输入费用并缩短响应时间。

<a id="功能对比"></a>

<a id="comparison"></a>

<a id="scenarios"></a>

## 功能对比

| 功能 | Responses API | Chat Completions |
| --- | --- | --- |
| [多轮对话](#conversation) | 用上一轮响应 ID 或会话 ID 继续对话 | 每轮需通过 `messages` 传入历史消息 |
| [知识库检索](../../model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) | 在 `file_search` 中指定百炼知识库 ID，模型按需检索 | 不支持直接检索百炼知识库 |
| [联网搜索与网页抓取](../../model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) | 在 `tools` 中同时启用 `web_search` 和 `web_extractor`，可在一次请求中搜索并抓取网页正文 | 支持联网搜索。部分模型可通过 `agent_max` 策略抓取网页，不支持在 `tools` 中配置 `web_extractor` |
| [后台任务](#storage) | 设置 `background=true`，通过响应 ID [查询状态和结果](openai-compatible-responses/retrieve-a-response.md) | 不支持后台执行 |
| [调用 MCP 服务](../../model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) | 在 `tools` 中配置 MCP 服务器，由百炼调用 | 不支持直接调用 MCP 服务 |
| [图片搜索](#web-search) | 支持文搜图和图搜图 | 不支持文搜图和图搜图 |
| [代码解释器](../../model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) | 通过 `code_interpreter_call` 的 `code` 字段查看实际执行的 Python 代码 | 部分模型支持执行代码，不支持查看实际执行的代码 |

<a id="从-chat-completions-迁移"></a>

<a id="migration-steps"></a>

## 从 Chat Completions 迁移

<a id="1-更新调用端点"></a>

<a id="first-request"></a>

<a id="before-migration"></a>

### 1\. 更新调用端点

将 `/chat/completions` 换成 `/responses`。同一地域和业务空间可沿用原来的 API Key 和 `base_url`（以 `/compatible-mode/v1` 结尾）。

| 修改项 | Responses API | Chat Completions |
| --- | --- | --- |
| 调用方法 | `responses.create` | `chat.completions.create` |
| POST 路径 | `/responses` | `/chat/completions` |
| 消息参数 | `input` | `messages` |
| 输出长度上限 | `max_output_tokens` | `max_tokens` 或 `max_completion_tokens` |
| 思考强度 | `reasoning.effort` | `reasoning_effort` |

当 `system` 和 `user` 消息的 `content` 均为字符串时，可直接传入 `input=messages`。单条用户消息可简写为 `input="你好！"`。

> **说明**
>
> Responses API 暂不支持通过 `X-DashScope-Custom-Data` 请求头将[自定义业务标识](../../model-user-guide/model-monitoring/model-log.md#h2-al-custom-data)写入审计日志。依赖此功能的请求请暂时保留原调用。

<a id="client"></a>

<a id="request"></a>

<a id="sec-tabs"></a>

<a id="responses"></a>

<a id="responses-h4"></a>

#### Responses

POST /responses

<a id="migration-request-responses-language"></a>

PythonNode.jscurl

<a id="code-block"></a>

```python
messages = [
    {"role": "system", "content": "请简短回答。"},
    {"role": "user", "content": "你好！"},
]
response = client.responses.create(
    model="qwen4-max", input=messages,
    reasoning={"effort": "none"}, store=False,
)
print(response.output_text)
```

<a id="code-block-2"></a>

```javascript
const messages = [
  { role: "system", content: "请简短回答。" },
  { role: "user", content: "你好！" },
];
const response = await client.responses.create({
  model: "qwen4-max", input: messages,
  reasoning: { effort: "none" }, store: false,
});
console.log(response.output_text);
```

<a id="code-block-3"></a>

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "input": [
      {"role": "system", "content": "请简短回答。"},
      {"role": "user", "content": "你好！"}
    ],
    "reasoning": {"effort": "none"},
    "store": false
  }'
```

<a id="chat"></a>

<a id="chat-h4"></a>

#### Chat

POST /chat/completions

<a id="migration-request-chat-language"></a>

PythonNode.jscurl

<a id="code-block-4"></a>

```python
messages = [
    {"role": "system", "content": "请简短回答。"},
    {"role": "user", "content": "你好！"},
]
completion = client.chat.completions.create(
    model="qwen4-max", messages=messages,
    extra_body={"enable_thinking": False},
)
print(completion.choices[0].message.content)
```

<a id="code-block-5"></a>

```javascript
const messages = [
  { role: "system", content: "请简短回答。" },
  { role: "user", content: "你好！" },
];
const completion = await client.chat.completions.create({
  model: "qwen4-max", messages,
  enable_thinking: false,
});
console.log(completion.choices[0].message.content);
```

<a id="code-block-6"></a>

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "messages": [
      {"role": "system", "content": "请简短回答。"},
      {"role": "user", "content": "你好！"}
    ],
    "enable_thinking": false
  }'
```

qwen4-max 的 `enable_thinking=false` 对应 `reasoning.effort="none"`。`store=false` 表示不保存本次响应。

<a id="2-将消息映射为条目"></a>

<a id="response"></a>

<a id="read-results"></a>

### 2\. 将消息映射为条目

Chat Completions 将回答和函数调用放在助手消息中。Responses API 的 `output` 数组将消息（`message`）、推理（`reasoning`）和函数调用（`function_call`）作为独立的条目返回。

| Chat Completions | Responses API |
| --- | --- |
| `messages` | `input`，可以是字符串或输入条目数组 |
| 系统指令 | 在 `input` 中保留 `system` 或 `developer` 消息。仅本轮生效的指令可通过顶层 `instructions` 传入 |
| 用户消息 | `input` 中 `role="user"` 的消息条目 |
| 助手回复 | `output` 中 `type="message"` 的条目 |
| `message.tool_calls` 中的函数调用 | 每次调用对应一个 `function_call` 输出条目 |
| `role="tool"` 的函数结果 | 通过 `function_call_output` 输入条目回传，用 `call_id` 关联对应的函数调用 |

只需要回答文本时，用 `response.output_text` 替换 `completion.choices[0].message.content`。

直接解析 JSON 时，遍历 `output` 中 `type="message"` 的条目，读取 `content` 数组里所有 `type="output_text"` 的 `text` 字段。工具调用可能排在回答之前。

[第 1 步](#request)的响应示例已替换 ID 并调整字段顺序。

<a id="sec-tabs-2"></a>

<a id="responses-2"></a>

<a id="responses-2-h4"></a>

#### Responses

<a id="code-block-7"></a>

```json
{
  "output": [{
    "type": "message",
    "content": [{
      "type": "output_text",
      "text": "你好！有什么我可以帮你的吗？\ud83d\ude0a",
      "annotations": [],
      "logprobs": []
    }],
    "id": "msg_example",
    "role": "assistant",
    "status": "completed"
  }],
  "id": "resp_example",
  "created_at": 1798618347,
  "error": null,
  "incomplete_details": null,
  "instructions": null,
  "metadata": {},
  "model": "qwen4-max",
  "object": "response",
  "parallel_tool_calls": true,
  "temperature": 1.0,
  "tool_choice": "auto",
  "tools": [],
  "top_p": 1.0,
  "background": false,
  "conversation": null,
  "max_output_tokens": null,
  "max_tool_calls": null,
  "previous_response_id": null,
  "prompt": null,
  "prompt_cache_key": null,
  "prompt_cache_retention": null,
  "reasoning": {
    "effort": "none",
    "generate_summary": null,
    "summary": null
  },
  "safety_identifier": null,
  "service_tier": "default",
  "status": "completed",
  "text": {
    "format": {
      "type": "text"
    },
    "verbosity": null
  },
  "top_logprobs": 0,
  "truncation": null,
  "usage": {
    "input_tokens": 66,
    "input_tokens_details": {
      "cached_tokens": 0,
      "cache_write_tokens": 0
    },
    "output_tokens": 10,
    "output_tokens_details": {
      "reasoning_tokens": 0
    },
    "total_tokens": 76
  },
  "user": null,
  "completed_at": 1798618349,
  "frequency_penalty": 0.0,
  "presence_penalty": 0.0,
  "store": false,
  "moderation": null,
  "billing": null,
  "tool_usage": {}
}
```

<a id="chat-2"></a>

<a id="chat-2-h4"></a>

#### Chat

<a id="code-block-8"></a>

```json
{
  "choices": [{
    "message": {
      "role": "assistant",
      "content": "你好！有什么可以帮你的吗？"
    },
    "index": 0,
    "finish_reason": "stop",
    "logprobs": null
  }],
  "id": "chatcmpl-example",
  "object": "chat.completion",
  "created": 1798618346,
  "model": "qwen4-max",
  "usage": {
    "prompt_tokens": 34,
    "total_tokens": 43,
    "completion_tokens": 9,
    "prompt_tokens_details": {
      "cached_tokens": 0,
      "text_tokens": 34
    },
    "completion_tokens_details": {}
  }
}
```

**完成状态和用量**

| Chat Completions | Responses API |
| --- | --- |
| `choices[0].finish_reason` | 查看顶层 `status`。若为 `incomplete`，从 `incomplete_details` 获取原因 |
| `usage.prompt_tokens` | `usage.input_tokens` |
| `usage.completion_tokens` | `usage.output_tokens` |

**多模态消息**

同一条消息中的文本、图片等内容块共用一个 `content` 数组。

| 消息内容 | `content` 数组中的改动 |
| --- | --- |
| 用户消息中的文本块 | 将 `type="text"` 改为 `type="input_text"`，保留 `text` 字段 |
| [图片](../../model-user-guide/model-experience/text-generation-model/vision.md) | 将 `type` 改为 `input_image`，把 `image_url.url` 的值直接赋给 `image_url` |
| [视频](../../model-user-guide/model-experience/text-generation-model/vision.md) | 将 `type` 改为 `input_video`，把 `video_url.url` 的值直接赋给 `video_url` |
| [PDF 文件](../../model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) | 将 `type` 改为 `input_file`，把 `file.file_url` 的值直接赋给 `file_url` |
| [音频](../../model-user-guide/model-experience/omni-modal/qwen-omni.md#qwen38-responses) | 保留 `type="input_audio"`，将 `input_audio.data` 中的音频 URL 移到 `audio_url`，将 `input_audio.format` 移到 `format` |

<a id="3-更新多轮对话"></a>

<a id="conversation"></a>

<a id="follow-up"></a>

### 3\. 更新多轮对话

将[第 1 步](#request)中的 `store=false` 改为 `store=true`，保存首轮响应。后续请求用 `previous_response_id` 引用上一轮响应的 `id`，`input` 只需传入新问题。

后续对话会沿用 `developer` 消息中的规则。顶层 `instructions` 仅对当前请求生效，如有需要，请在下一轮重新传入。

<a id="sec-tabs-3"></a>

<a id="responses-3"></a>

<a id="responses-3-h4"></a>

#### Responses

previous\_response\_id

<a id="migration-turns-responses-language"></a>

PythonNode.js

<a id="code-block-9"></a>

```python
import time
params = {"model": "qwen4-max", "reasoning": {"effort": "none"}, "store": True}
first = client.responses.create(input="用一句话解释什么是 API。", **params)
time.sleep(0.3)
second = client.responses.create(
    previous_response_id=first.id,
    input="它和 SDK 有什么区别？", **params,
)
print(second.output_text)
```

<a id="code-block-10"></a>

```javascript
const params = { model: "qwen4-max", reasoning: { effort: "none" }, store: true };
const first = await client.responses.create({
  ...params, input: "用一句话解释什么是 API。",
});
await new Promise(resolve => setTimeout(resolve, 300));
const second = await client.responses.create({
  ...params, previous_response_id: first.id, input: "它和 SDK 有什么区别？",
});
console.log(second.output_text);
```

<a id="chat-3"></a>

<a id="chat-3-h4"></a>

#### Chat

messages

<a id="migration-turns-chat-language"></a>

PythonNode.js

<a id="code-block-11"></a>

```python
params = {"model": "qwen4-max", "extra_body": {"enable_thinking": False}}
messages = [{"role": "user", "content": "用一句话解释什么是 API。"}]
first = client.chat.completions.create(messages=messages, **params)

messages.append(first.choices[0].message)
messages.append({"role": "user", "content": "它和 SDK 有什么区别？"})
second = client.chat.completions.create(messages=messages, **params)
print(second.choices[0].message.content)
```

<a id="code-block-12"></a>

```javascript
const params = { model: "qwen4-max", enable_thinking: false };
const messages = [{ role: "user", content: "用一句话解释什么是 API。" }];
const first = await client.chat.completions.create({ ...params, messages });

messages.push(first.choices[0].message);
messages.push({ role: "user", content: "它和 SDK 有什么区别？" });
const second = await client.chat.completions.create({ ...params, messages });
console.log(second.choices[0].message.content);
```

响应 ID 的有效期为 7 天。连续请求时，建议间隔约 300 毫秒，等待服务端写入上下文。

历史上下文仍计入 `usage.input_tokens`。命中缓存的 Token 数见 `usage.input_tokens_details.cached_tokens`。

也可使用 [Conversations API](../toolkits-and-frameworks/openai-compatible-conversations.md#8c6069bd19h5p)，每轮传入同一会话 ID。`conversation` 和 `previous_response_id` 不能同时使用。

<a id="4-选择是否保存响应"></a>

<a id="storage"></a>

### 4\. 选择是否保存响应

Responses API 默认保存响应。

| 应用需求 | 设置和后续操作 |
| --- | --- |
| 引用上轮响应或稍后查询结果 | 保留默认值 `store=true`，记录响应的顶层 `id` |
| 应用自行管理历史 | 从第一轮起设置 `store=false`，下一轮回传原始输入、完整的 `response.output` 和新消息 |
| 在后台运行任务 | 设置 `background=true`，并省略 `store` 或将其设为 `true`。设为 `false` 会返回 HTTP 400 |

自行管理历史时，将 `completion.choices[0].message` 替换为完整的 `response.output`。下例接续[第 1 步](#request)。

<a id="sec-tabs-4"></a>

<a id="responses-4"></a>

<a id="responses-4-h4"></a>

#### Responses

response.output

<a id="migration-context-responses-language"></a>

PythonNode.js

<a id="code-block-13"></a>

```python
history = [*messages, *response.output]
history.append({"role": "user", "content": "把刚才的回答翻译成英语。"})
follow_up = client.responses.create(
    model="qwen4-max",
    input=history,
    reasoning={"effort": "none"},
    store=False,
)
print(follow_up.output_text)
```

<a id="code-block-14"></a>

```javascript
const history = [...messages, ...response.output];
history.push({ role: "user", content: "把刚才的回答翻译成英语。" });
const followUp = await client.responses.create({
  model: "qwen4-max",
  input: history,
  reasoning: { effort: "none" },
  store: false,
});
console.log(followUp.output_text);
```

<a id="chat-4"></a>

<a id="chat-4-h4"></a>

#### Chat

completion.choices\[0\].message

<a id="migration-context-chat-language"></a>

PythonNode.js

<a id="code-block-15"></a>

```python
history = [*messages, completion.choices[0].message]
history.append({"role": "user", "content": "把刚才的回答翻译成英语。"})
follow_up = client.chat.completions.create(
    model="qwen4-max",
    messages=history,
    extra_body={"enable_thinking": False},
)
print(follow_up.choices[0].message.content)
```

<a id="code-block-16"></a>

```javascript
const history = [...messages, completion.choices[0].message];
history.push({ role: "user", content: "把刚才的回答翻译成英语。" });
const followUp = await client.chat.completions.create({
  model: "qwen4-max",
  messages: history,
  enable_thinking: false,
});
console.log(followUp.choices[0].message.content);
```

历史中如有函数调用，需同时保留调用条目和执行结果。使用 qwen4-max 的[思维链摘要与加密](../../model-user-guide/model-experience/text-generation-model/cot-summary.md#multi-turn)时，每轮设置 `reasoning.summary="auto"` 并原样回传 `reasoning` 条目中的 `encrypted_content`。

<a id="5-更新函数定义和调用结果"></a>

<a id="functions"></a>

### 5\. 更新函数定义和调用结果

自定义函数仍由应用执行。将函数定义移到工具对象顶层，用 `call_id` 关联调用和结果。

| 操作 | Responses API | Chat Completions |
| --- | --- | --- |
| 定义函数 | 直接在 `tools[]` 的函数对象中定义，设 `type="function"` | 在 `tools[].function` 中定义 |
| 获取函数名和参数 | 遍历 `output`，读取 `function_call` 项的 `name` 和 `arguments` | 读取 `message.tool_calls[].function` |
| 回传执行结果 | 追加 `function_call_output` 项，`call_id` 取自对应函数调用的 `call_id` | 发送 `role="tool"` 消息，`tool_call_id` 取自 `tool_calls[].id` |

调用 `count_characters` 计算“Responses API”的字符数（含空格）。Chat 按名称指定函数，Responses 只传入该工具并设置 `tool_choice="required"`。

<a id="sec-tabs-5"></a>

<a id="responses-5"></a>

<a id="responses-5-h4"></a>

#### Responses

call\_id

<a id="migration-functions-responses-language"></a>

PythonNode.js

<a id="code-block-17"></a>

```python
import json

tool = {
    "type": "function",
    "name": "count_characters",
    "description": "计算文本的字符数，包括空格。",
    "parameters": {
        "type": "object",
        "properties": {"text": {"type": "string"}},
        "required": ["text"],
    },
}
question = "字符串“Responses API”有多少个字符？计入空格。"
items = [{"role": "user", "content": question}]
first = client.responses.create(
    model="qwen4-max", input=items, tools=[tool],
    tool_choice="required",
    reasoning={"effort": "none"}, store=False,
)
for item in first.output:
    items.append(item)
    if item.type != "function_call":
        continue
    text = json.loads(item.arguments)["text"]
    if item.name != "count_characters" or not isinstance(text, str):
        raise ValueError("函数名或参数错误")
    items.append({
        "type": "function_call_output",
        "call_id": item.call_id,
        "output": str(len(text)),
    })

answer = client.responses.create(
    model="qwen4-max", input=items,
    reasoning={"effort": "none"}, store=False,
)
print(answer.output_text)
```

<a id="code-block-18"></a>

```javascript
const tool = {
  type: "function",
  name: "count_characters",
  description: "计算文本的字符数，包括空格。",
  parameters: {
    type: "object",
    properties: { text: { type: "string" } },
    required: ["text"],
  },
};
const question = "字符串“Responses API”有多少个字符？计入空格。";
const items = [{ role: "user", content: question }];
const first = await client.responses.create({
  model: "qwen4-max", input: items, tools: [tool],
  tool_choice: "required",
  reasoning: { effort: "none" }, store: false,
});
for (const item of first.output) {
  items.push(item);
  if (item.type !== "function_call") continue;
  const { text } = JSON.parse(item.arguments);
  if (item.name !== "count_characters" || typeof text !== "string") {
    throw new Error("函数名或参数错误");
  }
  items.push({
    type: "function_call_output",
    call_id: item.call_id,
    output: String(Array.from(text).length),
  });
}

const answer = await client.responses.create({
  model: "qwen4-max", input: items,
  reasoning: { effort: "none" }, store: false,
});
console.log(answer.output_text);
```

<a id="chat-5"></a>

<a id="chat-5-h4"></a>

#### Chat

tool\_call\_id

<a id="migration-functions-chat-language"></a>

PythonNode.js

<a id="code-block-19"></a>

```python
import json

tool = {
    "type": "function",
    "function": {
        "name": "count_characters",
        "description": "计算文本的字符数，包括空格。",
        "parameters": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
}
question = "字符串“Responses API”有多少个字符？计入空格。"
messages = [{"role": "user", "content": question}]
first = client.chat.completions.create(
    model="qwen4-max", messages=messages, tools=[tool],
    tool_choice={
        "type": "function",
        "function": {"name": "count_characters"},
    },
    extra_body={"enable_thinking": False},
)
message = first.choices[0].message
messages.append(message)
for call in message.tool_calls or []:
    text = json.loads(call.function.arguments)["text"]
    if call.function.name != "count_characters" or not isinstance(text, str):
        raise ValueError("函数名或参数错误")
    messages.append({
        "role": "tool",
        "tool_call_id": call.id,
        "content": str(len(text)),
    })

answer = client.chat.completions.create(
    model="qwen4-max", messages=messages,
    extra_body={"enable_thinking": False},
)
print(answer.choices[0].message.content)
```

<a id="code-block-20"></a>

```javascript
const tool = {
  type: "function",
  function: {
    name: "count_characters",
    description: "计算文本的字符数，包括空格。",
    parameters: {
      type: "object",
      properties: { text: { type: "string" } },
      required: ["text"],
    },
  },
};
const question = "字符串“Responses API”有多少个字符？计入空格。";
const messages = [{ role: "user", content: question }];
const first = await client.chat.completions.create({
  model: "qwen4-max", messages, tools: [tool],
  tool_choice: {
    type: "function",
    function: { name: "count_characters" },
  },
  enable_thinking: false,
});
const message = first.choices[0].message;
messages.push(message);
for (const call of message.tool_calls ?? []) {
  const { name, arguments: args } = call.function;
  const { text } = JSON.parse(args);
  if (name !== "count_characters" || typeof text !== "string") {
    throw new Error("函数名或参数错误");
  }
  messages.push({
    role: "tool",
    tool_call_id: call.id,
    content: String(Array.from(text).length),
  });
}

const answer = await client.chat.completions.create({
  model: "qwen4-max", messages, enable_thinking: false,
});
console.log(answer.choices[0].message.content);
```

执行前校验函数名和参数。每次调用单独回传结果，使用对应的 `call_id`，不要传响应或输出条目的 `id`。详见 [Function Calling](../../model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md#e819c10e32nge)。

<a id="6-更新结构化输出格式"></a>

<a id="structured-output"></a>

### 6\. 更新结构化输出格式

将 `response_format` 改为 `text.format`。两种模式[支持的模型](../../model-user-guide/model-experience/text-generation-model/qwen-structured-output.md#7a8e438e89xeq)有所不同。

**JSON Object**

使用 `json_object` 时，提示词需明确要求输出 JSON。结果可能是对象，也可能是数组。

<a id="sec-tabs-6"></a>

<a id="responses-6"></a>

<a id="responses-6-h4"></a>

#### Responses

text.format

<a id="migration-json-responses-language"></a>

PythonNode.js

<a id="code-block-21"></a>

```python
import json
prompt = "请用 JSON 返回编程术语 API 的英文全称。"
result = client.responses.create(
    model="qwen4-max", input=prompt,
    text={"format": {"type": "json_object"}},
    reasoning={"effort": "none"}, store=False,
)
print(json.loads(result.output_text))
```

<a id="code-block-22"></a>

```javascript
const prompt = "请用 JSON 返回编程术语 API 的英文全称。";
const result = await client.responses.create({
  model: "qwen4-max", input: prompt,
  text: { format: { type: "json_object" } },
  reasoning: { effort: "none" }, store: false,
});
console.log(JSON.parse(result.output_text));
```

<a id="chat-6"></a>

<a id="chat-6-h4"></a>

#### Chat

response\_format

<a id="migration-json-chat-language"></a>

PythonNode.js

<a id="code-block-23"></a>

```python
import json
prompt = "请用 JSON 返回编程术语 API 的英文全称。"
result = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": prompt}],
    response_format={"type": "json_object"},
    extra_body={"enable_thinking": False},
)
print(json.loads(result.choices[0].message.content))
```

<a id="code-block-24"></a>

```javascript
const prompt = "请用 JSON 返回编程术语 API 的英文全称。";
const result = await client.chat.completions.create({
  model: "qwen4-max",
  messages: [{ role: "user", content: prompt }],
  response_format: { type: "json_object" },
  enable_thinking: false,
});
console.log(JSON.parse(result.choices[0].message.content));
```

**JSON Schema**

如需约束字段名和类型，使用 `json_schema`。将 `response_format.json_schema` 中的 `name`、`schema` 和 `strict` 移到 `text.format` 下，与 `type` 同级。

<a id="sec-tabs-7"></a>

<a id="responses-7"></a>

<a id="responses-7-h4"></a>

#### Responses

text.format

<a id="migration-schema-responses-language"></a>

PythonNode.js

<a id="code-block-25"></a>

```python
import json

prompt = "编程术语 API 的英文全称是什么？"
result = client.responses.create(
    text={"format": {
        "type": "json_schema",
        "name": "abbreviation",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {"full_name": {"type": "string"}},
            "required": ["full_name"],
            "additionalProperties": False,
        },
    }},
    model="qwen4-max", input=prompt,
    reasoning={"effort": "none"}, store=False,
)
data = json.loads(result.output_text)
if not isinstance(data, dict) or not isinstance(data.get("full_name"), str):
    raise ValueError("缺少字符串字段 full_name")
print(data["full_name"])
```

<a id="code-block-26"></a>

```javascript
const prompt = "编程术语 API 的英文全称是什么？";
const result = await client.responses.create({
  text: { format: {
    type: "json_schema",
    name: "abbreviation",
    strict: true,
    schema: {
      type: "object",
      properties: { full_name: { type: "string" } },
      required: ["full_name"],
      additionalProperties: false,
    },
  } },
  model: "qwen4-max", input: prompt,
  reasoning: { effort: "none" }, store: false,
});
const data = JSON.parse(result.output_text);
if (typeof data?.full_name !== "string") {
  throw new Error("缺少字符串字段 full_name");
}
console.log(data.full_name);
```

<a id="chat-7"></a>

<a id="chat-7-h4"></a>

#### Chat

response\_format.json\_schema

<a id="migration-schema-chat-language"></a>

PythonNode.js

<a id="code-block-27"></a>

```python
import json

prompt = "编程术语 API 的英文全称是什么？"
result = client.chat.completions.create(
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "abbreviation",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {"full_name": {"type": "string"}},
                "required": ["full_name"],
                "additionalProperties": False,
            },
        },
    },
    model="qwen4-max", messages=[{"role": "user", "content": prompt}],
    extra_body={"enable_thinking": False},
)
data = json.loads(result.choices[0].message.content)
if not isinstance(data, dict) or not isinstance(data.get("full_name"), str):
    raise ValueError("缺少字符串字段 full_name")
print(data["full_name"])
```

<a id="code-block-28"></a>

```javascript
const prompt = "编程术语 API 的英文全称是什么？";
const result = await client.chat.completions.create({
  response_format: {
    type: "json_schema",
    json_schema: {
      name: "abbreviation",
      strict: true,
      schema: {
        type: "object",
        properties: { full_name: { type: "string" } },
        required: ["full_name"],
        additionalProperties: false,
      },
    },
  },
  model: "qwen4-max", messages: [{ role: "user", content: prompt }],
  enable_thinking: false,
});
const data = JSON.parse(result.choices[0].message.content);
if (typeof data?.full_name !== "string") {
  throw new Error("缺少字符串字段 full_name");
}
console.log(data.full_name);
```

<a id="7-处理流式响应"></a>

<a id="streaming"></a>

### 7\. 处理流式响应

保留 `stream=true`，按 `event.type` 处理事件。收到 `response.output_text.delta` 时，读取 `event.delta`，替代原来的 `chunk.choices[0].delta.content`。

<a id="sec-tabs-8"></a>

<a id="responses-8"></a>

<a id="responses-8-h4"></a>

#### Responses

response.output\_text.delta

<a id="migration-stream-responses-language"></a>

PythonNode.js

<a id="code-block-29"></a>

```python
stream = client.responses.create(
    model="qwen4-max", input="用一句话解释什么是 API。",
    reasoning={"effort": "none"}, stream=True, store=False,
)
for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        print()
    elif event.type in ("response.failed", "response.incomplete", "error"):
        raise RuntimeError(event.type)
```

<a id="code-block-30"></a>

```javascript
const stream = await client.responses.create({
  model: "qwen4-max", input: "用一句话解释什么是 API。",
  reasoning: { effort: "none" }, stream: true, store: false,
});
for await (const event of stream) {
  if (event.type === "response.output_text.delta") {
    process.stdout.write(event.delta);
  } else if (event.type === "response.completed") {
    console.log();
  } else if (["response.failed", "response.incomplete", "error"].includes(event.type)) {
    throw new Error(event.type);
  }
}
```

<a id="chat-8"></a>

<a id="chat-8-h4"></a>

#### Chat

delta.content

<a id="migration-stream-chat-language"></a>

PythonNode.js

<a id="code-block-31"></a>

```python
stream = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "用一句话解释什么是 API。"}],
    extra_body={"enable_thinking": False}, stream=True,
)
for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
print()
```

<a id="code-block-32"></a>

```javascript
const stream = await client.chat.completions.create({
  model: "qwen4-max",
  messages: [{ role: "user", content: "用一句话解释什么是 API。" }],
  enable_thinking: false, stream: true,
});
for await (const chunk of stream) {
  const text = chunk.choices[0]?.delta.content;
  if (text) process.stdout.write(text);
}
console.log();
```

| 事件 | 应用如何处理 |
| --- | --- |
| `response.created` | 从 `event.response.id` 获取响应 ID |
| `response.output_text.delta` | 将 `event.delta` 追加到已显示的文本 |
| `response.function_call_arguments.delta` | 按调用项收集参数片段，不要逐段解析 JSON |
| `response.function_call_arguments.done` | 函数参数已收齐，可以解析完整的 `arguments` |
| `response.output_item.done` | 如果 `event.item.type` 是 `function_call`，读取 `event.item.arguments` 和 `event.item.call_id`，按[第 5 步](#functions)执行并回传 |
| `response.completed` | 读取最终状态和 `event.response.usage`，结束本轮处理 |
| `response.incomplete`、`response.failed` 或 `error` | 检查未完成原因或错误信息，避免把部分输出当作完整结果 |

函数参数收齐和输出条目完成是两个事件，同一次调用只执行一次。详见[流式响应对象](openai-compatible-responses/qwen-api-via-openai-responses.md#94ea60632am5g)。

<a id="8-改用内置工具"></a>

<a id="web-search"></a>

### 8\. 改用内置工具

迁移[联网搜索](../../model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md#92ce83df3a599)时，在 `tools` 中添加 `web_search`。模型按需搜索，无需应用回传结果。

<a id="sec-tabs-9"></a>

<a id="responses-9"></a>

<a id="responses-9-h4"></a>

#### Responses

web\_search

<a id="migration-search-responses-language"></a>

PythonNode.jscurl

<a id="code-block-33"></a>

```python
search = client.responses.create(
    model="qwen4-max",
    input="搜索阿里云百炼的官方文档，给出 Responses API 的文档链接。",
    tools=[{"type": "web_search"}],
    reasoning={"effort": "none"},
    store=False,
)
for item in search.output:
    if item.type == "web_search_call":
        print(item.status)
print(search.output_text)
```

<a id="code-block-34"></a>

```javascript
const search = await client.responses.create({
  model: "qwen4-max",
  input: "搜索阿里云百炼的官方文档，给出 Responses API 的文档链接。",
  tools: [{ type: "web_search" }],
  reasoning: { effort: "none" },
  store: false,
});
for (const item of search.output) {
  if (item.type === "web_search_call") console.log(item.status);
}
console.log(search.output_text);
```

<a id="code-block-35"></a>

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "tools": [{"type": "web_search"}],
    "input": "搜索阿里云百炼的官方文档，给出 Responses API 的文档链接。",
    "reasoning": {"effort": "none"},
    "store": false
  }'
```

<a id="chat-9"></a>

<a id="chat-9-h4"></a>

#### Chat

enable\_search

<a id="migration-search-chat-language"></a>

PythonNode.jscurl

<a id="code-block-36"></a>

```python
prompt = "搜索阿里云百炼的官方文档，给出 Responses API 的文档链接。"
search = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": prompt}],
    extra_body={
        "enable_search": True, "include_tool_usage": True,
        "enable_thinking": False,
    },
)
print(search.usage.model_dump().get("x_tools"))
print(search.choices[0].message.content)
```

<a id="code-block-37"></a>

```javascript
const prompt = "搜索阿里云百炼的官方文档，给出 Responses API 的文档链接。";
const search = await client.chat.completions.create({
  model: "qwen4-max",
  messages: [{ role: "user", content: prompt }],
  enable_search: true, include_tool_usage: true,
  enable_thinking: false,
});
console.log(search.usage?.x_tools);
console.log(search.choices[0].message.content);
```

<a id="code-block-38"></a>

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "enable_search": true,
    "include_tool_usage": true,
    "messages": [{
      "role": "user",
      "content": "搜索阿里云百炼的官方文档，给出 Responses API 的文档链接。"
    }],
    "enable_thinking": false
  }'
```

将对 `usage.x_tools.search.count` 的检查改为在 `output` 中查找 `web_search_call` 条目。`status="completed"` 表示搜索已完成。

要强制搜索，只配置 `web_search` 并设置 `tool_choice="required"`。配置多个工具时，`required` 会回退为 `auto`。

各工具的适用模型、地域和费用见对应文档。

| 任务 | 配置方法 |
| --- | --- |
| [抓取网页正文](../../model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) | 开启思考模式，在 `tools` 中同时添加 `web_search` 和 `web_extractor` |
| [执行 Python 代码](../../model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) | 在 `tools` 中添加 `code_interpreter`，并开启思考模式 |
| [检索知识库](../../model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) | 添加 `file_search`，在 `vector_store_ids` 中传入一个知识库 ID |
| [文搜图](../../model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md)或[图搜图](../../model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) | 使用 `web_search_image` 或 `image_search`。图搜图还需在 `input` 中传入图片 |
| [调用 MCP 服务](../../model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) | 添加 `mcp` 并配置服务器信息 |

<a id="9-排查常见迁移问题"></a>

<a id="troubleshooting"></a>

### 9\. 排查常见迁移问题

| 现象 | 排查方法 |
| --- | --- |
| 请求成功，但读不到回答 | 原始 JSON 没有顶层 `output_text` 字段。检查 `output` 中的 `message` 条目。若只返回 `function_call`，先执行函数并回传结果 |
| 找不到上一轮响应 | 确认传入的是上一轮的顶层 `id`，且响应已保存并在 7 天有效期内。单次主动传入的 `input` 超过 1000 项时，即使 `store=true` 也不会保存该次响应 |
| 追问时未遵循原指令 | 如果上一轮通过 `instructions` 传入指令，请在本轮重新传入。[自行管理历史](#storage)时，检查 `input` 中是否保留了原始指令和完整输出条目 |
| 回传函数结果后无法继续 | 检查每个 `function_call_output` 是否都能通过 `call_id` 找到对应的 `function_call`，并确认历史中保留了这两项 |
| JSON 能解析，但字段不符合预期 | 检查返回的是对象还是数组。若依赖固定字段或层级，在 `text.format` 中使用 `json_schema`，并确认模型支持该模式 |
| 流式回答重复或缺失 | 只追加 `response.output_text.delta` 的文本。检查是否仍在读取 `choices`，或又追加了完成事件中的全文 |
| 回答被截断 | 查看 `incomplete_details`。如果达到输出上限，调大 `max_output_tokens` 后重试 |

<a id="迁移检查清单"></a>

<a id="verify"></a>

## 迁移检查清单

-   用相同模型、输入和思考设置核对回答，验证结构化输出的字段和类型。
-   确认追问能引用上文，函数结果按 `call_id` 回传，流式文本没有重复，并能处理未完成事件。
-   先切换少量流量，对比错误率、延迟、Token 用量和工具调用次数，再扩大范围。

[支持的模型和地域](../toolkits-and-frameworks/compatibility-with-openai-responses-api.md#models-title) · [Responses API 参考](openai-compatible-responses/qwen-api-via-openai-responses.md#f8eeeafac1c22)

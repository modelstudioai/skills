---
source_url: https://help.aliyun.com/zh/model-studio/qwen-function-calling
---

# Function Calling

模型根据用户问题选择函数并生成参数。你的程序执行函数并回传结果，模型再根据结果回答或继续调用工具。

<a id="快速开始"></a>

<a id="dd5a3dca390k9"></a>

<a id="6b4fbbb68fhul"></a>

<a id="4c970cd736may"></a>

<a id="ecbc6ae7f20im"></a>

<a id="e819c10e32nge"></a>

<a id="e814d5ef10f8c"></a>

## 快速开始

用本地库存表模拟查询。商品 A100 的库存为 17 件，运行示例后应输出 `17`。

用 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 设置环境变量 `DASHSCOPE_API_KEY`，用同地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。

<a id="sec-tabs"></a>

<a id="responses"></a>

<a id="responses-h4"></a>

#### Responses

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import json
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

stock = {"A100": 17, "B200": 8}
tools = [{
    "type": "function",
    "name": "get_stock",
    "description": "按商品编号查询可用库存，单位为件。",
    "parameters": {
        "type": "object",
        "properties": {"sku": {"type": "string"}},
        "required": ["sku"],
        "additionalProperties": False,
    },
}]

def get_stock(arguments):
    sku = json.loads(arguments)["sku"]
    return json.dumps({"sku": sku, "stock": stock.get(sku)})

def request(items):
    return client.responses.create(
        model="qwen4-max", input=items, tools=tools, store=False,
    )

items = [{"role": "user", "content": "查询商品 A100 的库存，只回答数量。"}]
for _ in range(5):
    response = request(items)
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        print(response.output_text)
        break

    items.extend(response.output)
    for call in calls:
        if call.name != "get_stock":
            raise ValueError(call.name)
        items.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": get_stock(call.arguments),
        })
else:
    raise RuntimeError("已达到调用轮数上限")
```

<a id="fig-code-group-node-js-tab"></a>

Node.js

<a id="code-code-group-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

const stock = new Map([["A100", 17], ["B200", 8]]);
const tools = [{
  type: "function",
  name: "get_stock",
  description: "按商品编号查询可用库存，单位为件。",
  parameters: {
    type: "object",
    properties: { sku: { type: "string" } },
    required: ["sku"],
    additionalProperties: false,
  },
}];

function getStock(args) {
  const { sku } = JSON.parse(args);
  return JSON.stringify({ sku, stock: stock.get(sku) ?? null });
}

function request(items) {
  return client.responses.create({
    model: "qwen4-max", input: items, tools, store: false,
  });
}

async function run() {
  const items = [{ role: "user", content: "查询商品 A100 的库存，只回答数量。" }];
  for (let i = 0; i < 5; i++) {
    const response = await request(items);
    const calls = response.output.filter(item => item.type === "function_call");
    if (!calls.length) return response.output_text;

    items.push(...response.output);
    for (const call of calls) {
      if (call.name !== "get_stock") throw new Error(call.name);
      items.push({
        type: "function_call_output",
        call_id: call.call_id,
        output: getStock(call.arguments),
      });
    }
  }
  throw new Error("已达到调用轮数上限");
}

console.log(await run());
```

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

<a id="code-block"></a>

```python
import json
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

stock = {"A100": 17, "B200": 8}
function = {
    "name": "get_stock",
    "description": "按商品编号查询可用库存，单位为件。",
    "parameters": {
        "type": "object",
        "properties": {"sku": {"type": "string"}},
        "required": ["sku"],
        "additionalProperties": False,
    },
}
tools = [{"type": "function", "function": function}]

def get_stock(arguments):
    sku = json.loads(arguments)["sku"]
    return json.dumps({"sku": sku, "stock": stock.get(sku)})

messages = [{"role": "user", "content": [{"text": "查询商品 A100 的库存，只回答数量。"}]}]
for _ in range(5):
    response = client.multimodal.chat.create(
        model="qwen4-max", messages=messages, tools=tools,
    )
    message = response.choices[0].message
    if not message.tool_calls:
        print(message.content)
        break

    messages.append(message.model_dump(exclude_none=True))
    for call in message.tool_calls:
        if call.function.name != "get_stock":
            raise ValueError(call.function.name)
        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": get_stock(call.function.arguments),
        })
else:
    raise RuntimeError("已达到调用轮数上限")
```

<a id="支持的模型"></a>

<a id="48631a8d2emg8"></a>

<a id="00cdc5d6b5mqe"></a>

## 支持的模型

<a id="sec-tabs-2"></a>

<a id="qwen"></a>

<a id="qwen-h4"></a>

#### Qwen

| 系列 | 模型 |
| --- | --- |
| Qwen | Qwen3.5 及后续系列的 Max、Plus、Flash 和开源模型<br>Qwen-Max、Qwen-Plus、Qwen-Flash、Qwen3-Coder-Flash、Qwen3-VL-Plus |
| Qwen-Omni | Qwen3.8-Omni-Flash、Qwen3.5-Omni-Plus<br>Qwen3.5-Omni-Flash、Qwen3-Omni-Flash |
| Qwen-Omni-Realtime | Qwen3.8-Omni-Flash-Realtime、Qwen3.5-Omni-Plus-Realtime<br>Qwen3.5-Omni-Flash-Realtime |
| Qwen-Audio | Qwen-Audio-3.1-Realtime（Plus、Flash）<br>Qwen-Audio-3.0-Realtime（Plus、Flash）、Qwen-Audio-Live |

<a id="第三方模型"></a>

<a id="第三方模型-h4"></a>

#### 第三方模型

[DeepSeek](#fc-model-deepseek) · [GLM](#fc-model-glm) · [Kimi](#fc-model-kimi) · [MiniMax](#fc-model-minimax) · [Ling](#fc-model-ling) · [Xing](#fc-model-xing) · [StepFun](#fc-model-stepfun) · [MiMo](#fc-model-mimo) · [Unisound](#fc-model-unisound)

<table><thead><tr><th>系列</th><th>部署方</th><th>模型</th></tr></thead><tbody><tr><td rowspan="3"><a id="fc-model-deepseek"></a>DeepSeek</td><td>阿里云百炼</td><td>deepseek-v4.1-flash、deepseek-v4.1-flash-1214<br>deepseek-v4.1-flash-1017、deepseek-v4-pro<br>deepseek-v4-pro-0813、deepseek-v4-flash-0731</td></tr><tr><td>快手万擎</td><td><p>vanchin/deepseek-v4.1-flash、vanchin/deepseek-v4.1-flash-1214<br>vanchin/deepseek-v4.1-flash-1017、vanchin/deepseek-v4-pro<br>vanchin/deepseek-v4-pro-0813、vanchin/deepseek-v3.2-think<br>vanchin/deepseek-v3.1-terminus、vanchin/deepseek-r1<br>vanchin/deepseek-v3</p><blockquote><p>vanchin/deepseek-v4-pro 不支持 <code>tool_stream</code>。</p></blockquote></td></tr><tr><td>硅基流动</td><td>siliconflow/deepseek-v3.2、siliconflow/deepseek-v3.1-terminus<br>siliconflow/deepseek-r1-0528、siliconflow/deepseek-v3-0324</td></tr><tr><td rowspan="2"><a id="fc-model-glm"></a>GLM</td><td>阿里云百炼</td><td><p>glm-5.4、glm-5.3-prime、glm-5.3<br>glm-5.2-fast-preview、glm-5.2、glm-5.1、glm-5</p><blockquote><p>在 Chat 或 DashScope 中使用 GLM 的<a href="../../../use-cases/third-party-model-integration-tutorial/glm.md#h7i8j9k0l1m2n">流式工具调用</a>时，<code>tool_stream</code> 控制是否增量返回函数参数。</p></blockquote></td></tr><tr><td>智谱</td><td><p>ZHIPU/GLM-5.4、ZHIPU/GLM-5.3-FlashX<br>ZHIPU/GLM-5.3-Flash、ZHIPU/GLM-5.3、ZHIPU/GLM-5.2<br>ZHIPU/GLM-5.1、ZHIPU/GLM-5</p><blockquote><p>流式调用时，设置 <code>tool_stream=true</code> 可增量返回函数参数，默认值为 <code>false</code>。</p></blockquote></td></tr><tr><td rowspan="4"><a id="fc-model-kimi"></a>Kimi</td><td>阿里云百炼</td><td><p>kimi-k3.1-pro-prime、kimi-k3.1-pro、kimi-k3<br>kimi-k2.7-code、kimi-k2.6、kimi-k2.5</p><blockquote><p>kimi-k3 不支持通过 <code>parallel_tool_calls</code> 限制并行调用。即使设为 <code>false</code>，仍需处理返回的所有调用。</p></blockquote></td></tr><tr><td rowspan="2">月之暗面</td><td>kimi/kimi-k3.2-flash</td></tr><tr><td><p>kimi/kimi-k3.1-pro、kimi/kimi-k3.1-pro-highspeed<br>kimi/kimi-k3</p><blockquote><p>思考模式下，每轮保留 <code>reasoning_content</code>。<code>tool_choice</code> 支持 <code>auto</code>（默认）、<code>none</code> 和 <code>required</code>。两个 K3.1 型号均不支持 <code>parallel_tool_calls</code>。</p></blockquote></td></tr><tr><td colspan="2"><blockquote><p>月之暗面直供的 K2.6、K2.7 Code 和 K2.8 Preview 的<a href="../../../../product-updates/release-notes/model-depreciation.md#cn2027jan01h">下线安排及迁移建议</a>。</p></blockquote></td></tr><tr><td rowspan="5"><a id="fc-model-minimax"></a>MiniMax</td><td>阿里云百炼</td><td>MiniMax-M2.5</td></tr><tr><td rowspan="3">稀宇科技</td><td><p>MiniMax/MiniMax-M4</p><blockquote><p><code>tool_choice</code> 和 <code>parallel_tool_calls</code> 不生效。每轮回传完整的 <code>assistant</code> 消息。模型按需思考，可能不返回 <code>reasoning_content</code>。</p></blockquote></td></tr><tr><td><p>MiniMax/MiniMax-M3.1-Flash</p><blockquote><p><code>tool_choice</code> 仅支持 <code>auto</code>，其他值可能报错或不生效。<code>parallel_tool_calls</code> 不生效。每轮回传完整的 <code>assistant</code> 消息。</p></blockquote></td></tr><tr><td>MiniMax/MiniMax-M3</td></tr><tr><td colspan="2"><blockquote><p>稀宇科技直供的 M2.1、M2.5 和 M2.7 的<a href="../../../../product-updates/release-notes/model-depreciation.md#cn2027jan01h">下线安排及迁移建议</a>。</p></blockquote></td></tr><tr><td><a id="fc-model-ling"></a>Ling</td><td>蚂蚁数科</td><td><p>antdigital/ling-3.2-air、antdigital/Ling-3.1-flash</p><blockquote><p>不支持 <code>parallel_tool_calls</code>。</p></blockquote></td></tr><tr><td><a id="fc-model-xing"></a>Xing</td><td>星辰大模型</td><td><p>Xing/Xing4.1-Preview</p><blockquote><p><code>parallel_tool_calls</code> 默认为 <code>true</code>，设为 <code>false</code> 不生效。</p></blockquote></td></tr><tr><td><a id="fc-model-stepfun"></a>StepFun</td><td>阶跃星辰</td><td><p>stepfun/step-5、stepfun/step-5-preview<br>stepfun/step-3.7-flash</p><blockquote><p>不支持 <code>tool_choice</code>。<code>parallel_tool_calls</code> 不生效。</p></blockquote></td></tr><tr><td><a id="fc-model-mimo"></a>MiMo</td><td>小米</td><td>xiaomi/mimo-v2.6-pro-ultraspeed</td></tr><tr><td><a id="fc-model-unisound"></a>Unisound</td><td>云知声</td><td><p>unisound/unisound-u2</p><blockquote><p>不支持 <code>tool_stream</code>。</p></blockquote></td></tr></tbody></table>

<a id="处理函数调用"></a>

<a id="038e24005c1vt"></a>

<a id="9f9f4215fe08u"></a>

## 处理函数调用

沿用[快速开始](#dd5a3dca390k9)中对应接口的客户端和查询函数，计算 A100 和 B200 的库存总数。

<a id="sec-tabs-3"></a>

<a id="responses-2"></a>

<a id="responses-2-h4"></a>

#### Responses

**1\. 定义工具**

<a id="46b66879c9bud"></a>

<a id="03929214d6leu"></a>

<a id="9632a61a34ep9"></a>

<a id="b7c8a0e72a9d0"></a>

直接在 `tools` 中声明 `name`、`description` 和 `parameters`。用 `description` 说明何时调用，用 `parameters` 定义参数的 JSON Schema。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
stock_tools = [{
    "type": "function",
    "name": "get_stock",
    "description": "按商品编号查询可用库存，单位为件。",
    "parameters": {
        "type": "object",
        "properties": {"sku": {"type": "string"}},
        "required": ["sku"],
        "additionalProperties": False,
    },
}]
```

<a id="fig-code-group-2-node-js-tab"></a>

Node.js

<a id="code-code-group-2-node-js"></a>

```javascript
const stockTools = [{
  type: "function",
  name: "get_stock",
  description: "按商品编号查询可用库存，单位为件。",
  parameters: {
    type: "object",
    properties: { sku: { type: "string" } },
    required: ["sku"],
    additionalProperties: false,
  },
}];
```

**2\. 发起请求**

<a id="3cffc8d450bh9"></a>

<a id="d3166f28c2r8i"></a>

<a id="a7fe96da6bfxf"></a>

<a id="5e72b6d4bc4ao"></a>

<a id="9f478b2e76wrk"></a>

<a id="0548fe3958jh6"></a>

设置 `store=true` 保存响应，以便下一轮通过 `previous_response_id` 传回查询结果。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
response = client.responses.create(
    model="qwen4-max",
    input="分别查询 A100 和 B200 的库存，只回答库存总数。",
    tools=stock_tools,
    parallel_tool_calls=True,
    store=True,
)
```

<a id="fig-code-group-3-node-js-tab"></a>

Node.js

<a id="code-code-group-3-node-js"></a>

```javascript
let response = await client.responses.create({
  model: "qwen4-max",
  input: "分别查询 A100 和 B200 的库存，只回答库存总数。",
  tools: stockTools,
  parallel_tool_calls: true,
  store: true,
});
```

**3\. 执行函数并回传结果**

<a id="77d223b12de3a"></a>

<a id="0e0189709bfw3"></a>

<a id="388e179fecs9z"></a>

<a id="ab7706377b83a"></a>

从 `response.output` 取出所有 `function_call`，校验函数名和参数后执行。将每次调用的结果放入 `function_call_output`，原样传回对应的 `call_id`。

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
for turn in range(5):
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        print(response.output_text)
        break
    if turn == 4:
        raise RuntimeError("已达到调用轮数上限")

    results = []
    for call in calls:
        if call.name != "get_stock":
            raise ValueError(call.name)
        results.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": get_stock(call.arguments),
        })

    response = client.responses.create(
        model="qwen4-max",
        previous_response_id=response.id,
        input=results,
        tools=stock_tools,
        store=True,
    )
```

<a id="fig-code-group-4-node-js-tab"></a>

Node.js

<a id="code-code-group-4-node-js"></a>

```javascript
for (let i = 0; i < 5; i++) {
  const calls = response.output.filter(item => item.type === "function_call");
  if (!calls.length) {
    console.log(response.output_text);
    break;
  }
  if (i === 4) throw new Error("已达到调用轮数上限");

  const results = calls.map(call => {
    if (call.name !== "get_stock") throw new Error(call.name);
    return {
      type: "function_call_output",
      call_id: call.call_id,
      output: getStock(call.arguments),
    };
  });

  response = await client.responses.create({
    model: "qwen4-max",
    previous_response_id: response.id,
    input: results,
    tools: stockTools,
    store: true,
  });
}
```

A100 有 `17` 件，B200 有 `8` 件，最终输出 `25`。下表用 `call_A` 和 `call_B` 代指实际的 `call_id`。

| `function_call.arguments` | `call_id` | `function_call_output.output` |
| --- | --- | --- |
| `{"sku":"A100"}` | `call_A` | `{"sku":"A100","stock":17}` |
| `{"sku":"B200"}` | `call_B` | `{"sku":"B200","stock":8}` |

`output` 可传入字符串，也可传入由 `input_text`、`input_image` 组成的内容数组。详见[请求参数](../../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#f8eeeafac1c22)。

**多轮对话**

<a id="e45596d2e64bf"></a>

<a id="29c92c5073u27"></a>

通过 [`previous_response_id`](../../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#f8eeeafac1c22) 续接已保存的响应时，`input` 中只需传入新结果。下一轮仍需调用工具时，继续传入 `tools`。

设置 `store=false` 时，先把完整的 `response.output` 追加到 `input`，再追加各项执行结果。

**思考模式**

<a id="fbf3d739f2q9f"></a>

<a id="7ab99501011yo"></a>

自行管理上下文时，保留 `output` 中的 `reasoning` 项。

<a id="6ca0b8b43erd7"></a>

<a id="4f558ca916mqq"></a>

<a id="aa7be9d7f2fbq"></a>

<a id="2b9255e2a1u8p"></a>

<a id="1aa110fe19oci"></a>

<a id="9e75063dc42bf"></a>

<a id="d7b1fc592cioc"></a>

<a id="37228b9e84gsp"></a>

<a id="3603beccb2ki4"></a>

<a id="c67fd4bebcuqw"></a>

<a id="deb085b978221"></a>

<a id="c233c1399e4tg"></a>

<a id="605f582dfanwt"></a>

<a id="82f57032aa9n1"></a>

<a id="9b782b988fsxb"></a>

<a id="cbb469e22e0al"></a>

<a id="ecf57f70e033j"></a>

<a id="167caa120f9so"></a>

<a id="9aeb286b9bo9j"></a>

<a id="aeb6ee3ccfk3n"></a>

<a id="dashscope-2"></a>

<a id="dashscope-2-h4"></a>

#### DashScope

**1\. 定义工具**

将 `name`、`description` 和 `parameters` 放入 `tools[].function`。在 `parameters` 的 JSON Schema 中，用 `required` 标出必填参数。

<a id="code-block-2"></a>

```python
function = {
    "name": "get_stock",
    "description": "按商品编号查询可用库存，单位为件。",
    "parameters": {
        "type": "object",
        "properties": {"sku": {"type": "string"}},
        "required": ["sku"],
        "additionalProperties": False,
    },
}
stock_tools = [{"type": "function", "function": function}]
```

**2\. 发起请求**

将问题放入 `messages`。设置 `parallel_tool_calls=True`，允许模型在一轮中请求多次查询。

<a id="code-block-3"></a>

```python
messages = [{"role": "user", "content": [{"text": "分别查询 A100 和 B200 的库存，只回答库存总数。"}]}]
response = client.multimodal.chat.create(
    model="qwen4-max",
    messages=messages,
    tools=stock_tools,
    parallel_tool_calls=True,
)
```

**3\. 执行函数并回传结果**

先将完整的 `assistant` 消息追加到 `messages`。遍历 `tool_calls`，校验函数名和参数后执行。每次调用都追加一条 `role="tool"` 消息，将 `tool_call_id` 设为对应的 `tool_calls[].id`。

<a id="code-block-4"></a>

```python
for turn in range(5):
    message = response.choices[0].message
    if not message.tool_calls:
        print(message.content)
        break
    if turn == 4:
        raise RuntimeError("已达到调用轮数上限")

    messages.append(message.model_dump(exclude_none=True))
    for call in message.tool_calls:
        if call.function.name != "get_stock":
            raise ValueError(call.function.name)
        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": get_stock(call.function.arguments),
        })

    response = client.multimodal.chat.create(
        model="qwen4-max",
        messages=messages,
        tools=stock_tools,
        parallel_tool_calls=True,
    )
```

A100 有 `17` 件，B200 有 `8` 件，最终输出 `25`。下表用 `call_A` 和 `call_B` 代指实际的 `tool_call_id`。

| `function.arguments` | `tool_call_id` | `content` |
| --- | --- | --- |
| `{"sku":"A100"}` | `call_A` | `{"sku":"A100","stock":17}` |
| `{"sku":"B200"}` | `call_B` | `{"sku":"B200","stock":8}` |

**多轮对话**

将更新后的 `messages` 和 `tools` 一起传入下一轮请求。

**思考模式**

保留 `assistant` 消息中返回的 `reasoning_content`，未返回时无需补空字段。

<a id="控制工具调用"></a>

<a id="3bd4ed56e6aqz"></a>

<a id="bb2f89fbc6ckh"></a>

## 控制工具调用

<a id="指定工具"></a>

<a id="56919040e6hjv"></a>

<a id="cec840ca39b8b"></a>

<a id="b0910669927j7"></a>

<a id="5e07424970wjx"></a>

### 指定工具

默认由模型决定是否调用工具。支持的取值因模型而异。

<a id="sec-tabs-4"></a>

<a id="responses-3"></a>

<a id="responses-3-h4"></a>

#### Responses

| `tool_choice` | 用途 |
| --- | --- |
| `"auto"` | 由模型决定是否调用以及调用哪个工具 |
| `"none"` | 本轮不调用工具 |
| `"required"` | 强制调用。仅在 `tools` 中只有一个工具时生效。多个工具时回退到 `auto` |
| `{"type": "function", "name": "get_stock"}` | 指定调用 `get_stock` |

<a id="dashscope-3"></a>

<a id="dashscope-3-h4"></a>

#### DashScope

| `tool_choice` | 用途 |
| --- | --- |
| `"auto"` | 由模型决定是否调用以及调用哪个工具 |
| `"none"` | 本轮不调用工具 |
| `"required"` | 要求模型至少调用一个工具 |
| `{"type": "function", "function": {"name": "get_stock"}}` | 指定调用 `get_stock` |

回传结果时，移除强制调用设置，否则模型可能再次请求调用工具。

<a id="并行调用"></a>

<a id="cb6b5c484bt4x"></a>

<a id="a0a0a8f95111u"></a>

### 并行调用

设置 `parallel_tool_calls=True` 时，模型可以在一轮中请求多次调用。互不依赖的查询可并行执行，收齐结果后一起回传。

如果后一次调用依赖前一次的结果，在支持的模型上设置 `parallel_tool_calls=False`，让模型每轮最多请求一次调用。仍需检查后续响应，直到没有新的函数调用。

<a id="流式输出"></a>

<a id="953d0d7b1ahuk"></a>

<a id="dad2dbe656yhp"></a>

## 流式输出

<a id="sec-tabs-5"></a>

<a id="responses-4"></a>

<a id="responses-4-h4"></a>

#### Responses

用 `output_index` 区分不同调用的参数片段。单个片段可能不是完整的 JSON。

-   收到 `response.function_call_arguments.done` 后，从 `event.arguments` 读取完整的 JSON 参数字符串。
-   收到 `response.output_item.done` 后，若 `event.item.type` 为 `function_call`，可从 `event.item` 读取函数名、完整参数和调用 ID。
-   收到 `response.completed` 后，从 `event.response.output` 读取本轮所有输出项。

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```python
import json
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

stock = {"A100": 17, "B200": 8}
tools = [{
    "type": "function",
    "name": "get_stock",
    "description": "按商品编号查询可用库存，单位为件。",
    "parameters": {
        "type": "object",
        "properties": {"sku": {"type": "string"}},
        "required": ["sku"],
        "additionalProperties": False,
    },
}]

def get_stock(arguments):
    sku = json.loads(arguments)["sku"]
    return json.dumps({"sku": sku, "stock": stock.get(sku)})

def request(items):
    stream = client.responses.create(
        model="qwen4-max", input=items, tools=tools,
        store=False, stream=True,
    )
    for event in stream:
        if (
            event.type == "response.output_item.added"
            and event.item.type == "function_call"
        ):
            print(event.output_index, event.item.name)
        elif event.type == "response.function_call_arguments.delta":
            print(event.output_index, event.delta)
        elif event.type == "response.completed":
            return event.response
    raise RuntimeError("未收到完整响应")

items = [{
    "role": "user",
    "content": "查询商品 A100 的库存，只回答数量。"
}]
for _ in range(5):
    response = request(items)
    calls = [item for item in response.output if item.type == "function_call"]
    if not calls:
        print(response.output_text)
        break

    items.extend(response.output)
    for call in calls:
        if call.name != "get_stock":
            raise ValueError(call.name)
        items.append({
            "type": "function_call_output",
            "call_id": call.call_id,
            "output": get_stock(call.arguments),
        })
else:
    raise RuntimeError("已达到调用轮数上限")
```

<a id="fig-code-group-5-node-js-tab"></a>

Node.js

<a id="code-code-group-5-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

const stock = new Map([["A100", 17], ["B200", 8]]);
const tools = [{
  type: "function",
  name: "get_stock",
  description: "按商品编号查询可用库存，单位为件。",
  parameters: {
    type: "object",
    properties: { sku: { type: "string" } },
    required: ["sku"],
    additionalProperties: false,
  },
}];

function getStock(args) {
  const { sku } = JSON.parse(args);
  return JSON.stringify({ sku, stock: stock.get(sku) ?? null });
}

async function request(items) {
  const stream = await client.responses.create({
    model: "qwen4-max", input: items, tools, store: false, stream: true,
  });
  let text = "";
  for await (const event of stream) {
    if (
      event.type === "response.output_item.added" &&
      event.item.type === "function_call"
    ) {
      console.log(event.output_index, event.item.name);
    } else if (event.type === "response.function_call_arguments.delta") {
      console.log(event.output_index, event.delta);
    } else if (event.type === "response.output_text.delta") {
      text += event.delta;
    } else if (event.type === "response.completed") {
      return { ...event.response, output_text: text };
    }
  }
  throw new Error("未收到完整响应");
}

async function run() {
  const items = [{
    role: "user",
    content: "查询商品 A100 的库存，只回答数量。"
  }];
  for (let i = 0; i < 5; i++) {
    const response = await request(items);
    const calls = response.output.filter(item => item.type === "function_call");
    if (!calls.length) return response.output_text;

    items.push(...response.output);
    for (const call of calls) {
      if (call.name !== "get_stock") throw new Error(call.name);
      items.push({
        type: "function_call_output",
        call_id: call.call_id,
        output: getStock(call.arguments),
      });
    }
  }
  throw new Error("已达到调用轮数上限");
}

console.log(await run());
```

<a id="dashscope-4"></a>

<a id="dashscope-4-h4"></a>

#### DashScope

按 `index` 拼接同一次调用的参数片段。收到 `finish_reason="tool_calls"` 后，再解析参数并执行函数。

<a id="code-block-5"></a>

```python
import json
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

stock = {"A100": 17, "B200": 8}
function = {
    "name": "get_stock",
    "description": "按商品编号查询可用库存，单位为件。",
    "parameters": {
        "type": "object",
        "properties": {"sku": {"type": "string"}},
        "required": ["sku"],
        "additionalProperties": False,
    },
}
tools = [{"type": "function", "function": function}]

def get_stock(arguments):
    sku = json.loads(arguments)["sku"]
    return json.dumps({"sku": sku, "stock": stock.get(sku)})

messages = [{
    "role": "user",
    "content": [{"text": "查询商品 A100 的库存，只回答数量。"}]
}]
for _ in range(5):
    stream = client.multimodal.chat.create(
        model="qwen4-max", messages=messages, tools=tools, stream=True,
    )
    calls = {}
    reasoning = ""
    text = ""
    finish = None
    for chunk in stream:
        if not chunk.choices:
            continue
        choice = chunk.choices[0]
        finish = choice.finish_reason or finish
        delta = choice.delta
        reasoning += delta.reasoning_content or ""
        text += delta.content or ""
        for part in delta.tool_calls or []:
            call = calls.setdefault(part.index, {
                "type": "function",
                "function": {"name": "", "arguments": ""},
            })
            if part.id:
                call["id"] = part.id
            if part.function:
                name = part.function.name or ""
                piece = part.function.arguments or ""
                call["function"]["name"] += name
                call["function"]["arguments"] += piece
                if name or piece:
                    print(part.index, name + piece)

    if not calls:
        print(text)
        break
    if finish != "tool_calls":
        raise RuntimeError("未收到完整响应")
    messages.append({
        "role": "assistant",
        "content": text,
        "reasoning_content": reasoning,
        "tool_calls": list(calls.values()),
    })
    for call in calls.values():
        fn = call["function"]
        if fn["name"] != "get_stock":
            raise ValueError(fn["name"])
        messages.append({
            "role": "tool",
            "tool_call_id": call["id"],
            "content": get_stock(fn["arguments"]),
        })
else:
    raise RuntimeError("已达到调用轮数上限")
```

<a id="全模态与实时对话"></a>

<a id="399065d71bd3r"></a>

<a id="8e9c756dcajdh"></a>

## 全模态与实时对话

<a id="qwen-omni"></a>

<a id="rt01nonrealti01"></a>

<a id="rt01nonrealtime"></a>

<a id="chat-models"></a>

### Qwen-Omni

<a id="sec-tabs-6"></a>

<a id="responses-5"></a>

<a id="responses-5-h4"></a>

#### Responses

在[快速开始](#dd5a3dca390k9)的 Responses 示例中，将 `model` 改为 `qwen3.8-omni-flash`。音视频输入见[全模态模型](../../omni-modal/qwen-omni.md#qwen38-offline)。

<a id="chat"></a>

<a id="chat-h4"></a>

#### Chat

将函数定义放在 `tools[].function` 中，通过 `role="tool"` 和 `tool_call_id` 回传结果。

<a id="code-block-6"></a>

```python
import json
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

stock = {"A100": 17, "B200": 8}
function = {
    "name": "get_stock",
    "description": "按商品编号查询可用库存，单位为件。",
    "parameters": {
        "type": "object",
        "properties": {"sku": {"type": "string"}},
        "required": ["sku"],
        "additionalProperties": False,
    },
}
tools = [{"type": "function", "function": function}]

def get_stock(arguments):
    sku = json.loads(arguments)["sku"]
    return json.dumps({"sku": sku, "stock": stock.get(sku)})

messages = [{"role": "user", "content": "调用 get_stock 查询商品 A100 的库存，只回答查询到的数量。"}]
for _ in range(5):
    response = client.chat.completions.create(
        model="qwen3.5-omni-plus", messages=messages, tools=tools,
    )
    message = response.choices[0].message
    if not message.tool_calls:
        print(message.content)
        break

    messages.append(message.model_dump(exclude_none=True))
    for call in message.tool_calls:
        if call.function.name != "get_stock":
            raise ValueError(call.function.name)
        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": get_stock(call.function.arguments),
        })
else:
    raise RuntimeError("已达到调用轮数上限")
```

流式响应包含音频时，跳过音频数据块，只拼接 `tool_calls` 中的参数片段。仅需文本时，设置 `modalities=["text"]`。

<a id="qwen-omni-realtime"></a>

<a id="rt02realtime01"></a>

<a id="rt02realtime"></a>

### Qwen-Omni-Realtime

Qwen3.8-Omni-Flash-Realtime、Qwen3.5-Omni-Plus-Realtime 和 Qwen3.5-Omni-Flash-Realtime 支持自定义 Function Calling，适用于语音对话场景。以下流程通过 DashScope SDK 或 WebSocket 原生协议调用，接入方式与 SDK 配置见[实时调用指南](../../omni-modal/realtime.md)。

Qwen3.8-Omni-Flash-Realtime 的服务端 MCP 工具调用与审批流程见[MCP 交互流程](../../../../model-api-reference/realtime-api-directory/omni-realtime-api-directory/omni-realtime-websocket-access.md#qwen38-mcp-flow)。

**工作流程**：

建立 WebSocket 连接后，通过 `session.update` 传入工具定义，即可进入以下交互流程：

**阶段一：语音输入与工具调用**

1.  用户发起语音提问，客户端采集音频并发送至服务端（对应 `append_audio()` 方法），服务端 VAD 检测语音结束后进行模型推理，判断需要调用工具。
2.  服务端将工具调用信息返回给客户端（对应 `response.function_call_arguments.done` 事件），包含函数名（`name`）、函数入参（`arguments`）和调用标识（`call_id`），示例如下：

<a id="code-block-7"></a>

```json
{
    "type": "response.function_call_arguments.done",
    "response_id": "resp_JnTOsWXlFhKcFohZbtfz6",
    "item_id": "item_Rhcms7CauTNsQprV5S4Hr",
    "output_index": 0,
    "name": "get_current_weather",
    "call_id": "call_2be200f4cafe419b9530dd",
    "arguments": "{\"location\": \"杭州\"}"
}
```

3.  客户端根据函数名和入参，在本地执行对应的工具函数，获得执行结果。

**阶段二：客户端回传工具结果并触发最终响应**

1.  客户端将工具执行结果发回服务端（对应 `conversation.item.create` 事件），包含调用标识（`call_id`）和执行结果（`output`），示例如下：

<a id="code-block-8"></a>

```json
{
    "type": "conversation.item.create",
    "item": {
        "type": "function_call_output",
        "call_id": "call_2be200f4cafe419b9530dd",
        "output": "杭州今天天气为晴，气温25℃，微风"
    }
}
```

2.  客户端继续发送 `response.create` 事件，触发服务端基于工具执行结果生成最终语音回答。
3.  客户端接收服务端返回的语音和文本（对应 `response.audio.delta` 和 `response.audio_transcript.delta` 事件），播放语音回复给用户。

> Qwen-Omni-Realtime 系列不支持 `tool_choice` 和 `parallel_tool_calls` 参数。

[客户端事件](../../../../model-api-reference/realtime-api-directory/omni-realtime-api-directory/client-events.md) · [服务端事件](../../../../model-api-reference/realtime-api-directory/omni-realtime-api-directory/server-events.md)

<a id="accordion-查看实时语音工具调用示例"></a>

查看实时语音工具调用示例

<a id="fig-code-group-6"></a>

<a id="fig-code-group-6-dashscope-tab"></a>

DashScope

<a id="code-code-group-6-dashscope"></a>

```python
# DashScope Python SDK v2.0.1
import os
import threading
import traceback
import json
import base64
import signal
import time
from typing import Dict, Any, Optional
import pyaudio
import queue
import contextlib
from concurrent.futures import ThreadPoolExecutor
import dashscope
from dashscope import DashScopeError

# ==================== 常量定义 ====================
VOICE = 'Tina'
MODEL = "qwen3.5-omni-plus-realtime"
AUDIO_SAMPLE_RATE = 16000
AUDIO_CHUNK_SIZE = 3200
OUTPUT_AUDIO_SAMPLE_RATE = 24000
OUTPUT_MODALITIES = ['audio', 'text']

# ==================== 客户端构造 ====================
# 新加坡和北京地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：api_key="sk-xxx"
# 以下为华北2（北京）地域的配置，调用时请将"{WorkspaceId}"替换为真实的业务空间ID；如需访问新加坡地域，请将 region 替换为 ap-southeast-1。
client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# ==================== 工具定义 ====================
def get_train_price(src: str, dst: str) -> str:
    """查询火车票价格"""
    return f"{src}到{dst}的火车票价格为100~200元。"

def get_flight_price(src: str, dst: str) -> str:
    """查询飞机票价格"""
    return f"{src}到{dst}的机票价格为200~300美元。"

def get_current_weather(location: str) -> str:
    """查询指定城市天气"""
    return f"{location}今天天气为霾转晴，气温4/-4℃，微风"

# 统一的 OpenAI 格式工具定义
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "当你想查询指定城市的天气时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "城市或县区，比如北京市、杭州市、余杭区等。",
                    }
                },
                "required": ["location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_flight_price",
            "description": "当你想查询飞机票价格时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "src": {
                        "type": "string",
                        "description": "飞机起飞的城市，比如北京市、杭州市等。",
                    },
                    "dst": {
                        "type": "string",
                        "description": "飞机降落的城市，比如北京市、杭州市区等。",
                    },
                },
                "required": ["src", "dst"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_train_price",
            "description": "当你想查询火车票价格时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "src": {
                        "type": "string",
                        "description": "火车出发的城市，比如北京市、杭州市等。",
                    },
                    "dst": {
                        "type": "string",
                        "description": "火车到达的城市，比如北京市、杭州市区等。",
                    },
                },
                "required": ["src", "dst"],
            },
        },
    },
]

# 工具名称到函数的映射
TOOL_FUNCTIONS = {
    "get_current_weather": get_current_weather,
    "get_flight_price": get_flight_price,
    "get_train_price": get_train_price,
}

# ==================== 工具调用处理 ====================
def handle_tool_call(tool_call_response: Dict[str, Any]) -> Dict[str, Any]:
    """
    处理工具调用请求

    Args:
        tool_call_response: 包含 name, arguments, call_id 的工具调用信息

    Returns:
        更新后的工具调用响应，包含 output 字段
    """
    try:
        function_name = tool_call_response['name']
        tool_call_arguments = json.loads(tool_call_response['arguments'])

        print(f'[Tool Call] 开始处理: name={function_name}, args={tool_call_arguments}')

        # 查找对应的函数
        if function_name not in TOOL_FUNCTIONS:
            tool_call_response['output'] = f"客户端未找到工具: {function_name}"
            print(f'[Tool Call] 错误: 未找到工具 {function_name}')
            return tool_call_response

        # 调用函数
        func = TOOL_FUNCTIONS[function_name]
        result = func(**tool_call_arguments)
        tool_call_response['output'] = result

        print(f'[Tool Call] 完成: {result}')
        return tool_call_response

    except Exception as e:
        error_msg = f"工具调用失败: {str(e)}"
        tool_call_response['output'] = error_msg
        print(f'[Tool Call] 异常: {error_msg}')
        traceback.print_exc()
        return tool_call_response

def send_tool_call_response(session, response: Dict[str, Any]) -> None:
    """发送工具调用结果到服务端（对应 conversation.item.create 事件）"""
    session.create_item({
        "type": "function_call_output",
        "call_id": response['call_id'],
        "output": response["output"],
    })

# ==================== PCM 音频播放器 ====================
class PCMPlayer:
    """
    PCM 音频播放器

    使用双线程架构实现实时音频播放：
    - 解码线程：将 base64 编码的音频数据解码为原始 PCM 数据
    - 播放线程：将 PCM 数据写入音频输出设备

    支持动态添加音频数据、取消播放、保存音频文件等功能。
    """

    def __init__(self, pya: pyaudio.PyAudio, sample_rate=24000, chunk_size_ms=100, save_file=False):
        """
        初始化 PCM 播放器

        Args:
            pya: pyaudio.PyAudio 实例
            sample_rate: 音频采样率（Hz），默认 24000
            chunk_size_ms: 音频块大小（毫秒），影响取消播放的延迟，默认 100ms
            save_file: 是否保存播放的音频到文件（result.pcm），默认 False
        """

        self.pya = pya
        self.sample_rate = sample_rate
        self.chunk_size_bytes = chunk_size_ms * sample_rate * 2 // 1000
        self.player_stream = pya.open(format=pyaudio.paInt16,
                                       channels=1,
                                       rate=sample_rate,
                                       output=True)

        self.raw_audio_buffer: queue.Queue = queue.Queue()
        self.b64_audio_buffer: queue.Queue = queue.Queue()
        self.status_lock = threading.Lock()
        self.status = 'playing'
        self.decoder_thread = threading.Thread(target=self.decoder_loop)
        self.player_thread = threading.Thread(target=self.player_loop)
        self.decoder_thread.start()
        self.player_thread.start()
        self.complete_event: threading.Event = None
        self.save_file = save_file
        if self.save_file:
            self.out_file = open('result.pcm', 'wb')

    def decoder_loop(self):
        """解码线程：将 base64 音频数据解码为 PCM 原始数据"""
        while self.status != 'stop':
            recv_audio_b64 = None
            with contextlib.suppress(queue.Empty):
                recv_audio_b64 = self.b64_audio_buffer.get(timeout=0.1)
            if recv_audio_b64 is None:
                continue
            recv_audio_raw = base64.b64decode(recv_audio_b64)
            # push raw audio data into queue by chunk
            for i in range(0, len(recv_audio_raw), self.chunk_size_bytes):
                chunk = recv_audio_raw[i:i + self.chunk_size_bytes]
                self.raw_audio_buffer.put(chunk)
                if self.save_file:
                    self.out_file.write(chunk)

    def player_loop(self):
        """播放线程：将 PCM 数据写入音频输出设备"""
        while self.status != 'stop':
            recv_audio_raw = None
            with contextlib.suppress(queue.Empty):
                recv_audio_raw = self.raw_audio_buffer.get(timeout=0.1)
            if recv_audio_raw is None:
                if self.complete_event:
                    self.complete_event.set()
                continue
            # write chunk to pyaudio audio player, wait until finish playing this chunk.
            self.player_stream.write(recv_audio_raw)

    def cancel_playing(self):
        """取消播放：清空所有缓冲队列"""
        self.b64_audio_buffer.queue.clear()
        self.raw_audio_buffer.queue.clear()

    def add_data(self, data):
        """添加 base64 编码的音频数据到播放队列"""
        self.b64_audio_buffer.put(data)

    def wait_for_complete(self):
        """等待播放完成"""
        self.complete_event = threading.Event()
        self.complete_event.wait()
        self.complete_event = None

    def shutdown(self):
        """关闭播放器并释放资源"""
        self.status = 'stop'
        self.decoder_thread.join()
        self.player_thread.join()
        self.player_stream.close()
        if self.save_file:
            self.out_file.close()

# ==================== 音频管理器 ====================
class AudioManager:
    """管理音频输入输出资源"""

    def __init__(self):
        self.pya: Optional[pyaudio.PyAudio] = None
        self.mic_stream: Optional[pyaudio.Stream] = None
        self.player: Optional[PCMPlayer] = None

    def initialize(self) -> None:
        """初始化音频设备"""
        print('初始化音频设备...')
        self.pya = pyaudio.PyAudio()
        self.mic_stream = self.pya.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=AUDIO_SAMPLE_RATE,
            input=True
        )
        self.player = PCMPlayer(self.pya, sample_rate=OUTPUT_AUDIO_SAMPLE_RATE)
        print('音频设备初始化完成')

    def read_audio_chunk(self) -> Optional[bytes]:
        """读取音频数据块"""
        if not self.mic_stream:
            return None
        try:
            return self.mic_stream.read(AUDIO_CHUNK_SIZE, exception_on_overflow=False)
        except Exception as e:
            print(f'[Error] 读取音频数据失败: {e}')
            return None

    def cleanup(self) -> None:
        """清理音频资源"""
        print('清理音频资源...')
        if self.player:
            self.player.shutdown()
        if self.mic_stream:
            self.mic_stream.close()
        if self.pya:
            self.pya.terminate()
        print('音频资源清理完成')

# ==================== 事件处理器 ====================
class OmniEventHandler:
    """
    Omni 实时对话事件处理器

    2.0 SDK 服务端事件不再通过回调下发，改为在接收线程中迭代会话的
    events() 并逐条交给本类，按 event["type"] 分发处理。
    """

    def __init__(self, audio_manager: AudioManager, session):
        self.audio_manager = audio_manager
        self.session = session
        self.tool_calls: Dict[str, Dict[str, Any]] = {}
        self.all_response_text: str = ''
        self.last_package_time: float = 0
        self.is_first_text: bool = True
        self.is_first_audio: bool = True

    def handle_event(self, response: Dict[str, Any]) -> None:
        """处理单条服务端事件"""
        try:
            event_type = response.get('type', '')

            # 会话创建
            if event_type == 'session.created':
                print(f'会话已启动: {response["session"]["id"]}')

            # 语音转文本完成
            elif event_type == 'conversation.item.input_audio_transcription.completed':
                print(f'用户问题: {response.get("transcript", "")}')

            # 文本增量响应
            elif event_type in ('response.audio_transcript.delta', 'response.text.delta'):
                if self.is_first_text:
                    self.is_first_text = False
                    latency = time.time() * 1000 - self.last_package_time
                    print(f'首字延迟 (VAD结束): {latency:.0f} ms')

                text = response.get('delta', '')
                self.all_response_text += text

            # 音频增量响应
            elif event_type == 'response.audio.delta':
                if self.is_first_audio:
                    self.is_first_audio = False
                    latency = time.time() * 1000 - self.last_package_time
                    print(f'首音延迟 (VAD结束): {latency:.0f} ms')

                audio_interval = time.time() * 1000 - self.last_package_time
                print(f'音频间隔: {audio_interval:.0f} ms')
                self.last_package_time = time.time() * 1000

                recv_audio_b64 = response.get('delta', '')
                if self.audio_manager.player:
                    self.audio_manager.player.add_data(recv_audio_b64)

            # VAD 检测到语音开始
            elif event_type == 'input_audio_buffer.speech_started':
                print('====== VAD 检测到语音开始 ======')
                if self.audio_manager.player:
                    self.audio_manager.player.cancel_playing()

            # VAD 检测到语音结束
            elif event_type == 'input_audio_buffer.speech_stopped':
                print('====== VAD 检测到语音结束 ======')
                self.last_package_time = time.time() * 1000
                self.is_first_text = True
                self.is_first_audio = True
                self.tool_calls = {}

            # 函数调用参数完成
            elif event_type == 'response.function_call_arguments.done':
                print('====== 收到工具调用请求 ======')
                call_id = response.get('call_id', '')
                self.tool_calls[call_id] = response.copy()
                self.tool_calls[call_id]['processed'] = False

            # 响应完成
            elif event_type == 'response.done':
                print('====== 响应完成 ======')
                print(f'完整回复: {self.all_response_text}')

                # 首包延迟等指标由会话自动统计
                response_id = self.session.last_response_id
                text_delay = self.session.last_first_text_delay
                audio_delay = self.session.last_first_audio_delay

                # 只有当所有指标都可用时才打印详细指标
                if response_id is not None and text_delay is not None and audio_delay is not None:
                    print(f'[Metric] 响应ID: {response_id}, '
                          f'首字延迟: {text_delay:.0f}ms, '
                          f'首音延迟: {audio_delay:.0f}ms')
                else:
                    print('[Metric] 指标信息暂不可用（可能是工具调用后的响应）')

                self.all_response_text = ''

                # 处理本轮累积的工具调用，并触发服务端生成最终语音回答
                if self.process_pending_tool_calls():
                    print("*** 工具调用完成，创建新响应 ***")
                    self.session.create_response(modalities=OUTPUT_MODALITIES)
                    print('====== 工具调用处理完成 ======\n')

        except Exception as e:
            print(f'[Error] 处理事件异常: {e}')
            traceback.print_exc()

    def process_pending_tool_calls(self) -> bool:
        """
        处理待处理的工具调用

        Returns:
            是否有新的工具调用需要响应
        """
        has_pending = False

        for call_id, tool_call in self.tool_calls.items():
            if not tool_call.get('processed', False):
                has_pending = True
                tool_call['processed'] = True

                # 处理工具调用
                result = handle_tool_call(tool_call)

                # 发送结果到服务端
                send_tool_call_response(self.session, result)

        return has_pending

def receive_events(session, handler: OmniEventHandler) -> None:
    """接收线程：迭代服务端事件并分发处理，连接关闭后自然退出"""
    try:
        for event in session.events():
            handler.handle_event(event)
    except DashScopeError as e:
        # 服务端错误事件（如参数校验失败）会以 DashScopeError 异常抛出
        print(f'[Error] 请求失败: code={e.code}, message={e.message}, request_id={e.request_id}')
    except Exception as e:
        print(f'[Error] 接收线程异常: {e}')
        traceback.print_exc()

# ==================== 主程序 ====================
def main():
    """主函数"""
    print('正在初始化 Omni 实时对话...')

    # 创建并初始化音频管理器
    audio_manager = AudioManager()
    audio_manager.initialize()

    # 创建会话：进入 with 上下文自动建立连接
    with client.audio.realtime.connect(model=MODEL) as session:
        # 创建事件处理器
        handler = OmniEventHandler(audio_manager, session)

        # 设置信号处理
        running = True

        def signal_handler(sig, frame):
            nonlocal running
            print('\n接收到 Ctrl+C，正在停止...')
            running = False
            # close 幂等：提前关闭连接，解除接收线程 events() 的阻塞等待
            session.close()

        signal.signal(signal.SIGINT, signal_handler)
        print("按 Ctrl+C 停止对话...\n")

        # 配置会话参数：注册工具定义，开启音频转写与 server_vad
        session.update_session(
            OUTPUT_MODALITIES,
            voice=VOICE,
            input_audio_config={'type': 'pcm', 'sample_rate': AUDIO_SAMPLE_RATE},
            output_audio_config={'type': 'pcm', 'sample_rate': OUTPUT_AUDIO_SAMPLE_RATE},
            enable_input_audio_transcription=True,
            enable_turn_detection=True,
            turn_detection_type='server_vad',
            tools=TOOLS,
        )
        # 读取至 session.updated 确认配置生效
        for event in session.events():
            handler.handle_event(event)
            if event.get('type') == 'session.updated':
                break

        # 接收线程：持续消费服务端事件
        with ThreadPoolExecutor(max_workers=1) as pool:
            receiver = pool.submit(receive_events, session, handler)
            try:
                # 主循环：持续采集麦克风音频并发送
                while running:
                    # 读取并发送音频数据（bytes 会自动 Base64 编码后发送）
                    audio_data = audio_manager.read_audio_chunk()
                    if audio_data:
                        session.append_audio(audio_data)
                    else:
                        break
            except Exception as e:
                print(f'[Error] 主循环异常: {e}')
                traceback.print_exc()
            finally:
                # close 幂等；需在接收线程仍在运行时调用，以解除 events() 的阻塞等待
                session.close()
                receiver.result()
                audio_manager.cleanup()
                print('Omni 实时对话已停止')

if __name__ == '__main__':
    main()
```

<a id="fig-code-group-6-dashscope-tab-2"></a>

DashScope

<a id="code-code-group-6-dashscope-2"></a>

```java
// DashScope Java SDK v2.22.15
import com.alibaba.dashscope.audio.omni.*;
import com.alibaba.dashscope.exception.NoApiKeyException;
import com.google.gson.Gson;
import com.google.gson.JsonObject;
import javax.sound.sampled.*;
import java.nio.ByteBuffer;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.Function;

public class Main {

    public static void main(String[] args) {
        try {
            // 初始化组件
            AudioPlayer audioPlayer = new AudioPlayer();
            ToolRegistry toolRegistry = new ToolRegistry();
            ConversationHandler handler = new ConversationHandler(audioPlayer, toolRegistry);

            // 创建并配置会话
            OmniRealtimeParam param = OmniRealtimeParam.builder()
                    .model("qwen3.5-omni-plus-realtime")
                    .apikey(System.getenv("DASHSCOPE_API_KEY"))
                    // 如果需要访问新加坡地域，请url将替换为：wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime
                    .url("wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime")
                    .build();

            OmniRealtimeConversation conversation = new OmniRealtimeConversation(param, handler);
            conversation.connect();

            // 配置会话参数
            configureSession(conversation, toolRegistry);

            // 启动音频采集
            startAudioCapture(conversation, handler);

            // 清理资源
            cleanup(conversation, audioPlayer);

        } catch (NoApiKeyException e) {
            System.err.println("未找到API KEY: 请设置环境变量 DASHSCOPE_API_KEY");
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private static void configureSession(OmniRealtimeConversation conversation, ToolRegistry toolRegistry) {
        HashMap<String, Object> additionalConfig = new HashMap<>();
        additionalConfig.put("tools", toolRegistry.buildToolsDefinition());

        conversation.updateSession(OmniRealtimeConfig.builder()
                .modalities(Arrays.asList(OmniRealtimeModality.AUDIO, OmniRealtimeModality.TEXT))
                .voice("Tina")
                .enableTurnDetection(true)
                .enableInputAudioTranscription(true)
                .parameters(additionalConfig)
                .build());

        System.out.println("工具调用已开启，请开始说话（按Ctrl+C退出）...");
    }

    private static void startAudioCapture(OmniRealtimeConversation conversation, ConversationHandler handler)
            throws LineUnavailableException {
        AudioFormat format = new AudioFormat(16000, 16, 1, true, false);
        TargetDataLine mic = AudioSystem.getTargetDataLine(format);
        mic.open(format);
        mic.start();

        ByteBuffer buffer = ByteBuffer.allocate(3200);
        while (!handler.getShouldStop().get()) {
            int bytesRead = mic.read(buffer.array(), 0, buffer.capacity());
            if (bytesRead > 0) {
                conversation.appendAudio(Base64.getEncoder().encodeToString(buffer.array()));

                // 检查并处理待处理的工具调用
                if (handler.hasPendingToolCalls()) {
                    System.out.println("*** create response after call tools");
                    handler.processPendingToolCalls(conversation);
                    conversation.createResponse(null, Arrays.asList(OmniRealtimeModality.AUDIO, OmniRealtimeModality.TEXT));
                    System.out.println("======TOOL CALL END======");
                }
            }
            try {
                Thread.sleep(20);
            } catch (InterruptedException ignored) {}
        }

        mic.close();
    }

    private static void cleanup(OmniRealtimeConversation conversation, AudioPlayer audioPlayer) {
        try {
            conversation.close(1000, "正常结束");
            audioPlayer.close();
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    /**
     * 音频播放器 - 负责音频数据的顺序播放
     */
    static class AudioPlayer {
        private final SourceDataLine line;
        private final Queue<byte[]> audioQueue = new ConcurrentLinkedQueue<>();
        private final Thread playerThread;
        private final AtomicBoolean shouldStop = new AtomicBoolean(false);

        public AudioPlayer() throws LineUnavailableException {
            AudioFormat format = new AudioFormat(24000, 16, 1, true, false);
            line = AudioSystem.getSourceDataLine(format);
            line.open(format);
            line.start();

            playerThread = new Thread(this::playLoop, "AudioPlayer");
            playerThread.start();
        }

        private void playLoop() {
            while (!shouldStop.get()) {
                byte[] audio = audioQueue.poll();
                if (audio != null) {
                    line.write(audio, 0, audio.length);
                } else {
                    try {
                        Thread.sleep(10);
                    } catch (InterruptedException ignored) {}
                }
            }
        }

        public void play(String base64Audio) {
            audioQueue.add(Base64.getDecoder().decode(base64Audio));
        }

        public void close() {
            shouldStop.set(true);
            try {
                playerThread.join(1000);
            } catch (InterruptedException ignored) {}
            line.drain();
            line.close();
        }
    }

    /**
     * 工具注册表 - 管理可用的工具及其实现
     */
    static class ToolRegistry {
        private final Map<String, Function<JsonObject, String>> tools = new ConcurrentHashMap<>();
        private final Map<String, JsonObject> pendingToolCalls = new ConcurrentHashMap<>();

        public ToolRegistry() {
            registerDefaultTools();
        }

        private void registerDefaultTools() {
            registerTool("get_current_weather", this::getCurrentWeather);
            registerTool("get_flight_price", this::getFlightPrice);
            registerTool("get_train_price", this::getTrainPrice);
        }

        public void registerTool(String name, Function<JsonObject, String> handler) {
            tools.put(name, handler);
        }

        /**
         * 构建工具定义（OpenAI 格式）
         */
        public List<Map<String, Object>> buildToolsDefinition() {
            List<Map<String, Object>> definitions = new ArrayList<>();

            definitions.add(createFunctionDefinition(
                    "get_current_weather",
                    "当你想查询指定城市的天气时非常有用。",
                    createParamsSchema(
                            Collections.singletonMap("location",
                                    createProperty("string", "城市或县区，比如北京市、杭州市、余杭区等。")),
                            Collections.singletonList("location")
                    )
            ));

            Map<String, Object> flightProps = new HashMap<>();
            flightProps.put("src", createProperty("string", "飞机起飞的城市，比如北京市、杭州市等。"));
            flightProps.put("dst", createProperty("string", "飞机降落的城市，比如北京市、杭州市区等。"));
            definitions.add(createFunctionDefinition(
                    "get_flight_price",
                    "当你想查询飞机票价格时非常有用。",
                    createParamsSchema(flightProps, Arrays.asList("src", "dst"))
            ));

            Map<String, Object> trainProps = new HashMap<>();
            trainProps.put("src", createProperty("string", "火车出发的城市，比如北京市、杭州市等。"));
            trainProps.put("dst", createProperty("string", "火车到达的城市，比如北京市、杭州市区等。"));
            definitions.add(createFunctionDefinition(
                    "get_train_price",
                    "当你想查询火车票价格时非常有用。",
                    createParamsSchema(trainProps, Arrays.asList("src", "dst"))
            ));

            return definitions;
        }

        private Map<String, Object> createFunctionDefinition(String name, String description, Map<String, Object> parameters) {
            Map<String, Object> function = new HashMap<>();
            function.put("name", name);
            function.put("description", description);
            function.put("parameters", parameters);

            Map<String, Object> tool = new HashMap<>();
            tool.put("type", "function");
            tool.put("function", function);
            return tool;
        }

        private Map<String, Object> createParamsSchema(Map<String, Object> properties, List<String> required) {
            Map<String, Object> schema = new HashMap<>();
            schema.put("type", "object");
            schema.put("properties", properties);
            schema.put("required", required);
            return schema;
        }

        private Map<String, Object> createProperty(String type, String description) {
            Map<String, Object> prop = new HashMap<>();
            prop.put("type", type);
            prop.put("description", description);
            return prop;
        }

        /**
         * 添加工具调用到待处理队列
         */
        public void addPendingToolCall(String callId, JsonObject toolCall) {
            pendingToolCalls.put(callId, toolCall);
        }

        /**
         * 检查是否有待处理的工具调用
         */
        public boolean hasPendingToolCalls() {
            return !pendingToolCalls.isEmpty();
        }

        /**
         * 处理所有待处理的工具调用
         */
        public void processPendingToolCalls(OmniRealtimeConversation conversation) {
            if (pendingToolCalls.isEmpty()) {
                return;
            }

            for (Map.Entry<String, JsonObject> entry : pendingToolCalls.entrySet()) {
                String callId = entry.getKey();
                JsonObject toolCall = entry.getValue();

                String result = executeTool(toolCall);
                sendToolResult(conversation, callId, result);
            }

            pendingToolCalls.clear();
        }

        private String executeTool(JsonObject toolCall) {
            String functionName = toolCall.get("name").getAsString();
            JsonObject arguments = new Gson().fromJson(
                    toolCall.get("arguments").getAsString(),
                    JsonObject.class
            );

            System.out.println("[Tool Call] start handling: " + functionName + ", args: " + arguments);

            Function<JsonObject, String> handler = tools.get(functionName);
            if (handler == null) {
                return "client没有找到这个工具，调用失败。";
            }

            String result = handler.apply(arguments);
            System.out.println("[Tool Call] response: " + result);
            return result;
        }

        private void sendToolResult(OmniRealtimeConversation conversation, String callId, String output) {
            JsonObject item = new JsonObject();
            item.addProperty("id", "item_" + UUID.randomUUID().toString().replace("-", ""));
            item.addProperty("type", "function_call_output");
            item.addProperty("call_id", callId);
            item.addProperty("output", output);

            conversation.createItem(item);
        }

        // ===== 工具实现 =====

        private String getCurrentWeather(JsonObject args) {
            String location = args.get("location").getAsString();
            return location + "今天天气为霾转晴，气温4/-4℃，微风";
        }

        private String getFlightPrice(JsonObject args) {
            String src = args.get("src").getAsString();
            String dst = args.get("dst").getAsString();
            return src + "到" + dst + "的机票价格为200~300美元。";
        }

        private String getTrainPrice(JsonObject args) {
            String src = args.get("src").getAsString();
            String dst = args.get("dst").getAsString();
            return "invalid apikey error";
        }
    }

    /**
     * 会话处理器 - 处理 WebSocket 事件
     */
    static class ConversationHandler extends OmniRealtimeCallback {
        private final AudioPlayer audioPlayer;
        private final ToolRegistry toolRegistry;
        private final AtomicBoolean shouldStop = new AtomicBoolean(false);
        private final AtomicReference<StringBuilder> responseTextRef = new AtomicReference<>(new StringBuilder());

        private long lastPackageTime = 0;
        private boolean isFirstText = true;
        private boolean isFirstAudio = true;

        public ConversationHandler(AudioPlayer audioPlayer, ToolRegistry toolRegistry) {
            this.audioPlayer = audioPlayer;
            this.toolRegistry = toolRegistry;
        }

        public AtomicBoolean getShouldStop() {
            return shouldStop;
        }

        @Override
        public void onOpen() {
            System.out.println("连接已建立");
        }

        @Override
        public void onClose(int code, String reason) {
            System.out.println("连接已关闭");
            shouldStop.set(true);
        }

        @Override
        public void onEvent(JsonObject message) {
            String type = message.get("type").getAsString();

            switch (type) {
                case "session.created":
                    handleSessionCreated(message);
                    break;
                case "conversation.item.input_audio_transcription.completed":
                    handleTranscriptionCompleted(message);
                    break;
                case "response.audio_transcript.delta":
                case "response.text.delta":
                    handleTextDelta(message);
                    break;
                case "response.audio.delta":
                    handleAudioDelta(message);
                    break;
                case "input_audio_buffer.speech_started":
                    handleSpeechStarted();
                    break;
                case "input_audio_buffer.speech_stopped":
                    handleSpeechStopped();
                    break;
                case "response.function_call_arguments.done":
                    handleFunctionCall(message);
                    break;
                case "response.done":
                    handleResponseDone();
                    break;
                default:
                    break;
            }
        }

        private void handleSessionCreated(JsonObject message) {
            String sessionId = message.get("session").getAsJsonObject().get("id").getAsString();
            System.out.println("start session: " + sessionId);
        }

        private void handleTranscriptionCompleted(JsonObject message) {
            System.out.println("question: " + message.get("transcript").getAsString());
        }

        private void handleTextDelta(JsonObject message) {
            if (isFirstText) {
                isFirstText = false;
                System.out.println("first text latency from vad end: " +
                        (System.currentTimeMillis() - lastPackageTime) + " ms");
            }
            String text = message.get("delta").getAsString();
            responseTextRef.get().append(text);
        }

        private void handleAudioDelta(JsonObject message) {
            if (isFirstAudio) {
                isFirstAudio = false;
                System.out.println("first audio latency from vad end: " +
                        (System.currentTimeMillis() - lastPackageTime) + " ms");
            }
            System.out.println("audio interval: " + (System.currentTimeMillis() - lastPackageTime) + " ms");
            lastPackageTime = System.currentTimeMillis();
            audioPlayer.play(message.get("delta").getAsString());
        }

        private void handleSpeechStarted() {
            System.out.println("======VAD Speech Start======");
        }

        private void handleSpeechStopped() {
            System.out.println("======VAD Speech End======");
            lastPackageTime = System.currentTimeMillis();
            isFirstText = true;
            isFirstAudio = true;
        }

        private void handleFunctionCall(JsonObject message) {
            System.out.println("======TOOL CALL======");
            String callId = message.get("call_id").getAsString();
            toolRegistry.addPendingToolCall(callId, message);
        }

        private void handleResponseDone() {
            System.out.println("======RESPONSE DONE======");
            System.out.println("all response text: " + responseTextRef.get());
            responseTextRef.set(new StringBuilder());
        }

        /**
         * 检查是否有待处理的工具调用
         */
        public boolean hasPendingToolCalls() {
            return toolRegistry.hasPendingToolCalls();
        }

        /**
         * 处理所有待处理的工具调用
         */
        public void processPendingToolCalls(OmniRealtimeConversation conversation) {
            toolRegistry.processPendingToolCalls(conversation);
        }
    }
}
```

<a id="fig-code-group-6-websocket-tab"></a>

WebSocket

<a id="code-code-group-6-websocket"></a>

```python
import asyncio
import json
import base64
import os
import pyaudio
import websockets

# ==================== 常量定义 ====================
API_KEY = os.getenv("DASHSCOPE_API_KEY")
# 如果需要访问新加坡地域，请替换为：
# wss://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api-ws/v1/realtime
URL = "wss://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api-ws/v1/realtime"
MODEL = "qwen3.5-omni-plus-realtime"
VOICE = "Ethan"

# ==================== 工具定义 ====================
def get_current_weather(location):
    """查询指定城市天气"""
    return f"{location}今天天气为霾转晴，气温4/-4℃，微风"

def get_flight_price(src, dst):
    """查询飞机票价格"""
    return f"{src}到{dst}的机票价格为200~300美元。"

def get_train_price(src, dst):
    """查询火车票价格"""
    return f"{src}到{dst}的火车票价格为100~200元。"

# 工具名称到函数的映射
TOOL_FUNCTIONS = {
    "get_current_weather": get_current_weather,
    "get_flight_price": get_flight_price,
    "get_train_price": get_train_price,
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "当你想查询指定城市的天气时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "城市或县区，比如北京市、杭州市、余杭区等。",
                    }
                },
                "required": ["location"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_flight_price",
            "description": "当你想查询飞机票价格时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "src": {
                        "type": "string",
                        "description": "飞机起飞的城市，比如北京市、杭州市等。",
                    },
                    "dst": {
                        "type": "string",
                        "description": "飞机降落的城市，比如北京市、杭州市区等。",
                    },
                },
                "required": ["src", "dst"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_train_price",
            "description": "当你想查询火车票价格时非常有用。",
            "parameters": {
                "type": "object",
                "properties": {
                    "src": {
                        "type": "string",
                        "description": "火车出发的城市，比如北京市、杭州市等。",
                    },
                    "dst": {
                        "type": "string",
                        "description": "火车到达的城市，比如北京市、杭州市区等。",
                    },
                },
                "required": ["src", "dst"],
            },
        },
    },
]

# ==================== 工具调用处理 ====================
def handle_tool_call(name, arguments_str):
    """
    处理工具调用请求

    Args:
        name: 工具函数名称
        arguments_str: JSON 格式的入参字符串

    Returns:
        工具执行结果字符串
    """
    try:
        arguments = json.loads(arguments_str)
        print(f'[工具调用] 开始处理: name={name}, args={arguments}')

        func = TOOL_FUNCTIONS.get(name)
        if func is None:
            result = f"客户端未找到工具: {name}"
            print(f'[工具调用] 错误: {result}')
            return result

        result = func(**arguments)
        print(f'[工具调用] 完成: {result}')
        return result

    except Exception as e:
        error_msg = f"工具调用失败: {str(e)}"
        print(f'[工具调用] 异常: {error_msg}')
        return error_msg

# ==================== 主程序 ====================
async def main():
    """主函数：建立 WebSocket 连接并进行语音对话"""
    pya = pyaudio.PyAudio()
    speaker = pya.open(format=pyaudio.paInt16, channels=1, rate=24000, output=True)

    # 建立 WebSocket 连接
    headers = {
        "Authorization": f"bearer {API_KEY}",
        "X-DashScope-OmniRealtime": "true",
    }
    async with websockets.connect(
        f"{URL}?model={MODEL}", additional_headers=headers,
    ) as ws:
        await ws.recv()

        # 配置会话参数
        await ws.send(json.dumps({
            "type": "session.update",
            "session": {
                "modalities": ["text", "audio"],
                "voice": VOICE,
                "input_audio_format": "pcm16",
                "output_audio_format": "pcm16",
                "instructions": "你是个人助理小云",
                "turn_detection": {"type": "server_vad"},
                "input_audio_transcription": {"model": "qwen3-asr-flash-realtime"},
                "tools": TOOLS,
            },
        }))
        await ws.recv()

        # 音频采集协程
        async def send_audio():
            mic = pya.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True)
            try:
                while True:
                    data = mic.read(3200, exception_on_overflow=False)
                    await ws.send(json.dumps({
                        "type": "input_audio_buffer.append",
                        "audio": base64.b64encode(data).decode(),
                    }))
                    await asyncio.sleep(0.01)
            except asyncio.CancelledError:
                mic.close()

        pending = {}
        all_response_text = ""
        send_task = asyncio.create_task(send_audio())
        print("工具调用已启用，对着麦克风说话 (Ctrl+C 退出)...")

        # 事件处理循环
        async for raw in ws:
            msg = json.loads(raw)
            t = msg["type"]

            # 会话创建
            if t == "session.created":
                print(f"会话已启动: {msg['session']['id']}")

            # 播放音频
            elif t == "response.audio.delta":
                speaker.write(base64.b64decode(msg["delta"]))

            # 文本增量响应
            elif t in ("response.audio_transcript.delta", "response.text.delta"):
                all_response_text += msg.get("delta", "")

            # 用户语音转文本
            elif t == "conversation.item.input_audio_transcription.completed":
                print(f"[用户] {msg['transcript']}")

            # VAD 检测到语音开始
            elif t == "input_audio_buffer.speech_started":
                print("====== VAD 检测到语音开始 ======")

            # VAD 检测到语音结束
            elif t == "input_audio_buffer.speech_stopped":
                print("====== VAD 检测到语音结束 ======")

            # 收到工具调用请求
            elif t == "response.function_call_arguments.done":
                print("====== 收到工具调用请求 ======")
                pending[msg["call_id"]] = {
                    "name": msg["name"],
                    "arguments": msg["arguments"],
                }

            # 响应完成
            elif t == "response.done":
                if pending:
                    # 执行待处理的工具调用
                    for cid, info in pending.items():
                        result = handle_tool_call(info["name"], info["arguments"])
                        # 发送工具执行结果
                        await ws.send(json.dumps({
                            "type": "conversation.item.create",
                            "item": {
                                "type": "function_call_output",
                                "call_id": cid,
                                "output": result,
                            },
                        }))
                    pending.clear()
                    # 触发服务端继续生成回复
                    await ws.send(json.dumps({
                        "type": "response.create",
                        "response": {"modalities": ["text", "audio"]},
                    }))
                    print("====== 工具调用处理完成 ======")
                else:
                    # 普通响应完成，打印完整回复
                    if all_response_text:
                        print(f"[模型] {all_response_text}")
                    all_response_text = ""

        send_task.cancel()
        speaker.close()
        pya.terminate()

asyncio.run(main())
```

<a id="qwen-audio"></a>

<a id="function-calling-audio"></a>

### Qwen-Audio

-   **Qwen-Audio-Realtime**  通过 `conversation.item.create` [回传工具结果](../../speech-and-audio/speech-to-speech/qwen-audio-realtime-user-guides.md#fc60h303)，再发送 `response.create` 触发回复。
-   **Qwen-Audio-Live**  通过 `session.item.create` [回传前台函数的执行结果](../../speech-and-audio/speech-to-speech/qwen-audio-live.md#live-function-calling)，无需发送 `response.create`。

<a id="使用建议"></a>

<a id="d54eb398dbfh8"></a>

<a id="89a262c0b7vnl"></a>

## 使用建议

-   工具定义按输入 Token 计费，只传入本轮所需的工具。使用已知答案的测试用例，分别检查模型是否选对函数、参数是否正确。
    
    <a id="3abf650fc1qop"></a>
    
    <a id="1b7cadb10b2sa"></a>
    
    <a id="97fd4bb2e8x72"></a>
    
    <a id="14ed1e08a7g3w"></a>
    
    <a id="61c4cd0841kdo"></a>
    
    <a id="cf2f65edde0il"></a>
    
-   只执行允许的函数。校验参数和用户权限，转账、删除等高风险操作需先让用户确认。
    
    <a id="438f2c17bc50x"></a>
    
    <a id="24f0151c8bc54"></a>
    
-   设置超时和最大调用轮数。执行失败时，用原调用 ID 返回可供模型处理的错误，避免重复执行有副作用的操作。接口报错见[错误码](../../../../model-api-reference/preparations/error-code.md)。
    
    <a id="c9653409d73qi"></a>
    
    <a id="ca77c3eeccppz"></a>
    
    <a id="226e299496dqg"></a>
    
    <a id="de16e4dc96qjl"></a>
    
    <a id="df704a5ddcq11"></a>
    
    <a id="d241d77570f5a"></a>
    
    <a id="a95c18d468a4"></a>
    
    <a id="c2438606b55px"></a>
    

如果旧版 Qwen 应用通过系统消息描述工具，需自行解析模型文本中的 `<tool_call>` 标记。改用 `tools` 后，直接读取结构化调用，无需在提示词中重复声明。

<a id="b22c78e6c2oy5"></a>

<a id="3315cc8583qrr"></a>

<a id="bf6cf5c763hft"></a>

<a id="6b04acd0b2rn3"></a>

<a id="c86545f6d43e9"></a>

<a id="b751dfb277z1g"></a>

<a id="4eca20f071j8y"></a>

<a id="ffd45217614mw"></a>

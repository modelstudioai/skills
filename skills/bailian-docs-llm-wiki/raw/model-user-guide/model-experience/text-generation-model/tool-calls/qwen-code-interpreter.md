---
source_url: https://help.aliyun.com/zh/model-studio/qwen-code-interpreter
---

# 代码解释器

调用模型时启用内置的 Python 代码解释器，可使模型在沙箱环境里编写与运行 Python 代码，以解决数学计算、数据分析等复杂问题。

<a id="使用方式"></a>

<a id="529c63eb16f2d"></a>

## 使用方式

代码解释器功能支持三种调用方式，启用参数有所不同：

> Chat Completions API 和 DashScope 仅支持 `qwen3.5-plus` 和 `qwen3-max`（思考模式）。

<a id="sec-tabs"></a>

<a id="openai-兼容-responses-api"></a>

<a id="openai-兼容-responses-api-h4"></a>

#### OpenAI 兼容-Responses API

通过 `tools` 参数启用代码解释器功能，需添加 `code_interpreter` 工具。

<a id="code-block"></a>

```python
# 导入依赖与创建客户端...
response = client.responses.create(
    model="qwen4-max",
    input="123的21次方是多少？",
    tools=[
        {"type": "code_interpreter"}
    ],
    extra_body={
        "enable_thinking": True
    }
)

print(response.output_text)
```

<a id="openai-兼容-chat-completions-api"></a>

<a id="openai-兼容-chat-completions-api-h4"></a>

#### OpenAI 兼容-Chat Completions API

在 API 请求中传入 `enable_code_interpreter: true` 即可启用代码解释器。

<a id="code-block-2"></a>

```python
# 导入依赖与创建客户端...
completion = client.chat.completions.create(
    # 需使用支持代码解释器的模型
    model="qwen3.5-plus",
    messages=[{"role": "user", "content": "123的21次方是多少？"}],
    # 由于 enable_code_interpreter 非 OpenAI 标准参数，使用 Python SDK 需要通过 extra_body 传入（使用Node.js SDK 需作为顶层参数传入）
    extra_body={
        "enable_code_interpreter": True,
        # 代码解释器功能仅支持思考模式调用
        "enable_thinking": True,
    },
    # 仅支持流式输出调用
    stream=True
)
```

> Chat Completions API 无法获取代码解释器运行的代码信息，如需获取请使用 Responses API 或 DashScope 协议。

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

在 API 请求中设置 `enable_code_interpreter` 为`true`即可启用代码解释器。

<a id="code-block-3"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将{WorkspaceId}替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
response = client.multimodal.chat.create(
    model="qwen3.5-plus",
    messages=[{"role": "user", "content": "123的21次方是多少？"}],
    # 通过 enable_code_interpreter 参数开启代码解释器
    parameters={"enable_code_interpreter": True},
    # 代码解释器功能仅支持思考模式
    enable_thinking=True,
    # 仅支持流式输出调用
    stream=True
)
```

代码解释器运行的代码将通过`tool_info`字段返回。

启用后，模型将分阶段处理请求：

1.  **思考**：模型分析用户请求，并生成解决问题的思路和步骤。
2.  **代码执行**：模型生成并执行 Python 代码。
3.  **结果整合**：模型接收代码执行结果，并规划后续步骤。
4.  **回复**：模型生成自然语言回复。

> 第二步和第三步可能循环执行多次。

不同 API 返回的字段有所差异：

-   Responses API：思考内容通过 output 中 type="reasoning" 的对象返回，代码执行通过 type="code\_interpreter\_call" 返回，回复通过 type="message" 返回。
-   Chat Completions API / DashScope：思考内容通过 reasoning\_content 字段返回，回复通过 content 字段返回。DashScope 额外支持 tool\_info 字段返回代码内容。

<a id="支持的模型"></a>

<a id="980e4e9787miv"></a>

<a id="ci_rec_title"></a>

<a id="ci_other_title"></a>

## 支持的模型

支持 Qwen3.5 及后续版本中的 Max、Plus、Flash 和开源模型（qwen3.6-27b 除外）。

-   DeepSeek：deepseek-v4.1-flash-1017、deepseek-v4.1-flash-1214、deepseek-v4-flash-0731
-   Kimi：kimi-k3.1-pro

<a id="快速开始"></a>

<a id="744bf8e1c66p3"></a>

## 快速开始

以下示例演示代码解释器如何高效解决数学计算问题。

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

python

<a id="code-code-group-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx",
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

response = client.responses.create(
    model="qwen4-max",
    input="12的3次方",
    tools=[
        {
            "type": "code_interpreter"
        }
    ],
    extra_body = {
        "enable_thinking": True
    }
)
# 取消以下注释查看中间过程输出
# print(response.output)
print("="*20+"回复内容"+"="*20)
print(response.output_text)
print("="*20+"Token 消耗与工具调用"+"="*20)
print(response.usage)
```

<a id="fig-code-group-javascript-tab"></a>

javascript

<a id="code-code-group-javascript"></a>

```javascript
import OpenAI from "openai";
import process from 'process';

const openai = new OpenAI({
    // 若没有配置环境变量，请用百炼API Key将下行替换为：apiKey: "sk-xxx",
    apiKey: process.env.DASHSCOPE_API_KEY,
    // 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
});

async function main() {
    const response = await openai.responses.create({
        model: "qwen4-max",
        input: "请计算12的三次方",
        tools: [
            { type: "code_interpreter" }
        ],
        enable_thinking: true
    });

    console.log("====================回复内容====================");
    console.log(response.output_text);

    // 打印工具调用次数
    console.log("====================Token 消耗与工具调用====================");
    if (response.usage && response.usage.x_tools) {
        console.log(`代码解释器运行次数: ${response.usage.x_tools.code_interpreter?.count || 0}`);
    }
    // 取消以下注释查看中间过程的输出
    // console.log(JSON.stringify(response.output[0], null, 2));
}

main();
```

<a id="fig-code-group-bash-tab"></a>

bash

<a id="code-code-group-bash"></a>

```bash
# 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-d '{
    "model": "qwen4-max",
    "input": "请计算12的三次方",
    "tools": [
        {"type": "code_interpreter"}
    ],
    "enable_thinking": true
}'
```

<a id="36fa335a3df1z"></a>

###### 响应示例

<a id="code-block-4"></a>

```text
====================回复内容====================
12的3次方等于 **1728**。

计算过程：
12³ = 12 × 12 × 12 = 144 × 12 = 1728
====================Token 消耗与工具调用====================
ResponseUsage(input_tokens=1160, input_tokens_details=InputTokensDetails(cached_tokens=0), output_tokens=195, output_tokens_details=OutputTokensDetails(reasoning_tokens=105), total_tokens=1355, x_tools={'code_interpreter': {'count': 1}})
```

<a id="响应解析"></a>

<a id="95fd5ba526qza"></a>

## 响应解析

以下示例使用 OpenAI Python SDK，演示如何在流式响应中解析 API 返回的数据。

<a id="code-block-5"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 以下为华北2（北京）地域的URL，调用时请将 {WorkspaceId} 替换为真实的业务空间ID，各地域的URL不同。
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
)

response = client.responses.create(
    model="qwen4-max",
    input="12的3次方",
    tools=[
        {"type": "code_interpreter"}
    ],
    extra_body={
        "enable_thinking": True
    },
    stream=True
)

def print_section(title):
    print(f"\n{'=' * 20}{title}{'=' * 20}")

current_section = None
final_response = None

for event in response:
    # 思考过程增量输出
    if event.type == "response.reasoning_text.delta":
        if current_section != "reasoning":
            print_section("思考过程")
            current_section = "reasoning"
        print(event.delta, end="", flush=True)

    # 代码解释器调用完成
    elif event.type == "response.output_item.done" and hasattr(event.item, "code"):
        print_section("代码执行")
        print(f"代码:\n{event.item.code}")
        if event.item.outputs:
            print(f"结果: {event.item.outputs[0].logs}")
        current_section = "code"

    # 最终回复增量输出
    elif event.type == "response.output_text.delta":
        if current_section != "answer":
            print_section("完整回复")
            current_section = "answer"
        print(event.delta, end="", flush=True)

    # 响应完成，保存最终结果用于获取 usage
    elif event.type == "response.completed":
        final_response = event.response

# 输出 Token 消耗和工具调用次数
if final_response and final_response.usage:
    print_section("Token 消耗与工具调用")
    usage = final_response.usage
    print(f"输入 Token: {usage.input_tokens}")
    print(f"输出 Token: {usage.output_tokens}")
    print(f"思考 Token: {usage.output_tokens_details.reasoning_tokens}")
    # 若模型未实际调用代码解释器（如简单问题直接给出结果），响应不含 x_tools 字段
    if hasattr(usage, 'x_tools'):
        print(f"代码解释器调用次数: {usage.x_tools.get('code_interpreter', {}).get('count', 0)}")
    else:
        print("代码解释器调用次数: 0")
```

<a id="注意事项"></a>

<a id="8c21a1ed873gp"></a>

## 注意事项

-   代码解释器与 [Function Calling](qwen-function-calling.md) 互斥，不可同时启用。
    
    > 同时启用会报错。
    
-   启用代码解释器后，单次请求会触发多次模型推理，`usage` 字段汇总所有调用的 Token 消耗。
    
-   大模型在进行精确数值计算（如时间戳转换、日期格式化、复杂数学运算等）时可能产生偏差。建议在涉及精确计算的场景下启用代码解释器，由 Python 代码完成计算，以确保结果准确。
    

<a id="计费说明"></a>

<a id="13a18236ef2en"></a>

## 计费说明

启用代码解释器工具**限时免费**，但会增加 Token 消耗。

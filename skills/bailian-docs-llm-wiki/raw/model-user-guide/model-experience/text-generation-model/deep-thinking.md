---
source_url: https://help.aliyun.com/zh/model-studio/deep-thinking
---

# 深度思考

深度思考模型在生成回复前先进行推理，从而在逻辑推理、数学计算等复杂任务中提升准确性。

在[体验中心](https://bailian.console.aliyun.com/model/experience/text)中选择混合思考模型，用同一个问题对比开启和关闭思考时的回答与耗时。调用示例见[快速开始](#0be77a07d89w8)。

<a id="使用方式"></a>

<a id="bf233b1632s0l"></a>

## 使用方式

**混合思考模式**允许按请求开启或关闭思考。Responses 使用 `reasoning.effort` 调节思考强度，DashScope 使用 `enable_thinking` 开关思考。**仅思考模式**的模型始终先思考，无法关闭。

流式输出可以边生成边查看。部分开源模型（如 qwen3.5-122b-a10b 和 qwen3.5-27b）仅支持流式输出。商业版模型的非流式调用方式见[常见问题](#b654fdb6bblx9)。

<a id="支持的模型"></a>

<a id="78286fdc35hlw"></a>

## 支持的模型

使用 Responses 前，请核对[支持的模型和参数](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#f8eeeafac1c22)。

<a id="accordion-千问模型"></a>

千问模型

<table><thead><tr><th>系列</th><th>模型</th><th>思考模式</th></tr></thead><tbody><tr><td>Qwen4</td><td>qwen4-max、qwen4-35b-a3b</td><td>默认开启，可关闭</td></tr><tr><td>Qwen3.8</td><td>qwen3.8-max、qwen3.8-max-0902<br>qwen3.8-flash、qwen3.8-omni-flash</td><td>默认开启，可关闭</td></tr><tr><td rowspan="2">Qwen3.8<br>开源版</td><td>qwen3.8-27b</td><td>默认开启，可关闭</td></tr><tr><td>qwen3.8-2.4t-a95b</td><td>始终开启</td></tr><tr><td rowspan="2">Qwen3.7</td><td>qwen3.7-max、qwen3.7-max-2026-05-20<br>qwen3.7-max-2026-06-08<br>qwen3.7-plus、qwen3.7-plus-2026-05-26<br>qwen3.7-flash、qwen3.7-flash-2026-07-15</td><td>默认开启，可关闭</td></tr><tr><td>qwen3.7-max-preview、qwen3.7-max-2026-05-17</td><td>始终开启</td></tr><tr><td>Qwen3.6</td><td>qwen3.6-plus、qwen3.6-plus-2026-04-02<br>qwen3.6-flash、qwen3.6-flash-2026-04-16</td><td>默认开启，可关闭</td></tr><tr><td>Qwen3.6<br>开源版</td><td>qwen3.6-35b-a3b、qwen3.6-27b</td><td>默认开启，可关闭</td></tr><tr><td>Qwen3.5<br>商业版</td><td>qwen3.5-plus、qwen3.5-plus-2026-02-15<br>qwen3.5-flash、qwen3.5-flash-2026-02-23</td><td>默认开启，可关闭</td></tr><tr><td>Qwen3.5<br>开源版</td><td>qwen3.5-397b-a17b、qwen3.5-122b-a10b<br>qwen3.5-27b、qwen3.5-35b-a3b</td><td>默认开启，可关闭</td></tr><tr><td>Qwen3<br>商业版</td><td>qwen-plus、qwen-plus-latest<br>qwen-plus-2025-04-28 及之后的快照版模型<br>qwen-flash<br>qwen-flash-2025-07-28 及之后的快照版模型</td><td>默认关闭，可开启</td></tr></tbody></table>

<a id="accordion-其他模型"></a>

其他模型

<table><thead><tr><th>系列</th><th>模型</th><th>思考模式</th></tr></thead><tbody><tr><td rowspan="2">DeepSeek<br>阿里云百炼</td><td>deepseek-v4.1-flash、deepseek-v4.1-flash-1017<br>deepseek-v4.1-flash-1214、deepseek-v4-pro</td><td>默认开启，可关闭</td></tr><tr><td>deepseek-r1 蒸馏模型</td><td>始终开启</td></tr><tr><td rowspan="2">DeepSeek<br>硅基流动</td><td>siliconflow/deepseek-v3.2<br>siliconflow/deepseek-v3.1-terminus</td><td>默认关闭，可开启</td></tr><tr><td>siliconflow/deepseek-r1-0528</td><td>始终开启</td></tr><tr><td rowspan="2">DeepSeek<br>快手万擎</td><td>vanchin/deepseek-v3.2-think<br>vanchin/deepseek-v3.1-terminus</td><td>默认关闭，可开启</td></tr><tr><td>vanchin/deepseek-r1</td><td>始终开启</td></tr><tr><td rowspan="3">Kimi<br>阿里云百炼</td><td>kimi-k3.1-pro、kimi-k3.1-pro-prime<br>kimi-k3</td><td>默认开启，可关闭</td></tr><tr><td>kimi-k2.6、kimi-k2.5</td><td>默认关闭，可开启</td></tr><tr><td>kimi-k2.7-code</td><td>始终开启</td></tr><tr><td rowspan="2">Kimi<br>月之暗面</td><td>kimi/kimi-k2.6、kimi/kimi-k2.5</td><td>默认开启，可关闭</td></tr><tr><td>kimi/kimi-k3.1-pro、kimi/kimi-k3<br>kimi/kimi-k3.1-pro-highspeed<br>kimi/kimi-k2.7-code<br>kimi/kimi-k2.7-code-highspeed</td><td>始终开启</td></tr><tr><td rowspan="2">GLM</td><td>glm-5.4、glm-5.3</td><td>始终开启</td></tr><tr><td>glm-5.2、glm-5.2-fast-preview、glm-5.1、glm-5</td><td>默认开启，可关闭</td></tr><tr><td>MiniMax<br>阿里云百炼</td><td>MiniMax-M2.5</td><td>始终开启</td></tr><tr><td rowspan="3">MiniMax<br>稀宇科技</td><td>MiniMax/MiniMax-M4<br>MiniMax/MiniMax-M3.1-Flash</td><td>始终开启</td></tr><tr><td>MiniMax/MiniMax-M3</td><td>默认自适应，可关闭</td></tr><tr><td>MiniMax/MiniMax-M2.7、MiniMax/MiniMax-M2.5<br>MiniMax/MiniMax-M2.1</td><td>始终开启</td></tr><tr><td>Stepfun</td><td>stepfun/step-3.7-flash、stepfun/step-5<br>stepfun/step-5-preview</td><td>始终开启</td></tr><tr><td>Ling</td><td>antdigital/Ling-3.1-flash<br>antdigital/ling-3.2-air</td><td>默认开启，可关闭</td></tr><tr><td>Xing</td><td>Xing/Xing4.1-Preview</td><td>默认开启，可关闭</td></tr></tbody></table>

-   对 glm-5.4 设置 `enable_thinking=false` 会返回 `invalid_parameter_error`。可将 `reasoning_effort` 设为 `low`、`high` 或 `max` 调节思考强度。
-   MiniMax/MiniMax-M4 和 MiniMax/MiniMax-M3.1-Flash 的 `reasoning_effort` 可设为 `low`、`medium`、`high`、`xhigh` 或 `max`，默认为 `max`。
-   MiniMax/MiniMax-M3 通过 `thinking` 控制思考模式，可选 `adaptive`（自适应，默认）或 `disabled`（关闭）。详见 [MiniMax-稀宇科技](../../use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)。
-   kimi/kimi-k2.6、kimi/kimi-k2.7-code、kimi/kimi-k2.7-code-highspeed 将于 2027 年 1 月 1 日下线。[查看迁移建议](../../../product-updates/release-notes/model-depreciation.md#cn2027jan01h)
-   MiniMax/MiniMax-M2.7、MiniMax/MiniMax-M2.5、MiniMax/MiniMax-M2.1 将于 2027 年 1 月 1 日下线。[查看迁移建议](../../../product-updates/release-notes/model-depreciation.md#cn2027jan01h)

<a id="快速开始"></a>

<a id="0be77a07d89w8"></a>

<a id="h2_demo_deep_thinking"></a>

## 快速开始

用 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 设置环境变量 `DASHSCOPE_API_KEY`，用同地域的[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。

<a id="sec-tabs"></a>

<a id="responses"></a>

<a id="responses-h4"></a>

#### Responses

<a id="476b0d8764uct"></a>

<a id="aa3379a8a8m8l"></a>

<a id="8a6ac5c012uov"></a>

<a id="code-block"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

stream = client.responses.create(
    model="qwen4-max",
    input="计算 137 × 281 + 69 的值，仅输出最终整数。",
    reasoning={"effort": "low"},
    store=False,
    stream=True,
)

print("思考过程")
answer_started = False
for event in stream:
    if event.type == "response.reasoning_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "response.output_text.delta":
        if not answer_started:
            print("\n答案")
            answer_started = True
        print(event.delta, end="", flush=True)
    elif event.type == "response.completed":
        print("\n思考 Token 数", event.response.usage.output_tokens_details.reasoning_tokens)
    elif event.type in ("response.incomplete", "response.failed", "error"):
        raise RuntimeError(event.type)
```

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

> Qwen3.5 系列须使用多模态接口。若遇到 `url error`，请参见[模型与调用接口不匹配或 SDK 版本过低](../../../model-api-reference/preparations/error-code.md#error_url)。

<a id="ed8257af27xad"></a>

<a id="4ac031f0676c1"></a>

<a id="e93608c894qfe"></a>

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
import dashscope

# 以下为华北2（北京）地域的配置，调用时请将{WorkspaceId}替换为真实的业务空间ID，各地域的region取值不同。
client = dashscope.Client(
    # 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：api_key="sk-xxx",
    # 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = [{"role": "user", "content": [{"text": "计算 137 × 281 + 69 的值，仅输出最终整数。"}]}]

completion = client.multimodal.chat.create(
    # 可按需更换为其它深度思考模型
    model="qwen4-max",
    messages=messages,
    enable_thinking=True,
    stream=True,
    # 流式输出默认为增量模式：每个数据块仅包含新生成的内容。
)

# 定义完整思考过程
reasoning_content = ""
# 定义完整回复
answer_content = ""
# 判断是否结束思考过程并开始回复
is_answering = False

print("=" * 20 + "思考过程" + "=" * 20)

for chunk in completion:
    # 获取当前chunk的内容（流式输出默认为增量模式）
    content_text = chunk.choices[0].delta.content or ""
    reasoning_text = chunk.choices[0].delta.reasoning_content or ""
    # 如果思考过程与回复皆为空，则忽略
    if content_text == "" and reasoning_text == "":
        pass
    else:
        # 如果当前为思考过程
        if reasoning_text != "" and content_text == "":
            print(reasoning_text, end="", flush=True)
            reasoning_content += reasoning_text
        # 如果当前为回复
        elif content_text != "":
            if not is_answering:
                print("\n" + "=" * 20 + "完整回复" + "=" * 20)
                is_answering = True
            print(content_text, end="", flush=True)
            answer_content += content_text

# 如果您需要打印完整思考过程与完整回复，请将以下代码解除注释后运行
# print("=" * 20 + "完整思考过程" + "=" * 20 + "\n")
# print(f"{reasoning_content}")
# print("=" * 20 + "完整回复" + "=" * 20 + "\n")
# print(f"{answer_content}")
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
// DashScope Java SDK 3.0.0 或更高版本
import java.util.Collections;
import java.util.List;
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.errors.DashScopeException;
import com.alibaba.dashscope.types.common.ResponseStream;
import com.alibaba.dashscope.types.multimodal.ContentPart;
import com.alibaba.dashscope.types.multimodal.MultimodalChatChunk;
import com.alibaba.dashscope.types.multimodal.MultimodalChatCreateParams;
import com.alibaba.dashscope.types.multimodal.MultimodalChoice;
import com.alibaba.dashscope.types.multimodal.MultimodalMessage;
import com.alibaba.dashscope.types.multimodal.MultimodalOutputMessage;

public class Main {
    private static StringBuilder reasoningContent = new StringBuilder();
    private static StringBuilder finalContent = new StringBuilder();
    private static boolean isFirstPrint = true;

    private static void handleMultimodalChatChunk(MultimodalChatChunk chunk) {
        MultimodalChoice choice = chunk.firstChoice();
        // 判断choice与消息是否存在
        if (choice == null || choice.getMessage() == null) {
            return;
        }
        MultimodalOutputMessage message = choice.getMessage();
        // 思考内容（流式输出默认为增量模式：每个数据块仅包含新生成的内容）
        String reasoning = message.getReasoningContent() == null ? "" : message.getReasoningContent();
        // 回复内容
        String content = message.text() == null ? "" : message.text();

        if (!reasoning.isEmpty()) {
            reasoningContent.append(reasoning);
            if (isFirstPrint) {
                System.out.println("====================思考过程====================");
                isFirstPrint = false;
            }
            System.out.print(reasoning);
        }

        if (!content.isEmpty()) {
            finalContent.append(content);
            if (!isFirstPrint) {
                System.out.println("\n====================完整回复====================");
                isFirstPrint = true;
            }
            System.out.print(content);
        }
    }

    public static void main(String[] args) {
        // 以下为华北2（北京）地域的配置，调用时请将{WorkspaceId}替换为真实的业务空间ID，各地域的region取值不同。
        try (DashScopeClient client = DashScopeClient.builder()
                // 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
                // 若没有配置环境变量，请用阿里云百炼API Key将下行替换为：.apiKey("sk-xxx")
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            List<MultimodalMessage> messages = Collections.singletonList(
                    MultimodalMessage.user(Collections.singletonList(ContentPart.text("计算 137 × 281 + 69 的值，仅输出最终整数。"))));
            // 流式输出默认为增量模式：每个数据块仅包含新生成的内容。
            try (ResponseStream<MultimodalChatChunk> responses = client.multimodal().chat().createStreaming(
                    MultimodalChatCreateParams.builder()
                            .model("qwen4-max")
                            .messages(messages)
                            .enableThinking(true)
                            .build())) {
                for (MultimodalChatChunk chunk : responses) {
                    handleMultimodalChatChunk(chunk);
                }
            }
//             打印最终结果
//            if (reasoningContent.length() > 0) {
//                System.out.println("\n====================完整回复====================");
//                System.out.println(finalContent.toString());
//            }
        } catch (DashScopeException e) {
            // SDK 3.x 调用失败抛出 DashScopeException，自带错误码、HTTP 状态码与请求 ID，便于排障
            System.err.println("调用失败: code=" + e.getCode()
                    + ", HTTP状态码=" + e.getStatusCode()
                    + ", 请求ID=" + e.getRequestId());
        }
        System.exit(0);
    }
}
```

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
# ======= 重要提示 =======
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
# 以下为北京地域url，若使用华北2（北京）地域的模型，需将url替换为：https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation
# === 执行时请删除该注释 ===
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-H "X-DashScope-SSE: enable" \
-d '{
    "model": "qwen4-max",
    "input":{
        "messages":[
            {
                "role": "user",
                "content": [{"text": "计算 137 × 281 + 69 的值，仅输出最终整数。"}]
            }
        ]
    },
    "parameters":{
        "enable_thinking": true,
        "incremental_output": true,
        "result_format": "message"
    }
}'
```

<a id="0a46d1b6d1jwu"></a>

<a id="ea1e31951foc2"></a>

<a id="3434f14720siq"></a>

<a id="ba3b8246a48qv"></a>

<a id="24452535a8371"></a>

<a id="1e0bfae0c9vk1"></a>

<a id="code-block-2"></a>

```text
思考过程
137 × 281 = 137 × 280 + 137 = 38497
38497 + 69 = 38566

答案
38566
```

<a id="核心能力"></a>

<a id="f8de8e9a49ucb"></a>

<a id="8fa1d9d3a7jxk"></a>

## 核心能力

<a id="关闭思考"></a>

<a id="5a3fefa9786lt"></a>

### 关闭思考

对于混合思考模型，修改[快速开始](#0be77a07d89w8)中的以下参数即可关闭思考。

<a id="sec-tabs-2"></a>

<a id="responses-2"></a>

<a id="responses-2-h4"></a>

#### Responses

<a id="0f2b6b7fcalv1"></a>

<a id="504bfa803c59y"></a>

<a id="9296838816y68"></a>

<a id="20bbe18d4apdz"></a>

<a id="afb225cc29u3t"></a>

<a id="code-block-3"></a>

```python
reasoning={"effort": "none"},
```

要重新开启思考，将 `none` 改为模型支持的[思考强度档位](#reasoning-effort)。

<a id="dashscope-2"></a>

<a id="dashscope-2-h4"></a>

#### DashScope

<a id="fbd4f30ff2lyr"></a>

<a id="c1a078ac98toz"></a>

<a id="d7b4e7164300j"></a>

<a id="81dc6a7769h34"></a>

<a id="adea09a017k6l"></a>

<a id="f64c0e57dfnap"></a>

<a id="code-block-4"></a>

```python
enable_thinking=False,
```

Java 使用 `.enableThinking(false)`，HTTP 请求在 `parameters` 中设置 `"enable_thinking": false`。

<a id="设置思考强度"></a>

<a id="reasoning-effort"></a>

### 设置思考强度

简单任务可降低思考强度以缩短响应时间。多步推理任务可提高思考强度，但可能消耗更多 Token。

<a id="sec-tabs-3"></a>

<a id="responses-3"></a>

<a id="responses-3-h4"></a>

#### Responses

<a id="code-block-5"></a>

```python
reasoning={"effort": "high"},
```

各模型的档位映射和默认值见 [`reasoning.effort`](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#f8eeeafac1c22)。

<a id="dashscope-3"></a>

<a id="dashscope-3-h4"></a>

#### DashScope

<a id="code-block-6"></a>

```python
parameters={"reasoning_effort": "high"},
```

建议不要同时设置 `reasoning_effort` 和 `thinking_budget`，否则可能导致请求失败。

各模型的档位映射和默认值见 [`reasoning_effort`](../../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md#2a1c410015otp)。

<a id="token-预算"></a>

<a id="e7c0002fe4meu"></a>

### Token 预算

<a id="sec-tabs-4"></a>

<a id="responses-4"></a>

<a id="responses-4-h4"></a>

#### Responses

用 `max_output_tokens` 设置输出上限。思考 Token [是否计入上限](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#f8eeeafac1c22)取决于模型，无法单独限制思考长度。达到上限时，响应状态为 `incomplete`，回复可能被截断。如果思考用完了全部预算，则不会返回答案。

<a id="code-block-7"></a>

```python
max_output_tokens=2048,
```

<a id="dashscope-4"></a>

<a id="dashscope-4-h4"></a>

#### DashScope

`thinking_budget` 只限制思考 Token 数。达到上限后，模型开始生成回复。kimi-k3.1-pro 和 kimi-k3 不支持该参数，deepseek-v4.1-flash 会忽略该参数。参见[支持的模型和默认值](../../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md#2a1c410015otp)。

<a id="code-block-8"></a>

```python
thinking_budget=500,
```

<a id="传递思考过程"></a>

<a id="jln7docdq5et5"></a>

<a id="6q1m6d42gm7zm"></a>

<a id="zj18n55n2hahz"></a>

<a id="myoz9dl6pyu63"></a>

<a id="83wsvftv26m9f"></a>

<a id="ayokqnr2jhn7d"></a>

<a id="9llmpvme58had"></a>

### 传递思考过程

<a id="sec-tabs-5"></a>

<a id="responses-5"></a>

<a id="responses-5-h4"></a>

#### Responses

要让模型参考上一轮的思考过程，请将完整的 `output` 追加到下一轮的 `input`，保留其中的 `reasoning` 条目。仅用 `previous_response_id` [接续对话](../../../model-api-reference/qwen-api-reference/migrate-to-responses.md#conversation)时，不会自动传递明文思考过程。

<a id="code-block-9"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

history = []
questions = [
    "31 乘以 7 是多少？只答数字。",
    "再加 9 等于多少？只答数字。",
]
for question in questions:
    history.append({"role": "user", "content": question})
    response = client.responses.create(
        model="qwen4-max",
        input=history,
        reasoning={"effort": "low"},
        store=False,
    )
    history.extend(response.output)
    print(response.output_text)
```

<a id="dashscope-5"></a>

<a id="dashscope-5-h4"></a>

#### DashScope

要让模型参考上一轮的思考过程，请设置 `preserve_thinking=true`，并将包含 `reasoning_content` 的 `assistant` 消息原样追加到 `messages`。

模型使用的历史思考按输入 Token 计费。[查看支持的模型和默认值](../../../model-api-reference/qwen-api-reference/qwen-api-via-dashscope.md#preserve-thinking)

<a id="2hybb7qx5x673"></a>

<a id="km28zc40ouxpi"></a>

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

messages = []
questions = [
    "31 乘以 7 是多少？只答数字。",
    "再加 9 等于多少？只答数字。",
]
for question in questions:
    messages.append({"role": "user", "content": [{"text": question}]})
    stream = client.multimodal.chat.create(
        model="qwen4-max",
        messages=messages,
        enable_thinking=True,
        parameters={"preserve_thinking": True},
        stream=True,
    )
    answer = ""
    reasoning = ""
    for chunk in stream:
        delta = chunk.choices[0].delta
        answer += delta.content or ""
        reasoning += delta.reasoning_content or ""
    messages.append({
        "role": "assistant",
        "content": [{"text": answer}],
        "reasoning_content": reasoning,
    })
    print(answer)
```

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
# 各地域的API Key不同。获取API Key：https://help.aliyun.com/zh/model-studio/get-api-key
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation" \
-H "Authorization: Bearer $DASHSCOPE_API_KEY" \
-H "Content-Type: application/json" \
-H "X-DashScope-SSE: enable" \
-d '{
    "model": "qwen4-max",
    "input":{
        "messages":[
            {
                "role": "user",
                "content": [{"text": "31 乘以 7 是多少？只答数字。"}]
            },
            {
                "role": "assistant",
                "content": [{"text": "217"}],
                "reasoning_content": "31 × 7 = 217"
            },
            {
                "role": "user",
                "content": [{"text": "再加 9 等于多少？只答数字。"}]
            }
        ]
    },
    "parameters":{
        "enable_thinking": true,
        "preserve_thinking": true,
        "incremental_output": true,
        "result_format": "message"
    }
}'
```

<a id="1wpk5lk2sxtce"></a>

<a id="rq5sek85kfs70"></a>

两轮依次输出 `217` 和 `226`。

<a id="计费说明"></a>

<a id="e1b6949c321lc"></a>

## 计费说明

-   思考内容按输出 Token 计费。
    
-   部分混合思考模型在思考与非思考模式下价格不同。模型输出了思考过程时，所有输出 Token（包括思考 Token 和回复 Token）均按思考模式的输出价格计费。
    
    > 若模型在思考模式下未输出思考过程，则按非思考模式价格计费。
    

<a id="常见问题"></a>

<a id="b654fdb6bblx9"></a>

## 常见问题

<a id="accordion-q-怎么关闭思考模式"></a>

Q：怎么关闭思考模式？

使用 Responses 时，如果模型支持关闭思考，设置 `reasoning.effort="none"`。使用 DashScope 时，请按模型选择参数。

-   混合思考模式模型（如 qwen3.6-plus、deepseek-v4-pro）：将 `enable_thinking` 设为 `false` 即可关闭；
-   仅思考模式模型（如 glm-5.4、glm-5.3、kimi-k2.7-code）：无法关闭。
-   kimi-k3.1-pro 和 kimi-k3 默认开启思考，可通过 `enable_thinking=false` 关闭，但建议保持开启。kimi-k3.1-pro 关闭思考会显著影响输出效果，强烈建议保持开启。

<a id="accordion-q-如何确认思考模式是否已开启"></a>

Q：如何确认思考模式是否已开启？

使用 Responses 时，在 `response.completed` 中查看 `usage.output_tokens_details.reasoning_tokens`。值大于 0 表明本次请求生成了思考 Token。

<a id="accordion-q-如何以非流式-同步-方式调用深度思考模型"></a>

Q：如何以非流式（同步）方式调用深度思考模型？

对于支持非流式输出的模型，在 Responses 请求中设置 `stream=False`。复用[快速开始](#0be77a07d89w8)中的 OpenAI 客户端，直接读取返回对象的 `output_text`。需要思考摘要时，从 `output` 中的 `reasoning` 项读取 `summary`。

<a id="code-block-10"></a>

```python
response = client.responses.create(
    model="qwen4-max",
    input="计算 137 × 281 + 69 的值，仅输出最终整数。",
    reasoning={"effort": "low", "summary": "auto"},
    store=False,
    stream=False,
)
for item in response.output:
    if item.type == "reasoning":
        for part in item.summary:
            print(part.text)
print(response.output_text)
```

<a id="accordion-q-免费额度用完后如何购买-token"></a>

Q：免费额度用完后如何购买 Token？

前往[费用与成本](https://usercenter2.aliyun.com/home)中心充值，保持账户余额充足即可正常调用模型。

> 超出免费额度后自动扣费，出账周期为分钟级，消费明细请前往 [**账单详情**](https://billing-cost.console.aliyun.com/finance/expense-report/expense-detail-by-instance) 进行查看。

<a id="accordion-q-如何接入-chatbox-cherry-studio-cline-或-dify"></a>

Q：如何接入 Chatbox、Cherry Studio、Cline 或 Dify？

请根据所用工具参考以下步骤：

> 以下以常用工具为例，其他大模型工具的接入方法类似。

<a id="sec-tabs-6"></a>

<a id="chatbox"></a>

<a id="chatbox-h4"></a>

#### Chatbox

请参见[Chatbox](https://help.aliyun.com/zh/model-studio/cline-tool)。

<a id="cherry-studio"></a>

<a id="cherry-studio-h4"></a>

#### Cherry Studio

请参见[Cherry Studio](../../../token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)。

<a id="cline"></a>

<a id="cline-h4"></a>

#### Cline

请参见[Cline](../../../token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)。

<a id="accordion-q-可以上传图片或文档进行提问吗"></a>

Q：可以上传图片或文档进行提问吗？

Qwen4-35B-A3B 支持文本、图片和视频输入。Qwen3-VL 模型支持图片深度思考，[Qwen-Long](specialized-models/long-context-qwen-long.md) 模型支持文档输入。

<a id="accordion-q-如何在使用-langchain-时输出思考过程"></a>

Q：如何在使用 LangChain 时输出思考过程？

请按以下步骤操作：

1.  **更新依赖库**
    
    将 `langchain_community` 和 `dashscope` 更新到最新版本：
    

<a id="code-block-11"></a>

```bash
pip install -U langchain_community dashscope
```

2.  **调用深度思考模型**
    
    通过以下代码分别打印思考过程与回复内容：
    

<a id="code-block-12"></a>

```python
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_core.messages import HumanMessage

chatLLM = ChatTongyi(
    # 您可按需更换为其它深度思考模型
    model="qwen4-max",
    model_kwargs={
        "enable_thinking":True
    }
)
completion = chatLLM.stream(
    [HumanMessage(content="你是谁")])
is_answering = False
print("="*20+"思考过程 "+"="*20)
for chunk in completion:
    if chunk.additional_kwargs.get("reasoning_content"):
        print(chunk.additional_kwargs.get("reasoning_content"),end="",flush=True)
    else:
        if not is_answering:
            print("\n"+"="*20+"回复内容"+"="*20)
            is_answering = True
        print(chunk.content,end="",flush=True)
```

<a id="accordion-q-如何查看-token-用量和调用次数"></a>

Q：如何查看 Token 用量和调用次数？

模型调用发生后**分钟级**即可在监控图表查看。登录模型监控页面（[北京](https://bailian.console.aliyun.com/cn-beijing/model/telemetry)或[新加坡](https://bailian.console.aliyun.com/ap-southeast-1/model/telemetry)），在左侧导航栏选择**运维管理** > **模型监控**进入监控概览页，设置查询条件（例如，选择时间范围、业务空间等），再在**模型列表**区域找到目标模型并单击**查看详情**，即可查看该模型的调用统计结果。具体请参见[模型监控](../../model-monitoring/model-telemetry.md)文档。

> 监控数据按分钟级更新，仅供参考，不作为计费依据。

<a id="accordion-q-长提示词生成失败或超时怎么办"></a>

Q：长提示词生成失败或超时怎么办？

如果模型支持关闭思考，可在 Responses 请求中设置 `reasoning.effort="none"`。如需保留思考，设置 `stream=True` 逐步接收输出，并将客户端超时时间调至 180 秒或更长。

<a id="accordion-q-使用第三方客户端调用深度思考模型时-输出思考标签后客户端断连怎么办"></a>

Q：使用第三方客户端调用深度思考模型时，输出思考标签后客户端断连怎么办？

排查步骤：

-   检查客户端网络连接的稳定性。
-   将客户端升级至最新版本。
-   查看客户端日志，确认断连时间点与思考标签输出的关联。

您也可以通过 DashScope API 直接调用模型，验证思考功能是否正常工作。

<a id="accordion-q-使用视觉模型-如-qwen3-vl-plus-进行图片安全判断时-模型结论与内容描述矛盾怎么办"></a>

Q：使用视觉模型（如 qwen3-vl-plus）进行图片安全判断时，模型结论与内容描述矛盾怎么办？

视觉模型输出的安全判断是模型生成文本的一部分，并非独立的内容审核裁决。该结论可能随模型版本和所在区域不同而变化，也可能与同一次响应中的内容描述不一致，因此不建议将其作为内容合规的唯一依据。

如果您需要稳定、统一的安全判断标准，请接入 AI 安全护栏，对模型的输入与输出进行独立的内容审核。具体请参见[AI 安全护栏](../../security-and-compliance/content-security.md)。

<a id="api-参考"></a>

<a id="8202e9793agxx"></a>

## API 参考

[Responses 参数](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#f8eeeafac1c22)和[深度思考示例](../../../model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md#example-deep-thinking-title)。

深度思考模型的输入输出参数，请参见[文本生成](../../../model-api-reference/qwen-api-reference.md)。

<a id="错误码"></a>

<a id="2048aa1f92x46"></a>

## 错误码

执行报错时，请参见[错误码](../../../model-api-reference/preparations/error-code.md)排查解决。

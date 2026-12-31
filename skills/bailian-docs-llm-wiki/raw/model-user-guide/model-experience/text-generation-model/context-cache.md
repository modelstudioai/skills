---
source_url: https://help.aliyun.com/zh/model-studio/context-cache
---

# 上下文缓存（Context Cache）

多次请求开头完全相同的部分称为公共前缀。上下文缓存复用这部分内容的计算结果，可以缩短响应时间、降低输入成本，不影响回复效果。

[隐式缓存](context-cache.md#2317ea09cfxok)在支持该功能的模型上默认开启。如果需要在有效期内稳定复用指定内容，可以使用[显式缓存](context-cache.md#825f201c5fy6o)。一次请求只使用一种缓存模式。

| 对比项 | 显式缓存 | 隐式缓存 |
| --- | --- | --- |
| 缓存方式 | 在要复用的内容末尾设置断点。部分模型支持[自动设置断点](explicit-cache-qwen4.md#advanced) | 默认开启，无法手动关闭。系统自动匹配公共前缀，不保证命中 |
| 最短前缀 | 1,024 Token | 百炼部署的模型为 1,024 Token，部分第三方模型为 512 Token，详见[命中条件](context-cache.md#cf508f91cc3x4) |
| 有效期 | 默认 5 分钟，部分模型支持 [1 小时](context-cache.md#explicit-cache-ttl) | 无固定有效期，系统定期清理 |
| 输入计费 | 创建、命中和普通输入分别计费。[创建单价](https://bailian.console.aliyun.com/cn-beijing/model/market)取决于有效期。[显式缓存计费示例](context-cache.md#904e3da8aatwp) | 命中和普通输入分别计费，无额外创建费用。[隐式缓存计费示例](context-cache.md#7768a4362ailr) |
| 支持的模型 | [支持显式缓存的模型](context-cache.md#29f4500309mmr) | [支持隐式缓存的模型](context-cache.md#05160254d97rg) |

在 Responses API 中开启 [Session 缓存](context-cache.md#7fc35587e9byq)后，系统优先使用显式缓存。模型仅支持隐式缓存时，命中部分仍按隐式缓存计费。

预置吞吐（PTU）部署支持上下文缓存，命中部分按[缓存折算系数](../../model-high-speed-inference/tpm-reservation-index/tpm-reservation-long-input.md#tpm-long-input-conversion-h2)消耗额度。

<a id="显式缓存"></a>

<a id="825f201c5fy6o"></a>

<a id="d041c165d4wi3"></a>

## 显式缓存

显式缓存可以复用从输入开头到指定位置的计算结果。这个位置称为**缓存断点**。

-   **连续追问**时，在每轮 Responses API 请求中开启 [Session 缓存](context-cache.md#7fc35587e9byq)。从第二轮起，只需提供上轮响应 ID 和新问题。
-   **独立提问**时，可在系统指令、参考资料等固定内容末尾[手动设置断点](context-cache.md#e6a07a16d4o9z)。每次发送完整资料，只更换断点后的问题。

<a id="显式缓存调用示例"></a>

<a id="7fc35587e9byq"></a>

### 显式缓存调用示例

代码生成一份库存表，分两次查询不同商品的库存。输出第二行的**命中**大于 0，表示第二次请求复用了缓存。

将北京地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 存入环境变量 `DASHSCOPE_API_KEY`，用[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。curl 示例还需要 Bash 和 jq。

<a id="sec-tabs"></a>

<a id="responses-api"></a>

<a id="responses-api-h4"></a>

#### Responses API

1.  每轮都设置请求头 `x-dashscope-session-cache: enable`，开启 [Session 缓存](../../../model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md#example-session-cache-title)。该请求头的默认值为 `disable`。
2.  第一轮发送库存表和问题。保留默认设置 `store=true`，以便下一轮[通过响应 ID 引用历史消息](context-cache.md#faq-ttl-h3)。
3.  第二轮只发送新问题，将第一轮响应顶层的 `id` 传给 `previous_response_id`。仅设置 `previous_response_id` 不会开启 Session 缓存。

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
import time
from openai import OpenAI

session_client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
    default_headers={"x-dashscope-session-cache": "enable"},
)

# 生成一份超过 1,024 Token 的库存表。
stock = "\n".join(f"商品 A{i:03d} 库存 {i * 3} 件" for i in range(1, 121))
first = session_client.responses.create(
    model="qwen4-max",
    input=stock + "\n商品 A037 有多少件？只回答数字。",
)

# 只发送追问，用上一轮的响应 ID 关联库存表和回答。
time.sleep(0.3)
second = session_client.responses.create(
    model="qwen4-max",
    previous_response_id=first.id,
    input="商品 A038 有多少件？只回答数字。",
)

for response in (first, second):
    details = response.usage.input_tokens_details
    print("库存", response.output_text, "输入", response.usage.input_tokens,
          "创建", details.cache_write_tokens, "命中", details.cached_tokens)
```

<a id="fig-code-group-node-js-tab"></a>

Node.js

<a id="code-code-group-node-js"></a>

```javascript
import OpenAI from "openai";

const sessionClient = new OpenAI({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
    defaultHeaders: { "x-dashscope-session-cache": "enable" },
});

const stock = Array.from({ length: 120 }, (_, i) => {
    const id = String(i + 1).padStart(3, "0");
    return "商品 A" + id + " 库存 " + (i + 1) * 3 + " 件";
}).join("\n");

const first = await sessionClient.responses.create({
    model: "qwen4-max",
    input: stock + "\n商品 A037 有多少件？只回答数字。",
});

await new Promise(resolve => setTimeout(resolve, 300));
const second = await sessionClient.responses.create({
    model: "qwen4-max",
    previous_response_id: first.id,
    input: "商品 A038 有多少件？只回答数字。",
});

for (const response of [first, second]) {
    const details = response.usage.input_tokens_details;
    console.log("库存", response.output_text, "输入", response.usage.input_tokens,
        "创建", details.cache_write_tokens, "命中", details.cached_tokens);
}
```

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses"
stock=$(for i in {1..120}; do
  printf '商品 A%03d 库存 %d 件\n' "$i" "$((i * 3))"
done)

request() {
  curl -fsS "$url" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -H "x-dashscope-session-cache: enable" \
    -d @-
}

show_usage() {
  jq -r '
    .usage as $u |
    .output[].content[]? | select(.type == "output_text") |
    "库存 \(.text) 输入 \($u.input_tokens) " +
    "创建 \($u.input_tokens_details.cache_write_tokens) 命中 \($u.input_tokens_details.cached_tokens)"'
}

first=$(jq -n --arg stock "$stock" '{
  model: "qwen4-max",
  input: ($stock + "\n商品 A037 有多少件？只回答数字。")
}' | request)
printf '%s\n' "$first" | show_usage
id=$(printf '%s\n' "$first" | jq -er '.id')

sleep 0.3
jq -n --arg id "$id" '{
  model: "qwen4-max",
  previous_response_id: $id,
  input: "商品 A038 有多少件？只回答数字。"
}' | request | show_usage
```

**示例输出**

<a id="code-block"></a>

```text
库存 111 输入 1715 创建 1709 命中 0
库存 114 输入 1743 创建 28 命中 1709
```

第二轮没有重发库存表，但 `usage.input_tokens` 仍包含历史消息，共 1,743 个 Token。

-   从缓存中读取 **1,709 个**（`usage.input_tokens_details.cached_tokens`）。
-   新写入缓存 **28 个**（`usage.input_tokens_details.cache_write_tokens`）。
-   其余 **6 个**按普通输入计费。

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

两次请求都在系统消息中发送完整的库存表，并在表格所在的文本块上设置 `cache_control`。模型响应后才会创建缓存，请等第一次请求完成后再发送第二个问题。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
# DashScope Python SDK 2.x
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

stock = "\n".join(f"商品 A{i:03d} 库存 {i * 3} 件" for i in range(1, 121))
prefix = {
    "type": "text",
    "text": stock,
    "cache_control": {"type": "ephemeral"},
}
questions = ["商品 A037 有多少件？只回答数字。", "商品 A038 有多少件？只回答数字。"]

for question in questions:
    response = client.multimodal.chat.create(
        model="qwen4-max",
        messages=[
            {"role": "system", "content": [prefix]},
            {"role": "user", "content": [{"text": question}]},
        ],
    )
    details = response.usage.prompt_tokens_details
    print("库存", response.output_text, "输入", response.usage.input_tokens,
          "创建", details["cache_creation_input_tokens"], "命中", details["cached_tokens"])
```

<a id="fig-code-group-2-java-tab"></a>

Java

<a id="code-code-group-2-java"></a>

```java
// Main.java (DashScope Java SDK 3.x)
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.multimodal.ContentPart;
import com.alibaba.dashscope.types.multimodal.MultimodalChatCreateParams;
import com.alibaba.dashscope.types.multimodal.MultimodalMessage;
import java.util.List;
import java.util.Map;
import java.util.StringJoiner;

public class Main {
    public static void main(String[] args) {
        StringJoiner stock = new StringJoiner("\n");
        for (int i = 1; i <= 120; i++) {
            stock.add("商品 A%03d 库存 %d 件".formatted(i, i * 3));
        }
        var prefix = ContentPart.text(stock.toString())
                .withValue("cache_control", Map.of("type", "ephemeral"));
        var system = MultimodalMessage.system(List.of(prefix));
        var questions = List.of(
                "商品 A037 有多少件？只回答数字。",
                "商品 A038 有多少件？只回答数字。");

        try (var client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            for (String question : questions) {
                var user = MultimodalMessage.user(List.of(ContentPart.text(question)));
                var response = client.multimodal().chat().create(
                        MultimodalChatCreateParams.builder()
                                .model("qwen4-max")
                                .messages(List.of(system, user))
                                .build());
                var usage = response.getUsage();
                var details = (Map<?, ?>) usage.getExtra().get("prompt_tokens_details");
                System.out.printf("库存 %s 输入 %d 创建 %s 命中 %s%n",
                        response.outputText(), usage.getInputTokens(),
                        details.get("cache_creation_input_tokens"), details.get("cached_tokens"));
            }
        }
    }
}
```

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"
stock=$(for i in {1..120}; do
  printf '商品 A%03d 库存 %d 件\n' "$i" "$((i * 3))"
done)

for question in \
  "商品 A037 有多少件？只回答数字。" \
  "商品 A038 有多少件？只回答数字。"
do
  jq -n --arg stock "$stock" --arg question "$question" '{
    model: "qwen4-max",
    input: {messages: [
      {role: "system", content: [{
        type: "text",
        text: $stock,
        cache_control: {type: "ephemeral"}
      }]},
      {role: "user", content: [{text: $question}]}
    ]}
  }' | curl -fsS "$url" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d @- | jq -r '
      .usage.prompt_tokens_details as $u |
      .output.choices[0].message.content[0].text as $answer |
      "库存 \($answer) 输入 \(.usage.input_tokens) " +
      "创建 \($u.cache_creation_input_tokens) 命中 \($u.cached_tokens)"'
done
```

**示例输出**

<a id="code-block-2"></a>

```text
库存 111 输入 1683 创建 1659 命中 0
库存 114 输入 1683 创建 0 命中 1659
```

第一次请求写入了 1,659 个 Token，第二次全部复用。`usage.input_tokens` 包含命中量。第二次请求的普通输入是 `1,683 − 1,659 = 24` 个 Token。

在 `usage.prompt_tokens_details` 中，`cache_creation_input_tokens` 表示写入量，`cached_tokens` 表示命中量。

<a id="anthropic-兼容"></a>

<a id="anthropic-兼容-h4"></a>

#### Anthropic 兼容

两次请求都在 `system` 中发送完整的库存表，并在表格所在的文本块上设置 `cache_control`。模型响应后才会创建缓存，请等第一次请求完成后再更换 `messages` 中的问题。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
import os
from anthropic import Anthropic

client = Anthropic(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
)

stock = "\n".join(f"商品 A{i:03d} 库存 {i * 3} 件" for i in range(1, 121))
prefix = {
    "type": "text",
    "text": stock,
    "cache_control": {"type": "ephemeral"},
}
questions = ["商品 A037 有多少件？只回答数字。", "商品 A038 有多少件？只回答数字。"]

for question in questions:
    response = client.messages.create(
        model="qwen4-max",
        max_tokens=2048,
        system=[prefix],
        messages=[{"role": "user", "content": question}],
    )
    usage = response.usage
    answer = "".join(block.text for block in response.content if block.type == "text")
    written = usage.cache_creation_input_tokens or 0
    cached = usage.cache_read_input_tokens or 0
    total = usage.input_tokens + written + cached
    print("库存", answer, "输入", total, "创建", written, "命中", cached)
```

<a id="fig-code-group-3-node-js-tab"></a>

Node.js

<a id="code-code-group-3-node-js"></a>

```javascript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
});

const stock = Array.from({ length: 120 }, (_, i) => {
    const id = String(i + 1).padStart(3, "0");
    return "商品 A" + id + " 库存 " + (i + 1) * 3 + " 件";
}).join("\n");
const prefix = {
    type: "text",
    text: stock,
    cache_control: { type: "ephemeral" },
};
const questions = ["商品 A037 有多少件？只回答数字。", "商品 A038 有多少件？只回答数字。"];

for (const question of questions) {
    const response = await client.messages.create({
        model: "qwen4-max",
        max_tokens: 2048,
        system: [prefix],
        messages: [{ role: "user", content: question }],
    });
    const usage = response.usage;
    const answer = response.content.filter(block => block.type === "text")
        .map(block => block.text).join("");
    const written = usage.cache_creation_input_tokens ?? 0;
    const cached = usage.cache_read_input_tokens ?? 0;
    const total = usage.input_tokens + written + cached;
    console.log("库存", answer, "输入", total, "创建", written, "命中", cached);
}
```

<a id="fig-code-group-3-curl-tab"></a>

curl

<a id="code-code-group-3-curl"></a>

```bash
url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic/v1/messages"
stock=$(for i in {1..120}; do
  printf '商品 A%03d 库存 %d 件\n' "$i" "$((i * 3))"
done)

for question in \
  "商品 A037 有多少件？只回答数字。" \
  "商品 A038 有多少件？只回答数字。"
do
  jq -n --arg stock "$stock" --arg question "$question" '{
    model: "qwen4-max",
    max_tokens: 2048,
    system: [{
      type: "text",
      text: $stock,
      cache_control: {type: "ephemeral"}
    }],
    messages: [{role: "user", content: $question}]
  }' | curl -fsS "$url" \
    -H "x-api-key: $DASHSCOPE_API_KEY" \
    -H "anthropic-version: 2023-06-01" \
    -H "Content-Type: application/json" \
    -d @- | jq -r '
      .usage as $u |
      [.content[] | select(.type == "text") | .text] | join("") as $answer |
      ($u.cache_creation_input_tokens // 0) as $written |
      ($u.cache_read_input_tokens // 0) as $cached |
      ($u.input_tokens + $written + $cached) as $total |
      "库存 \($answer) 输入 \($total) 创建 \($written) 命中 \($cached)"'
done
```

**示例输出**

<a id="code-block-3"></a>

```text
库存 111 输入 1683 创建 1659 命中 0
库存 114 输入 1683 创建 0 命中 1659
```

第一次写入 1,659 个 Token，第二次全部复用。第二次的 `usage.input_tokens` 为 24，只统计普通输入。

加上创建量（`usage.cache_creation_input_tokens`）和命中量（`usage.cache_read_input_tokens`），总输入为 `24 + 0 + 1,659 = 1,683` 个 Token。

<a id="支持显式缓存的模型"></a>

<a id="29f4500309mmr"></a>

### 支持显式缓存的模型

在 Responses API 中，只有部分模型支持[手动设置断点](context-cache.md#e6a07a16d4o9z)。

| 模型系列 | 模型 ID |
| --- | --- |
| 千问 Max | qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-06-08、qwen3.7-max-2026-05-20 |
| 千问 Plus | qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen3.6-plus、qwen3.5-plus、qwen3.5-plus-2026-04-20、qwen-plus |
| 千问 Flash | qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen3.6-flash、qwen3.5-flash、qwen-flash |
| 千问 Coder | qwen3-coder-flash |
| 千问 Character | qwen-plus-character（仅限北京） |
| 千问 Doc | qwen-doc-turbo |
| 千问开源 | qwen4-35b-a3b、qwen3.8-27b、qwen3.8-2.4t-a95b |
| Kimi | kimi-k3.1-pro、kimi-k3、kimi-k2.7-code、kimi-k2.6、kimi-k2.5 |
| GLM | glm-5.1 |

<a id="显式缓存的范围与限制"></a>

<a id="6b2bbf688a3dl"></a>

<a id="3ac7cbab7fzz0"></a>

### 显式缓存的范围与限制

从输入开头到断点所在内容块的末尾都可以缓存。缓存写入后，同一账号使用同一模型，在有效期内保持前缀和断点不变，即可命中。最后一个断点之后的问题按普通输入计费。

| 项目 | 说明 |
| --- | --- |
| 消息内容 | 可缓存系统指令、用户提供的资料、历史回复和工具调用结果。 |
| 图片和文件 | 模型和接口都需支持相应的输入类型和缓存标记。 |
| 工具定义 | 需与系统消息一起缓存，不能单独缓存。 |
| 最短前缀 | 从输入开头到每个断点至少有 **1,024 个 Token**。 |
| 断点数量 | 每次请求最多 **4 个**，包括[自动断点](explicit-cache-qwen4.md#auto)。超出时只保留最后 4 个有效断点。 |
| 断点标记 | `prompt_cache_breakpoint` 的 `mode` 固定为 `explicit`，`cache_control` 的 `type` 固定为 `ephemeral`。 |
| 回溯范围 | 系统从每个断点向前最多检查 **20 个 `content` 块**。新增内容较多时，保留原前缀末尾的断点。 |

<a id="设置缓存断点和有效期"></a>

<a id="e6a07a16d4o9z"></a>

### 设置缓存断点和有效期

手动指定缓存范围时，在要复用的最后一个内容块上设置断点。每次请求都发送完整资料，保持断点位置不变，只更换断点后的问题。

-   使用 **Responses API** 时，仅 qwen4-max、qwen4-35b-a3b、kimi-k3.1-pro 和 kimi-k3 支持手动设置断点。在请求体顶层设置 `"prompt_cache_options": {"mode": "explicit"}`，在内容块上设置 `"prompt_cache_breakpoint": {"mode": "explicit"}`。
-   使用 **DashScope 或 Anthropic 兼容接口**时，在内容块上设置 `"cache_control": {"type": "ephemeral"}`。使用 DashScope 时，将消息的 `content` 写成数组。参见[显式缓存调用示例](context-cache.md#7fc35587e9byq)。

缓存**图片或文件**时，在对应的内容块上设置断点，保持从输入开头到断点的内容和顺序不变。使用 Responses API 时，文件对应的内容块类型为 `input_file`。

<a id="accordion-在图片上设置缓存断点"></a>

在图片上设置缓存断点

两次请求都在**图片内容块**上设置断点。先问图中是什么动物，再问它身上有什么花纹。断点后的问题按普通输入计费。

创建缓存时，输入开头到图片末尾至少要有 **1,024 个 Token**，不包括断点后的问题。前缀太短时，可以把共用的分类规则等固定内容放在图片前面。

<a id="sec-tabs-2"></a>

<a id="responses-api-2"></a>

<a id="responses-api-2-h4"></a>

#### Responses API

在 `input_image` 上设置 `prompt_cache_breakpoint`，将问题放在随后的 `input_text` 中。用 `extra_body` 在请求体顶层传入 `prompt_cache_options`。

<a id="code-block-4"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

image = {
    "type": "input_image",
    "image_url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png",
    "prompt_cache_breakpoint": {"mode": "explicit"},
}
questions = [
    "图中是什么动物？只回答动物名称。",
    "图中的动物身上是条纹还是斑点？只回答条纹或斑点。",
]

for question in questions:
    response = client.responses.create(
        model="qwen4-max",
        input=[{
            "role": "user",
            "content": [image, {"type": "input_text", "text": question}],
        }],
        extra_body={"prompt_cache_options": {"mode": "explicit"}},
    )
    details = response.usage.input_tokens_details
    print(response.output_text, "创建", details.cache_write_tokens,
          "命中", details.cached_tokens)
```

第二次请求的示例输出为 `条纹 创建 0 命中 1078`。

在 `usage.input_tokens_details` 中，`cached_tokens` 表示命中量，`cache_write_tokens` 表示创建量。

<a id="dashscope-2"></a>

<a id="dashscope-2-h4"></a>

#### DashScope

在 `image` 所在的内容块中设置 `cache_control`。

<a id="code-block-5"></a>

```python
# DashScope Python SDK 2.x
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

image = {
    "image": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png",
    "cache_control": {"type": "ephemeral"},
}
questions = [
    "图中是什么动物？只回答动物名称。",
    "图中的动物身上是条纹还是斑点？只回答条纹或斑点。",
]

for question in questions:
    response = client.multimodal.chat.create(
        model="qwen4-max",
        messages=[{
            "role": "user",
            "content": [image, {"text": question}],
        }],
    )
    details = getattr(response.usage, "prompt_tokens_details", None) or {}
    print(response.output_text, "创建", details.get("cache_creation_input_tokens", 0),
          "命中", details.get("cached_tokens", 0))
```

第二次请求的示例输出为 `条纹 创建 0 命中 1042`。其中图片占 1,026 个 Token（`usage.image_tokens`）。

在 `usage.prompt_tokens_details` 中，`cached_tokens` 表示命中量，`cache_creation_input_tokens` 表示创建量。

<a id="anthropic-兼容-2"></a>

<a id="anthropic-兼容-2-h4"></a>

#### Anthropic 兼容

在 `type` 为 `image` 的内容块上设置 `cache_control`，与 `source` 同级。

<a id="code-block-6"></a>

```python
import os
from anthropic import Anthropic

client = Anthropic(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
)

image = {
    "type": "image",
    "source": {
        "type": "url",
        "url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png",
    },
    "cache_control": {"type": "ephemeral"},
}
questions = [
    "图中是什么动物？只回答动物名称。",
    "图中的动物身上是条纹还是斑点？只回答条纹或斑点。",
]

for question in questions:
    response = client.messages.create(
        model="qwen4-max",
        max_tokens=2048,
        messages=[{
            "role": "user",
            "content": [image, {"type": "text", "text": question}],
        }],
    )
    answer = "".join(item.text for item in response.content if item.type == "text")
    usage = response.usage
    print(answer, "创建", usage.cache_creation_input_tokens,
          "命中", usage.cache_read_input_tokens)
```

第二次请求的示例输出为 `条纹 创建 0 命中 1042`。

在 `usage` 中，`cache_read_input_tokens` 表示命中量，`cache_creation_input_tokens` 表示创建量。

<a id="accordion-追加资料时-如何复用原来的缓存"></a>

追加资料时，如何复用原来的缓存？

追加资料后，系统从新断点向前最多检查 [20 个内容块](context-cache.md#3ac7cbab7fzz0)，复用匹配的最长缓存前缀。

用 Responses API 查询运费时，第一次在运费表 A 末尾设置断点。第二次保留表 A 的内容，追加运费表 B，并将断点移到表 B 末尾。

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)


def rates(start, end):
    return "\n".join(f"线路 R{i:03d} 运费 {2 * i + 80} 元" for i in range(start, end + 1))


def query(tables, route):
    content = [{"type": "input_text", "text": table} for table in tables]
    content[-1]["prompt_cache_breakpoint"] = {"mode": "explicit"}
    content.append({"type": "input_text", "text": f"线路 {route} 运费多少元？只回答数字。"})
    response = client.responses.create(
        model="qwen4-max",
        input=[{"role": "user", "content": content}],
        extra_body={"prompt_cache_options": {"mode": "explicit"}},
    )
    details = response.usage.input_tokens_details
    written = details.cache_write_tokens
    cached = details.cached_tokens
    regular = response.usage.input_tokens - written - cached
    print("运费", response.output_text, "创建", written, "命中", cached, "普通输入", regular)


table_a = rates(1, 120)
table_b = "\n" + rates(121, 150)
query([table_a], "R025")
query([table_a, table_b], "R139")
```

<a id="fig-code-group-4-node-js-tab"></a>

Node.js

<a id="code-code-group-4-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

function rates(start, end) {
    return Array.from({ length: end - start + 1 }, (_, i) => {
        const n = start + i;
        const id = String(n).padStart(3, "0");
        return "线路 R" + id + " 运费 " + (2 * n + 80) + " 元";
    }).join("\n");
}

async function query(tables, route) {
    const content = tables.map(text => ({ type: "input_text", text }));
    content.at(-1).prompt_cache_breakpoint = { mode: "explicit" };
    const question = "线路 " + route + " 运费多少元？只回答数字。";
    content.push({ type: "input_text", text: question });
    const response = await client.responses.create({
        model: "qwen4-max",
        input: [{ role: "user", content }],
        prompt_cache_options: { mode: "explicit" },
    });
    const details = response.usage.input_tokens_details;
    const written = details.cache_write_tokens;
    const cached = details.cached_tokens;
    const regular = response.usage.input_tokens - written - cached;
    console.log("运费", response.output_text, "创建", written,
        "命中", cached, "普通输入", regular);
}

const tableA = rates(1, 120);
const tableB = "\n" + rates(121, 150);
await query([tableA], "R025");
await query([tableA, tableB], "R139");
```

**示例输出**

<a id="code-block-7"></a>

```text
运费 130 创建 1722 命中 0 普通输入 20
运费 358 创建 420 命中 1722 普通输入 20
```

第二次请求复用了表 A 的 1,722 个 Token，只写入新增的 420 个 Token。**1,024 个 Token 的最低要求适用于整个前缀**，因此表 B 可以更短。断点后的问题按[普通输入计费](context-cache.md#904e3da8aatwp)。

将断点移到表 B 末尾后，表 A 的缓存不会续期。如需单独复用表 A 并为其续期，请保留表 A 末尾的断点，在表 B 末尾再设置一个断点。

<a id="使用多个缓存断点"></a>

<a id="2bb8a2e7desl2"></a>

#### 使用多个缓存断点

可以按内容的更新频率设置多个断点。每个断点对应的前缀都必须**至少包含 1,024 个 Token**，长度从输入开头算起。

1.  在系统指令末尾设置第一个断点。检索结果变化时，仍能复用系统指令。
2.  在检索结果末尾设置第二个断点。对同一份资料追问时，可一并复用系统指令和检索结果。
3.  如需复用对话历史，可在历史消息末尾再设置一个断点，把当前问题放在最后。

<a id="设置缓存有效期-ttl"></a>

<a id="explicit-cache-ttl"></a>

#### 设置缓存有效期（TTL）

显式缓存的默认有效期为 5 分钟（`5m`）。保留原断点并命中缓存时，系统会自动[续期](explicit-cache-qwen4.md#ttl-rules)。

qwen4-max、qwen4-35b-a3b、kimi-k3.1-pro 和 kimi-k3 支持将有效期设为 1 小时（`1h`）。

-   使用 **Responses API** 的 Session 缓存或手动断点时，在请求体顶层的 `prompt_cache_options` 中添加 `"ttl": "1h"`。使用 [OpenAI Python SDK](../../../model-api-reference/preparations/install-sdk.md) 时，通过 `extra_body` 传入 `prompt_cache_options`。
-   使用 **DashScope 或 Anthropic 兼容接口**时，在内容块的 `cache_control` 中添加 `"ttl": "1h"`。

从 `5m` 升级到 `1h` 时，升级部分按 [1 小时的缓存创建单价](explicit-cache-qwen4.md#billing)计费。详见[计费示例](context-cache.md#904e3da8aatwp)。

<a id="缓存工具定义"></a>

<a id="a7c4e9f21bn6q"></a>

#### 缓存工具定义

使用 Function Calling 时，在系统消息末尾设置断点，可以一起缓存工具定义和系统消息。直接在 `tools` 中添加 `cache_control` 会被忽略，无法单独缓存工具定义。

工具定义会序列化为 JSON，参与前缀匹配。建议每次复用同一份 `tools`，保持工具排列顺序、字段顺序和结构一致，包括空字段和可选字段。

<a id="accordion-复用天气查询工具的定义"></a>

复用天气查询工具的定义

用 Responses API 询问两座城市的天气。两次请求复用同一份工具定义和系统消息。系统消息中加入城市代码表，使前缀达到 1,024 个 Token 的最低要求。示例不执行天气查询。

<a id="fig-code-group-5"></a>

<a id="fig-code-group-5-python-tab"></a>

Python

<a id="code-code-group-5-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 每次请求都复用相同的工具列表和城市代码表。
tools = [{
    "type": "function",
    "name": "get_weather",
    "description": "Get the weather in a city.",
    "parameters": {
        "type": "object",
        "properties": {"city": {"type": "string"}},
        "required": ["city"],
    },
}]
codes = "\n".join(f"城市代码 C{i:03d} 对应第 {i} 个服务区" for i in range(1, 101))
questions = ["北京现在的天气怎么样？", "上海现在的天气怎么样？"]

for question in questions:
    response = client.responses.create(
        model="qwen4-max",
        tools=tools,
        input=[
            {"role": "system", "content": [{
                "type": "input_text",
                "text": codes,
                "prompt_cache_breakpoint": {"mode": "explicit"},
            }]},
            {"role": "user", "content": question},
        ],
        extra_body={"prompt_cache_options": {"mode": "explicit"}},
    )
    details = response.usage.input_tokens_details
    names = [item.name for item in response.output if item.type == "function_call"]
    print("工具", names, "输入", response.usage.input_tokens,
          "创建", details.cache_write_tokens, "命中", details.cached_tokens)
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

const tools = [{
    type: "function",
    name: "get_weather",
    description: "Get the weather in a city.",
    parameters: {
        type: "object",
        properties: { city: { type: "string" } },
        required: ["city"],
    },
}];
const codes = Array.from({ length: 100 }, (_, i) => {
    const id = String(i + 1).padStart(3, "0");
    return "城市代码 C" + id + " 对应第 " + (i + 1) + " 个服务区";
}).join("\n");
const questions = [
    "北京现在的天气怎么样？",
    "上海现在的天气怎么样？"
];

for (const question of questions) {
    const response = await client.responses.create({
        model: "qwen4-max",
        tools,
        input: [
            { role: "system", content: [{
                type: "input_text",
                text: codes,
                prompt_cache_breakpoint: { mode: "explicit" },
            }] },
            { role: "user", content: question },
        ],
        prompt_cache_options: { mode: "explicit" },
    });
    const details = response.usage.input_tokens_details;
    const names = response.output.filter(item => item.type === "function_call")
        .map(item => item.name);
    console.log("工具", names, "输入", response.usage.input_tokens,
        "创建", details.cache_write_tokens, "命中", details.cached_tokens);
}
```

**示例输出**

<a id="code-block-8"></a>

```text
工具 ['get_weather'] 输入 1799 创建 1783 命中 0
工具 ['get_weather'] 输入 1799 创建 0 命中 1783
```

第二次请求复用了 1,783 个 Token，包括工具定义和系统消息。

<a id="并行调用工具时的断点位置"></a>

<a id="h3-parallel-tool-opt"></a>

#### 并行调用工具时的断点位置

如果只需要复用工具定义和系统消息，保留系统消息末尾的断点即可。将断点移到大量工具结果之后，原前缀可能超出 [20 个内容块的回溯范围](context-cache.md#3ac7cbab7fzz0)。

使用 [Responses API 回传工具结果](tool-calls/qwen-function-calling.md#e819c10e32nge)时，先将完整的 `response.output` 追加到对话历史，再为每个 `function_call` 分别追加一条 `function_call_output`，用 `call_id` 对应调用和结果。

<a id="显式缓存计费"></a>

<a id="904e3da8aatwp"></a>

### 显式缓存计费

一次请求可以同时读取已有缓存、写入新内容。每个输入 Token 只按下表中的一项计费。输出 Token 的计费方式不变。

| 输入部分 | 如何确定 Token 数 | 适用单价 |
| --- | --- | --- |
| 读取缓存 | 从已有缓存读取的部分，不含升级有效期的部分 | 显式缓存命中单价 |
| 创建缓存 | 新写入的前缀、已有前缀的新增部分，以及从 5m 升级到 1h 的部分 | 对应有效期的显式缓存创建单价 |
| 普通输入 | 既未读取也未写入缓存的部分，例如断点后的问题 | 输入单价 |

以 Responses API 查询运费为例。第一次请求发送运费表 A，后续每次请求都按顺序发送表 A 和表 B。断点设在最后一张表的末尾，问题放在断点后。后续请求均在缓存过期前发出。表中用量单位为 Token。

| 请求 | 总输入 | 读取 | 创建 | 普通输入 |
| --- | --- | --- | --- | --- |
| 首次提交表 A（5m） | 1,742 | 0 | 1,722 | 20 |
| 追加表 B（5m） | 2,162 | 1,722 | 420 | 20 |
| 将两张表的有效期改为 1h | 2,162 | 0 | 2,142 | 20 |
| 以 5m 再次查询两张表 | 2,162 | 2,142 | 0 | 20 |

第二次请求共输入 2,162 个 Token（`usage.input_tokens`）。扣除 `usage.input_tokens_details` 中的命中量（`cached_tokens`）和创建量（`cache_write_tokens`），普通输入为 `2,162 − 1,722 − 420 = 20` 个 Token。以下公式使用每百万 Token 的单价。

`输入费用 = (1,722 × 命中单价 + 420 × 5 分钟创建单价 + 20 × 普通输入单价) ÷ 1,000,000`

-   **第三次请求**将有效期从 5 分钟升级到 1 小时，2,142 个 Token 全部按 1 小时创建单价计费。
-   **第四次请求**指定 5 分钟，但已有的 1 小时缓存仍然有效，2,142 个 Token 只按命中单价计费。

断点后移时，实际读取量可能小于原前缀长度。请按[各接口返回的用量字段](context-cache.md#b728b718d5dxf)计算。

<a id="隐式缓存"></a>

<a id="2317ea09cfxok"></a>

## 隐式缓存

[支持隐式缓存的模型](context-cache.md#05160254d97rg)自动匹配请求开头的相同内容，无需设置断点。即使前缀足够长，也不保证命中。

<a id="隐式缓存调用示例"></a>

<a id="implicit-cache-example"></a>

<a id="366ab5759d8ab"></a>

### 隐式缓存调用示例

用两次独立请求查询库存。每次都发送**完整的库存表**，只更换末尾问题中的商品编号。输出第二行的**命中**大于 0，表示第二次请求复用了缓存。

将北京地域的 [API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 存入环境变量 `DASHSCOPE_API_KEY`，用[业务空间 ID](https://bailian.console.aliyun.com/cn-beijing/settings/workspace) 替换 `{WorkspaceId}`。curl 示例还需要 Bash 和 jq。

<a id="sec-tabs-3"></a>

<a id="responses-api-3"></a>

<a id="responses-api-3-h4"></a>

#### Responses API

无需设置 `x-dashscope-session-cache` 请求头或 `prompt_cache_options`。在支持[自动断点](explicit-cache-qwen4.md#auto)的模型上，将 `prompt_cache_options.mode` 设为 `implicit` 会启用自动断点，按**显式缓存**计费。

<a id="fig-code-group-6"></a>

<a id="fig-code-group-6-python-tab"></a>

Python

<a id="code-code-group-6-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 生成一份超过 1,024 Token 的库存表。
stock = "\n".join(f"商品 A{i:03d} 库存 {i * 3} 件" for i in range(1, 121))
questions = [
    "商品 A037 有多少件？只回答数字。",
    "商品 A038 有多少件？只回答数字。",
]

for question in questions:
    response = client.responses.create(
        model="qwen4-max",
        input=stock + "\n" + question,
    )
    details = response.usage.input_tokens_details
    print("库存", response.output_text, "输入", response.usage.input_tokens,
          "命中", details.cached_tokens)
```

<a id="fig-code-group-6-node-js-tab"></a>

Node.js

<a id="code-code-group-6-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
});

const stock = Array.from({ length: 120 }, (_, i) => {
    const id = String(i + 1).padStart(3, "0");
    return "商品 A" + id + " 库存 " + (i + 1) * 3 + " 件";
}).join("\n");

const questions = [
    "商品 A037 有多少件？只回答数字。",
    "商品 A038 有多少件？只回答数字。",
];

for (const question of questions) {
    const response = await client.responses.create({
        model: "qwen4-max",
        input: stock + "\n" + question,
    });
    const details = response.usage.input_tokens_details;
    console.log("库存", response.output_text, "输入", response.usage.input_tokens,
        "命中", details.cached_tokens);
}
```

<a id="fig-code-group-6-curl-tab"></a>

curl

<a id="code-code-group-6-curl"></a>

```bash
url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses"
stock=$(for i in {1..120}; do
  printf '商品 A%03d 库存 %d 件\n' "$i" "$((i * 3))"
done)

for question in \
  "商品 A037 有多少件？只回答数字。" \
  "商品 A038 有多少件？只回答数字。"
do
  jq -n --arg stock "$stock" --arg question "$question" '{
    model: "qwen4-max",
    input: ($stock + "\n" + $question)
  }' | curl -fsS "$url" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d @- | jq -r '
      .usage as $u |
      .output[].content[]? | select(.type == "output_text") |
      "库存 \(.text) 输入 \($u.input_tokens) " +
      "命中 \($u.input_tokens_details.cached_tokens)"'
done
```

**示例输出**

<a id="code-block-9"></a>

```text
库存 111 输入 1715 命中 0
库存 114 输入 1715 命中 1536
```

<a id="dashscope-3"></a>

<a id="dashscope-3-h4"></a>

#### DashScope

<a id="fig-code-group-7"></a>

<a id="fig-code-group-7-python-tab"></a>

Python

<a id="code-code-group-7-python"></a>

```python
# DashScope Python SDK 2.x
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

stock = "\n".join(f"商品 A{i:03d} 库存 {i * 3} 件" for i in range(1, 121))
questions = [
    "商品 A037 有多少件？只回答数字。",
    "商品 A038 有多少件？只回答数字。",
]

for question in questions:
    response = client.multimodal.chat.create(
        model="qwen4-max",
        messages=[
            {"role": "system", "content": [{"text": stock}]},
            {"role": "user", "content": [{"text": question}]},
        ],
    )
    usage = response.usage
    details = getattr(usage, "prompt_tokens_details", None) or {}
    print("库存", response.output_text, "输入", usage.input_tokens,
          "命中", details.get("cached_tokens", 0))
```

<a id="fig-code-group-7-java-tab"></a>

Java

<a id="code-code-group-7-java"></a>

```java
// Main.java (DashScope Java SDK 3.x)
import com.alibaba.dashscope.DashScopeClient;
import com.alibaba.dashscope.types.multimodal.ContentPart;
import com.alibaba.dashscope.types.multimodal.MultimodalChatCreateParams;
import com.alibaba.dashscope.types.multimodal.MultimodalMessage;
import java.util.List;
import java.util.Map;
import java.util.StringJoiner;

public class Main {
    public static void main(String[] args) {
        StringJoiner stock = new StringJoiner("\n");
        for (int i = 1; i <= 120; i++) {
            stock.add("商品 A%03d 库存 %d 件".formatted(i, i * 3));
        }
        var system = MultimodalMessage.system(List.of(ContentPart.text(stock.toString())));
        var questions = List.of(
                "商品 A037 有多少件？只回答数字。",
                "商品 A038 有多少件？只回答数字。");

        try (var client = DashScopeClient.builder()
                .apiKey(System.getenv("DASHSCOPE_API_KEY"))
                .workspace("{WorkspaceId}")
                .region("cn-beijing")
                .build()) {
            for (String question : questions) {
                var user = MultimodalMessage.user(List.of(ContentPart.text(question)));
                var response = client.multimodal().chat().create(
                        MultimodalChatCreateParams.builder()
                                .model("qwen4-max")
                                .messages(List.of(system, user))
                                .build());
                var usage = response.getUsage();
                var details = (Map<?, ?>) usage.getExtra().get("prompt_tokens_details");
                var cached = details == null ? null : details.get("cached_tokens");
                System.out.printf("库存 %s 输入 %d 命中 %s%n", response.outputText(),
                        usage.getInputTokens(), cached == null ? 0 : cached);
            }
        }
    }
}
```

<a id="fig-code-group-7-curl-tab"></a>

curl

<a id="code-code-group-7-curl"></a>

```bash
url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"
stock=$(for i in {1..120}; do
  printf '商品 A%03d 库存 %d 件\n' "$i" "$((i * 3))"
done)

for question in \
  "商品 A037 有多少件？只回答数字。" \
  "商品 A038 有多少件？只回答数字。"
do
  jq -n --arg stock "$stock" --arg question "$question" '{
    model: "qwen4-max",
    input: {messages: [
      {role: "system", content: [{text: $stock}]},
      {role: "user", content: [{text: $question}]}
    ]}
  }' | curl -fsS "$url" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d @- | jq -r '
      .usage as $u |
      .output.choices[0].message.content[0].text as $answer |
      ($u.prompt_tokens_details.cached_tokens // 0) as $cached |
      "库存 \($answer) 输入 \($u.input_tokens) 命中 \($cached)"'
done
```

**示例输出**

<a id="code-block-10"></a>

```text
库存 111 输入 1683 命中 0
库存 114 输入 1683 命中 1536
```

<a id="anthropic-兼容-3"></a>

<a id="anthropic-兼容-3-h4"></a>

#### Anthropic 兼容

<a id="fig-code-group-8"></a>

<a id="fig-code-group-8-python-tab"></a>

Python

<a id="code-code-group-8-python"></a>

```python
import os
from anthropic import Anthropic

client = Anthropic(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
)

stock = "\n".join(f"商品 A{i:03d} 库存 {i * 3} 件" for i in range(1, 121))
questions = [
    "商品 A037 有多少件？只回答数字。",
    "商品 A038 有多少件？只回答数字。",
]

for question in questions:
    response = client.messages.create(
        model="qwen4-max",
        max_tokens=2048,
        system=stock,
        messages=[{"role": "user", "content": question}],
    )
    usage = response.usage
    answer = "".join(block.text for block in response.content if block.type == "text")
    cached = usage.cache_read_input_tokens or 0
    print("库存", answer, "输入", usage.input_tokens + cached, "命中", cached)
```

<a id="fig-code-group-8-node-js-tab"></a>

Node.js

<a id="code-code-group-8-node-js"></a>

```javascript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic({
    apiKey: process.env.DASHSCOPE_API_KEY,
    baseURL: "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
});

const stock = Array.from({ length: 120 }, (_, i) => {
    const id = String(i + 1).padStart(3, "0");
    return "商品 A" + id + " 库存 " + (i + 1) * 3 + " 件";
}).join("\n");

const questions = [
    "商品 A037 有多少件？只回答数字。",
    "商品 A038 有多少件？只回答数字。",
];

for (const question of questions) {
    const response = await client.messages.create({
        model: "qwen4-max",
        max_tokens: 2048,
        system: stock,
        messages: [{ role: "user", content: question }],
    });
    const usage = response.usage;
    const answer = response.content.filter(block => block.type === "text")
        .map(block => block.text).join("");
    const cached = usage.cache_read_input_tokens ?? 0;
    console.log("库存", answer, "输入", usage.input_tokens + cached, "命中", cached);
}
```

<a id="fig-code-group-8-curl-tab"></a>

curl

<a id="code-code-group-8-curl"></a>

```bash
url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic/v1/messages"
stock=$(for i in {1..120}; do
  printf '商品 A%03d 库存 %d 件\n' "$i" "$((i * 3))"
done)

for question in \
  "商品 A037 有多少件？只回答数字。" \
  "商品 A038 有多少件？只回答数字。"
do
  jq -n --arg stock "$stock" --arg question "$question" '{
    model: "qwen4-max",
    max_tokens: 2048,
    system: $stock,
    messages: [{role: "user", content: $question}]
  }' | curl -fsS "$url" \
    -H "x-api-key: $DASHSCOPE_API_KEY" \
    -H "anthropic-version: 2023-06-01" \
    -H "Content-Type: application/json" \
    -d @- | jq -r '
      .usage as $u |
      [.content[] | select(.type == "text") | .text] | join("") as $answer |
      ($u.cache_read_input_tokens // 0) as $cached |
      "库存 \($answer) 输入 \($u.input_tokens + $cached) 命中 \($cached)"'
done
```

**示例输出**

<a id="code-block-11"></a>

```text
库存 111 输入 1683 命中 0
库存 114 输入 1683 命中 1536
```

<a id="支持隐式缓存的模型"></a>

<a id="05160254d97rg"></a>

### 支持隐式缓存的模型

> 月之暗面直供的部分 Kimi 模型和稀宇科技直供的部分 MiniMax 模型将于 2027 年 1 月 1 日下线。请核对[下线模型 ID 和迁移建议](../../../product-updates/release-notes/model-depreciation.md#cn2027jan01h)。

| 模型系列 | 模型 ID |
| --- | --- |
| 千问 Max | qwen4-max、qwen3.8-max、qwen3.8-max-0902、qwen3.7-max、qwen3.7-max-2026-06-08、qwen3.7-max-2026-05-20、qwen-max |
| 千问 Plus | qwen3.7-plus、qwen3.7-plus-2026-05-26、qwen-plus |
| 千问 Flash | qwen3.8-flash、qwen3.7-flash、qwen3.7-flash-2026-07-15、qwen-flash |
| 千问 Coder | qwen3-coder-flash |
| 千问 Character | qwen-flash-character、qwen-flash-character-2026-02-26、qwen-plus-character、qwen-plus-character-ja |
| [千问 Doc](specialized-models/data-mining-qwen-doc.md) | qwen-doc-turbo |
| [千问 Omni](../../test-1/model-pricing.md#4c2e910ce4pcq) | qwen3.8-omni-flash |
| 千问开源 | qwen4-35b-a3b、qwen3.8-27b、qwen3.8-2.4t-a95b |
| DeepSeek | deepseek-v4.1-flash、vanchin/deepseek-v4.1-flash、deepseek-v4.1-flash-1214、vanchin/deepseek-v4.1-flash-1214、deepseek-v4.1-flash-1017、vanchin/deepseek-v4.1-flash-1017、deepseek-v4-pro、vanchin/deepseek-v4-pro、deepseek-v4-pro-0813、vanchin/deepseek-v4-pro-0813、deepseek-v4-flash-0731、vanchin/deepseek-v3.2-think、vanchin/deepseek-v3.1-terminus、vanchin/deepseek-r1、vanchin/deepseek-v3 |
| Kimi | kimi-k3.1-pro、kimi-k3.1-pro-prime、kimi/kimi-k3.1-pro、kimi/kimi-k3.1-pro-highspeed、kimi-k3、kimi/kimi-k3、kimi/kimi-k2.8-preview、kimi-k2.7-code、kimi/kimi-k2.7-code-highspeed、kimi/kimi-k2.7-code、kimi-k2.6、kimi/kimi-k2.6、kimi-k2.5 |
| GLM | glm-5.4、ZHIPU/GLM-5.4、glm-5.3、glm-5.3-prime、ZHIPU/GLM-5.3、ZHIPU/GLM-5.3-FlashX、ZHIPU/GLM-5.3-Flash、glm-5.2、glm-5.2-fast-preview、ZHIPU/GLM-5.2、glm-5.1、ZHIPU/GLM-5.1、glm-5、ZHIPU/GLM-5 |
| MiniMax | MiniMax/MiniMax-M4、MiniMax/MiniMax-M3.1-Flash、MiniMax/MiniMax-M3、MiniMax/MiniMax-M2.7、MiniMax-M2.5、MiniMax/MiniMax-M2.5、MiniMax/MiniMax-M2.1 |
| MiMo | xiaomi/mimo-v2.6-pro-ultraspeed |
| Stepfun | stepfun/step-5、stepfun/step-5-preview、stepfun/step-3.7-flash |
| Unisound | unisound/unisound-u2 |
| Ling | antdigital/ling-3.2-air、antdigital/Ling-3.1-flash |
| Xing | Xing/Xing4.1-Preview |
| [对话分析](../../../_short/tongyi-xiaomi-analysis-pro-972391ee7b0391a7.md) | tongyi-xiaomi-analysis-pro、tongyi-xiaomi-analysis-flash |

<a id="隐式缓存的范围与限制"></a>

<a id="cf508f91cc3x4"></a>

### 隐式缓存的范围与限制

命中时，模型复用公共前缀的计算结果，只处理剩余输入。未命中时，模型处理全部输入，系统可将前缀存入缓存。

| 部署方和模型 | 最短公共前缀 |
| --- | --- |
| 百炼部署的模型 | 1,024 Token |
| 智谱部署的 GLM（模型 ID 以 `ZHIPU/` 开头） | 512 Token |
| 稀宇科技部署的 MiniMax/MiniMax-M3、MiniMax/MiniMax-M2.7 和 MiniMax/MiniMax-M2.5 | 512 Token |

即使前缀足够长，也可能因缓存尚未生成、已被清理或系统调度而未命中。请以响应中的[缓存读取量](context-cache.md#implicit-cache-example)为准。

<a id="提高隐式缓存命中率"></a>

<a id="879d1c813epsv"></a>

<a id="c54101d34fvj1"></a>

### 提高隐式缓存命中率

**把固定内容放在请求开头，把每次变化的内容放在最后。**

| 场景 | 保持不变的开头 | 每次变化的结尾 |
| --- | --- | --- |
| 长文本问答 | 系统提示词和文章全文 | 针对文章的问题 |
| 代码补全 | 文件中已有的代码 | 在文件末尾新增的代码 |
| 多轮对话 | 按原顺序保留的对话历史 | 上一轮回复和本轮问题 |
| 角色扮演或少样本提示 | 角色设定、输出格式和示例 | 本次任务，如待推广的商品 |
| 对同一图片或视频提问 | 图片或视频 | 不同问题，如概括内容或标注事件时间 |
| 用同一问题分析不同图片或视频 | 固定的问题 | 每次提交的图片或视频 |

分析不同图片或视频时，只重复一句简短的问题通常达不到[最短公共前缀长度](context-cache.md#cf508f91cc3x4)。如果有共用的分析要求、分类规则或示例，也放在图片或视频之前。

<a id="accordion-对同一张图片多次提问"></a>

对同一张图片多次提问

先让模型识别图片中的动物，再问它身上有什么花纹。每次都把**同一张图片放在问题前面**，无需设置缓存参数。

<a id="sec-tabs-4"></a>

<a id="responses-api-4"></a>

<a id="responses-api-4-h4"></a>

#### Responses API

<a id="code-block-12"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

image = {
    "type": "input_image",
    "image_url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png",
}
questions = [
    "图中是什么动物？只回答动物名称。",
    "图中的动物身上是条纹还是斑点？只回答条纹或斑点。",
]

for question in questions:
    response = client.responses.create(
        model="qwen4-max",
        input=[{
            "role": "user",
            "content": [image, {"type": "input_text", "text": question}],
        }],
    )
    details = response.usage.input_tokens_details
    print(response.output_text, "命中", details.cached_tokens)
```

第二次请求的示例输出为 `条纹 命中 1024`。1,098 个输入 Token 中，1,024 个命中缓存（`usage.input_tokens_details.cached_tokens`），其余 74 个按普通输入计费。

<a id="accordion-查看第二次请求的响应节选"></a>

查看第二次请求的响应节选

<a id="code-block-13"></a>

```json
{
  "usage": {
    "input_tokens": 1098,
    "input_tokens_details": {
      "cached_tokens": 1024,
      "cache_write_tokens": 0
    },
    "output_tokens": 20,
    "output_tokens_details": {"reasoning_tokens": 17},
    "total_tokens": 1118
  },
  "object": "response",
  "model": "qwen4-max",
  "status": "completed",
  "output": [{
    "type": "message",
    "role": "assistant",
    "content": [{"type": "output_text", "text": "条纹"}]
  }]
}
```

<a id="dashscope-4"></a>

<a id="dashscope-4-h4"></a>

#### DashScope

<a id="code-block-14"></a>

```python
# DashScope Python SDK 2.x
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

image = {
    "image": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png",
}
questions = [
    "图中是什么动物？只回答动物名称。",
    "图中的动物身上是条纹还是斑点？只回答条纹或斑点。",
]

for question in questions:
    response = client.multimodal.chat.create(
        model="qwen4-max",
        messages=[{
            "role": "user",
            "content": [image, {"text": question}],
        }],
    )
    details = getattr(response.usage, "prompt_tokens_details", None) or {}
    print(response.output_text, "命中", details.get("cached_tokens", 0))
```

第二次请求的示例输出为 `条纹 命中 1024`。1,062 个输入 Token 中，1,024 个命中缓存（`usage.prompt_tokens_details.cached_tokens`），其余 38 个按普通输入计费。

<a id="accordion-查看第二次请求的响应节选-2"></a>

查看第二次请求的响应节选

<a id="code-block-15"></a>

```json
{
  "usage": {
    "input_tokens": 1062,
    "output_tokens": 49,
    "total_tokens": 1111,
    "input_tokens_details": {"text_tokens": 36, "image_tokens": 1026},
    "output_tokens_details": {"reasoning_tokens": 46},
    "image_tokens": 1026,
    "prompt_tokens_details": {
      "cached_tokens": 1024
    }
  },
  "request_id": "...",
  "output": {
    "choices": [{
      "finish_reason": "stop",
      "message": {
        "role": "assistant",
        "content": [{"text": "条纹"}],
        "reasoning_content": "..."
      },
      "index": 0
    }]
  }
}
```

<a id="anthropic-兼容-4"></a>

<a id="anthropic-兼容-4-h4"></a>

#### Anthropic 兼容

<a id="code-block-16"></a>

```python
import os
from anthropic import Anthropic

client = Anthropic(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
)

image = {
    "type": "image",
    "source": {
        "type": "url",
        "url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/tiger.png",
    },
}
questions = [
    "图中是什么动物？只回答动物名称。",
    "图中的动物身上是条纹还是斑点？只回答条纹或斑点。",
]

for question in questions:
    response = client.messages.create(
        model="qwen4-max",
        max_tokens=2048,
        messages=[{
            "role": "user",
            "content": [image, {"type": "text", "text": question}],
        }],
    )
    answer = "".join(item.text for item in response.content if item.type == "text")
    usage = response.usage
    print(answer, "命中", usage.cache_read_input_tokens)
```

第二次请求的示例输出为 `条纹 命中 1024`。`usage.cache_read_input_tokens` 和 `usage.prompt_tokens_details.cached_tokens` 记录同一批命中的 Token，只计一次。`usage.input_tokens` 只统计 38 个普通输入 Token。总输入为 `38 + 1,024 = 1,062` 个 Token。

<a id="accordion-查看第二次请求的响应节选-3"></a>

查看第二次请求的响应节选

<a id="code-block-17"></a>

```json
{
  "usage": {
    "input_tokens": 38,
    "output_tokens": 28,
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 1024,
    "prompt_tokens_details": {
      "cached_tokens": 1024
    }
  },
  "id": "msg_...",
  "type": "message",
  "role": "assistant",
  "model": "qwen4-max",
  "content": [
    {"type": "thinking", "thinking": "..."},
    {"type": "text", "text": "条纹"}
  ],
  "stop_reason": "end_turn",
  "stop_sequence": null
}
```

<a id="accordion-对同一段视频多次提问"></a>

对同一段视频多次提问

用 DashScope 先生成视频摘要，再按时间列出主要事件。两次都把 `video` 放在 `text` 之前，只更换问题。

<a id="code-block-18"></a>

```python
# DashScope Python SDK 2.x
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

video = {
    "video": (
        "https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/"
        "zh-CN/20250328/eepdcq/phase_change_480p.mov"
    ),
}
questions = [
    "用一句话概括视频内容。",
    "用 JSON 数组列出视频中的主要事件。"
    "每项包含 start_time、end_time 和 event。只返回 JSON。",
]

for question in questions:
    response = client.multimodal.chat.create(
        model="qwen4-max",
        messages=[{
            "role": "user",
            "content": [video, {"text": question}],
        }],
    )
    details = getattr(response.usage, "prompt_tokens_details", None) or {}
    print(response.output_text)
    print("命中", details.get("cached_tokens", 0))
```

本例中，第二次请求复用了 9,472 个 Token（`usage.prompt_tokens_details.cached_tokens`）。

<a id="隐式缓存计费"></a>

<a id="7768a4362ailr"></a>

### 隐式缓存计费

隐式缓存不额外收取创建费用。命中的输入 Token 按[隐式缓存命中单价](https://bailian.console.aliyun.com/cn-beijing/model/market)计费，其余按普通输入单价计费。输出 Token 的计费方式不变。

例如，一次请求共输入 1,715 个 Token，其中 1,536 个命中缓存，其余 179 个按普通输入计费。公式中的单价以每百万 Token 为单位。

`输入费用 = (1,536 × 隐式缓存命中单价 + 179 × 普通输入单价) ÷ 1,000,000`

通过 [OpenAI 兼容 Batch（文件输入）](../../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md#fecc98d9514rv) 发起的请求不享受缓存折扣。

<a id="常见问题"></a>

<a id="b7552d704f6zp"></a>

## 常见问题

<a id="q-上下文缓存的有效期是多久"></a>

<a id="faq-ttl-h3"></a>

### Q：上下文缓存的有效期是多久？

A：**显式缓存**默认保留 5 分钟，部分模型支持[设置为 1 小时](context-cache.md#explicit-cache-ttl)。系统会自动清理过期的缓存块。

**隐式缓存**没有固定有效期，系统定期清理长期未使用的缓存。

> **说明**
>
> 缓存过期不影响**体验中心**的**模型调试**面板中显示的历史对话记录。
>
> 通过 `previous_response_id` 继续对话时，即使缓存已过期，仍可在[响应 ID 的有效期](../../../model-api-reference/qwen-api-reference/openai-compatible-responses/qwen-api-via-openai-responses.md#8b91df45f4k58)内引用历史消息。如果上一轮设置了 `store=false`，系统不会保存该轮响应，后续请求无法通过响应 ID 引用它。

<a id="q-如何关闭隐式缓存"></a>

<a id="c2021da48cz8w"></a>

### Q：如何关闭隐式缓存？

A：无法关闭。支持隐式缓存的模型默认开启该功能。

将 `x-dashscope-session-cache` 设为 `disable` 只会关闭 Session 缓存。

<a id="q-为什么创建显式缓存后没有命中"></a>

<a id="4192bc246bbsb"></a>

### Q：为什么创建显式缓存后没有命中？

A：先确认[模型支持显式缓存](context-cache.md#29f4500309mmr)。如果模型仅支持隐式缓存，开启 Session 缓存或设置 `cache_control` 都不会创建显式缓存。

检查首次请求的[缓存创建量](context-cache.md#b728b718d5dxf)。从输入开头到断点不足 1,024 个 Token 时，请求仍可成功，但不会创建缓存。

如果后续请求的读取量为 0，请逐项排查。

-   缓存尚未写入完成。请等上一次请求完成后再试。
-   缓存已过期。默认有效期为 5 分钟，系统会清理过期的缓存块。
-   前缀发生变化。请检查系统消息、工具定义和历史消息是否保持一致，包括顺序和空格。
-   断点与已有缓存块末尾的间隔超过 20 个 `content` 块。可保留原前缀末尾的断点，或在新位置创建缓存块。

如果将有效期从 5 分钟升级到 1 小时，即使命中已有缓存，升级部分也计入创建量，不计入读取量。详见[续期规则](explicit-cache-qwen4.md#ttl-rules)。

<a id="q-显式缓存命中后-是否会重置有效期"></a>

<a id="659b1eb4b88x0"></a>

### Q：显式缓存命中后，是否会重置有效期？

A：保留原断点并命中时，系统按本次请求的有效期续期，默认为 5 分钟。依次发送请求时，如果按本次有效期算出的到期时间更早，原到期时间保持不变。如果将断点后移且不保留原断点，读取原前缀不会为原缓存块续期。详见[续期规则](explicit-cache-qwen4.md#ttl-rules)。

<a id="q-不同账号之间的显式缓存是否会共享"></a>

<a id="39c3701cb21ax"></a>

### Q：不同账号之间的显式缓存是否会共享？

A：不会。显式缓存和隐式缓存都按账号隔离。

<a id="q-同一账号下-不同模型能共享显式缓存吗"></a>

<a id="bf7bad26d5mry"></a>

### Q：同一账号下，不同模型能共享显式缓存吗？

A：不能。不同模型的缓存相互隔离。

<a id="q-为什么-usage-的-input-tokens-不等于-cache-creation-input-tokens-和-cached-tokens-的总和"></a>

<a id="b728b718d5dxf"></a>

### Q：为什么 `usage` 的 `input_tokens` 不等于 `cache_creation_input_tokens` 和 `cached_tokens` 的总和？

A：以 DashScope 为例，`input_tokens` 还包含普通输入，例如断点后的问题。为了确保模型输出效果，后端服务会在提示词之后追加少量 Token（通常在 10 个以内）。这些 Token 位于 `cache_control` 标记之后，不计入缓存的创建量或读取量，但计入 `input_tokens`。

各接口统计输入 Token 的方式有所不同。

-   Responses API 的 `usage.input_tokens` 包含普通输入、缓存创建和缓存读取。`input_tokens_details.cached_tokens` 表示读取量。部分模型不返回创建量 `input_tokens_details.cache_write_tokens`，详见[缓存用量](explicit-cache-qwen4.md#usage)。
-   DashScope 的 `usage.input_tokens` 同样包含这三部分。`usage.prompt_tokens_details` 中的 `cache_creation_input_tokens` 表示创建量，`cached_tokens` 表示读取量。
-   Anthropic 兼容接口用 `input_tokens` 单独统计普通输入，另用 `cache_creation_input_tokens` 和 `cache_read_input_tokens` 统计创建量和读取量。详见[隐式缓存调用示例](context-cache.md#implicit-cache-example)。

<a id="q-如何按天或按周查看缓存命中的-token-数"></a>

<a id="faq-cache-stats-by-day-h3"></a>

### Q：如何按天或按周查看缓存命中的 Token 数？

A：可通过模型监控查看每日命中量，或导出账单明细按天、按周汇总。

-   **模型监控：**在百炼控制台“[模型监控](https://bailian.console.aliyun.com/cn-beijing/model/telemetry)”页面，进入目标模型的监控详情，选择时间范围，查看[缓存命中量](../../model-monitoring/model-telemetry.md#h3-md-metrics)（`cache_tokens`）。查询范围不超过 1 天时，可按分钟或小时查看。超过 1 天时，可按天查看。
-   **账单明细：**在百炼控制台导出目标时间段的账单明细，筛选缓存命中（`cache`）记录，按天或按周汇总命中的 Token 数。汇总时不要计入缓存创建量。账单明细仅包含后付费账单。详细操作请参见[账单查询与成本管理](../../test-1/bill-query-and-cost-management.md#bill-detail-console)。

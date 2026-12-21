---
source_url: https://help.aliyun.com/zh/model-studio/web-search
---

# 联网搜索

大模型的训练数据存在知识截止日期，无法回答实时问题。启用联网搜索后，模型可从网络获取实时数据，准确回答股票价格、天气预报、最新新闻等时效性问题。

<a id="使用方式"></a>

<a id="529c63eb16f2d"></a>

## 使用方式

联网搜索支持四种 API 调用方式：

| 调用方式 | 启用方式 |
| --- | --- |
| DashScope、OpenAI 兼容 Chat Completions | 设置 `enable_search: true`，通过 `search_options.search_strategy` 配置 `turbo`、`max`、`agent` 或 `agent_max` 策略。 |
| OpenAI 兼容 Responses、Anthropic 兼容 | 在 `tools` 中添加 `web_search` 工具。 |

<a id="支持的模型"></a>

<a id="980e4e9787miv"></a>

## 支持的模型

下表按模型系列列出联网搜索策略和协议的支持情况。Qwen 版本系列指该版本下的 Plus、Flash、Max 和开源模型。

<a id="accordion-千问模型"></a>

千问模型

<table><thead><tr><th rowspan="2">模型</th><th colspan="2">DashScope/OpenAI 兼容 Chat Completions</th><th>Responses</th><th>Anthropic</th></tr><tr><th>enable_search（turbo / max）</th><th>enable_search（agent / agent_max）</th><th>web_search</th><th>web_search</th></tr></thead><tbody><tr><td><p>Qwen4、Qwen3.8 系列</p></td><td>支持</td><td>不支持</td><td>支持</td><td>支持</td></tr><tr><td><p>Qwen3.7 系列</p></td><td>支持</td><td>支持</td><td>支持</td><td>支持</td></tr><tr><td><p>Qwen3.8-Omni-Flash</p></td><td>不支持</td><td>仅 agent</td><td>支持</td><td>不支持</td></tr><tr><td><p>Qwen3.5-Omni（Plus、Flash）<br>Qwen3.8-Omni-Flash-Realtime<br>Qwen3.5-Omni-Realtime（Plus、Flash）</p></td><td>不支持</td><td>仅 agent</td><td>不支持</td><td>不支持</td></tr><tr><td><p>qwen-plus-character、qwen-flash-character、qwen-flash-character-2026-02-26</p></td><td>支持</td><td>不支持</td><td>不支持</td><td>不支持</td></tr></tbody></table>

<a id="accordion-第三方模型"></a>

第三方模型

<table><thead><tr><th rowspan="2">模型</th><th colspan="2">DashScope/OpenAI 兼容 Chat Completions</th><th>Responses</th><th>Anthropic</th></tr><tr><th>enable_search（turbo / max）</th><th>enable_search（agent / agent_max）</th><th>web_search</th><th>web_search</th></tr></thead><tbody><tr><td><p>DeepSeek V4 / V4.1 系列（含 deepseek-v4.1-flash-1017）</p></td><td>支持</td><td>支持</td><td>支持</td><td>支持</td></tr><tr><td><p>GLM 系列</p></td><td>不支持</td><td>不支持</td><td>glm-5.2、glm-5.3 支持</td><td>glm-5.2、glm-5.3 支持</td></tr><tr><td><p>Kimi 系列</p></td><td>不支持</td><td>不支持</td><td>kimi-k3、kimi-k3.1-pro 支持</td><td>kimi-k3、kimi-k3.1-pro 支持</td></tr></tbody></table>

<a id="accordion-qwen3-6-及更早版本"></a>

Qwen3.6 及更早版本

<table><thead><tr><th rowspan="2">模型</th><th colspan="2">DashScope/OpenAI 兼容 Chat Completions</th><th>Responses</th><th>Anthropic</th></tr><tr><th>enable_search（turbo / max）</th><th>enable_search（agent / agent_max）</th><th>web_search</th><th>web_search</th></tr></thead><tbody><tr><td><p>Qwen3.6 系列</p></td><td>支持</td><td>支持</td><td>支持</td><td>支持</td></tr><tr><td><p>Qwen3.5 系列</p></td><td>支持</td><td>支持</td><td>支持</td><td>支持</td></tr><tr><td><p>Qwen-Max 系列</p></td><td>支持</td><td>不支持</td><td>不支持</td><td>不支持</td></tr><tr><td><p>Qwen-Plus 系列</p></td><td>支持</td><td>支持</td><td><p>支持（不含 qwen-plus-2025-01-25）</p></td><td>不支持</td></tr><tr><td><p>Qwen-Flash 系列</p></td><td>支持</td><td>支持</td><td>支持</td><td>不支持</td></tr></tbody></table>

<a id="核心能力"></a>

<a id="f2a1f70bdcd6f"></a>

## 核心能力

<table><thead><tr><th>搜索策略</th><th>功能特性</th><th>DashScope</th><th>Chat Completions</th><th>Responses / Anthropic</th></tr></thead><tbody><tr><td rowspan="11"><p>turbo / max</p></td><td><p>基础联网搜索</p></td><td>支持</td><td>支持</td><td>不支持</td></tr><tr><td><p>强制联网搜索</p></td><td>支持</td><td>支持</td><td>不支持</td></tr><tr><td><p>设置搜索量级策略</p></td><td>支持</td><td>支持</td><td>不支持</td></tr><tr><td><p>开启垂域搜索</p></td><td>支持</td><td>不支持</td><td>不支持</td></tr><tr><td><p>设置搜索时效性</p></td><td>支持</td><td>支持</td><td>不支持</td></tr><tr><td><p>限定搜索来源站点</p></td><td>支持</td><td>支持</td><td>不支持</td></tr><tr><td><p>通过自然语言干预检索范围</p></td><td>支持</td><td>支持</td><td>不支持</td></tr><tr><td><p>返回搜索来源</p></td><td>支持</td><td>不支持</td><td>不支持</td></tr><tr><td><p>角标引用标注</p></td><td>支持</td><td>不支持</td><td>不支持</td></tr><tr><td><p>提前返回搜索来源</p></td><td>支持</td><td>不支持</td><td>不支持</td></tr><tr><td><p>图文混合输出</p></td><td>支持</td><td>支持</td><td>不支持</td></tr><tr><td><p>web_search</p></td><td><p>基础联网搜索</p></td><td>不支持</td><td>不支持</td><td>支持</td></tr><tr><td rowspan="2"><p>agent / agent_max</p></td><td><p>基础联网搜索</p></td><td>支持</td><td>支持</td><td>不支持</td></tr><tr><td><p>返回搜索来源</p></td><td>支持</td><td>不支持</td><td>不支持</td></tr></tbody></table>

<a id="参数说明"></a>

## 参数说明

`enable_search` 的相关参数见下表。Responses API 和 Anthropic 协议下的 `web_search` 不支持配置以下参数。

<a id="顶层参数"></a>

### 顶层参数

| 参数 | 类型与取值 | 说明 |
| --- | --- | --- |
| `enable_search` | boolean；`true`、`false` | 设置为 `true` 开启联网搜索。 |
| `search_options` | object | 联网搜索配置。子参数见下方说明。 |
| `include_tool_usage` | boolean；`true` | Chat Completions 返回联网搜索用量，通过 `usage.x_tools.search.count` 查看搜索计数。 |
| `enable_text_image_mixed` | boolean；`true`、`false` | 在回复中嵌入图片，与 `enable_search` 相互独立。图片以 HTML `<img>` 标签返回，可渲染 HTML 或转换为 Markdown。 |

<a id="search-options"></a>

### search\_options

将以下参数放入 `search_options` 对象。

| 参数 | 类型与取值 | 说明 |
| --- | --- | --- |
| `search_strategy` | string；`turbo`（默认）、`max`、`agent`、`agent_max` | `turbo` 兼顾速度与搜索效果；`max` 调用多源搜索引擎，检索更全面，响应时间可能更长；`agent`、`agent_max` 支持多轮检索，仅支持返回搜索来源，其他搜索配置不可用。费用见[计费说明](#92ce83df3a599)。 |
| `forced_search` | boolean；`true`、`false`（默认） | `true` 强制联网搜索；`false` 由模型判断是否联网。 |
| `enable_source` | boolean；`true`、`false` | 返回 `search_info.search_results` 中的搜索来源。 |
| `enable_citation` | boolean；`true`、`false` | 在回复中标注引用角标，需同时设置 `enable_source: true`。 |
| `citation_format` | string；`[<number>]`（默认）、`[ref_<number>]` | 角标样式分别为 `[1]`、`[ref_1]`。 |
| `enable_search_extension` | boolean；`true`、`false`（默认） | 开启垂域搜索。覆盖汇率、天气、股票、油价、万年历、金价、银价、彩票、电视剧、电影、车牌限行和足球赛事；股票支持 A 股、港股、美股的实时股价、前一交易日收盘价、历史趋势和 30 日收盘价，天气支持实时、未来及历史数据。 |
| `freshness` | integer；`7`、`30`、`180`、`365` | 仅检索最近指定天数内的内容；不设置则不限制时间。 |
| `assigned_site_list` | array；`["baidu.com", "sina.cn"]` | 限定来源站点，最多 25 项；默认 `[]` 不限制来源；站点内无相关内容时搜索结果可能为空。 |
| `intention_options.prompt_intervene` | string；`仅检索 AI 技术相关内容` | 用自然语言指定主题或地域等检索范围。 |
| `prepend_search_result` | boolean；`true`、`false`（默认） | `true`：首个数据包仅包含搜索来源，回复在后续包中返回；`false`：首包包含搜索来源和回复起始部分。 |

<a id="5a7d30420fc5k"></a>

<a id="6f83c89f7dw0v"></a>

<a id="17ac5c28bdahf"></a>

<a id="b12beb35b0hy4"></a>

<a id="4f84e80e30i5a"></a>

<a id="95oc6uryup2j2"></a>

<a id="f58e95a5cam6f"></a>

<a id="9d0c3dc42c8ev"></a>

<a id="7t3r4tdm792ay"></a>

<a id="9b41940862qf3"></a>

<a id="调用示例"></a>

## 调用示例

以下示例统一使用多模态模型 `qwen4-max`，联网查询杭州西湖的天气和游览提醒。DashScope、Chat Completions 使用 `max` 策略；Responses、Anthropic 使用 `web_search` 工具。

<a id="744bf8e1c66p3"></a>

<a id="ef2b8c7994vlk"></a>

<a id="ae812ef175byt"></a>

<a id="ws_mm_search_h3a"></a>

<a id="c6a805a2b249n"></a>

<a id="1aa2458ff89fg"></a>

<a id="7b82860922v0y"></a>

<a id="ws_resp_get_sources"></a>

<a id="sec-tabs"></a>

<a id="dashscope"></a>

<a id="dashscope-h4"></a>

#### DashScope

<a id="fig-code-group"></a>

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    workspace=os.environ["DASHSCOPE_WORKSPACE"],
    region="cn-beijing",
)
stream = client.multimodal.chat.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": [{"text": '请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。'}]}],
    stream=True,
    incremental_output=True,
    max_tokens=2500,
    enable_search=True,
    search_options={
        "search_strategy": "max",
        "forced_search": True,
        "enable_search_extension": True,
        "enable_source": True,
        "enable_citation": True,
        "citation_format": "[ref_<number>]",
        "prepend_search_result": True,
    },
)
usage = None
sources_printed = False
for chunk in stream:
    if chunk.search_info and not sources_printed:
        print(chunk.search_info.model_dump_json(indent=2))
        sources_printed = True
    for choice in chunk.choices:
        print(choice.delta.content or "", end="", flush=True)
    if chunk.usage:
        usage = chunk.usage
print()
if usage:
    print(usage.model_dump_json(indent=2))
```

<a id="fig-code-group-node-js-http-tab"></a>

Node.js（HTTP）

<a id="code-code-group-node-js-http"></a>

```javascript
// Node.js 18 及以上，使用内置 fetch，无需安装依赖。
const response = await fetch(
  `https://${process.env.DASHSCOPE_WORKSPACE}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`,
  {
    method: "POST",
    headers: {
      Authorization: `Bearer ${process.env.DASHSCOPE_API_KEY}`,
      "Content-Type": "application/json",
      "X-DashScope-SSE": "enable",
    },
    body: JSON.stringify({
  "model": "qwen4-max",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "text": "请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "incremental_output": true,
    "max_tokens": 2500,
    "enable_search": true,
    "search_options": {
      "search_strategy": "max",
      "forced_search": true,
      "enable_search_extension": true,
      "enable_source": true,
      "enable_citation": true,
      "citation_format": "[ref_<number>]",
      "prepend_search_result": true
    }
  }
}),
    signal: AbortSignal.timeout(240000),
  },
);
if (!response.ok) {
  throw new Error(`HTTP ${response.status}: ${await response.text()}`);
}
// 逐段输出 SSE 响应，包括搜索来源、回答分片和用量统计。
const decoder = new TextDecoder();
for await (const chunk of response.body) {
  process.stdout.write(decoder.decode(chunk, { stream: true }));
}
process.stdout.write(decoder.decode());
```

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
#!/usr/bin/env bash
set -euo pipefail
: "${DASHSCOPE_API_KEY:?请设置 DASHSCOPE_API_KEY}"
: "${DASHSCOPE_WORKSPACE:?请设置 DASHSCOPE_WORKSPACE}"
host="https://${DASHSCOPE_WORKSPACE}.cn-beijing.maas.aliyuncs.com"

curl -sS --no-buffer --max-time 240 \
  --config <(printf 'header = "Authorization: Bearer %s"\n' "$DASHSCOPE_API_KEY") \
  "$host/api/v1/services/aigc/multimodal-generation/generation" \
  -H "Content-Type: application/json" \
  -H "X-DashScope-SSE: enable" \
  --data-binary @- <<'JSON'
{
  "model": "qwen4-max",
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "text": "请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。"
          }
        ]
      }
    ]
  },
  "parameters": {
    "incremental_output": true,
    "max_tokens": 2500,
    "enable_search": true,
    "search_options": {
      "search_strategy": "max",
      "forced_search": true,
      "enable_search_extension": true,
      "enable_source": true,
      "enable_citation": true,
      "citation_format": "[ref_<number>]",
      "prepend_search_result": true
    }
  }
}
JSON
```

`output.search_info.search_results` 返回搜索来源，正文中的 `[ref_n]` 对应来源编号；`usage.plugins.search` 返回搜索计数和策略。

<a id="accordion-查看响应示例"></a>

查看响应示例

以下响应省略了重复条目、内容分片和长文本。

<a id="code-block"></a>

```text
id:1
event:result
:HTTP_STATUS/200
data: {"output":{"choices":[{"message":{"content":"","role":"assistant"},"finish_reason":"null"}],"search_info":{"search_results":[{"url":"https://www.sina.cn/news/detail/5366647989994682.html","title":"杭州11 月18 日16 时三小时天气预报","index":1,"icon":"https://img.alicdn.com/imgextra/i2/O1CN01mvEkNg1mbgbrppM5C_!!6000000004973-55-tps-32-32.svg","site_name":"新浪网"},"…（省略其余同类条目）"]}},"usage":{},"request_id":"18111bce-11b8-9833-ae80-1f0048984c37"}

…（省略重复的内容分片）

id:2
event:result
:HTTP_STATUS/200
data: {"output":{"choices":[{"finish_reason":"null","message":{"role":"assistant","content":[],"reasoning_content":"The"}}],"search_info":{"extra_tool_info":[{"result":"杭州市2026-11-18基本天气信息：\n天气：阴\n温度：14℃\n风向：西北风\n风力：3级","tool":"weather"}],"search_results":[]}},"usage":{"input_tokens":1211,"output_tokens":1,"total_tokens":1212,"input_tokens_details":{"text_tokens":1211},"output_tokens_details":{"reasoning_tokens":1},"prompt_tokens_details":{"cached_tokens":0},"plugins":{"search":{"count":1,"strategy":"max"}}},"request_id":"18111bce-11b8-9833-ae80-1f0048984c37"}

…（省略重复的内容分片）

id:167
event:result
:HTTP_STATUS/200
data: {"output":{"choices":[{"finish_reason":"null","message":{"role":"assistant","content":[{"text":"**2"}],"reasoning_content":""}}],"search_info":{"extra_tool_info":[{"result":"杭州市2026-11-18基本天气信息：\n天气：阴\n温度：14℃\n风向：西北风\n风力：3级","tool":"weather"}],"search_results":[]}},"usage":{"input_tokens":1211,"output_tokens":547,"total_tokens":1758,"input_tokens_details":{"text_tokens":1211},"output_tokens_details":{"reasoning_tokens":544},"prompt_tokens_details":{"cached_tokens":0},"plugins":{"search":{"count":1,"strategy":"max"}}},"request_id":"18111bce-11b8-9833-ae80-1f0048984c37"}

…（省略重复的内容分片）

id:225
event:result
:HTTP_STATUS/200
data: {"output":{"choices":[{"finish_reason":"stop","message":{"role":"assistant","content":[]}}],"search_info":{"extra_tool_info":[{"result":"杭州市2026-11-18基本天气信息：\n天气：阴\n温度：14℃\n风向：西北风\n风力：3级","tool":"weather"}],"search_results":[]}},"usage":{"input_tokens":1211,"output_tokens":788,"total_tokens":1999,"input_tokens_details":{"text_tokens":1211},"output_tokens_details":{"reasoning_tokens":544},"prompt_tokens_details":{"cached_tokens":0},"plugins":{"search":{"count":1,"strategy":"max"}}},"request_id":"18111bce-11b8-9833-ae80-1f0048984c37"}
```

<a id="openai-兼容-chat-completions"></a>

<a id="openai-兼容-chat-completions-h4"></a>

#### OpenAI 兼容-Chat Completions

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-python-tab"></a>

Python

<a id="code-code-group-2-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=f"https://{os.environ['DASHSCOPE_WORKSPACE']}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
stream = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": '请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。'}],
    stream=True,
    stream_options={"include_usage": True},
    max_tokens=2500,
    extra_body={
        "enable_search": True,
        "include_tool_usage": True,
        "search_options": {"search_strategy": "max", "forced_search": True},
    },
)
for chunk in stream:
    for choice in chunk.choices:
        print(choice.delta.content or "", end="", flush=True)
    if chunk.usage:
        print(chunk.usage.model_dump_json(indent=2))
```

<a id="fig-code-group-2-node-js-tab"></a>

Node.js

<a id="code-code-group-2-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: `https://${process.env.DASHSCOPE_WORKSPACE}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`,
});
const stream = await client.chat.completions.create({
  model: "qwen4-max",
  messages: [{ role: "user", content: "请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。" }],
  stream: true,
  stream_options: { include_usage: true },
  max_tokens: 2500,
  enable_search: true,
  include_tool_usage: true,
  search_options: { search_strategy: "max", forced_search: true },
});
for await (const chunk of stream) {
  for (const choice of chunk.choices) process.stdout.write(choice.delta.content ?? "");
  if (chunk.usage) console.log(JSON.stringify(chunk.usage, null, 2));
}
```

<a id="fig-code-group-2-curl-tab"></a>

curl

<a id="code-code-group-2-curl"></a>

```bash
#!/usr/bin/env bash
set -euo pipefail
: "${DASHSCOPE_API_KEY:?请设置 DASHSCOPE_API_KEY}"
: "${DASHSCOPE_WORKSPACE:?请设置 DASHSCOPE_WORKSPACE}"
host="https://${DASHSCOPE_WORKSPACE}.cn-beijing.maas.aliyuncs.com"

curl -sS --no-buffer --max-time 240 \
  --config <(printf 'header = "Authorization: Bearer %s"\n' "$DASHSCOPE_API_KEY") \
  "$host/compatible-mode/v1/chat/completions" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen4-max",
  "messages": [
    {
      "role": "user",
      "content": "请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。"
    }
  ],
  "stream": true,
  "stream_options": {
    "include_usage": true
  },
  "max_tokens": 2500,
  "enable_search": true,
  "include_tool_usage": true,
  "search_options": {
    "search_strategy": "max",
    "forced_search": true
  }
}
JSON
```

`choices[].delta.content` 返回回答分片，最后的 `usage` 返回用量统计；启用 `include_tool_usage` 后，搜索计数位于 `usage.x_tools.search.count`。

<a id="accordion-查看响应示例-2"></a>

查看响应示例

以下响应省略了重复条目、内容分片和长文本。

<a id="code-block-2"></a>

```text
data: {"model":"qwen4-max","id":"chatcmpl-ab888ded-f63b-9eee-93b8-fb015e1c081f","created":1795766819,"object":"chat.completion.chunk","usage":null,"choices":[{"logprobs":null,"index":0,"delta":{"role":"assistant","content":"","reasoning_content":""},"finish_reason":null}]}

…（省略重复的内容分片）

data: {"id":"chatcmpl-ab888ded-f63b-9eee-93b8-fb015e1c081f","object":"chat.completion.chunk","created":1795766819,"model":"qwen4-max","choices":[{"index":0,"delta":{"reasoning_content":"The","content":""},"logprobs":null,"finish_reason":null}],"usage":null}

…（省略重复的内容分片）

data: {"id":"chatcmpl-ab888ded-f63b-9eee-93b8-fb015e1c081f","object":"chat.completion.chunk","created":1795766819,"model":"qwen4-max","choices":[{"index":0,"delta":{"content":"**","reasoning_content":""},"logprobs":null,"finish_reason":null}],"usage":null}

…（省略重复的内容分片）

data: {"id":"chatcmpl-ab888ded-f63b-9eee-93b8-fb015e1c081f","object":"chat.completion.chunk","created":1795766819,"model":"qwen4-max","choices":[{"index":0,"delta":{"content":"","reasoning_content":""},"finish_reason":"stop","logprobs":null}],"usage":null}

…（省略重复的内容分片）

data: {"id":"chatcmpl-ab888ded-f63b-9eee-93b8-fb015e1c081f","object":"chat.completion.chunk","created":1795766819,"model":"qwen4-max","choices":[],"usage":{"prompt_tokens":1932,"total_tokens":2747,"completion_tokens":815,"prompt_tokens_details":{"cached_tokens":0,"text_tokens":1932},"completion_tokens_details":{"reasoning_tokens":609}}}

data: [DONE]
```

<a id="openai-兼容-responses"></a>

<a id="openai-兼容-responses-h4"></a>

#### OpenAI 兼容-Responses

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-python-tab"></a>

Python

<a id="code-code-group-3-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=f"https://{os.environ['DASHSCOPE_WORKSPACE']}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
response = client.responses.create(
    model="qwen4-max",
    input='请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。',
    tools=[
        {"type": "web_search"},
    ],
    max_output_tokens=2500,
)
print(response.output_text)
for item in response.output:
    if item.type != "message":
        print(item.model_dump_json(indent=2))
print(response.model_dump_json(indent=2))
```

<a id="fig-code-group-3-node-js-tab"></a>

Node.js

<a id="code-code-group-3-node-js"></a>

```javascript
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: `https://${process.env.DASHSCOPE_WORKSPACE}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`,
});
const response = await client.responses.create({
  model: "qwen4-max",
  input: "请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。",
  tools: [{ type: "web_search" }],
  max_output_tokens: 2500,
});
console.log(response.output_text);
console.log(JSON.stringify(response, null, 2));
```

<a id="fig-code-group-3-curl-tab"></a>

curl

<a id="code-code-group-3-curl"></a>

```bash
#!/usr/bin/env bash
set -euo pipefail
: "${DASHSCOPE_API_KEY:?请设置 DASHSCOPE_API_KEY}"
: "${DASHSCOPE_WORKSPACE:?请设置 DASHSCOPE_WORKSPACE}"
host="https://${DASHSCOPE_WORKSPACE}.cn-beijing.maas.aliyuncs.com"

curl -sS --no-buffer --max-time 240 \
  --config <(printf 'header = "Authorization: Bearer %s"\n' "$DASHSCOPE_API_KEY") \
  "$host/compatible-mode/v1/responses" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'JSON'
{
  "model": "qwen4-max",
  "input": "请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。",
  "tools": [
    {
      "type": "web_search"
    }
  ],
  "max_output_tokens": 2500
}
JSON
```

`web_search_call` 返回搜索状态和来源 URL，`message` 返回回答；`tool_usage.web_search.num_requests` 返回搜索计数。

<a id="accordion-查看响应示例-3"></a>

查看响应示例

以下响应省略了重复条目、内容分片和长文本。

<a id="code-block-3"></a>

```json
{
  "background": false,
  "completed_at": 1795766978,
  "created_at": 1795766925,
  "frequency_penalty": 0.0,
  "id": "resp_4012e5f3-0630-90ae-ac11-4fd485a666b8",
  "max_output_tokens": 2500,
  "metadata": {},
  "model": "qwen4-max",
  "object": "response",
  "output": [
    {
      "content": [
        {
          "text": "The user is asking about the weather at West Lake in Hangzhou on November 18, 2026. Note: there's a …（省略后续文本）",
          "type": "reasoning_text"
        }
      ],
      "id": "rs_e5c82af9-9b6a-4ba0-ac2d-ffc07edc2f50",
      "status": "completed",
      "summary": [],
      "type": "reasoning"
    },
    {
      "action": {
        "queries": [
          "杭州 2026年11月18日 天气 气温",
          "…（省略其余同类条目）"
        ],
        "query": "杭州 2026年11月18日 天气 气温",
        "sources": [
          {
            "type": "url",
            "url": "https://www.tianqi.com/tianqi/hangzhou/20261118.html"
          },
          "…（省略其余同类条目）"
        ],
        "type": "search"
      },
      "id": "ws_9a6f7d63-101e-4d88-8377-4d25dc969502",
      "status": "completed",
      "type": "web_search_call"
    },
    {
      "content": [
        {
          "text": "The search results contain good data. Let me confirm the details: November 18, 2026 Hangzhou: light …（省略后续文本）",
          "type": "reasoning_text"
        }
      ],
      "id": "rs_0f6cfb19-3031-49ae-84ab-03de8471b929",
      "status": "completed",
      "summary": [],
      "type": "reasoning"
    },
    {
      "content": [
        {
          "text": "Confirmed data:\n- November 18, 2026, Hangzhou: light rain in the morning turning cloudy (tianqi.com …（省略后续文本）",
          "type": "reasoning_text"
        }
      ],
      "id": "rs_51ce5c32-52b1-49db-bbac-6291010e75d7",
      "status": "completed",
      "summary": [],
      "type": "reasoning"
    },
    {
      "content": [
        {
          "annotations": [],
          "logprobs": [],
          "text": "**天气**：11月18日西湖一带小雨转阴到多云，约9~15℃，20时实况11.2℃；冷空气影响，偏北风3级、阵风较大；降雨以小雨为主，傍晚渐止，次日转晴、最低仅5℃。\n\n**提醒**：9–11月秋季…（省略后续文本）",
          "type": "output_text"
        }
      ],
      "id": "msg_408428e5-cbe8-42a9-a750-68ccdf5395cd",
      "role": "assistant",
      "status": "completed",
      "type": "message"
    }
  ],
  "parallel_tool_calls": true,
  "presence_penalty": 0.0,
  "service_tier": "default",
  "status": "completed",
  "store": true,
  "temperature": 1.0,
  "text": {
    "format": {
      "type": "text"
    }
  },
  "tool_choice": "auto",
  "tool_usage": {
    "web_search": {
      "num_requests": 1
    }
  },
  "tools": [
    {
      "type": "web_search"
    },
    "…（省略其余同类条目）"
  ],
  "top_logprobs": 0,
  "top_p": 1.0,
  "usage": {
    "input_tokens": 11109,
    "input_tokens_details": {
      "cache_write_tokens": 0,
      "cached_tokens": 5120
    },
    "output_tokens": 1629,
    "output_tokens_details": {
      "reasoning_tokens": 997
    },
    "total_tokens": 12738
  }
}
```

<a id="anthropic-兼容"></a>

<a id="anthropic-兼容-h4"></a>

#### Anthropic 兼容

<a id="fig-code-group-4"></a>

<a id="fig-code-group-4-python-tab"></a>

Python

<a id="code-code-group-4-python"></a>

```python
import os
from anthropic import Anthropic

client = Anthropic(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=f"https://{os.environ['DASHSCOPE_WORKSPACE']}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
)
response = client.messages.create(
    model="qwen4-max",
    max_tokens=2500,
    system=[{"type": "text", "text": "x-anthropic-billing-header: cc_entrypoint=cli;"}],
    messages=[{"role": "user", "content": '请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。'}],
    tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}],
)
for block in response.content:
    if block.type == "text":
        print(block.text)
    elif block.type in ("server_tool_use", "web_search_tool_result"):
        print(block.model_dump_json(indent=2))
print(response.usage.model_dump_json(indent=2))
```

<a id="fig-code-group-4-node-js-tab"></a>

Node.js

<a id="code-code-group-4-node-js"></a>

```javascript
import Anthropic from "@anthropic-ai/sdk";

const client = new Anthropic({
  apiKey: process.env.DASHSCOPE_API_KEY,
  baseURL: `https://${process.env.DASHSCOPE_WORKSPACE}.cn-beijing.maas.aliyuncs.com/apps/anthropic`,
});
const response = await client.messages.create({
  model: "qwen4-max",
  max_tokens: 2500,
  system: [{ type: "text", text: "x-anthropic-billing-header: cc_entrypoint=cli;" }],
  messages: [{ role: "user", content: "请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。" }],
  tools: [{ type: "web_search_20250305", name: "web_search", max_uses: 3 }],
});
for (const block of response.content) {
  if (block.type === "text") console.log(block.text);
  else if (["server_tool_use", "web_search_tool_result"].includes(block.type)) console.log(JSON.stringify(block, null, 2));
}
console.log(JSON.stringify(response.usage, null, 2));
```

<a id="fig-code-group-4-curl-tab"></a>

curl

<a id="code-code-group-4-curl"></a>

```bash
#!/usr/bin/env bash
set -euo pipefail
: "${DASHSCOPE_API_KEY:?请设置 DASHSCOPE_API_KEY}"
: "${DASHSCOPE_WORKSPACE:?请设置 DASHSCOPE_WORKSPACE}"
host="https://${DASHSCOPE_WORKSPACE}.cn-beijing.maas.aliyuncs.com"

curl -sS --no-buffer --max-time 240 \
  --config <(printf 'header = "Authorization: Bearer %s"\n' "$DASHSCOPE_API_KEY") \
  "$host/apps/anthropic/v1/messages" \
  -H "Content-Type: application/json" \
  -H "anthropic-version: 2023-06-01" \
  --data-binary @- <<'JSON'
{
  "model": "qwen4-max",
  "max_tokens": 2500,
  "system": [
    {
      "type": "text",
      "text": "x-anthropic-billing-header: cc_entrypoint=cli;"
    }
  ],
  "messages": [
    {
      "role": "user",
      "content": "请联网查询2026年11月18日杭州西湖的天气、气温、降雨和风力，以及景区近期游览提醒，给出简短路线与穿衣建议，注明信息来源，正文控制在200字以内。"
    }
  ],
  "tools": [
    {
      "type": "web_search_20250305",
      "name": "web_search",
      "max_uses": 3
    }
  ]
}
JSON
```

`server_tool_use`、`web_search_tool_result` 分别返回工具调用和搜索结果，`text` 返回回答；`usage.server_tool_use.web_search_requests` 返回搜索计数。

<a id="accordion-查看响应示例-4"></a>

查看响应示例

以下响应省略了重复条目、内容分片和长文本。

<a id="code-block-4"></a>

```json
{
  "content": [
    {
      "signature": "",
      "thinking": "The user is asking in Chinese: search the web for the weather at West Lake in Hangzhou on November 1…（省略后续文本）",
      "type": "thinking"
    },
    {
      "caller": {
        "type": "direct"
      },
      "id": "srvtoolu_34f8e54c7e6c496e9fbcb5b5",
      "input": {
        "queries": [
          "杭州 2026年11月18日 天气 气温 降雨 风力",
          "…（省略其余同类条目）"
        ]
      },
      "name": "web_search",
      "type": "server_tool_use"
    },
    {
      "caller": {
        "type": "direct"
      },
      "content": [
        {
          "encrypted_content": "eyJ0aXRsZSI6ICLmna3lt54iLCAidXJsIjogImh0dHBzOi8vd29ybGR3ZWF0aGVyLndtby5pbnQvemgvY2l0eS5odG1sP2NpdHlJZD01NTYiLCAiaW5kZXgiOiAxfQ==",
          "title": "杭州",
          "type": "web_search_result",
          "url": "https://worldweather.wmo.int/zh/city.html?cityId=556"
        },
        "…（省略其余同类条目）"
      ],
      "tool_use_id": "srvtoolu_34f8e54c7e6c496e9fbcb5b5",
      "type": "web_search_tool_result"
    },
    {
      "signature": "",
      "thinking": "I have enough data. Regarding November 18, 2026: according to tianqi.com, light rain (xiaoyu), 15/9°…（省略后续文本）",
      "type": "thinking"
    },
    {
      "text": "**2026年11月18日杭州西湖**：阴到多云、局部小雨，气温约9～15℃，西北风3级，冷空气影响伴大风降温；当日16时市气象台发布霜冻蓝色预警，次日晨西湖街道等地最低仅2～4℃。\n\n**游览提醒*…（省略后续文本）",
      "type": "text"
    }
  ],
  "id": "msg_6c9a0823-cdba-48e9-89b3-c64e36153b6b",
  "model": "qwen4-max",
  "role": "assistant",
  "stop_reason": "end_turn",
  "type": "message",
  "usage": {
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 0,
    "input_tokens": 4724,
    "output_tokens": 846,
    "prompt_tokens_details": {
      "cached_tokens": 512
    },
    "server_tool_use": {
      "web_search_requests": 1
    },
    "x_tools": {
      "web_search": {
        "count": 1
      }
    }
  }
}
```

<a id="计费说明"></a>

<a id="92ce83df3a599"></a>

## 计费说明

为了便于体验和测试联网搜索能力，同一阿里云主账号的前 2000 次联网搜索调用免费。每个账号仅享受一次，不按月刷新，额度用尽后按现行规则计费。适用范围包括：

-   联网搜索 `enable_search`（`search_strategy` 为 `turbo` 或 `max` 策略）。
-   联网搜索 MCP，详情请参见[联网搜索 MCP](https://bailian.console.aliyun.com/cn-beijing/store/mcp/detail/WebSearch)。

联网搜索费用由模型调用费用和搜索工具费用组成：

-   **模型调用费用**：检索到的网页内容会增加输入 Token，按所用模型的标准价格计费，参见[模型价格](../../../test-1/model-pricing.md)。
-   **搜索工具费用**：按调用次数计费。各协议支持的搜索方式、策略和地域，以及对应价格见下表。

<table><thead><tr><th>协议</th><th>搜索方式</th><th>策略版本</th><th>计费适用范围</th><th>每 1000 次调用价格</th></tr></thead><tbody><tr><td rowspan="4">DashScope / OpenAI 兼容 Chat Completions</td><td rowspan="4"><code>enable_search</code></td><td><code>turbo</code></td><td>华北2（北京）</td><td>3 元</td></tr><tr><td><code>max</code></td><td>华北2（北京）</td><td>4 元</td></tr><tr><td rowspan="2"><code>agent</code> / <code>agent_max</code></td><td>华北2（北京）<br>全球模式：新加坡、美国（弗吉尼亚）、中国香港、日本（东京）、德国（法兰克福）</td><td>4 元</td></tr><tr><td>国际模式：新加坡</td><td>73.392381 元</td></tr><tr><td rowspan="2">Responses</td><td rowspan="2"><code>web_search</code></td><td rowspan="2">—</td><td>华北2（北京）<br>全球模式：新加坡、美国（弗吉尼亚）、中国香港、日本（东京）、德国（法兰克福）</td><td>4 元</td></tr><tr><td>国际模式：新加坡</td><td>73.392381 元</td></tr><tr><td rowspan="2">Anthropic</td><td rowspan="2"><code>web_search</code></td><td rowspan="2">—</td><td>华北2（北京）<br>全球模式：新加坡、美国（弗吉尼亚）、中国香港、日本（东京）、德国（法兰克福）</td><td>4 元</td></tr><tr><td>国际模式：新加坡</td><td>73.392381 元</td></tr></tbody></table>

`agent_max` 当前为限时优惠价格，其中网页抓取工具限时免费。

<a id="限流说明"></a>

<a id="c2ea761ab4kif"></a>

## 限流说明

联网搜索限流为 15 RPS（每秒请求数），按阿里云主账号维度计算（所有API Key 的联网搜索请求总和，不区分模型）。超出限制时API不会报错，但搜索链路不会触发。

<a id="常见问题"></a>

<a id="36e50005b3h9p"></a>

## 常见问题

<a id="q-开启联网搜索后-模型为何没有执行网络搜索"></a>

<a id="307a2db423hvj"></a>

### Q：开启联网搜索后，模型为何没有执行网络搜索？

A：可能原因如下：

-   **模型判断无需联网**：模型判断当前问题不涉及实时信息，可直接使用自身知识回答。如需强制联网，请在 `search_options` 中设置 `forced_search: true`。
-   **触发限流**：账号的请求频率超过了 15 RPS。API 不会报错，但会跳过搜索步骤，请控制请求频率。
-   **模型不支持：**调用的模型不支持联网搜索，请参见[支持的模型](web-search.md#980e4e9787miv)。

<a id="q-如何判断是否执行了搜索"></a>

<a id="32e3bcbbe7fi3"></a>

### Q：如何判断是否执行了搜索？

A：分两层判断：

-   **是否触发了搜索**
    -   DashScope：响应包含 `search_info` 字段，`usage` 中包含 `plugins` 字段。
    -   Chat Completions：设置 `include_tool_usage: true`，通过 `usage.x_tools.search.count` 查看搜索计数。
    -   Responses：根据响应结构，通过 `usage.x_tools.web_search.count` 或顶层 `tool_usage.web_search.num_requests` 查看搜索次数。
    -   Anthropic：通过 `usage.server_tool_use.web_search_requests` 查看搜索次数。
-   **是否检索到内容**
    
    -   DashScope：查看 `search_info.search_results`。触发限流等情况下，`search_info` 仍可能返回，但 `search_results` 为空。
    -   Responses：查看 `web_search_call.action.sources`。
    -   Anthropic：查看 `web_search_tool_result.content` 中的来源 URL。
    -   输入 Token 数量：对比是否增加，判断是否注入了网页内容。
    
    例如：提问“杭州天气”，未联网时输入 Token 为 10，联网搜索后输入 Token 变为 1953。
    

> 名称为 `count` 的字段在意图判定阶段即被置位，不代表检索已实际完成，不作为计费或对账依据。Qwen4 和 Anthropic 返回的计次字段分别为 `num_requests` 和 `web_search_requests`，详见[账单次数与 API 返回次数不一致](web-search.md#faq-search-billing-count-mismatch-title)。

<a id="q-账单的联网搜索次数与-api-返回的搜索次数不一致-如何对账"></a>

<a id="faq-search-billing-count-mismatch-title"></a>

### Q：账单的联网搜索次数与 API 返回的搜索次数不一致，如何对账？

A：不同协议和模型返回的搜索计次字段不同：

-   DashScope：`usage.plugins.search.count`。
-   Chat Completions：`usage.x_tools.search.count`。
-   Responses：根据响应结构，通过 `usage.x_tools.web_search.count` 或顶层 `tool_usage.web_search.num_requests` 查看。
-   Anthropic：`usage.server_tool_use.web_search_requests`。

其中，名称为 `count` 的字段表示本轮对话经意图判定需要联网搜索，不代表检索已实际完成。即使[触发限流](web-search.md#c2ea761ab4kif)或检索未返回结果，仍可能返回计数；`num_requests` 和 `web_search_requests` 表示 API 返回的搜索请求次数。

账单以搜索服务实际完成检索并正常返回结果为计费依据。API 返回的计次字段用于观察调用情况，**对账请以账单出账数据为准**。

<a id="q-为何输入英文无法执行联网搜索"></a>

<a id="6c5905d39092p"></a>

### Q：为何输入英文无法执行联网搜索？

A：平台正在持续优化联网的判定流程对于英文的支持。当前建议使用中文提问，或在输入英文时[强制联网搜索](web-search.md#6f83c89f7dw0v)。

<a id="q-开启联网搜索后-用户的提问内容是否会泄露到外部"></a>

<a id="b8c9d0e1f2g3h"></a>

### Q：开启联网搜索后，用户的提问内容是否会泄露到外部？

A：不会。系统不会将原始问题直接透传给搜索引擎，而是对查询意图进行深度解析和多层脱敏处理，仅提取可用于检索的关键信息片段。从原始 query 到实际检索会经过多次改写，确保敏感内容不会明文外泄。阿里云采用数据加密和隐私保护措施确保安全，具体请参考[服务协议](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html)。

<a id="q-向量化检索是否会导致信息泄露"></a>

<a id="f0g1h2i3j4k5l"></a>

### Q：向量化检索是否会导致信息泄露？

A：不会。向量是高维数学表示，不具可读性，外部系统无法从中还原原始文字。向量匹配过程在封闭可信环境中完成，不会暴露给公共搜索引擎。

<a id="q-联网搜索的搜索判定机制是什么"></a>

<a id="i9j0k1l2m3n4o"></a>

### Q：联网搜索的搜索判定机制是什么？

A：系统先判断是否需要搜索——不涉及时事的内容通常不会触发。触发搜索的多为时事信息或百科知识类查询，与机密信息重叠度低。每次搜索都经过多次 query 改写后才执行检索。

<a id="q-联网搜索后模型返回-无法回答-或无响应"></a>

<a id="faq-search-content-moderation-title"></a>

### Q：联网搜索后模型返回“无法回答”或无响应？

A：联网搜索结果可能包含管控信息，触发内容安全规则，导致模型返回 `DataInspectionFailed` 错误 (HTTP 400)，响应内容为“抱歉，我无法回答这个问题”。排查方法：关闭联网搜索后重新发送相同查询，若模型正常回复，则确认是搜索返回的内容触发了拦截。内容安全拦截为非确定性行为，取决于搜索返回的具体内容，并非所有敏感话题查询都会触发。

<a id="q-联网搜索查询股票价格时-非交易日仍返回股价数据-如何处理"></a>

<a id="faq-stock-price-non-trading-day-title"></a>

### Q：联网搜索查询股票价格时，非交易日仍返回股价数据，如何处理？

A：使用 qwen3.7-max 或更新版本的模型。qwen3.7-max 能识别非交易日并提示无收盘价；qwen-max 缺少日期推理能力，会在非交易日返回搜索获取的股价。`enable_search_extension` 与 `prompt_intervene` 无法解决该问题。

<a id="q-如何让-kimi-系列模型执行联网搜索"></a>

<a id="faq-kimi-enable-search-not-working-title"></a>

### Q：如何让 Kimi 系列模型执行联网搜索？

A：kimi-k3.1-pro（阿里云百炼部署）在北京、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）和中国香港均支持 Responses `web_search` 和 Anthropic `web_search`，不支持 Chat Completions `enable_search`。

kimi-k3 支持 Responses 和 Anthropic 的 `web_search` 工具联网搜索，不支持 Chat Completions 的 `enable_search` 参数。如需更灵活的检索方式，也可在百炼控制台创建智能体应用，并通过**工具 > MCP 服务**添加联网搜索 MCP 工具（如 `bailian_web_search`）。联网搜索 MCP 与内置联网搜索是相互独立的两个功能，计费也相互独立，详情请参见[接入 Harness 工具](../../../../token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md#tpha-h-access)。

<a id="错误信息"></a>

<a id="2048aa1f92x46"></a>

## 错误信息

如果执行报错，请参见[错误码](../../../../model-api-reference/preparations/error-code.md)进行解决。

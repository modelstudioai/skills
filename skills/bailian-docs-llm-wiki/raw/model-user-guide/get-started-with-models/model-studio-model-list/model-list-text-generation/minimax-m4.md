# MiniMax/MiniMax-M4

MiniMax M4 是 MiniMax 的原生多模态旗舰模型，总参数 2.74 万亿、单 Token 激活 660 亿，支持 100 万 Token 上下文，面向编程、专业知识、芯片设计、金融商业、3D 建模与游戏视频设计、Computer Use 等复杂任务。

<a id="推理服务供应商"></a>

<a id="minimax-m4-provider"></a>

## 推理服务供应商

`MiniMax/MiniMax-M4` 模型的推理服务供应商为 MiniMax。

<a id="模型能力"></a>

<a id="minimax-m4-capabilities"></a>

## 模型能力

<a id="sec-tabs"></a>

<a id="华北2-北京"></a>

<a id="华北2-北京-h4"></a>

#### 华北2（北京）

| 能力项 | 支持情况 | 能力项 | 支持情况 |
| --- | --- | --- | --- |
| 输入模态 | **Text** **Image** **Video** | 输出模态 | **Text** |
| Function Calling | 支持 | 结构化输出 | 支持 |
| 联网搜索 | 不支持 | 前缀续写 | 不支持 |
| cache缓存 | 支持 | 批量推理 | 不支持 |

<a id="上下文限制"></a>

<a id="minimax-m4-context"></a>

## 上下文限制

| 参数 | 值 |
| --- | --- |
| 上下文长度 | 1048576 |
| 最大输入长度 | 1048576 |
| 最大输出长度 | 262144 |

生成内容长度（含思维链）通过 `max_completion_tokens` 指定，推荐值为 131072（128K），上限为 262144（256K）。传入超过上限的值会返回 400 错误。

<a id="模型价格"></a>

<a id="minimax-m4-pricing"></a>

## 模型价格

本文仅展示模型调用原价，不包含限时优惠等活动信息，请前往[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)查看活动优惠。

<a id="sec-tabs-2"></a>

<a id="华北2-北京-2"></a>

<a id="华北2-北京-2-h4"></a>

#### 华北2（北京）

| 计费项 | 价格（元） | 单位 |
| --- | --- | --- |
| 输入 | 5 | 每百万 Token |
| 输出 | 20 | 每百万 Token |
| 输入（缓存命中） | 0.3 | 每百万 Token |

<a id="限流"></a>

<a id="minimax-m4-rate-limits"></a>

## 限流

<a id="sec-tabs-3"></a>

<a id="华北2-北京-3"></a>

<a id="华北2-北京-3-h4"></a>

#### 华北2（北京）

| 参数 | 值 |
| --- | --- |
| RPM（每分钟请求数） | 500 |
| TPM（每分钟tokens） | 20,000,000 |

实际服务可能同时按 RPS（RPM/60）与 TPS（TPM/60）执行每秒限流，具体规则请参见[限流](../../rate-limit.md)。

<a id="使用限制"></a>

<a id="minimax-m4-limitations"></a>

## 使用限制

-   **思考始终开启，不支持关闭**：传入 `thinking: {"type": "disabled"}` 或 `reasoning_effort: "none"` 会返回 400 错误。可通过 `reasoning_effort` 设置 `low`、`medium`、`high`、`xhigh` 或 `max`，默认值为 `max`；降低思考深度可减少思考耗时与 Token 消耗。
-   **思考内容单独返回**：思考内容始终通过 `reasoning_content` 字段返回，`content` 仅包含回答，不支持将 `reasoning_split` 设为 `false`。
-   **`n` 仅支持 `1`**：每次请求只能生成一条回复，传入大于 `1` 的值会返回 400 错误。
-   **不支持 `stop`**：传入后不会按指定停止词截断输出；请求可能仍成功且返回 `finish_reason: "stop"`，但这不表示指定停止词已生效。
-   **不支持通过 `parallel_tool_calls` 控制工具调用的并行性**：设置为 `false` 也不能保证串行调用，模型仍可能在一轮中返回多个 `tool_calls`。
-   **`tool_choice` 不生效**：`none`、`required` 或指定函数名称均不能保证模型按指定方式调用工具，请按实际返回结果处理。

<a id="调用方式"></a>

<a id="minimax-m4-call"></a>

## 调用方式

使用 OpenAI 兼容接口调用模型，具体方法以及与 MiniMax-M3.1-Flash 的参数差异请参见[MiniMax-稀宇科技](../../../use-cases/third-party-model-integration-tutorial/minimax-api-by-minimax.md)。

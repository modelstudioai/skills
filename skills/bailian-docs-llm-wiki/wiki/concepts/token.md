# Token

Token 是百炼平台对模型输入与输出内容进行标准化计量的基本单位，由模型原生 tokenizer（如 `cl100k_base`）将原始文本、图像描述、音频转录等结构化输入切分为离散语义单元后生成的整数计数。它是平台统一计费、配额控制、资源调度与性能评估的核心度量基准，**不等同于字符、字节或单词**，所有用量统计、额度扣减与账单生成均严格基于 tokenizer 实际输出的 token 数。

## 在百炼平台的不同场景中，这个概念如何使用

- **API 调用（同步/异步）**：每次 `/v1/chat/completions`、`/v1/embeddings` 等请求的 `input_tokens` 与 `output_tokens` 由服务端自动计算并返回在响应头中（`X-Bailian-Input-Tokens` / `X-Bailian-Output-Tokens`），`total_tokens = input + output` 用于实时扣减 Token Plan 额度。
- **工作流（Workflow）**：每个 LLM 节点执行时独立统计输入输出 token，按节点配置的额度池或项目默认 Token Plan 扣减；多节点串联时 token 消耗累加。
- **批量推理（Batch Inference）**：token 在任务完成时一次性汇总扣减；失败任务不产生 token 消耗。
- **控制台 Playground 调试**：所有交互式请求均纳入 Token Plan 计量，响应头与调试面板实时显示 token 分布。
- **多模态能力（图像/视频/语音/决策）**：非文本模型同样遵循 token 计量逻辑——例如图像生成中 prompt 文本被 tokenizer 编码为 `input_tokens`，返回的元数据或结构化结果计入 `output_tokens`；语音识别（ASR）将音频转录文本编码计费，TTS 将输入文本编码计费。
- **Agent 场景（Managed/Flow/Harness）**：模型调用环节（如 LLM 节点、知识库问答、Rerank 排序）的 token 消耗单独计量并计入对应计费项；工具调用（如 `web_search`）若内嵌于模型响应流中，则其输入 prompt 和返回结果均参与 token 计算。

> ⚠️ 注意：`auto` 模型、`decision-model-preview` 等特殊模型仍以标准 tokenizer 计算 token，不因路由或协议差异改变计量本质。

## 关键参数和配置

| 参数 | 说明 | 开发者须知 |
|------|------|------------|
| `model` | 必填，指定模型 ID（如 `"qwen3"`、`"qwen-image-3.0-pro"`） | 决定 tokenizer 类型、上下文窗口上限（如 qwen3 为 32768）及 token 单价；不同模型 token 不可跨模型换算。 |
| `X-Bailian-Input-Tokens`（响应头） | 实际输入 token 数 | 由服务端精确计算，不可客户端传入；可用于调试 prompt 长度优化。 |
| `X-Bailian-Output-Tokens`（响应头） | 实际输出 token 数 | 包含模型生成的全部内容（含 tool calls、function arguments、JSON 结构符等）；流式响应中为最终累计值。 |
| `total_tokens`（响应头或用量接口） | `input_tokens + output_tokens` | 是 Token Plan 配额扣减、账单统计与用量查询（`/v1/usage`）的唯一依据。 |
| 上下文窗口限制 | 模型最大支持 `total_tokens` | 超限直接返回 `400 Bad Request`；需主动截断 prompt 或启用 `truncation_strategy`（部分模型支持）。 |

- **无客户端可配置的 token 相关参数**：平台不接受 `max_tokens` 以外的 token 控制参数（如 `estimated_tokens`、`token_budget`）；所有 token 统计强制以模型原生 tokenizer 输出为准。
- **地域约束**：所有 token 计量行为仅在 `cn-beijing`（华北2）地域生效；跨地域调用将导致鉴权失败或计量异常。

## 面向开发者，简洁实用

- ✅ **必做**：  
  - 使用 `sk-sp-xxx` API Key 调用模型接口（Token Plan 专属密钥），确保 Credits 正确抵扣；  
  - 解析响应头获取 `X-Bailian-Input-Tokens` / `X-Bailian-Output-Tokens`，用于监控与成本分析；  
  - 对长 prompt 做预 tokenizer（推荐 `tiktoken.get_encoding("cl100k_base")`）估算长度，避免超限；  
  - 多模态请求中，将非文本输入（如 base64 图片、音频 URL）的描述性 prompt 文本作为 token 计算主体。

- ❌ **禁止**：  
  - 传入自定义 token 估算值覆盖服务端计算；  
  - 混用 `sk-sp-xxx`（模型/Credits）与 `sk-xxx`（Harness 工具）密钥；  
  - 假设不同模型 token 具有可比性（如 qwen3 的 100 token ≠ glm-5.3 的 100 token，单价与上下文策略不同）。

- 💡 **优化建议**：  
  - 减少冗余 system message、重复 role 指令、过长 JSON schema 描述；  
  - 对知识库检索结果做 `TopK` 截断（如设为 `10` 而非 `100`），显著降低 Rerank 模型 token 消耗；  
  - 异步任务中启用 `stream: false` 可减少网络开销，但不影响 token 总量；  
  - 查看控制台「用量与额度」仪表盘或调用 `/v1/usage?date_from=...&date_to=...` 获取明细，定位高消耗场景。

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [agent billing](../guides/agent-billing.md)



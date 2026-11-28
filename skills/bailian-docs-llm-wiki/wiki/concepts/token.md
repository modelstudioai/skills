# Token

Token 是百炼平台中用于计量模型计算资源消耗的最小计费与调度单位，代表模型处理输入内容（文本、图像、音频等）或生成输出内容时所消耗的计算步数。其数量直接决定 API 调用的成本与额度扣减，是 Token Plan 计费体系、模型能力边界控制及配额管理的核心度量基准。

## 在百炼平台的不同场景中，这个概念如何使用

- **计费与额度扣减**：所有 Token Plan（个人版、团队版、通用资源包）均以实际消耗的 token 数为唯一计费依据。例如调用 `qwen4-max` 生成 1000 字响应，系统会精确统计输入 [prompt](../guides/prompt.md)（含 system message、function schema）和输出 completion 的总 token 数，并从账户 Credits 或资源包余额中实时抵扣。
- **多模态统一计量**：Token 不仅用于文本，也覆盖图像、语音、视频等模态。不同模态按预设规则折算为等效 token（如 1 张 1024×1024 图像 ≈ 512 text tokens；1 秒 16kHz 音频 ≈ 128 tokens），确保跨能力计费一致性。
- **模型能力约束**：各模型有明确的上下文长度限制（如 `qwen-turbo`: 8192 tokens），该限制即指单次请求中 `input + output` 的最大 token 总和，超限将返回 `400 Bad Request`。
- **工具调用与 Agent 执行**：当启用 `web_search`、`code_interpreter` 等内置工具时，工具调用请求与结果解析过程产生的额外 token 也被计入本次请求总消耗（含工具 schema、输入参数、执行日志等隐式内容）。
- **结构化输出与思考预算**：对支持 `response_format: {"type": "json_object"}` 或 `thinking.budget_tokens` 的模型，指定格式或预算会额外占用少量 token 用于约束解析逻辑，需在总预算中预留。

## 关键参数和配置

- **`input.token_type`**（可选，默认 `"text"`）：显式声明输入内容类型（`"text"`/`"image"`/`"audio"`），影响 token 折算规则与计费粒度，建议多模态调用时显式设置。
- **`max_tokens`**（可选）：限制模型生成的最大输出 token 数，不参与输入计费，但影响最终总消耗（`total = input_tokens + min(output_tokens, max_tokens)`）。
- **`stream`**（布尔值）：流式响应本身不改变 token 总数，但因分块返回，需注意客户端累计解析时可能触发多次小 token 消耗（如重试、心跳保活）。
- **`enable_thinking` / `thinking_budget_tokens`**：开启深度推理会增加隐式 token 开销（用于思维链生成与验证），建议低延迟场景（如命令预检）显式设为 `false` 以控本降延。
- **`--watermark false`**（CLI/Playbook 场景）：禁用水印虽不改变 token 数，但避免因水印嵌入导致首帧 token 重复计算（尤其视频生成）。

## 面向开发者，简洁实用

- ✅ **始终校验响应头**：成功调用后检查 `x-dashscope-used-tokens: <n>`，确认实际消耗；若缺失该 header，说明未走 Token Plan 流程（如误用普通 API Key）。
- ✅ **精准估算再调用**：使用 [Token 计算器](https://help.aliyun.com/token-calculator) 或 SDK 的 `count_tokens()` 方法预估输入 token，避免超限失败。
- ✅ **多模态输入务必结构化**：图像用 `{"type": "image_url", "image_url": {"url": "..."}}`，音频用 `{"type": "audio_url", "audio_url": {"url": "..."}}`，错误格式会导致解析失败或 token 计量偏差。
- ⚠️ **警惕隐式 token**：system [prompt](../guides/prompt.md)、function call schema、tool response、JSON schema 约束等均计入总 token，调试时可用 `logprobs: true` 查看详细 token 分解。
- ⚠️ **额度不跨项目/地域/Key 类型共享**：Token Plan 绑定项目、华北2 地域、`sk-sp-xxx` Key 三者强绑定；Harness 工具使用 `sk-xxx` Key，其额度与 Credits 完全隔离。

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [token plan playbooks](../guides/token-plan-playbooks.md)
- [model experience](../guides/model-experience.md)



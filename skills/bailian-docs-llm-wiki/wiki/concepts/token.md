# Token 计量与管理

Token 计量与管理是百炼平台对 AI 模型调用资源进行精细化核算与控制的核心机制，以 **Credits（信用点）为统一计量单位**，按实际消耗的输入 Token、输出 Token 及缓存 Token 动态计费，并通过 API Key 绑定、地域隔离、额度配额、并发控制等手段实现安全、合规、可追溯的资源使用管理。

## 在百炼平台的不同场景中，这个概念如何使用

- **Token Plan（个人版/团队版）**：Credits 是唯一计费单位。模型调用（含内置工具如 `web_search`、`code_interpreter`）必须使用 `sk-sp-` 开头的专属 API Key 和指定 Base URL，所有消耗实时抵扣订阅额度；Harness 工具（如联网搜索增强版、图像生成）则使用独立 `sk-` Key 调用 MCP 接口，**不占用 Credits，单独计量**。团队版支持席位制配额分配与共享用量包弹性控制。

- **Agent 场景（Flow Agent / Managed Agents / Harness Agent）**：Token 计量嵌套在多层计费结构中——模型调用部分仍按 Credits 计费（计入 `input_tokens`/`output_tokens`），而沙箱运行、知识库检索、记忆库存储、ParseX 解析等组件均**独立计量、独立抵扣免费额度**，不与 Token Plan Credits 互通或混算。

- **模型监控与用量分析**：Token 消耗数据（`usage.input_tokens`、`usage.output_tokens`、`usage.cache_tokens`）由平台自动统计并同步至用量看板，延迟约 10 分钟；该数据用于账单生成与配额校验，**不参与健康监控（如失败率、延时）**，二者逻辑分离。

- **跨模型/多模态调用**：视觉理解（`input_type: "image"`）、语音识别（ASR）、视频生成等任务中，原始媒体数据经编码后计入 `input_tokens` 总量；视频/音频按分辨率、时长折算为等效 Token，结算在任务异步完成时统一触发。

- **参数级精细控制**：支持显式声明 `input_tokens`（用于预扣费与配额校验）和 `output_tokens`（用于截断保护与预算控制）；`thinking_budget`、`reasoning_effort` 等参数直接影响输出 Token 消耗量，但 `auto` 模型不支持此类参数。

- **合规性边界管控**：Token Plan 明确禁止将 `sk-sp-` Key 用于自动化脚本、Web 后端、定时任务等非交互场景；违规调用不计入 Credits 抵扣，且可能触发 Key 封禁——Token 计量在此既是计费依据，也是使用合规性的技术锚点。

## 关键参数和配置

| 参数 | 说明 | 注意事项 |
|------|------|----------|
| `API Key` | 必须为 `sk-sp-xxx`（Token Plan）或 `sk-xxx`（Harness/MCP），类型严格绑定调用路径 | 混用将导致鉴权失败或计费错误；`sk-sp-` Key 仅限 `/v1/chat/completions` 等模型接口 |
| `Base URL` | Token Plan 必须使用专属 endpoint（非通用 `dashscope.aliyuncs.com`）；团队版由管理员统一分发 | 跨地域（如非 `cn-beijing`）调用将失败 |
| `plan_id` | 必填字段，标识所绑定的 Token Plan 实例，需通过 `GET /v1/plans` 获取 | 未传或无效 `plan_id` 的请求按原价计费，不享受套餐权益 |
| `input_tokens` / `output_tokens` | 显式声明 Token 数量，用于预扣费、配额校验与截断控制 | `input_tokens` 必须 ≥ 实际值；`output_tokens` 不得超过模型最大上下文的 80% |
| `thinking_budget` / `reasoning_effort` | 控制深度思考 Token 预算，影响输出长度与推理成本 | 仅 `qwen3.8-max` 等高价模型支持；`auto` 模型不支持 |
| `cache_tokens` | 缓存命中时按更低单价计费，计入总用量但不额外收费 | 缓存策略由平台自动管理，开发者无需配置 |

> ⚠️ 提示：所有 Token 计量均以百炼平台最终返回的 `usage` 字段为准（含 `prompt_tokens`、`completion_tokens`、`cache_prompt_tokens`、`plan_deduction`），本地估算仅作参考。

## 面向开发者，简洁实用

- ✅ **务必校验响应中的 `usage` 字段**：每次调用后检查 `plan_deduction` 是否为正数，确认 Credits 已正确抵扣；若为 `0`，检查 `plan_id`、API Key 类型、Base URL 是否匹配。
- ✅ **显式设置 `output_tokens`**：防止长输出意外超支，尤其在生产环境；配合 `truncated: true` 响应标志实现安全重试。
- ✅ **区分两类工具调用路径**：  
  - 模型内置工具（`tools` 字段声明）→ `sk-sp-` Key → 消耗 Credits  
  - Harness 工具（MCP 接口）→ `sk-` Key → 不消耗 Credits，查 [Harness 权益页](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal/harness) 获取 URL  
- ✅ **用量监控直达链接**：  
  - 个人版：[个人用量详情](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal/usage-detail)  
  - 团队版：[团队用量分析](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/usage)  
- ❌ **禁止行为**：  
  - 将 `sk-sp-` Key 用于后端服务、定时任务、批量脚本；  
  - 在非 `cn-beijing` 地域调用 Token Plan 接口；  
  - 在请求头 `X-DashScope-Custom-Data` 中传递敏感信息。  

Token 计量不是黑盒——它是你掌控成本、保障合规、优化体验的第一道防线。从一次 `curl` 请求开始，让每个 Token 都可测、可管、可信。

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [agent billing](../guides/agent-billing.md)
- [model monitoring](../guides/model-monitoring.md)



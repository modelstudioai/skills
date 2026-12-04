# Token/Credits 计量与计费

Token/Credits 计量与计费是百炼平台衡量资源消耗并折算费用的统一机制：**Token** 用于按量付费的模型推理，**Credits** 用于 Token Plan 订阅套餐的额度抵扣，两者之外还存在请求次数、kTPM·时长、张/秒/页/次等并行口径。不同计费体系的凭证、额度与账单相互隔离，选错口径会直接导致鉴权失败或产生预期外费用。

## 计量单位与适用场景

| 计量单位 | 适用场景 | 说明 |
| --- | --- | --- |
| Token（输入/输出/缓存命中分别定价） | 按量付费模型调用、Prime 模式、Token 按量部署、机密推理、Agent 中的模型调用 | 通常以「元/百万 Token」或「元/千 Token」报价 |
| Credits | Token Plan 个人版/团队版订阅 | 统一折算各模型消耗，含模型内置工具（`web_search`、`code_interpreter` 等） |
| 请求次数 | Coding Plan | 按**实际模型调用次数**扣减，与 Token 长度无关 |
| kTPM × 时长 / TPM × 时长 / 单元数 × 时长 | 吞吐预留、独占算力 DTU/MU | 与实际调用量无关，购买即计费 |
| 小时 / 秒 / GiB·小时 / 快照个数·小时 | Sandbox、Managed Agents 运行时与持久化、知识库规格 | 资源占用型计费 |
| 张 / 秒 / 页 / 次 / 万条·小时 | 图像、视频、ParseX、记忆库、MCP 工具 | 非文本模态与组件调用 |

> **注意**：`Credits` 在平台中有两处含义——Token Plan 的套餐额度，以及 Agent 安全高级防护的「超额 Credits」。二者是不同产品的独立计量体系，不可互相抵扣或套用估算。

## 三套隔离的凭证与计费体系

| 计费模式 | API Key 前缀 | Base URL | 计量口径 |
| --- | --- | --- | --- |
| Token Plan | `sk-sp-` | Token Plan 专属 Base URL | Credits |
| Coding Plan | `sk-sp-`（Coding Plan 页面获取） | `https://coding.dashscope.aliyuncs.com/v1`（OpenAI）/ `/apps/anthropic`（Anthropic） | 请求次数 |
| 按量付费 | `sk-` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | Token |

- Key 与 Base URL 必须**配套使用**；用按量 Key 访问订阅额度不会生效，混用会走按量付费扣费。
- **已产生的按量费用无法用 Credits 事后抵扣或退款**，这是最常见的成本事故来源。
- Token Plan 附赠的 Harness 权益使用**通用 `sk-` Key**调用 AgentStudio 工具，独立计量，不占用 Credits。

## 各场景的计量口径

### 按量付费模型调用
- 输入、输出、缓存命中分别计价；支持隐式缓存的模型自动生效，无需配置。
- 思考内容计入输出 Token，流式响应可通过 `usage.completion_tokens_details.reasoning_tokens` 读取思考 Token 数。
- 批量推理为实时推理价格的 **50%**；Prime 模式与标准 API 同逻辑按 Token 计费，仅单价不同。
- 视频类模型按**秒**计费（如 `wan3.0-video-prime` 计费时长 = 输入视频时长 + 输出视频时长）。
- 新人免费额度、节省计划与资源包有各自的适用模型、有效期与抵扣顺序，**跨计费项不一定通用**。

### Token Plan（Credits）
- 个人版四档月额度：Lite 20,000 / Essential 45,000 / Standard 80,000 / Pro 200,000 Credits；用量包 100 元含 20,000 Credits，最多同时持有 5 个，有效期 1 个月，**到期作废、不退款**，且只补充模型 Credits。
- 模型内置工具（联网搜索、文搜图、图搜图、网页抓取、代码解释器）经 Responses API 自动触发，**按 Credits 抵扣**；Harness 工具是另一套计量。
- Harness 权益按订阅月发放、**不结转**，用尽后按目录价 88 折后付费；抵扣顺序为

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [test 1](../guides/test-1.md)
- [billing api](../api/billing-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [agent billing](../guides/agent-billing.md)
- [model high speed inference](../guides/model-high-speed-inference.md)



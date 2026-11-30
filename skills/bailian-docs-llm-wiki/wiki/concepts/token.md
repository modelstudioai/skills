# Token 计量与计费

Token 计量与计费是百炼平台对模型调用资源消耗进行统一量化、实时追踪与精准扣费的核心机制，以 **Token（输入/输出 token 数）** 为最小计量单位，贯穿免费额度、按量付费、订阅计划（Token Plan）、吞吐预留及节省计划等全计费场景。

## 在百炼平台的不同场景中，这个概念如何使用

- **免费额度**：新用户开通后自动获得的初始资源（如 100 万 tokens），仅限华北2（北京）地域的实时推理调用，按实际消耗的 input + output token 累计抵扣，90 天过期清零。  
- **按量计费（后付费）**：无预存、无合约，调用即计费；Token 消耗实时上报，2–10 分钟内出账，费用从账户余额扣除；支持所有公开模型（含多模态、语音、视频）。  
- **Token Plan（资源包/订阅版）**：  
  - *通用 Token Plan*：按预购 token 包额度抵扣，需显式传入 `x-bailian-token-plan-id` 和签名，严格校验模型白名单与地域一致性，**余额不足直接拒绝（402），不降级**。  
  - *个人版/团队版*：以 Credits 为计量单位（1 Credit = 1 Token），按坐席或套餐档位发放月度额度，内置工具（如 `web_search`）与模型调用共用同一 Credits 池；Harness 工具则独立计量，不占用 Credits。  
- **吞吐预留（TPM）**：以 kTPM（1,000 Tokens/分钟）为容量单位，按时间周期预付费；实际调用时仍按真实 token 数计量，但受预留带宽约束（超限将限流或排队）。  
- **节省计划**：承诺月度消费额，换取阶梯折扣（最高 5.3 折），抵扣范围覆盖按量产生的 token 费用，自动优先使用。

> ✅ 统一性原则：所有场景均基于同一 tokenizer（百炼标准分词器）对原始请求内容（含 prompt、messages、tools、image base64 等）进行分词，输出 token 同样按模型实际生成内容计算，确保计量一致、可对账。

## 关键参数和配置

| 参数 | 说明 | 使用场景 | 注意事项 |
|------|------|----------|----------|
| `x-bailian-used-tokens`（响应头） | 返回本次请求实际消耗的总 token 数（input + output） | 所有 API 调用 | 开发者应记录该值用于本地用量监控与成本分析；Token Plan 用户可用其做余额对账。 |
| `max_tokens` | 单次请求允许的最大 token 总数（含 prompt + completion） | Token Plan 配置、模型调试、安全限流 | 全局上限为 32768（视频模型为 8192）；超限返回 `400 Bad Request`。 |
| `prompt_ratio` / `completion_ratio` | 输入/输出 token 占比硬性约束（如 `prompt_ratio: 0.7` 表示 prompt 不得超过总 token 的 70%） | Token Plan Best Practice 配置 | 二者互斥；用于防恶意长 prompt 或失控生成，提升服务稳定性。 |
| `model`（请求体） | 显式指定模型 ID（如 `qwen4-max`、`wan2.7-image-pro`） | 所有调用 | 模型快照版本（如 `qwen4-max-20241001`）视为独立模型，token 计量、额度、价格均不互通。 |
| `tool_choice` / `tools` | 声明调用内置工具（如 `code_interpreter`） | 个人版/团队版、Token Plan 支持模型 | 工具执行消耗的 token 计入当前请求总 token，按对应 Credits 抵扣。 |

## 面向开发者，简洁实用

- ✅ **务必校验响应头 `x-bailian-used-tokens`**：这是你本次调用的真实 token 消耗，也是成本核算唯一依据；不要依赖估算或前端统计。  
- ✅ **Token Plan 用户请严格同步 NTP 时间**：签名有效期仅 5 分钟，时间偏差 > ±300 秒将被拒绝；推荐使用 `ntpd` 或 `chrony`。  
- ✅ **多模态输入需主动启用能力**：若调用 `qwen3-vl-8b-instruct` 并传入图片，必须在配置中设置 `enable_vision: true` 且 `skills: [vision]`，否则 token 计量失败。  
- ✅ **免费额度 ≠ 无限调用**：仅覆盖实时推理，Batch、训练、部署、RAG Embedding 等均不享受；额度用尽后默认转为按量计费（除非开启“用完即停”）。  
- ✅ **跨地域调用必失败**：Token Plan ID、API Key、吞吐预留均绑定地域（如华北2），切勿混用 endpoint（如用北京 Key 调美国 endpoint）。  
- ✅ **调试建议**：在控制台「模型调试」页发起测试请求，实时查看分项 token 拆解（prompt tokens、completion tokens、tool call tokens），快速定位高消耗环节。

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [test 1](../guides/test-1.md)



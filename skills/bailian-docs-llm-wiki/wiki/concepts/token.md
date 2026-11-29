# Token 计量与管理

Token 计量与管理是百炼平台对 AI 模型调用成本进行精细化核算与控制的核心机制，以 **Token（输入/输出/缓存）为基本计量单位**，结合模型单价、调用场景与凭证类型，实现额度隔离、自动抵扣、实时监控与策略化管控。

## 在百炼平台的不同场景中，这个概念如何使用

Token 计量与管理贯穿百炼全栈服务，但具体实现因使用模式而异：

- **Token Plan（订阅制）**：以 Credits 为统一计费单位（1 Credit ≈ 1 Token，按模型精度和能力浮动），通过 `sk-sp-` 专属 API Key + Token Plan Base URL 调用模型及内置工具（如 `web_search`、`code_interpreter`），Credits 按公式实时抵扣：  
  `单次消耗 = 输入 Token × 模型单价 + 缓存 Token × 缓存单价 + 输出 Token × 模型单价`。  
  多模态能力（图像/视频/语音/决策模型）需调用独立接口，同样计入 Credits，**不可通过标准 `/v1/chat/completions` 接口调用**。

- **Harness 权益（个人版 Standard/Pro 套餐附赠）**：提供 RAG、Memory、Managed Agent 等工具的免费额度或折扣，**完全独立于 Credits 计量体系**，必须使用 `sk-` 百炼通用 API Key + 百炼通用 Base URL（如 `dashscope.aliyuncs.com`）调用 MCP 服务，不消耗任何 Token Plan Credits。

- **免费额度（新人/活动）**：面向华北2（北京）地域指定模型（如 `qwen4-max`）发放，以 **纯 Token 数（如 100 万 Token）为单位**，自动抵扣标准推理 API 调用，不支持 Batch、训练、部署等场景；额度按模型 ID 独立计量，且严格绑定地域。

- **吞吐预留（TPM 预留）**：以 **kTPM（1,000 Tokens/分钟）为单位**，按输入/输出容量分别预留，调用时需显式指定预留 model code，系统按实际吞吐量（非请求 Token 数）结算，适用于高并发、低延迟生产场景。

- **三方直供模型（DeepSeek/Kimi/MiniMax 等）**：在 Token Plan 或通用计费体系下，均按相同 Token 逻辑计量，但部分模型（如 `auto`）不支持 `tool_choice` 等高级参数，且夜间折扣、免费额度等优惠需单独确认是否适用。

> ⚠️ 关键区分：`sk-sp-` Key → Token Plan Credits 计量；`sk-` Key → Harness 免费额度或通用按量计费；二者凭证、Base URL、接口路径、计费单元**完全隔离，混用将导致鉴权失败或计费异常**。

## 关键参数和配置

| 参数 | 说明 | 开发者须知 |
|------|------|------------|
| **API Key 类型** | `sk-sp-xxx`（Token Plan）、`sk-xxx`（百炼通用/Harness） | 必须严格匹配调用场景，Key 错误将返回 `401 Unauthorized` 或 `403 Forbidden` |
| **Base URL** | Token Plan：`https://token-plan.cn-beijing.maas.aliyuncs.com/...`；通用：`https://dashscope.aliyuncs.com/api/v1` | URL 与 Key 强绑定，错配将触发 `404 Not Found` 或计费异常 |
| **`model` 字段** | 必填，指定模型 ID（如 `qwen4-max`、`wan3.0-video`）；`auto` 模型不支持 `tool_choice`/`thinking_budget` | 模型变更（如下线 `qwen4-max-preview`）会自动路由并按目标模型计费，无需改代码，但需关注控制台公告 |
| **多模态参数** | 图像：`parameters.size`；视频：`parameters.duration`/`resolution`；语音：`input.format`/`sample_rate`；决策模型：`questions`/`criteria` | 显式设置可选参数可优化效果与成本（如小分辨率图像更省 Token），未设则走默认值（可能更高价） |
| **夜间折扣时段** | 每日 22:00–08:00（UTC+8），仅限指定模型（如 `qwen3.8-flash`、`deepseek-v4-pro-0813`） | 折扣自动生效，无需额外参数，开发者可通过用量分析页验证实际抵扣金额 |
| **用量监控入口** | 个人版：[用量详情](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal/usage-detail)；团队版：[团队用量分析](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/usage) | 建议每日查看，尤其关注“缓存命中率”与“工具调用占比”，可针对性优化 [prompt](../guides/prompt.md) 或启用缓存策略 |

## 面向开发者，简洁实用

- ✅ **快速起步**：买套餐 → 控制台复制 `sk-sp-xxx` Key → 替换 SDK 中的 `api_key` 和 `base_url` → 发起 `/v1/chat/completions` 请求 → Credits 自动扣减。
- ✅ **避坑要点**：
  - 不要用 `sk-` Key 调 Token Plan 接口，也不要用 `sk-sp-` Key 调 Harness MCP；
  - 多模态能力（图/音/视/决）必须用独立 URL 和专用参数，勿塞进 `messages`；
  - `auto` 模型省心但功能受限，需高级控制请明确指定模型 ID；
  - 所有调用必须在华北2（北京）地域发起，跨地域=无额度+失败。
- ✅ **成本优化建议**：
  - 启用缓存（`cache_level=1`）降低重复请求 Token 消耗；
  - 夜间跑批量任务（如数据处理），享受折扣；
  - 团队版管理员可为成员设置共享用量包上限，防止单点超支；
  - 用量接近阈值时，及时购用量包（个人版）或加购坐席/共享包（团队版），**不会自动转按量计费**。

Token 计量不是黑盒——每一次 `input_tokens`、`output_tokens`、`cache_hit_tokens` 都在控制台用量页清晰可见。善用它，才能让每一次 AI 调用都精准、可控、可预期。

## 关联主题页

- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [test 1](../guides/test-1.md)



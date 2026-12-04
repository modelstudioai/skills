# Token 计划个人版与团队版对比

百炼平台的 Token Plan 提供两种订阅形态：**个人版**面向独立开发者，以账号为单位按月发放 Credits；**团队版**面向组织，以坐席（席位）为最小订阅单位，配套成员管理、权限分级与共享用量池。两者在计费模型、API Key 体系、模型覆盖和运维能力上存在结构性差异，选错方案会直接影响成本结构与接入方式。

本文从技术选型角度对二者做横向对比，帮助开发者在立项阶段确定订阅形态，避免后期迁移带来的 Key 更换、额度重算与管理流程改造成本。

---

## 一、核心差异速览

| 维度 | 个人版 | 团队版 |
|------|--------|--------|
| 订阅单位 | 账号（一个用户一份订阅） | 坐席（每坐席绑定一名成员） |
| 档位数量 | 4 档：Lite / Essential / Standard / Pro | 3 档：标准 / 高级 / 尊享 |
| 价格区间 | 39 – 312 元/月 | 150 – 1,298 元/坐席/月 |
| 月度 Credits | 20,000 – 200,000 | 25,000 – 250,000（每坐席独立计量） |
| 额度共享 | 不支持，单账号独享 | 坐席额度不共享，超额部分走共享用量包 |
| 用量包 | 100 元 / 20,000 Credits，最多同时持有 5 个 | 5,000 元 / 625,000 Credits，可按成员设上限 |
| API Key 格式 | `sk-sp-xxx`（模型）+ `sk-xxx`（Harness） | 分配席位后系统自动生成，随 Base URL 下发 |
| Harness 权益 | Standard / Pro 附赠，独立于 Credits | 未提供该权益体系 |
| 成员管理 | 无 | 所有者 / 管理员 / 成员三级角色 |
| SSO 接入 | 不适用 | SAML 2.0 + 钉钉 |
| 地域限制 | 无特殊说明 | 仅支持华北2（北京） |
| 并发 Agent | 按档位 1–2 / 2–3 / 3–4 / 6–8 | 未按坐席标注并发档位 |
| 降配 | — | 不支持，须到期后重新订阅 |

---

## 二、关键维度详细对比

### 2.1 计费方式与额度结构

| 项目 | 个人版 | 团队版 |
|------|--------|--------|
| 基础计费 | 月订阅费 → 固定 Credits 池 | 坐席月费 × 坐席数 → 各坐席独立 Credits 池 |
| 超额补充 | 用量包（100 元/20,000 Credits），需先有有效套餐 | 共享用量包（5,000 元/625,000 Credits） |
| 单位 Credit 成本（基础档） | Lite ≈ 0.00195 元/Credit | 标准坐席 = 0.006 元/Credit |
| 单位 Credit 成本（顶配档） | Pro ≈ 0.00156 元/Credit | 尊享坐席 ≈ 0.005192 元/Credit |
| 用量包单价 | 0.005 元/Credit | 0.008 元/Credit |
| 额度有效期 | 1 个月，到期作废、不退款 | 1 个月，到期未用自动清零 |
| 新用户优惠 | Lite 19.5 元、Essential 39.5 元（截至 2026-11-30 23:59:59 UTC+8） | 无对应限时价 |
| 额度调整政策 | 2026-11-09 起四档额度上调、Pro 目录价下调；存量订阅当前周期补齐 | 加购/升级按剩余时长折算 |

> **成本提示**：单纯从 Credits 单价看，个人版显著低于团队版。团队版的溢价对应的是成员管理、权限隔离、SSO 与统一账单能力，而非算力本身。若团队只有 1–2 人且无合规诉求，个人版性价比更高。

### 2.2 输入格式与接入协议

| 维度 | 个人版 | 团队版 |
|------|--------|--------|
| 模型调用协议 | OpenAI 兼容 / Anthropic 兼容 / Responses API | 同左 |
| 鉴权头 | `Authorization: Bearer sk-sp-xxx` | `Authorization: Bearer <席位自动生成的 Key>` |
| Base URL | Token Plan 专属端点 | 由管理员随 Key 一并下发给成员 |
| MCP 工具接入 | 支持，使用百炼标准 Key `sk-xxx`，HTTP Streamable | 未提供 Harness/MCP 附赠通道 |
| 内置工具触发 | Responses API 调用时自动触发 | Responses API 调用时自动触发 |
| 参数限制 | `auto` 不支持 `tool_choice`、`thinking.budget_tokens`、`thinking_budget` | 同左 |

两版在**请求体结构上完全一致**，迁移时主要改动集中在 Key 与 Base URL，业务代码中的 `messages`、`tools`、`stream` 等字段无需重写。

### 2.3 输出格式与内置工具

| 内置工具 | 个人版 | 团队版 | 计费 |
|----------|--------|--------|------|
| `web_search` | ✓ | ✓ | Credits 抵扣 |
| `web_search_image` | ✓ | ✓ | Credits 抵扣 |
| `image_search` | ✓ | ✓ | Credits 抵扣 |
| `web_extractor` | ✓ | ✓ | Credits 抵扣 |
| `code_interpreter` | ✓ | ✓ | Credits 抵扣 |

输出侧均为标准 Chat Completions / Responses 结构，多模态模型（视觉理解、图片生成、语音合成、实时语音、语音识别、视频生成）返回各自的模态载荷，两版无差异。

### 2.4 支持模型对比

| 模型族 | 个人版 | 团队版 |
|--------|--------|--------|
| 千问文本/推理 | `auto`、`qwen4-max`、`qwen3.8-max/flash`、`qwen3.7-max/plus`、`qwen3.6-flash` | `auto`、`qwen4-max`、`qwen3.8-max/flash`、`qwen3.7-max/plus` |
| 千问图片 | `qwen-image-3.0-pro` | `qwen-image-2.0`、`qwen-image-2.0-pro`、`qwen-image-3.0-pro` |
| 千问语音 | tts-plus / realtime-plus / asr-flash | 同左 |
| DeepSeek | v4.1-flash(-1017)、v4-pro(-0813)、v4-flash-0731 | 同左 |
| 万相 | `wan2.7-image(-pro)`、`wan3.0-video` | 同左 |
| 智谱 AI | `glm-5.3`、`glm-5.2` | `glm-5.3`、`glm-5.2`、`glm-5.1`、`glm-5` |
| 月之暗面 | 未列出 | `kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5` |
| MiniMax | 未列出 | `MiniMax-M2.5` |
| HappyHorse | i2v / t2v / r2v | 同左 |
| 领域模型 | `decision-model`、`decision-model-preview`（限时免费，即将下线） | `decision-model` |

**选型要点**：
- 需要 **Kimi / MiniMax / GLM 旧版本**做多模型横评的团队，只能走团队版。
- 需要 **`qwen3.6-flash`** 或 **`decision-model-preview`** 的场景，目前仅个人版覆盖。
- 两版均已下线 `qwen4-max-preview`，原 ID 仍可调用但自动路由至 `qwen4-max` 并按标准价计费，**建议立即更新配置中的模型 ID**，避免误判成本。

### 2.5 折扣策略

| 时段 | 个人版 | 团队版 |
|------|--------|--------|
| 22:00 – 次日 08:00 | `qwen3.8-max` / `qwen3.8-flash` **4 折** | 未列出千问夜间折扣 |
| 22:00 – 次日 08:00 | DeepSeek 四款 **5 折** | DeepSeek 四款 **5 折** |
| Harness 后付费 | 免费额度用尽后 **88 折** | 不适用 |

对于可调度到夜间执行的批处理任务（离线评测、数据清洗、批量摘要），个人版的千问 4 折是团队版目前不具备的成本优势。

### 2.6 API 端点与 Key 体系

这是两版最容易踩坑的差异点。

**个人版双 Key 体系：**

| 用途 | Key 格式 | 抵扣来源 |
|------|----------|----------|
| 模型调用 | `sk-sp-xxx` | 套餐 Credits / 用量包 |
| Harness MCP 工具 | `sk-xxx` | Harness 免费额度 → 88 折后付费 |

> ⚠️ 两者**不可混用**。用 `sk-sp-xxx` 调 MCP 服务、或用 `sk-xxx` 期望抵扣 Credits，都会导致鉴权失败或计费落到非预期账户。建议在配置中心用两个独立环境变量区分，例如 `TOKEN_PLAN_KEY` 与 `DASHSCOPE_API_KEY`。

**团队版单 Key 体系：**

分配席位后系统自动生成 API Key，管理员将 Key 与 Base URL 一并下发。成员无法查看团队订阅、坐席额度与共享用量包余量，需联系管理员确认——这意味着**客户端无法自查余额**，配额告警必须由管理侧建设。

**Harness MCP 接入示例（仅个人版）：**

MCP 地址 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`，类型 HTTP Streamable。

```bash
# Claude Code
claude mcp add EnhancedSearch \
  https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  -t http -H "Authorization: Bearer YOUR_API_KEY"
```

```toml
# Codex: ~/.codex/config.toml
[mcp_servers.EnhancedSearch]
url = "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp"
bearer_token_env_var = "DASHSCOPE_API_KEY"
```

```json
// Qwen Code: ~/.qwen/settings.json → mcpServers
"EnhancedSearch": {
  "httpUrl": "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp",
  "headers": { "Authorization": "Bearer YOUR_API_KEY" }
}
```

### 2.7 Harness 权益（个人版独有）

Standard / Pro 套餐附赠，**独立于 Credits 计量**，不占用套餐额度。

| 工具 | Standard | Pro |
|------|----------|-----|
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成 / 知识库 RAG / Memory / Managed Agent / Harness Agent | 无免费额度，享 88 折 | 无免费额度，享 88 折 |

**抵扣顺序**：服务自身免费额度 → Token Plan 附赠权益额度 → 88 折按量计费。

**升级额度计算公式**（向上取整）：

```
剩余权益额度 = (原档位总次数 − 已用次数)
             + (新档位总次数 − 原档位总次数) × 剩余天数 ÷ 30
```

示例：Standard 100 次已用 20 次，升 Pro 500 次，剩余 10 天 → `(100−20) + (500−100)×10÷30 ≈ 214 次`。

> 对于重度使用 AgentStudio / MCP 工具链的独立开发者，Standard 档的 Harness 权益往往比 Credits 本身更有价值——这部分成本在团队版中需要全额自付。

### 2.8 管理与运维能力

| 能力 | 个人版 | 团队版 |
|------

## 被对比主题页

- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)



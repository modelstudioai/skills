# token plan personal

Token Plan 个人版是百炼平台面向个人开发者的订阅制模型调用方案，提供四档套餐（Lite / Essential / Standard / Pro），以 Credits 为统一计量单位覆盖文本、视觉、语音、图片及视频生成等多模态能力。Standard 与 Pro 套餐额外附赠 Harness 权益，涵盖 AgentStudio 工具的每月免费额度与后付费折扣，独立于 Credits 体系核算。本文汇总套餐定价、支持模型、接入方式及关键限制，供开发者快速评估与集成。

---

## 套餐档位与定价

| 档位 | 月价 | 新用户限时价 | 每月 Credits | 并发 Agent |
|------|------|-------------|-------------|-----------|
| Lite | 39 元 | 19.5 元 | 20,000 | 1–2 |
| Essential | 79 元 | 39.5 元 | 45,000 | 2–3 |
| Standard | 139 元 | — | 80,000 | 3–4 |
| Pro | 312 元 | — | 200,000 | 6–8 |

- **新用户限时价**有效期至 2027-01-01 00:00:00（UTC+8），同一用户下全部账号均未购买过个人版时可享受。
- **用量包**：100 元/个/月，含 20,000 Credits，最多同时持有 5 个；有效期 1 个月，到期未用自动作废，不支持退款。需先有有效套餐才能购买。
- **额度调整**：2026-11-09 起四档额度上调，Pro 目录价下调；存量订阅当前周期按新额度补齐，Pro 新价格下一周期生效。

详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

> **注意**：Essential 套餐在定价表中列有"赠送 Harness 权益"，但 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) 文档明确指出"Lite 与 Essential 套餐不包含 Harness 权益"。两处描述存在矛盾，请以控制台实际展示为准。

---

## 支持的模型

### 千问系列

| Model ID | 能力 |
|----------|------|
| `auto` | 智能路由，按请求内容自动匹配底层模型 |
| `qwen4-max` | 推理、视觉理解、文本生成 |
| `qwen3.8-max` / `qwen3.8-flash` | 推理、视觉理解、文本生成 |
| `qwen3.7-max` | 推理、文本生成 |
| `qwen3.7-plus` | 推理、视觉理解、文本生成 |
| `qwen3.6-flash` | 推理、视觉理解、文本生成 |
| `qwen-image-3.0-pro` | 图片生成 |
| `qwen-audio-3.0-tts-plus` | 语音合成 |
| `qwen-audio-3.0-realtime-plus` | 实时语音对话 |
| `qwen-audio-3.0-asr-flash` | 语音识别 |

### DeepSeek

| Model ID | 能力 |
|----------|------|
| `deepseek-v4.1-flash` / `deepseek-v4.1-flash-1017` | 推理、视觉理解、文本生成 |
| `deepseek-v4-pro` / `deepseek-v4-pro-0813` | 推理、文本生成 |
| `deepseek-v4-flash-0731` | 推理、文本生成 |

### 其他模型

- **智谱 AI**：`glm-5.4`（推理+视觉）、`glm-5.3` / `glm-5.2`（推理+文本）
- **万相**：`wan2.7-image` / `wan2.7-image-pro`（图片生成）、`wan3.0-video`（视频生成）
- **HappyHorse**：`happyhorse-1.1-i2v` / `t2v` / `r2v`（视频生成）
- **HappyWan**：`happywan`（视频生成）
- **领域模型**：`decision-model`（消耗 Credits）、`decision-model-preview`（限时免费，即将下线）

> **注意**：`qwen4-max-preview` 已下线，原 ID 仍可调用但自动路由至 `qwen4-max`，预览期限时折扣不再适用，建议更新配置中的模型 ID。

### 限时夜间折扣

每晚 22:00–次日 08:00：
- `qwen3.8-max`、`qwen3.8-flash` → **4 折**
- `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` → **5 折**

### 模型内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣：

| 工具名称 | 能力 |
|----------|------|
| `web_search` | 联网搜索 |
| `web_search_image` | 文搜图 |
| `image_search` | 图搜图 |
| `web_extractor` | 网页抓取 |
| `code_interpreter` | 代码解释器 |

---

## Harness 权益（Standard / Pro）

Harness 权益独立于 Credits 体系，使用**百炼 API Key**（`sk-xxx`）调用 MCP 服务，不占用套餐 Credits 或用量包。

### 每月免费额度

| 工具 | Standard | Pro |
|------|----------|-----|
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成 / 知识库 RAG / Memory / Managed Agent / Harness Agent | — | — |

"—"表示无免费额度，仍享 **88 折**后付费。免费额度按月发放，未用完不结转。

### 抵扣顺序

1. 对应服务自身的免费额度（试用/新用户额度）
2. Token Plan 附赠的 Harness 权益额度
3. 超出部分按原目录价 88 折后付费

### 升级后额度计算

```
剩余权益额度 = (原档位总次数 − 已用次数) + (新档位总次数 − 原档位总次数) × 剩余天数 ÷ 30
```

向上取整。示例：Standard→Pro，联网搜索已用 20 次，剩余 10 天 → (100−20)+(500−100)×10÷30 ≈ 214 次。

---

## 使用方式

### API Key 区分

| 用途 | Key 格式 | 说明 |
|------|---------|------|
| 模型调用（Credits 抵扣） | `sk-sp-xxx` | Token Plan 专属 Key |
| Harness 工具（MCP 服务） | `sk-xxx` | 百炼标准 API Key |

两者不可混用。系统自动识别账号下的 Token Plan 订阅并应用 Harness 权益。

### Harness 工具接入

各工具支持 MCP、CLI、API、SDK 等接入方式。以联网搜索增强版为例：

**Claude Code：**
```bash
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp -t http -H "Authorization: Bearer YOUR_API_KEY"
```

**Qwen Code**（`~/.qwen/settings.json`）：
```json
"EnhancedSearch": {
  "httpUrl": "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp",
  "headers": { "Authorization": "Bearer YOUR_API_KEY" }
}
```

**Codex**（`~/.codex/config.toml`）：
```toml
[mcp_servers.EnhancedSearch]
url = "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp"
bearer_token_env_var = "DASHSCOPE_API_KEY"
```

也可通过 AI Native 一键接入：在控制台 **我的订阅 > Harness 权益** 页签点击"一键接入"，复制配置指令发给本地 Agent（支持 Qoder、QwenWork、Claude Code、Codex）。

完整接入流程参见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

---

## 订阅管理

- **升级**：支持低档→高档，不重置订阅周期，已用 Credits 不清零；按剩余时间补缴差价，新增额度按天折算。
- **续费**：支持包月/包季/包年，可手动或自动续费；续费不增加当前周期额度。
- **退订**：个人版暂不支持退订。
- **降配**：不支持，需到期后重新购买低档位。
- **到期处理**：API Key 变为不可用；重新购买后原 Key 恢复，无需重新配置。

---

## 限制与注意事项

1. **地域限制**：仅支持**华北2（北京）**地域。
2. **`auto` 模型参数限制**：不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）。
3. **用量包不可抵扣 Harness**：用量包仅补充模型 Credits，Harness 超出部分走按量账单。
4. **额度不结转**：套餐月额度和 Harness 免费额度均按订阅周期发放，未用完不累积。
5. **活动变更**：阿里云百炼有权调整限时折扣等活动内容和有效期，以页面最新内容为准。

更多套餐总览信息参见 [个人版](../../raw/token-plan-user-guide/token-plan-personal.md)。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)



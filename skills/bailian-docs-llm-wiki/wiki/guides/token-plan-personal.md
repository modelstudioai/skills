# token plan personal

Token Plan 个人版是百炼平台面向个人开发者的订阅制模型调用方案，以 Credits 为统一计量单位，覆盖千问、DeepSeek、智谱等主流模型的推理与多模态能力。Standard 及以上套餐额外附赠 Harness 权益，提供联网搜索、图像生成等 AgentStudio 工具的独立免费额度与后付费折扣。本文汇总套餐档位、支持模型、接入方式及关键限制，供开发者快速评估与集成。

## 套餐档位与定价

个人版提供四档套餐，按月订阅，仅支持**华北2（北京）**地域。详细规则见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

| 档位 | 月价 | 每月 Credits | 并发 Agent | Harness 权益 |
|------|------|-------------|-----------|-------------|
| Lite | 39 元（新用户限时 19.5 元） | 20,000 | 1-2 | ✗ |
| Essential | 79 元（新用户限时 39.5 元） | 45,000 | 2-3 | ✗ |
| Standard | 139 元 | 80,000 | 3-4 | ✓ |
| Pro | 312 元 | 200,000 | 6-8 | ✓ |

- **新用户限时价**有效期至 2027-01-01，同一用户下全部账号均未购买过个人版时可享受。
- **用量包**：100 元/个/月，含 20,000 Credits，最多同时持有 5 个，有效期 1 个月，到期未用作废，不支持退款。需先有有效套餐才能购买。
- 支持包月、包季、包年；支持手动续费和自动续费。

> **注意**：2026-11-09 起四档套餐额度上调，Pro 目录价下调。存量订阅在当前周期内按新额度补齐，Pro 新价格于下一周期生效。具体以控制台和官方通知为准。

## 支持的模型

通过 Token Plan 专属 API Key（`sk-sp-xxx`）调用，按 Credits 抵扣。完整模型列表见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 的"支持的模型"章节。

### 主要模型一览

| 厂商 | 代表模型 ID | 能力 |
|------|------------|------|
| 千问 | `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash` | 推理、视觉理解、文本生成 |
| 千问 | `qwen-image-3.0-pro`、`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-asr-flash` | 图片生成、语音合成、语音识别 |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4-pro` | 推理、视觉理解、文本生成 |
| 智谱 AI | `glm-5.4`、`glm-5.3` | 推理、视觉理解、文本生成 |
| 万相 | `wan2.7-image-pro`、`wan3.0-video` | 图片/视频生成 |
| HappyHorse / HappyWan | `happyhorse-1.1-i2v`、`happywan` | 视频生成 |
| 领域模型 | `decision-model`、`decision-model-preview` | 决策（preview 限时免费） |

### 关键参数限制

- `auto` 模型**不支持** `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。
- 限时夜间折扣（22:00–08:00）：`qwen3.8-max`/`qwen3.8-flash` 享 4 折；部分 DeepSeek 模型享 5 折。

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 仍可调用但自动路由至 `qwen4-max`，预览期限时折扣不再适用，费用可能高于预览期。建议将配置中的模型 ID 更新为 `qwen4-max`。

### 模型内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣，无需单独接入：

| 工具名称 | 能力 |
|---------|------|
| `web_search` | 联网搜索 |
| `web_search_image` | 文搜图 |
| `image_search` | 图搜图 |
| `web_extractor` | 网页抓取 |
| `code_interpreter` | 代码解释器 |

## Harness 权益

Standard 与 Pro 套餐附赠，独立于 Credits 计量，使用百炼标准 API Key（`sk-xxx`）调用 MCP 服务。详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

### 核心规则

- 每月免费额度按订阅周期发放，未用完不结转。
- 免费额度用尽后，超出部分按原目录价 **88 折**后付费。
- **不占用**套餐 Credits 或用量包。
- Lite / Essential 不包含此权益；团队版不支持。

### 各工具每月免费额度

| 工具 | Standard | Pro |
|------|----------|-----|
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成 / RAG / Memory / Managed Agent / Harness Agent | — | — |

"—"表示无免费额度，仍享 88 折。

### 抵扣顺序

先扣服务自身免费额度 → 再扣 Token Plan 附赠权益额度 → 超出按折扣价按量计费。

## 使用方式

### 模型调用

使用 Token Plan 专属 API Key（格式 `sk-sp-xxx`），通过百炼 API 调用模型，消耗计入 Credits。在控制台 [我的订阅](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan) 查看总额度、已用量及消耗明细。

### Harness 工具接入

使用百炼标准 API Key（格式 `sk-xxx`），通过 MCP 协议接入。两种 API Key **不可混用**。

**快速接入示例（Claude Code + 联网搜索增强版）：**

```bash
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  -t http -H "Authorization: Bearer YOUR_API_KEY"
```

进入 Claude Code 后执行 `/mcp` 确认状态为 connected。

其他客户端（Codex、Qwen Code、OpenCode）的配置方式见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) 的手动接入章节。也可在控制台 Harness 权益页签点击"一键接入"获取完整配置指令。

### 升级与续费

- **升级**：低档位可升至高档位，不重置订阅周期，已用 Credits 不清零，按剩余时间补缴差价并折算新增额度。
- **续费**：不增加当前周期额度，支持切换续费周期。
- Harness 权益升级后剩余额度公式：`(原总次数 − 已用) + (新总次数 − 原总次数) × 剩余天数 ÷ 30`，向上取整。

## 限制与注意事项

1. **地域限制**：仅支持华北2（北京）。
2. **不支持退订**：个人版暂不支持自助退订，Harness 权益随订阅失效终止。
3. **不支持降配**：如需更低档位，须等到期后重新购买。
4. **API Key 生命周期**：订阅到期后 Key 不可用；重新购买后原 Key 自动恢复，无需重新配置。
5. **用量包不可抵扣 Harness**：用量包仅补充模型 Credits，Harness 超出部分走按量账单。
6. **额度不结转**：套餐月额度和 Harness 免费额度均按订阅周期刷新，未用完自动作废。

> **注意**：[个人版](../../raw/token-plan-user-guide/token-plan-personal.md) 入口页提到 Grok Build 原名 Cursor，两者指同一工具。文档中涉及的模型列表、折扣活动和定价可能随运营调整变更，请以控制台实际展示和阿里云官方通知为准。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)



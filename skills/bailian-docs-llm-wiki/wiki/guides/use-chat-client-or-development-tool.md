# use chat client or development tool

百炼平台支持将 Token Plan、Coding Plan 和按量付费三种计费方案接入主流 AI 编程工具与智能体客户端。开发者只需配置对应方案的 API Key 和 Base URL，即可在 Claude Code、Codex、Qwen Code、Grok Build（原 Cursor）、Cherry Studio 等二十余款工具中调用百炼模型。本文汇总各工具的接入方式、关键参数和使用限制。

## 支持的计费方案与 Base URL

三种计费方案的 API Key 和 Base URL **相互隔离，必须配套使用**。混用会导致 401/403 鉴权错误或意外走按量计费通道扣费。详见[接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)。

| 计费方案 | API Key 前缀 | OpenAI 兼容 Base URL | Anthropic 兼容 Base URL |
|---|---|---|---|
| Token Plan | `sk-sp-` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | 专属 Key | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 按量付费 | `sk-` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

> **注意**：按量付费的 Base URL 中 `{WorkspaceId}` 需替换为实际的业务空间 ID，且 API Key 必须与 Base URL 同地域（华北2 北京）。Token Plan 的 API Key 仅在生成时完整显示一次，请妥善保存。

## 支持的工具一览

### 专用集成工具（内置 Provider）

以下工具已内置百炼供应商选项，选择后填入 API Key 即可完成配置：

| 工具 | 客户端形态 | 接入文档 |
|---|---|---|
| Qoder | 桌面端 / IDE / CLI | [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) |
| 千问（千问Go） | APP / 桌面端 | [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) |
| Qwen Code | CLI / 桌面版 / IDE 插件 | [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) |
| OpenClaw | CLI（插件式） | [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) |
| Hermes Agent | CLI / 桌面版 | [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) |
| OpenCode | TUI | [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) |
| DeepSeek Harness | Web UI | [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) |
| Kilo CLI | TUI | [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) |
| QwenPaw | CLI / Console | [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) |

### 通用自定义模型工具

以下工具通过手动填写 Base URL + API Key + 模型 ID 接入，参考[通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)：

| 工具 | 协议支持 | 接入文档 |
|---|---|---|
| Claude Code | Anthropic | [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) |
| Codex | OpenAI (Responses / Chat) | [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) |
| Grok Build（原 Cursor） | OpenAI | [Grok Build](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) |
| Trae | OpenAI | [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) |
| Cherry Studio | OpenAI | [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) |
| Chatbox | OpenAI | [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) |
| Cline | OpenAI | [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) |
| WorkBuddy | OpenAI | [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) |
| VS Code | OpenAI (Chat Completions) | [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) |
| ZCode | OpenAI / Anthropic | [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) |

## 可用模型

Token Plan 支持的主要文本生成模型（以千问Go为例）：

| 模型 | 定位 |
|---|---|
| `qwen4-max` | 旗舰模型，复杂推理与编程，上下文 1M Token |
| `qwen3.8-max` | 复杂推理与编程 |
| `qwen3.8-flash` | 快速、低成本 |
| `qwen3.7-max` | 复杂推理 |
| `qwen3.7-plus` | 性能与成本均衡 |
| `qwen3.6-flash` | 快速、低成本 |
| `auto` | 自动路由（部分工具支持） |

> **注意**：不同计费方案支持的模型列表不同。Token Plan 个人版与团队版的可用模型也可能存在差异，请以控制台套餐页面为准。Coding Plan 主要支持 `qwen3.7-plus` 等模型。工具内置的模型目录可能多于当前套餐实际支持范围。

## 关键配置参数

### Claude Code 环境变量示例（Token Plan）

```bash
export ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"
export ANTHROPIC_BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic"
export ANTHROPIC_MODEL="auto"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="qwen3.6-flash"
export ANTHROPIC_DEFAULT_SONNET_MODEL="qwen3.8-flash"
export ANTHROPIC_DEFAULT_OPUS_MODEL="qwen4-max"
export CLAUDE_CODE_MAX_CONTEXT_TOKENS="983616"
```

长输出被截断时可设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。`qwen4-max` 非思考模式最大输出 131,072 Token，思考与最终回答合计最大 262,144 Token。

### Codex config.toml 示例（Token Plan）

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

> **注意**：Coding Plan 使用 Chat Completions API（`wire_api = "chat"`），需安装 Codex **0.93.0 或更早版本**。高版本 Codex 默认使用 Responses API，与 Coding Plan 不兼容。

### 通用工具配置三要素

对于支持手动填写的工具（如 Cherry Studio、Chatbox、Cline、Trae 等），核心配置项为：

1. **Base URL**：按计费方案和协议选择上表中的地址，结尾无需追加 `/chat/completions`
2. **API Key**：对应方案的专属密钥
3. **模型 ID**：须与百炼模型名完全一致（区分大小写），如 `qwen3.8-max`

## 使用限制与注意事项

### 工具类型限制

Token Plan（个人版和团队版）及 Coding Plan **仅限在 AI 编程工具和 OpenClaw 类型 Agent 中使用**。以下场景不支持：

- 工作流/自动化平台（Dify、n8n、Coze 等）
- API 测试工具（Postman、Insomnia 等）
- 自定义应用程序后端直接调用 API

违规使用可能导致订阅暂停或 API Key 被封禁。

### 千问Go 特殊限制

千问Go **仅支持 Token Plan**，不支持按量计费或 Coding Plan。手机 APP 需升级到 **7.1.2 及以上版本**。

### WorkBuddy 协议限制

WorkBuddy 自定义模型仅支持 OpenAI 兼容的 Chat Completions 协议，**不支持 Responses API 与 Anthropic 协议**。

### 常见错误排查

| 错误现象 | 可能原因 |
|---|---|
| 401 Unauthorized | API Key 与计费方案不匹配；按量付费 Key 与 Base URL 不同地域；Key 复制不完整 |
| 403 Forbidden | 订阅过期或权限不足 |
| 模型不存在 | 模型 ID 拼写错误或不在当前套餐支持列表中 |
| 404 端点不存在 | Base URL 误加了 `/chat/completions` 后缀 |
| 意外按量扣费 | Token Plan Key 搭配了按量付费的 Base URL |

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)



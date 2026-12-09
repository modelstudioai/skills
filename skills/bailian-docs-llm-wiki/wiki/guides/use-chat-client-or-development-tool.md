# use chat client or development tool

百炼支持将 Token Plan、Coding Plan 和按量付费三种计费方案接入主流 AI 编程工具与智能体客户端，通过 OpenAI 兼容或 Anthropic 兼容协议调用 Qwen 系列模型。本文汇总各工具的接入方式、通用配置参数和使用限制，帮助开发者快速完成对接。

## 支持的计费方案与 Base URL

三种计费方案的 API Key 和 Base URL **相互隔离，必须配套使用**。混用会导致 401/403 鉴权错误或意外走按量计费通道扣费（详见 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)）。

| 计费方案 | API Key 前缀 | OpenAI 兼容 Base URL | Anthropic 兼容 Base URL |
|---|---|---|---|
| Token Plan | `sk-sp-` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | Coding Plan 专属 | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 按量付费 | `sk-` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

> **注意**：按量付费的 Base URL 中 `{WorkspaceId}` 需替换为实际的 Workspace ID，且 API Key 必须与 Base URL 同地域（华北2 北京）。Token Plan 的 API Key 仅在生成时完整显示一次，请妥善保存。

## 支持的工具一览

### 内置 Provider 支持的工具

以下工具已内置百炼 provider，可通过交互式向导或 GUI 直接选择计费方案并填入 API Key：

| 工具 | 客户端形态 | 接入入口 |
|---|---|---|
| [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) | 桌面端 / IDE / CLI | 设置 → 模型 → 添加模型，供应商选"阿里云百炼 - 中国" |
| [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) | APP / 桌面端 | 千问Go → 添加模型，粘贴 API Key |
| [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) | CLI / 桌面版 / IDE 插件 | CLI 首次运行选 Alibaba ModelStudio；桌面版在设置中添加 |
| [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) | CLI | `/connect` → 选择 Alibaba Token Plan (China) |
| [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) | CLI | `/connect` → 选择对应服务商 |
| [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) | CLI / 桌面版 | `hermes model` → 选择 Qwen > Alibaba Cloud |
| [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) | Web UI | `dsh web` → 设置 → 模型 → 添加模型提供商 |
| [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) | CLI / Console | `qwenpaw models config` 或 Console 设置页 |
| [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) | CLI | 安装 `@openclaw/qwen-provider` 插件后 `openclaw onboard` |

### 手动填写 Base URL 的工具

以下工具需在自定义模型设置中手动填写 Base URL、API Key 和模型 ID：

| 工具 | 协议 | 参考文档 |
|---|---|---|
| [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) | Anthropic | 环境变量配置或 CC Switch |
| [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) | OpenAI (Responses API) | `~/.codex/config.toml` |
| [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) | OpenAI | 设置 → 模型 → 添加模型 → 自定义模型 |
| [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) | OpenAI | Settings → Models → Override OpenAI Base URL |
| [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) | OpenAI | 设置 → 模型 → 添加，类型选 OpenAI |
| [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) | OpenAI | 设置 → 模型提供方 → 添加，API 模式选 OpenAI API 兼容 |
| [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) | OpenAI | Bring my own API key → OpenAI Compatible |
| [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) | OpenAI | 模型选择器 → 配置自定义模型 |
| [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) | OpenAI (Chat Completions) | Chat: Manage Language Models → Custom Endpoint |
| [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) | OpenAI / Anthropic | 模型设置 → 添加供应商 |

更多工具及通用接入方法参见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)。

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

长输出被截断时可设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。qwen4-max 上下文长度 1M Token，非思考模式最大输出 131,072 Token，思考与回答合计最大 262,144 Token。

### Codex 配置文件示例（Token Plan）

文件路径：`~/.codex/config.toml`

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

> **注意**：Coding Plan 使用 Chat Completions API（`wire_api = "chat"`），需安装 Codex 0.93.0 或更早版本（`npm install -g @openai/codex@0.93.0`）。新版 Codex 默认使用 Responses API，与 Coding Plan 不兼容。

### 可用模型（以千问 Go 为例）

| 模型 | 定位 |
|---|---|
| Qwen4-Max | 旗舰模型，复杂推理与编程 |
| Qwen3.8-Max | 复杂推理与编程 |
| Qwen3.8-Flash | 快速、低成本 |
| Qwen3.7-Max | 复杂推理 |
| Qwen3.7-Plus | 性能与成本均衡 |
| Qwen3.6-Flash | 快速、低成本 |

各计费方案支持的模型范围不同，以套餐实际支持列表为准。工具 provider 列表中显示的模型可能多于当前套餐支持范围。

## 使用限制与注意事项

### 工具类型限制

Token Plan（个人版/团队版）和 Coding Plan **仅限在 AI 编程工具和 OpenClaw 类型 Agent 中使用**。以下场景不支持接入：

- 工作流/自动化平台（Dify、n8n、Coze 等）
- API 测试工具（Postman、Insomnia 等）
- 自定义应用程序后端直接调用 API

违规使用可能导致订阅暂停或 API Key 被封禁。

### 千问 Go 的特殊限制

千问 Go 仅支持 Token Plan（个人版和团队版），不支持按量计费或 Coding Plan。手机 APP 需升级到 7.1.2 及以上版本。

### WorkBuddy 协议限制

WorkBuddy 自定义模型仅支持 OpenAI 兼容的 Chat Completions 协议，不支持 Responses API 与 Anthropic 协议。接口地址填写 Base URL 即可，结尾无需包含 `/chat/completions`。

### 常见错误排查

| 错误 | 原因 | 解决方法 |
|---|---|---|
| 401 Unauthorized | API Key 与计费方案不匹配，或订阅过期 | 确认 API Key 类型与 Base URL 配套 |
| 403 Forbidden | 同上，或 RAM 子账号缺少权限 | 检查权限配置 |
| 模型不存在 | 模型 ID 不在当前套餐支持范围内 | 核对套餐支持的模型列表 |
| 404 端点不存在 | Base URL 误加了 `/chat/completions` | 部分工具（如 ZCode）只需填 Base URL |

> **注意**：Grok Build 的原名是 Cursor，文档中 Cursor、Cursor IDE、Cursor AI 均为 Grok Build 的旧称，配置方式相同。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)



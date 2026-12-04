# use chat client or development tool

阿里云百炼支持在多种聊天客户端和 AI 编程工具中使用其模型，涵盖 Token Plan（个人版/团队版）、按量计费和 Coding Plan 三种计费方案。不同工具支持的协议（OpenAI 兼容 / Anthropic 兼容）和配置方式各异，但核心流程一致：获取对应方案的 API Key → 填写 Base URL 和模型 ID → 验证连通性。本文汇总各工具的接入要点、关键参数和使用限制。

## 支持的计费方案与 Base URL

所有工具共享以下三套接入地址，详见[通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)：

| 计费方案 | OpenAI 兼容 Base URL | Anthropic 兼容 Base URL |
|---|---|---|
| **Token Plan** | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| **按量计费** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| **Coding Plan** | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

> **注意**：三种方案的 API Key **互不通用**。Token Plan API Key 不能用于按量计费或 Coding Plan 的 Base URL，反之亦然。按量计费还需将 `{WorkspaceId}` 替换为实际的 Workspace ID，且 API Key 必须与 Base URL 同地域（华北2 北京）。

## 可用模型概览

以 [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) 文档中列出的 Token Plan 模型为例：

| 模型 | 定位 |
|---|---|
| Qwen4-Max | 旗舰模型，复杂推理与编程 |
| Qwen3.8-Max | 复杂推理与编程 |
| Qwen3.8-Flash | 快速、低成本 |
| Qwen3.7-Max | 复杂推理 |
| Qwen3.7-Plus | 性能与成本均衡 |
| Qwen3.6-Flash | 快速、低成本 |

Token Plan 支持 `auto` 模型标识，由平台自动路由到合适的模型。按量计费常用 `qwen3.8-max`、`qwen3.8-flash`；Coding Plan 常用 `qwen3.7-plus`。完整模型列表请参考各方案的官方文档。

## 工具分类与接入方式

### GUI 聊天客户端

这类工具通过图形界面添加自定义模型供应商，填写 Base URL、API Key 和模型 ID 即可。

| 工具 | 协议 | 配置入口 | 参考文档 |
|---|---|---|---|
| **Cherry Studio** | OpenAI 兼容 | 设置 → 模型 → 添加，提供商类型选 OpenAI | [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) |
| **Chatbox** | OpenAI 兼容 | 设置 → 模型提供方 → 添加，API 模式选 OpenAI API 兼容 | [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) |
| **千问（千问Go）** | 内置集成 | 千问Go → 添加模型，粘贴 Token Plan API Key | [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) |
| **WorkBuddy** | OpenAI 兼容 | 模型选择器 → 配置自定义模型，供应商选自定义 | [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) |

> **注意**：千问Go **仅支持 Token Plan**（个人版和团队版），不支持按量计费或 Coding Plan。手机 APP 需升级到 7.1.2 及以上版本。WorkBuddy 的自定义模型仅支持 OpenAI Chat Completions 协议，不支持 Responses API 与 Anthropic 协议。

### IDE 与编辑器插件

| 工具 | 协议 | 配置方式 | 参考文档 |
|---|---|---|---|
| **Grok Build（原 Cursor）** | OpenAI 兼容 | Settings → Models，开启 OpenAI API Key 和 Override Base URL | [Grok Build](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) |
| **Cline** | OpenAI 兼容 | Bring my own API key → OpenAI Compatible | [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) |
| **Trae** | OpenAI 兼容 | 设置 → 模型 → 添加模型 → 自定义模型 | [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) |
| **VS Code** | OpenAI Chat Completions | `Chat: Manage Language Models` → Custom Endpoint | [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) |
| **ZCode** | OpenAI / Anthropic | 模型设置 → 添加供应商，支持双协议 | [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) |
| **Qoder** | 内置集成 | 桌面端/IDE：设置 → 模型 → 添加，选阿里云百炼 - 中国 | [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) |

Grok Build 和 Cline 还支持通过安装百炼 CLI（`npm install -g bailian-cli`）注册 Skill，在对话中直接调用百炼能力。

### CLI 编程工具

| 工具 | 协议 | 快速配置命令 | 配置文件路径 |
|---|---|---|---|
| **Claude Code** | Anthropic | 设置环境变量 `ANTHROPIC_AUTH_TOKEN`、`ANTHROPIC_BASE_URL` 等 | 环境变量或配置文件 |
| **Codex** | OpenAI Responses / Chat | 编辑 `config.toml` | `~/.codex/config.toml` |
| **Qwen Code** | OpenAI 兼容 | `qwen` → 选 Alibaba ModelStudio | `~/.qwen/settings.json` |
| **OpenCode** | Anthropic | `/connect` → 选服务商 | `~/.config/opencode/opencode.json` |
| **Kilo CLI** | Anthropic | `/connect` → 选服务商 | `~/.config/kilo/config.json` |
| **Hermes Agent** | OpenAI / Anthropic | `hermes model` → 选 provider | `~/.hermes/config.yaml` |
| **QwenPaw** | OpenAI 兼容 | `qwenpaw models config` | `~/.qwenpaw.secret/providers/custom/<id>.json` |

#### Claude Code 关键环境变量

以 Token Plan 为例（参见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)）：

```bash
export ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"
export ANTHROPIC_BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic"
export ANTHROPIC_MODEL="auto"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="qwen3.6-flash"
export ANTHROPIC_DEFAULT_SONNET_MODEL="qwen3.8-flash"
export ANTHROPIC_DEFAULT_OPUS_MODEL="qwen4-max"
export CLAUDE_CODE_SUBAGENT_MODEL="auto"
export CLAUDE_CODE_MAX_CONTEXT_TOKENS="983616"
```

长输出被截断时可设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。环境变量仅对当前终端生效，持久化需写入配置文件。也可使用 CC Switch 图形化管理多供应商切换。

#### Codex 配置示例

Token Plan 使用 Responses API（参见 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)）：

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

> **注意**：Coding Plan 使用 Chat Completions API（`wire_api = "chat"`），需安装 Codex **0.93.0 或更早版本**（`npm install -g @openai/codex@0.93.0`）。新版 Codex 默认使用 Responses API，与 Coding Plan 不兼容。

### Agent 类工具

| 工具 | 协议 | 配置方式 |
|---|---|---|
| **OpenClaw** | Anthropic | `openclaw plugins install @openclaw/qwen-provider` → `openclaw onboard --auth-choice qwen-token-plan-cn` |
| **DeepSeek Harness (DSH)** | OpenAI Chat Completions | `dsh web` → Web UI 设置 → 模型 → 添加模型提供商 |

OpenClaw 的配置文件位于 `~/.openclaw/openclaw.json`，DSH 的配置文件位于 `~/.dsh/profiles/web/cordis.patch.yml`。两者均支持通过配置文件手动接入。

## 关键参数说明

| 参数 | 说明 |
|---|---|
| `model` / 模型 ID | 必须与百炼模型名完全一致（区分大小写），如 `qwen3.8-max`。Token Plan 支持 `auto` 自动路由 |
| `base_url` | 填写 Base URL 即可，**不要**追加 `/chat/completions`（VS Code 的 `url` 字段除外，需填完整路径） |
| `api_key` | 按计费方案获取专属 Key，不可混用 |
| `wire_api` | Codex 专用：Token Plan / 按量计费用 `responses`，Coding Plan 用 `chat` |
| `context_window` | 模型上下文长度，如 qwen4-max 为 1M Token |
| `max_output_tokens` | 最大输出 Token 数，因模型和模式而异 |
| `reasoning_effort` / `thinking_budget` | 思考模式相关参数，部分模型仅支持思考模式运行 |

## 使用限制与注意事项

### 工具类型限制

根据[通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)，Token Plan 和 Coding Plan **仅限在 AI 编程工具和 OpenClaw 类型 Agent 中使用**。以下类型**不支持**接入：

- **工作流/自动化平台**：Dify、n8n、Coze 等
- **API 测试工具**：Postman、Insomnia 等
- **自定义应用程序**：直接在脚本或后端代码中调用 API

违规使用可能导致订阅暂停或 API Key 被封禁。按量计费无此限制。

### 常见错误排查

| 错误 | 可能原因 |
|---|---|
| **401 Unauthorized** | API Key 与计费方案不匹配；Key 复制不完整；按量计费 Key 与 Base URL 不同地域；订阅已过期 |
| **模型不存在** | 模型 ID 拼写错误或不属于当前方案支持范围 |
| **404 / 端点不存在** | Base URL 误加了 `/chat/completions` 后缀 |
| **enable_thinking restricted to True** | 该模型仅支持思考模式，需在客户端开启 thinking |
| **RAM 子账号无权限** | 需在业务空间中授予模型调用权限 |

### 其他注意事项

- VS Code 配置 `chatLanguageModels.json` 后需**重启编辑器**才能在模型选择器中看到新模型。组织策略可能限制 BYOK（Bring Your Own Key），需联系管理员确认。
- Hermes Agent 的 provider 列表从 **v2026.8.31** 起包含阿里云百炼，旧版本需通过配置文件手动接入。
- 更多工具（如 Kilo CLI、QwenPaw 等）的详细配置见[更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)索引页。

## 来源文档

- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)



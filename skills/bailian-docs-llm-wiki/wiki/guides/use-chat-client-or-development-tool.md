# use chat client or development tool

本页汇总在第三方聊天客户端与 AI 编程/Agent 工具中接入阿里云百炼模型的通用做法：凭证与 Base URL 的对应关系、各工具的接入入口与配置文件位置、关键模型参数，以及套餐使用范围限制。所有工具本质上都是通过 OpenAI 兼容或 Anthropic 兼容协议调用百炼，差异只在于配置界面与协议支持程度。工具清单见 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)。

## 计费方案与凭证隔离

百炼有三套互相隔离的凭证体系，**API Key 与 Base URL 必须配套**：

| 计费方案 | API Key 特征 | 获取入口 |
| --- | --- | --- |
| Token Plan 个人版 | `sk-sp-` 开头 | 控制台 → 订阅 → Token Plan 个人版 |
| Token Plan 团队版 | `sk-sp-` 开头（需先分配坐席） | 控制台 → 组织成员管理 |
| Coding Plan | Coding Plan 专属 Key | 控制台 → 订阅 → Coding Plan |
| 按量计费 | `sk-` 开头的百炼 API Key | 控制台 → API-KEY 管理 |

Token Plan 专属 Key 仅在生成时完整显示一次，需及时保存。混用凭证会导致 401/403，或使调用落到按量计费通道产生额外扣费。

## Base URL 与协议

| 方案 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 按量计费 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

`{WorkspaceId}` 需替换为真实 Workspace ID，示例均为华北2（北京）；按量计费时 API Key 必须与 Base URL 同地域。完整协议说明见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)。

> **注意**：[接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 的通用配置表将按量计费 Base URL 写为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，且未列出 Anthropic 地址；而各工具子文档（Claude Code、Codex、Cherry Studio 等）统一使用带 `{WorkspaceId}` 的 maas 域名。新接入建议以子文档中的 Workspace 级域名为准。

> **注意**：部分基于 Vercel AI SDK 的工具（OpenCode、Kilo CLI）在配置文件中填写的 Anthropic baseURL 带 `/v1` 后缀（`.../apps/anthropic/v1`），这是 SDK 自身拼接路径的要求，不要照搬到其他工具。

## 支持的模型与关键参数

Token Plan 常见文本生成模型（以套餐支持列表为准）：

| 模型 ID | 定位 |
| --- | --- |
| `auto` | 自动路由，多数工具的默认值 |
| `qwen4-max` | 旗舰，复杂推理与编程 |
| `qwen3.8-max` / `qwen3.8-flash` | 复杂推理编程 / 快速低成本 |
| `qwen3.7-max` / `qwen3.7-plus` | 复杂推理 / 性能成本均衡 |
| `qwen3.6-flash` | 快速低成本 |

Coding Plan 常用 `qwen3.7-plus`；按量计费常用 `qwen3.8-max`、`qwen3.8-flash`。模型 ID 会原样作为请求的 `model` 参数，区分大小写、不带前后缀。

关键参数（以 `qwen4-max` 为例，见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)）：

- 上下文长度 1M Token；非思考模式最大输出 131,072 Token，思考 + 最终回答合计最大 262,144 Token。
- 默认 `reasoning_effort=high`、`thinking_budget=131072`。
- Claude Code 侧：`CLAUDE_CODE_MAX_CONTEXT_TOKENS=983616`；长输出被截断时设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。
- Codex 侧：`wire_api` 决定协议，Token Plan / 按量计费用 `responses`，Coding Plan 用 `chat`。
- 客户端表单中的 `Context Window` / `Thinking Effort`（Qoder CLI）、`maxInputTokens` / `maxOutputTokens` / `toolCalling` / `vision`（VS Code）需按模型规格填写，输入与输出 Token 之和不得超过上下文长度。

> **注意**：各工具配置文件里预置的 `maxTokens` 并不一致——OpenClaw / OpenCode 中 `auto` 为 393216、`qwen4-max` 为 262144、`qwen3.8-max` 为 131072，而 QwenPaw 中 `auto` 的 `max_tokens` 为 65536。这些是客户端侧的保守默认值，实际能力以模型规格为准。

## 接入方式

### 1. 内置 provider（优先选择）

多数工具已内置百炼供应商，只需选 provider + 填 Key：

| 工具 | 入口 | Token Plan provider 名称 |
| --- | --- | --- |
| Qoder | 设置 → 模型 → 添加模型；CLI `/model` → Custom | 阿里云百炼 - 中国 / Alibaba Cloud Model Studio - China |
| Qwen Code | `qwen` 首次启动向导；桌面版 设置 → 模型 | Alibaba ModelStudio → Token Plan |
| OpenCode | `/connect` → `/models` | Alibaba Token Plan (China) |
| Kilo CLI | `kilo` → `/connect` → `/models` | Alibaba Token Plan (China) |
| Hermes Agent | `hermes model` | Qwen → Alibaba Cloud (Token Plan, China) |
| QwenPaw | `qwenpaw models config` 或 Console（`http://127.0.0.1:8088/`） | Aliyun Token Plan（`aliyun-tokenplan`） |
| OpenClaw | `openclaw plugins install @openclaw/qwen-provider` 后 `openclaw onboard --auth-choice qwen-token-plan-cn` | qwen-token-plan |
| DeepSeek Harness | `dsh web`（`http://127.0.0.1:3080`）→ 设置 → 模型 | `qwen-token-plan-individual-cn`（个人版）/ `qwen-token-plan-cn`（团队版） |
| 千问 | 千问Go → 添加模型 | 仅支持 Token Plan |

OpenClaw 按量计费用 `--auth-choice qwen-standard-api-key-cn`，Coding Plan 用 `--auth-choice qwen-api-key-cn`。Hermes 的 provider 列表自 v2026.8.31 起包含百炼，旧版本需走配置文件。

### 2. 自定义模型表单

工具无内置 provider 时，选择「OpenAI 兼容」并填写 Base URL / API Key / 模型 ID：

- **Trae**：设置 → 模型 → 添加模型 → 自定义模型（按量计费与 Coding Plan 可直接选「阿里云」）。
- **Grok Build（原 Cursor）**：Settings → Models，开启 OpenAI API Key 与 Override OpenAI Base URL；部分模型需设置别名。
- **Cherry Studio / Chatbox**：添加提供商，类型选 OpenAI / OpenAI API 兼容，API 路径留空。
- **Cline**：Bring my own API key → OpenAI Compatible。
- **WorkBuddy**：模型选择器 → 配置自定义模型 → 供应商「自定义」。
- **ZCode**：添加供应商，支持 Anthropic 与 OpenAI 两种协议。
- **VS Code**：`Chat: Manage Language Models` → Add Models → Custom Endpoint → Chat Completions。

> **注意**：Base URL 是否追加 `/chat/completions` 因工具而异。WorkBuddy、Chatbox、ZCode 只填 Base URL（ZCode 误加该路径会返回 404）；VS Code 的 `models[].url` 必须是含 `/chat/completions` 的完整地址。

### 3. 配置文件

| 工具 | 路径（macOS / Linux） |
| --- | --- |
| Qwen Code | `~/.qwen/settings.json` |
| Codex | `~/.codex/config.toml`（模型元数据：`~/.codex/model-catalog.local.json`） |
| OpenClaw | `~/.openclaw/openclaw.json` |
| Hermes Agent | `~/.hermes/config.yaml`（Windows：`%LOCALAPPDATA%\hermes\config.yaml`） |
| OpenCode | `~/.config/opencode/opencode.json` |
| Kilo CLI | `~/.config/kilo/config.json` |
| DeepSeek Harness | `~/.dsh/profiles/web/cordis.patch.yml`（Key 走 `BAILIAN_API_KEY` 环境变量） |
| QwenPaw | `~/.qwenpaw.secret/providers/custom/<provider-id>.json` |
| VS Code | `chatLanguageModels.json`（`vendor: customendpoint`、`apiType: chat-completions`） |

Windows 路径一般为 `C:\Users\<用户名>\...`。修改 OpenClaw / DSH 配置时只增量更新 `models`、`agents`、`gateway` 等对应字段，不要全量覆盖已有配置。VS Code 向导会为 `apiKey` 生成安全输入引用，不要写明文 Key。

Codex 最小配置示例（Token Plan，详见 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)）：

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

不配置 `model-catalog.local.json` 时仍可调用，但启动会提示 `Model metadata ... not found`，且无法用 `codex -m` 或 `/model` 切换模型。

### 4. 环境变量（Claude Code）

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

环境变量仅对当前终端生效，需持久化时改用配置文件；也可用 CC Switch 管理多套供应商配置。

### 5. 验证

| 工具 | 验证命令 |
| --- | --- |
| Claude Code | `claude -p "你好"` |
| Qwen Code | `qwen -p "你好"` |
| Codex | `codex exec "你好"` |
| OpenCode / Kilo CLI | `opencode run "你好"` / `kilo run "你好"` |
| Hermes Agent | `hermes chat -q "你好"` |
| QwenPaw | `qwenpaw task -i "你好"`（返回 `status: success`） |
| OpenClaw | `openclaw models list --provider qwen-token-plan`；`openclaw agent --model qwen-token-plan/qwen3.8-max --message "只回复 ok"` |

GUI 工具在模型选择器中选中新增模型后发送一条消息即可。

## 限制与注意事项

- **使用范围**：Token Plan（个人版/团队版）与 Coding Plan 仅限 AI 编程工具和 OpenClaw 类 Agent。工作流/自动化平台（Dify、n8n、Coze）、API 测试工具（Postman、Insomnia）、自建应用后端或脚本直调**均不支持**，违规使用可能导致订阅暂停或 API Key 封禁。
- **协议支持**：WorkBuddy 自定义模型仅支持 OpenAI 兼容 Chat Completions，不支持 Responses API 与 Anthropic 协议；千问Go 仅支持 Token Plan，且 APP 需 ≥ 7.1.2。
- **版本约束**：Coding Plan 走 Chat Completions，Codex 需安装 0.93.0 或更早版本（`npm install -g @openai/codex@0.93.0`）。
- **模型可见范围**：客户端 provider 内置目录中的模型可能多于套餐实际支持范围，以套餐支持列表为准。
- **节省计划/资源包**：仅作用于按量计费，接入方式不变，购买后自动按抵扣顺序生效。
- **命名变更**：Cursor / Cursor IDE / Cursor AI 均为 Grok Build 旧称；DSH 即 DeepSeek Harness。搜索旧文档时注意对应关系。
- **百炼 CLI Skill**：Grok Build 与 Cline 可通过 `npm install -g bailian-cli`（Node.js 18+）注册 Skill（分别位于 `~/.cursor/skills/bailian-cli/`、`~/.cline/skills/bailian-cli/`），以对话方式调用百炼能力，此处使用百炼通用 API Key。

## 常见错误排查

| 现象 | 排查方向 |
| --- | --- |
| 401 / 403 / 鉴权失败 | Key 与方案不匹配；Key 复制不完整或含空格；按量计费 Key 与 Base URL 不同地域；订阅过期 |
| 模型不存在 | 模型 ID 与方案不匹配，或大小写/前后缀错误 |
| 404 / 端点不存在 | Base URL 误加 `/chat/completions`（ZCode 等），或缺少该路径（VS Code） |
| 模型不出现在选择器 | VS Code 保存 `chatLanguageModels.json` 后重启；ZCode 需开启启用开关并保存 |
| 输出被截断 | 提高客户端最大输出 Token（如 `CLAUDE_CODE_MAX_OUTPUT_TOKENS`） |
| RAM 子账号无权限 | 为子账号授予对应业务空间的模型调用权限 |
| VS Code 无法 BYOK | 联系 Copilot Business/Enterprise 管理员确认 BYOK 策略 |

更多错误信息参考 Token Plan 常见问题、Coding Plan 常见问题与百炼错误码文档；[接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) 与 [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) 的常见问题章节给出了较完整的排查清单。

## 来源文档

- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)



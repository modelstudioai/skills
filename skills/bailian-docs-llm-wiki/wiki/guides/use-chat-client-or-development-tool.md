# use chat client or development tool

本页汇总在第三方 AI 编程工具、Agent 与聊天客户端中接入阿里云百炼模型的配置方法，覆盖 Token Plan（个人版/团队版）、Coding Plan 与按量计费三种计费方案。核心是「协议 + Base URL + API Key + 模型 ID」四要素必须属于同一方案，其余差异主要来自各工具的配置文件格式与协议支持范围。

## 支持的工具

| 类别 | 工具 |
| --- | --- |
| 编程 CLI / Agent | Claude Code、Codex、Qwen Code、OpenCode、Kilo CLI、Hermes Agent、DeepSeek Harness、QwenPaw、OpenClaw |
| IDE / 桌面端 | Qoder（桌面端 / IDE / CLI）、Trae、Grok Build（原 Cursor）、Cline、VS Code、ZCode |
| 聊天客户端 | 千问（千问Go）、Cherry Studio、Chatbox、WorkBuddy |

完整入口见 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 与 [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)。

## 通用配置：协议与 Base URL

工具支持手动填写 Base URL 时，按协议选择（详见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)）：

| 计费方案 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 按量计费 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

- Token Plan 专属 API Key 以 `sk-sp-` 开头，**仅在生成时完整显示一次**；按量计费百炼 API Key 以 `sk-` 开头。
- 按量计费需将 `{WorkspaceId}` 替换为真实 Workspace ID，且 API Key 与 Base URL 必须同地域（示例均为华北2 北京）。
- Base URL 结尾不要追加 `/chat/completions`（VS Code 的 `models[].url` 例外，需填完整 URL）。

> **注意**：[接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 的通用配置表将按量计费 Base URL 写为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，而各工具子文档（Codex、Claude Code、Cherry Studio、WorkBuddy 等）统一使用带 Workspace ID 的 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/...`。两者为不同域名形态，建议以所使用工具子文档中的地址为准，并确认地域与 API Key 一致。

> **注意**：Anthropic 协议 Base URL 在通用文档中为 `/apps/anthropic`，但 [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) 与 [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) 的配置文件示例使用 `/apps/anthropic/v1`（这类工具基于 `@ai-sdk/anthropic`，SDK 只补 `/messages`）。填写时按工具示例，不要自行增删 `/v1`。

## 关键参数

### 模型 ID

- Token Plan：填写个人版/团队版套餐支持的文本生成模型；多数工具支持 `auto` 自动路由。
- 按量计费：如 `qwen3.8-max`、`qwen3.8-flash`。
- Coding Plan：如 `qwen3.7-plus`。
- 模型名作为请求的 `model` 参数发送，需与百炼模型名完全一致（区分大小写、无多余前后缀）。

常见规格（取自 OpenCode 配置示例）：

| 模型 | 上下文 | 最大输出 | 输入模态 |
| --- | --- | --- | --- |
| `auto` | 1,000,000 | 393,216 | text |
| `qwen4-max` | 1,000,000 | 262,144 | text、image |
| `qwen3.8-max` | 1,000,000 | 131,072 | text、image |

### Claude Code 环境变量

参见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)：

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

- 长输出被截断时设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。
- `qwen4-max` 默认 `reasoning_effort=high`、`thinking_budget=131072`；非思考模式最大输出 131,072 Token，思考 + 最终回答合计最大 262,144 Token。
- 环境变量仅对当前终端生效，需持久化时改用配置文件或 CC Switch。

### Codex 配置

参见 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)，配置文件 `~/.codex/config.toml`（Windows：`C:\Users\<用户名>\.codex\config.toml`）：

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

- Token Plan / 按量计费使用 `wire_api = "responses"`；Coding Plan 使用 `wire_api = "chat"`，且需安装 `@openai/codex@0.93.0` 或更早版本。
- 可选配置 `~/.codex/model-catalog.local.json` 定义模型元数据（`default_reasoning_level`、`supported_reasoning_levels` 等），用于 `codex -m` 或 TUI `/model` 切换模型；不配置时会提示 `Model metadata ... not found`，但调用仍可用。

### 其他工具的关键字段

- **VS Code**：`chatLanguageModels.json` 中 `vendor=customendpoint`、`apiType=chat-completions`、`models[].url` 填完整 `.../v1/chat/completions`，并按模型规格填 `toolCalling`、`vision`、`maxInputTokens`、`maxOutputTokens`；API Key 使用向导生成的安全输入引用，勿写明文。
- **Qwen Code**：`~/.qwen/settings.json`，`$version: 4`，通过 `env.BAILIAN_TOKEN_PLAN_API_KEY` + `modelProviders.openai[].baseUrl/envKey` 配置。
- **Hermes Agent**：`~/.hermes/config.yaml`（Windows `%LOCALAPPDATA%\hermes\config.yaml`）的 `model` 段填 `default`、`provider: custom`、`base_url`、`api_key`；`hermes model` 的 provider 列表自 v2026.8.31 起内置百炼。
- **OpenClaw**：先 `openclaw plugins install @openclaw/qwen-provider`，再 `openclaw onboard --auth-choice qwen-token-plan-cn`；手动配置改 `~/.openclaw/openclaw.json` 的 `models`/`agents`/`gateway`，`api: anthropic-messages`，只增量更新对应字段。
- **DeepSeek Harness**：`dsh web`（默认 `http://127.0.0.1:3080`）；Token Plan 用内置 provider `qwen-token-plan-individual-cn`（个人版）/ `qwen-token-plan-cn`（团队版）；按量计费与 Coding Plan 走「自定义模型 API」+ OpenAI Chat Completions。配置文件 `~/.dsh/profiles/web/cordis.patch.yml`，Key 通过 `BAILIAN_API_KEY` 环境变量注入。
- **QwenPaw**：`qwenpaw models config`，provider 为 `aliyun-tokenplan` / `dashscope` / `aliyun-codingplan`；Console 地址 `http://127.0.0.1:8088/`；自定义 provider 文件 `~/.qwenpaw.secret/providers/custom/<provider-id>.json`。

## 使用方式

三种典型接入路径：

1. **内置 provider（推荐）**：工具已预置百炼供应商，只需选方案 + 粘贴 API Key。
   - Qoder：设置 → 模型 → 添加模型 → 供应商「阿里云百炼 - 中国」→ 校验并添加；CLI 用 `/model` → Tab 切到 Custom → Platform presets。
   - Qwen Code：`qwen` → Alibaba ModelStudio → China (Beijing) → 输入 Key。
   - OpenCode / Kilo CLI：`/connect` 选 **Alibaba Token Plan (China)** → `/models` 选模型。
   - Hermes Agent：`hermes model` → `Qwen` > `Alibaba Cloud (Token Plan, China)`。
2. **自定义模型表单**：填协议、Base URL、模型 ID、API Key。适用于 Trae、Grok Build、Cline、Cherry Studio、Chatbox、WorkBuddy、ZCode、VS Code。
3. **配置文件 / 环境变量**：适合 CLI 与 IDE 插件持久化配置，路径见上文各工具字段说明。

验证命令：

```bash
claude -p "你好"
codex exec "你好"
qwen -p "你好"
opencode run "你好"
kilo run "你好"
hermes chat -q "你好"
qwenpaw task -i "你好"          # 返回 status: success
openclaw models list --provider qwen-token-plan
```

GUI 工具在模型选择器中选中新增模型并发送一条消息，收到回复即接入成功。

## 限制与注意事项

- **凭证与地址必须配套**：Token Plan、Coding Plan、按量计费的 API Key 与 Base URL 相互隔离。混用会走按量计费通道产生扣费，或返回 401/403。
- **使用范围限制**：Token Plan 个人版/团队版与 Coding Plan 仅限 AI 编程工具及 OpenClaw 类型 Agent 使用；工作流/自动化平台（Dify、n8n、Coze）、API 测试工具（Postman、Insomnia）、自定义应用后端脚本调用均不被支持，违规使用可能导致订阅暂停或 API Key 封禁。

> **注意**：[通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) 声明套餐 Key 仅限编程工具与 OpenClaw 类 Agent，但文档集合同时提供了 Cherry Studio、Chatbox、千问Go 等通用聊天客户端的接入步骤。使用前请确认所用工具是否在套餐允许范围内，避免被判定为滥用。

- **协议支持差异**：WorkBuddy 自定义模型仅支持 OpenAI 兼容 Chat Completions，不支持 Responses API 与 Anthropic 协议；Codex 的 Coding Plan 通道只支持 Chat Completions（需 ≤0.93.0）。
- **千问Go**：仅支持 Token Plan（个人版/团队版），不支持按量计费与 Coding Plan；手机 APP 需 7.1.2 及以上版本才有模型入口。参见 [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)。
- **模型可用范围**：工具 provider 列表中的模型可能多于套餐实际支持范围，以套餐支持列表为准（Hermes Agent 明确说明）。
- **Token 预算**：输入与输出 Token 之和不得超过模型上下文长度（VS Code 需显式配置 `maxInputTokens`/`maxOutputTokens`）。
- **地域一致性**：按量计费下 API Key 与 Base URL 必须同地域，否则鉴权失败。
- **RAM 子账号**：需具备目标模型的调用权限，否则报无权限。
- **VS Code BYOK**：Copilot Business / Enterprise 组织策略可能禁用「Bring Your Own Language Model Key in VS Code」，需管理员放开。
- **百炼 CLI Skill**：Grok Build 与 Cline 可通过 `npm install -g bailian-cli`（Node.js 18+）注册 Skill（分别写入 `~/.cursor/skills/bailian-cli/`、`~/.cline/skills/bailian-cli/`），此处使用百炼通用 API Key。

> **注意**：工具与模型名称存在版本演进：Grok Build 即原 Cursor（旧称 Cursor IDE / Cursor AI），DeepSeek Harness 简称 DSH。[千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) 的操作步骤示例为 Qwen3.8-Max，而可用模型表以 Qwen4-Max 为旗舰，填写模型 ID 时以套餐最新支持列表为准。

## 常见错误排查

| 现象 | 排查方向 |
| --- | --- |
| 401 Unauthorized / 鉴权失败 | API Key 与方案不匹配、Key 复制不完整或含空格、订阅过期、按量计费 Key 与地域不一致 |
| 403 | 使用了其他计费模式的 Base URL 或 Key |
| 模型不存在 | 模型 ID 与方案不匹配，或大小写/前后缀错误 |
| 404 / 端点不存在 | Base URL 误加 `/chat/completions`（ZCode 等使用 Base URL 的工具） |
| 模型未出现在选择器 | VS Code 保存 `chatLanguageModels.json` 后重启；ZCode 需开启启用开关并保存 |
| 输出被截断 | Claude Code 设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS`；核对模型最大输出规格 |
| Codex 提示 `Model metadata ... not found` | 可选配置 `model-catalog.local.json`，不影响调用 |

错误码详情按方案查阅 Token Plan 常见问题、Coding Plan 常见问题或百炼错误码文档；按量计费购买节省计划/资源包后自动按抵扣顺序生效，接入方式不变。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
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
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)



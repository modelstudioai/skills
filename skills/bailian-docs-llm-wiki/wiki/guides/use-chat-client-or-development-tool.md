# use chat client or development tool

本页汇总在第三方聊天客户端与开发工具（IDE、CLI、Agent）中接入阿里云百炼模型的通用方法。核心要素只有三个：**计费方案对应的 API Key**、**协议对应的 Base URL**、**该方案支持的模型 ID**，三者必须匹配。多数工具已内置百炼 provider，可直接选择；未内置时通过自定义模型或配置文件接入。

## 计费方案与凭证

不同方案的 API Key **互不通用**，混用会返回 401。

| 方案 | API Key 获取入口（控制台） | 说明 |
| --- | --- | --- |
| Token Plan 个人版 | `subscription/token-plan/personal` | 订阅制，支持 `auto` 自动选模型 |
| Token Plan 团队版 | `subscription/uac-admin/organization/members/list` | 需先分配坐席再获取 Key |
| 按量计费 | `model/settings/api-key` | 百炼通用 API Key，Base URL 含 `{WorkspaceId}`，需与 Key 同地域 |
| Coding Plan | `subscription/coding-plan` | 编程套餐专属 Key |

## 支持的模型

- **Token Plan**：`auto`（自动路由）、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`。准确范围以个人版/团队版概览中的“支持的模型”为准。
- **按量计费**：[OpenAI 兼容接口](../concepts/openai-compatible-api.md)支持的全部文本生成模型，例如 `qwen3.8-max`、`qwen3.8-flash`。
- **Coding Plan**：以 `qwen3.7-plus` 为代表，范围见 Coding Plan 文档。

模型定位参考 [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)：Max 系列面向复杂推理与编程，Flash 系列面向低延迟低成本，Plus 系列性能与成本均衡。

> **注意**：工具 provider 列表中预置的模型可能多于当前套餐实际支持的模型（[Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) 明确说明此点）。可用范围以套餐支持列表为准，填入不支持的模型会报“模型不存在”。

## 关键参数：协议与 Base URL

通用规则见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)：OpenAI 协议用 `compatible-mode/v1` 或 `/v1`，Anthropic 协议用 `/apps/anthropic`。

| 方案 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| 按量计费 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

以上以华北2（北京）为例，`{WorkspaceId}` 需替换为真实 Workspace ID。

其他关键参数：

- **Base URL 结尾**：一般只填 Base URL，不要追加 `/chat/completions`（[ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)、[接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)）。例外是 VS Code 的 `models[].url` 需要完整路径。
- **Codex**：`wire_api` 决定协议，Token Plan / 按量计费用 `responses`，Coding Plan 用 `chat`；`env_key` 指向存放 Key 的环境变量。
- **Claude Code**：`ANTHROPIC_AUTH_TOKEN`、`ANTHROPIC_BASE_URL`、`ANTHROPIC_MODEL`，以及 Haiku/Sonnet/Opus 三档映射变量、`CLAUDE_CODE_SUBAGENT_MODEL`、`CLAUDE_CODE_MAX_CONTEXT_TOKENS`、`CLAUDE_CODE_MAX_OUTPUT_TOKENS`。
- **VS Code**：`chatLanguageModels.json` 中的 `vendor=customendpoint`、`apiType=chat-completions`、`models[].url`、`toolCalling`、`vision`、`maxInputTokens`、`maxOutputTokens`。
- **模型元数据**：Codex 的 `~/.codex/model-catalog.local.json`（`supported_reasoning_levels` 等）、Qoder CLI 的 **Context Window** 与 **Thinking Effort**、OpenCode/Kilo 的 `limit.context` / `limit.output`。

## 使用方式

### 1. 图形界面客户端（自定义模型表单）

统一流程：进入模型设置 → 添加模型/供应商 → 选择协议（OpenAI 兼容或 Anthropic）→ 填 Base URL、API Key、模型 ID → 保存并校验 → 在模型选择器中选中 → 发一条消息验证。

| 工具 | 入口 | 要点 |
| --- | --- | --- |
| [Cursor](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) | Cursor Settings → Models | 开启 OpenAI API Key 与 Override OpenAI Base URL；部分模型需设置别名 |
| [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) | 设置 → 模型 → 添加 | 提供商类型选 OpenAI |
| [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) | 设置 → 模型提供方 → 添加 | API 模式选“OpenAI API 兼容”，API 路径留空 |
| [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) | Bring my own API key | API Provider 选 OpenAI Compatible |
| [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) | 设置 → 模型 → 添加模型 | Token Plan 用“自定义模型”，按量计费/Coding Plan 选“阿里云” |
| [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) | 设置 → 模型 / Qoder IDE 设置 → 模型 | 供应商选“阿里云百炼 - 中国”，校验后在“自定义”分组选模型 |
| [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) | `Chat: Manage Language Models` → Add Models → Custom Endpoint | 协议选 Chat Completions；Key 用安全输入引用，勿写明文 |
| [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) | `dsh web` → 设置 → 模型 | Token Plan 用内置 provider（个人版 `qwen-token-plan-individual-cn`，团队版 `qwen-token-plan-cn`）；其他方案用自定义模型 API |
| [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) | 千问 Go → 添加模型 | 仅支持 Token Plan，APP 需 ≥ 7.1.2 |

### 2. CLI / Agent 工具（内置 provider）

多数 CLI 已内置百炼 provider，只需选择方案并粘贴 Key：

```bash
# Qwen Code：首次运行选择 Alibaba ModelStudio → China (Beijing)
qwen && qwen -p "你好"

# OpenCode / Kilo CLI：/connect 选 provider，/models 选模型
opencode run "你好"
kilo run "你好"

# Hermes Agent：hermes model 选 Qwen → Alibaba Cloud (Token Plan / DashScope / Coding Plan, China)
hermes chat -q "你好"

# QwenPaw
qwenpaw models config && qwenpaw task -i "你好"

# OpenClaw：先装插件，再 onboard
openclaw plugins install @openclaw/qwen-provider
openclaw onboard --auth-choice qwen-token-plan-cn   # 按量计费 qwen-standard-api-key-cn；Coding Plan qwen-api-key-cn
openclaw agent --model qwen-token-plan/qwen3.8-max --message "只回复 ok"
```

Claude Code 与 Codex 通过环境变量/配置文件接入，示例见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 与 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)：

```bash
# Claude Code + Token Plan
export ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"
export ANTHROPIC_BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic"
export ANTHROPIC_MODEL="auto"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="qwen3.6-flash"
export ANTHROPIC_DEFAULT_SONNET_MODEL="qwen3.8-flash"
export ANTHROPIC_DEFAULT_OPUS_MODEL="qwen4-max"
claude -p "你好"
```

```toml
# ~/.codex/config.toml（Token Plan）
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

环境变量仅对当前终端生效，需持久化时改用配置文件或 CC Switch 等切换工具。

### 3. 配置文件路径速查

| 工具 | 路径 |
| --- | --- |
| Codex | `~/.codex/config.toml`、`~/.codex/model-catalog.local.json` |
| Qwen Code | `~/.qwen/settings.json` |
| Hermes Agent | `~/.hermes/config.yaml`（Windows：`%LOCALAPPDATA%\hermes\config.yaml`） |
| OpenClaw | `~/.openclaw/openclaw.json` |
| OpenCode | `~/.config/opencode/opencode.json` |
| Kilo CLI | `~/.config/kilo/config.json` |
| QwenPaw | `~/.qwenpaw.secret/providers/custom/<provider-id>.json` |
| DeepSeek Harness | `~/.dsh/profiles/web/cordis.patch.yml` |
| VS Code | `chatLanguageModels.json` |

写入时**只增量更新对应字段**（`models`、`provider`、`agents` 等），不要全量覆盖已有配置。

## 限制和注意事项

- **使用范围限制**：Token Plan 个人版/团队版与 Coding Plan 仅限 AI 编程工具和 OpenClaw 类 Agent 使用；工作流平台（Dify、n8n、Coze）、API 测试工具（Postman、Insomnia）、自建应用后端脚本调用均不被允许，违规可能导致订阅暂停或 Key 封禁（见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)）。
- **协议支持因工具而异**：WorkBuddy 自定义模型仅支持 OpenAI Chat Completions，不支持 Responses API 与 Anthropic 协议；ZCode、Hermes、OpenClaw 等支持双协议。
- **地域一致性**：按量计费的 API Key 必须与 Base URL 中的 `{WorkspaceId}`/地域一致，否则鉴权失败。
- **上下文与输出上限**：`qwen4-max` 上下文 1M Token；Claude Code 文档给出非思考模式最大输出 131,072、思考+回答合计 262,144，默认 `reasoning_effort=high`、`thinking_budget=131072`。长输出被截断时设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。VS Code 中需保证 `maxInputTokens + maxOutputTokens` 不超过模型上下文长度。
- **思考模式**：部分模型仅支持思考模式，客户端未开启会报 `The value of the enable_thinking parameter is restricted to True`。
- **RAM 子账号**：需具备目标模型的调用权限，否则报无权限。
- **节省计划/资源包**：按量计费接入方式不变，购买后自动按抵扣顺序生效。
- **企业策略**：VS Code Copilot Business/Enterprise 需管理员放开 BYOK 策略。

> **注意**：Codex 的 Coding Plan 接入使用 Chat Completions（`wire_api = "chat"`），需安装 **0.93.0 或更早版本**（`npm install -g @openai/codex@0.93.0`）；而 Token Plan / 按量计费使用 `responses`。升级 Codex 后 Coding Plan 配置可能失效。

> **注意**：Anthropic Base URL 后缀在不同文档中不一致——[通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) 与 Claude Code 使用 `/apps/anthropic`，而 [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)、[Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) 的配置文件示例使用 `/apps/anthropic/v1`（AI SDK 会自行拼接路径）。按所用工具的示例填写，出现 404 时优先检查后缀。

> **注意**：`/chat/completions` 的处理规则相反：ZCode、WorkBuddy 明确要求**不要**追加，而 VS Code 的 `models[].url` **必须**是含 `/chat/completions` 的完整地址。

> **注意**：模型输出上限在各工具配置中取值不一致（OpenCode 中 `auto` 为 393216、`qwen4-max` 为 262144、`qwen3.8-max` 为 131072；QwenPaw 中 `auto` 为 65536）。这些是客户端侧声明值，实际以模型规格与套餐限制为准。

> **注意**：Hermes Agent 的 provider 列表自 **v2026.8.31** 起才包含阿里云百炼，低版本需手动写配置文件；千问 APP 需 **7.1.2+** 才有 Token Plan 入口。

## 常见错误排查

| 现象 | 排查方向 |
| --- | --- |
| 401 / Incorrect API key | Key 与方案不匹配、Key 复制不完整或含空格、按量计费 Key 与地域不一致、订阅过期 |
| 模型不存在 | 模型 ID 与方案不匹配；名称需与百炼模型名完全一致（区分大小写、无多余前后缀） |
| 404 / 端点不存在 | Base URL 后缀错误（多写或漏写 `/chat/completions`、`/v1`） |
| 模型未出现在选择器 | 未启用/未保存模型条目；VS Code

## 来源文档

- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)
- [Cursor](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)



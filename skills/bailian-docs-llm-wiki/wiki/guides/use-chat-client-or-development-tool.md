# use chat client or development tool

本页汇总在第三方聊天客户端与 AI 编程工具中接入阿里云百炼模型的方式。所有工具均通过 OpenAI 兼容或 Anthropic 兼容协议调用百炼，核心差异在于计费方案对应的 API Key、Base URL 和可用模型列表。未单独收录的工具可按 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) 自行配置。

## 计费方案与凭证

三种计费方案的 API Key **互不通用**，必须与 Base URL、模型 ID 属于同一方案，否则返回 401 或"模型不存在"。

| 方案 | API Key 获取入口 |
| --- | --- |
| Token Plan 个人版 | 控制台 → 订阅 → Token Plan 个人版 |
| Token Plan 团队版 | 控制台 → 组织成员管理，先分配坐席再获取 Key |
| 按量计费 | 控制台 → API Key（需与 Base URL 同地域） |
| Coding Plan | 控制台 → 订阅 → Coding Plan |

## Base URL 对照表

以华北2（北京）为例。`{WorkspaceId}` 需替换为真实 Workspace ID。

| 方案 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| 按量计费 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

填写规则：多数工具只填 Base URL，**不要追加 `/chat/completions`**；VS Code 的 Custom Endpoint 例外，`models[].url` 需要完整路径（见 [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)）。OpenCode / Kilo CLI 使用 `@ai-sdk/anthropic` 时 baseURL 结尾为 `/apps/anthropic/v1`。

## 支持的模型

- **Token Plan**：`auto`（自动路由）、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`。实际范围以个人版/团队版套餐支持列表为准。
- **按量计费**：如 `qwen3.8-max`、`qwen3.8-flash`，以 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)支持列表为准。
- **Coding Plan**：如 `qwen3.7-plus`。

模型 ID 区分大小写，不带额外前后缀。部分工具内置的 provider 模型目录可能多于套餐实际支持范围，以套餐列表为准。

### 关键参数

| 参数 | 说明 |
| --- | --- |
| `contextWindow` / `maxInputTokens` | qwen4-max 上下文 1M Token；输入与输出 Token 之和不得超过上下文长度 |
| `maxTokens` / `maxOutputTokens` | qwen4-max 非思考模式最大输出 131,072；思考 + 最终回答合计最大 262,144 |
| `reasoning_effort` / Thinking Effort | qwen4-max 默认 `high`，`thinking_budget=131072`；Codex 元数据支持 low/medium/high/xhigh |
| `enable_thinking` | 仅支持思考模式的模型必须开启，否则报 `The value of the enable_thinking parameter is restricted to True` |
| `wire_api`（Codex） | Token Plan / 按量计费用 `responses`；Coding Plan 用 `chat` |

> **注意**：不同文档给出的 `auto` 输出上限不一致——[OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) 与 OpenCode 配置示例写 `393216`，而 Claude Code 文档中 qwen4-max 的思考+回答合计上限为 `262144`。建议按具体模型规格填写，不要直接沿用 `auto` 的示例值。

## 使用方式

### 内置 provider（推荐）

以下工具已内置百炼供应商，只需选择方案并粘贴 API Key：

| 工具 | 入口 |
| --- | --- |
| Qwen Code | `qwen` → Alibaba ModelStudio → China (Beijing)；桌面版/IDE 插件同理 |
| Qoder | 设置 → 模型 → 添加模型 → 阿里云百炼 - 中国；CLI 用 `/model` → Custom |
| OpenCode / Kilo CLI | `/connect` → Alibaba Token Plan / Alibaba / Alibaba Coding Plan (China)，再 `/models` |
| Hermes Agent | `hermes model` → Qwen → 对应 provider（v2026.8.31 起内置） |
| QwenPaw | `qwenpaw models config`，或 Console `http://127.0.0.1:8088/` |
| DeepSeek Harness | `dsh web` → 设置 → 模型；Token Plan 用内置 provider，其余用自定义模型 API |
| OpenClaw | `openclaw plugins install @openclaw/qwen-provider`，再 `openclaw onboard --auth-choice ...` |
| Trae | 设置 → 模型 → 添加模型；按量计费/Coding Plan 选"阿里云"，Token Plan 选"自定义模型" |

### 手动填写自定义模型

Grok Build（原 Cursor）、Cline、Cherry Studio、Chatbox、WorkBuddy、ZCode、VS Code 等需在设置中选择 OpenAI Compatible / Anthropic 协议，手动填写 Base URL、API Key、Model ID。详见 [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) 下的各工具页面。

### 环境变量与配置文件

适合 CI、无 GUI 环境或需要持久化配置的场景。

**Claude Code**（环境变量，仅当前终端生效）：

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

长输出被截断时追加 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。完整说明见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)。

**Codex**（`~/.codex/config.toml`）：

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

需要在模型间切换时，另建 `~/.codex/model-catalog.local.json` 配置模型元数据，否则启动会提示 `Model metadata ... not found`（不影响调用）。参见 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)。

**其他配置文件路径**：

| 工具 | 路径 |
| --- | --- |
| Qwen Code | `~/.qwen/settings.json` |
| OpenCode | `~/.config/opencode/opencode.json` |
| Kilo CLI | `~/.config/kilo/config.json` |
| Hermes Agent | `~/.hermes/config.yaml`（Windows：`%LOCALAPPDATA%\hermes\config.yaml`） |
| OpenClaw | `~/.openclaw/openclaw.json` |
| DeepSeek Harness | `~/.dsh/profiles/web/cordis.patch.yml` |
| QwenPaw | `~/.qwenpaw.secret/providers/custom/<provider-id>.json` |
| VS Code | `chatLanguageModels.json` |

修改已有配置文件时只增量更新 `models` / `providers` / `agents` 等对应字段，不要全量覆盖。

### 验证

```bash
claude -p "你好"          # Claude Code
qwen -p "你好"            # Qwen Code
codex exec "你好"         # Codex
opencode run "你好"       # OpenCode
kilo run "你好"           # Kilo CLI
hermes chat -q "你好"     # Hermes Agent
qwenpaw task -i "你好"    # QwenPaw，返回 status: success
```

GUI 工具在模型选择器中选中新增模型后发送一条消息即可。

## 限制和注意事项

### 使用范围限制

Token Plan 个人版、团队版和 Coding Plan **仅限在 AI 编程工具和 OpenClaw 类型 Agent 中使用**。以下场景不支持：

- 工作流/自动化平台：Dify、n8n、Coze 等
- API 测试工具：Postman、Insomnia 等
- 自定义应用程序：自动化脚本、应用后端直接调用 API

超出允许范围的调用可能被视为违规滥用，导致订阅暂停或 API Key 封禁。

> **注意**：[千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)（千问Go）仅支持 Token Plan 个人版/团队版，不支持按量计费与 Coding Plan；且手机 APP 需升级到 7.1.2 及以上版本才有模型入口。这与通用接入指南中"任意兼容工具均可接入"的表述存在差异，接入前请先确认目标工具的计费方案支持情况。

### 协议与版本约束

- **WorkBuddy** 自定义模型仅支持 OpenAI 兼容 Chat Completions，不支持 Responses API 与 Anthropic 协议。
- **Coding Plan + Codex** 使用 Chat Completions API，需安装 Codex 0.93.0 或更早版本：`npm install -g @openai/codex@0.93.0`。
- **VS Code** Custom Endpoint 协议选择 Chat Completions；`apiKey` 应使用向导生成的安全输入引用，不要写入明文。保存后需重启 VS Code 才能在模型选择器中看到模型。
- **ZCode** 同时支持 Anthropic 与 OpenAI 协议，Base URL 不追加 `/chat/completions`，误加会返回 404。

### 常见错误排查

| 现象 | 排查方向 |
| --- | --- |
| 401 / Incorrect API key provided | API Key 与方案不匹配；Key 复制不完整或含空格；订阅过期 |
| 401（按量计费） | API Key 与 Base URL 地域不一致；`{WorkspaceId}` 未替换或地域错误 |
| 模型不存在 | 模型 ID 与方案不匹配，或大小写/前后缀有误 |
| 404 / 端点不存在 | Base URL 误加 `/chat/completions` |
| RAM 子账号无权限 | 需授予模型调用权限，参见业务空间管理 |
| 模型未出现在选择器 | 确认已保存并启用；VS Code 需重启 |
| VS Code 无法使用 BYOK | 联系 Copilot Business/Enterprise 管理员确认 BYOK 策略 |

### 成本相关

按量计费接入方式不变，购买节省计划或资源包后自动生效，按抵扣顺序自动抵扣，无需修改 Base URL 或 API Key。

## 来源文档

- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)



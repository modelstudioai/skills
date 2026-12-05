# use chat client or development tool

本页汇总在第三方 AI 编程工具、Agent 和聊天客户端中接入阿里云百炼模型的配置方法，覆盖 Token Plan（个人版/团队版）、Coding Plan 和按量计费三种方案。核心是三件事：选对协议（OpenAI 兼容 / Anthropic 兼容）、填对 Base URL、用对应方案的专属 API Key。各工具的详细步骤见下文引用的原始文档。

## 支持的工具与接入形态

| 类别 | 工具 | 接入方式 |
| --- | --- | --- |
| IDE / 编辑器 | Qoder（桌面端 / IDE / CLI）、Grok Build（原 Cursor）、Trae、VS Code、ZCode、Cline | GUI 模型设置或 `chatLanguageModels.json` |
| CLI Agent | Claude Code、Codex、Qwen Code、OpenCode、Kilo CLI、Hermes Agent、QwenPaw | 交互式向导 + 配置文件 / 环境变量 |
| Agent 平台 | OpenClaw、DeepSeek Harness（DSH） | 插件 + onboard 命令 / Web UI |
| 聊天客户端 | 千问（千问Go）、Cherry Studio、Chatbox、WorkBuddy | GUI 自定义模型 |

工具清单与入口见 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 和 [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)。多数工具提供两条路径：**内置 provider 向导**（推荐，Base URL 已预置）和**手动配置文件**（provider 列表缺失或需要版本管理时使用）。

## 关键参数：协议、Base URL 与 API Key

三种计费方案的凭证与地址完全隔离，必须配套使用。

| 方案 | API Key 特征 | OpenAI 兼容 Base URL | Anthropic 兼容 Base URL |
| --- | --- | --- | --- |
| Token Plan | `sk-sp-` 开头 | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | Coding Plan 专属 Key | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 按量计费 | `sk-` 开头（百炼 Key） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

要点：

- **Token Plan API Key 仅在生成时完整显示一次**，务必立即保存。个人版在订阅页创建，团队版需先分配坐席再获取。
- 按量计费的 `{WorkspaceId}` 必须替换为真实 Workspace ID，且 **API Key 与 Base URL 必须同地域**（示例均为华北2 北京）。
- Base URL 只填到上表所示层级，**不要追加 `/chat/completions`**。例外：VS Code 的 `models[].url` 字段要求填写含 `/chat/completions` 的完整地址；OpenCode / Kilo CLI 使用 `@ai-sdk/anthropic` SDK 时 baseURL 结尾为 `/apps/anthropic/v1`。
- 混用会走按量计费通道产生扣费，或返回 401/403。详见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)。

> **注意**：[接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 的"重要"提示中，按量付费 Base URL 写作 `https://dashscope.aliyuncs.com/compatible-mode/v1`，而各工具子文档（Codex、Claude Code、Chatbox、Cherry Studio、Cline、VS Code、ZCode 等）统一使用带 `{WorkspaceId}` 的 `maas.aliyuncs.com` 域名。新接入请以子文档中的 Workspace 域名为准，旧域名可能为历史写法。

## 支持的模型

模型 ID 必须与所选方案的支持列表一致，区分大小写、不带前后缀。

- **Token Plan**：`auto`（自动路由）、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`。个人版与团队版可用范围不同，以套餐支持列表为准。
- **按量计费**：如 `qwen3.8-max`、`qwen3.8-flash`，完整列表见 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)支持模型。
- **Coding Plan**：如 `qwen3.7-plus`。

`auto` 是 Token Plan 特有的模型标识，适合让平台自动选择模型；在 Codex、Claude Code、OpenClaw、OpenCode、Kilo CLI、QwenPaw 的配置示例中均作为默认值。

### 上下文与输出限制

| 模型 | 上下文 | 最大输出 |
| --- | --- | --- |
| `auto` | 1,000,000 | 393,216 |
| `qwen4-max` | 1,000,000 | 262,144（思考+回答合计）；非思考模式 131,072 |
| `qwen3.8-max` | 1,000,000 | 131,072 |

`qwen4-max` 默认 `reasoning_effort=high`、`thinking_budget=131072`。在 Claude Code 中可通过 `CLAUDE_CODE_MAX_CONTEXT_TOKENS=983616` 声明上下文，长输出被截断时设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`，参见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)。

> **注意**：[OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) 的配置示例把 `qwen4-max` 的 `limit.output` 写为 `262144`，而 Claude Code 文档说明该值是"思考与最终回答合计"上限，非思考模式下实际输出上限为 131,072。填写客户端 output 限制时不要直接把 262144 当作单次回答长度。另 [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) 示例中 `auto` 的 `max_tokens` 为 65536，明显低于其他工具的 393216，属于保守默认值而非模型硬限制。

## 典型使用方式

### 1. 环境变量（Claude Code）

```bash
export ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"
export ANTHROPIC_BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic"
export ANTHROPIC_MODEL="auto"
export ANTHROPIC_DEFAULT_HAIKU_MODEL="qwen3.6-flash"
export ANTHROPIC_DEFAULT_SONNET_MODEL="qwen3.8-flash"
export ANTHROPIC_DEFAULT_OPUS_MODEL="qwen4-max"
export CLAUDE_CODE_SUBAGENT_MODEL="auto"
```

环境变量仅对当前终端生效，需要持久化时改用配置文件或 CC Switch 管理多套供应商。

### 2. TOML 配置（Codex）

`~/.codex/config.toml`（Windows：`C:\Users\<用户名>\.codex\config.toml`）：

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

`wire_api` 决定协议：Token Plan / 按量计费用 `responses`，Coding Plan 用 `chat`。要在模型间切换需额外写 `~/.codex/model-catalog.local.json`，否则启动时会提示 `Model metadata ... not found`（不影响调用），详见 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)。

> **注意**：Codex 接入 Coding Plan 需降级到 `@openai/codex@0.93.0` 或更早版本（`npm install -g @openai/codex@0.93.0`），因为新版仅走 Responses API 而 Coding Plan 只提供 Chat Completions。这是版本约束，不是配置问题。

### 3. 交互式向导

| 工具 | 命令 |
| --- | --- |
| Qwen Code | `qwen` → Alibaba ModelStudio → China (Beijing) |
| OpenCode | `opencode` → `/connect` → `/models` |
| Kilo CLI | `kilo` → `/connect` → `/models` |
| Hermes Agent | `hermes model` → Qwen → 对应 provider |
| QwenPaw | `qwenpaw models config` |
| OpenClaw | `openclaw plugins install @openclaw/qwen-provider`，再 `openclaw onboard --auth-choice qwen-token-plan-cn` |
| DeepSeek Harness | `dsh web` → `http://127.0.0.1:3080` → 设置 → 模型 |

OpenClaw 的 `--auth-choice` 取值区分方案：Token Plan 用 `qwen-token-plan-cn`，按量计费用 `qwen-standard-api-key-cn`，Coding Plan 用 `qwen-api-key-cn`。DSH 的内置 provider 分个人版 `qwen-token-plan-individual-cn` 与团队版 `qwen-token-plan-cn`；按量计费和 Coding Plan 无内置 provider，需走"自定义模型 API"。

### 4. 配置文件路径速查

| 工具 | 路径 |
| --- | --- |
| Codex | `~/.codex/config.toml` |
| Qwen Code | `~/.qwen/settings.json` |
| OpenClaw | `~/.openclaw/openclaw.json` |
| Hermes Agent | `~/.hermes/config.yaml`（Windows：`%LOCALAPPDATA%\hermes\config.yaml`） |
| OpenCode | `~/.config/opencode/opencode.json` |
| Kilo CLI | `~/.config/kilo/config.json` |
| DeepSeek Harness | `~/.dsh/profiles/web/cordis.patch.yml` |
| QwenPaw | `~/.qwenpaw.secret/providers/custom/<provider-id>.json` |
| VS Code | `chatLanguageModels.json` |

修改已有配置文件时**只增量更新对应字段**（OpenClaw 的 `models`/`agents`/`gateway`、DSH 的 patch 条目），不要全量覆盖。

### 5. 验证

```bash
claude -p "你好"
codex exec "你好"
qwen -p "你好"
opencode run "你好"
kilo run "你好"
hermes chat -q "你好"
qwenpaw task -i "你好"          # 返回 status: success
openclaw agent --model qwen-token-plan/qwen3.8-max --message "只回复 ok"
```

GUI 工具在模型选择器中选中新增模型后发送一条消息即可。

## 限制与注意事项

**使用范围限制（重要）**：Token Plan 个人版、团队版和 Coding Plan **仅限在 AI 编程工具和 OpenClaw 类型 Agent 中使用**。以下场景不支持：

- 工作流 / 自动化平台：Dify、n8n、Coze 等
- API 测试工具：Postman、Insomnia 等
- 自定义应用程序：自动化脚本、应用后端直接调 API

超出允许范围的调用可能被判定为违规滥用，导致订阅暂停或 API Key 封禁。需要这类场景请使用按量计费。

**协议能力差异**：

- WorkBuddy 的自定义模型**仅支持 OpenAI 兼容 Chat Completions**，不支持 Responses API 与 Anthropic 协议。
- 千问Go **仅支持 Token Plan**（个人版 / 团队版），不支持按量计费和 Coding Plan；手机 APP 需升级到 **7.1.2 及以上**。
- VS Code 走 Custom Endpoint + Chat Completions，`vendor` 固定 `customendpoint`、`apiType` 固定 `chat-completions`；`apiKey` 应使用向导生成的安全输入引用，不要写明文。组织若启用 Copilot Business/Enterprise 策略，需管理员放开 BYOK。
- Hermes Agent 的 provider 列表自 **v2026.8.31** 起才包含阿里云百炼，低版本请走配置文件。

**常见错误定位**：

| 现象 | 排查方向 |
| --- | --- |
| 401 / 403 / 鉴权失败 | Key 与方案不匹配；Key 复制不完整或含空格；按量计费 Key 与 Base URL 不同地域；订阅过期 |
| 模型不存在 | 模型 ID 不在该方案支持列表内，或大小写/前后缀不一致 |
| 404 / 端点不存在 | Base URL 误加 `/chat/completions`（ZCode 等工具只填 Base URL） |
| 模型不出现在选择器 | VS Code 保存后需重启；ZCode 需开启启用开关并保存 |
| RAM 子账号无权限 | 需在业务空间中授予模型调用权限 |
| 输出被截断 | 提高客户端 output token 上限，注意不超过模型规格 |

**其他**：

- 按量计费购买节省计划或资源包后自动生效，接入方式不变，仍用百炼通用 Key 与 Base URL。
- 部分工具（Grok Build、Cline）可安装 `bailian-cli`（需 Node.js 18+）注册 Skill，通过对话调用百炼能力；该路径使用的是百炼 API Key，与套餐 Key 无关。
- Grok Build 中部分模型需要设置别名才能识别，详见 [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) 的常见问题。
- 工具内置 provider 展示的模型可能多于套餐实际支持范围，**以套餐支持列表为准**。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)




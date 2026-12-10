# use chat client or development tool

本页汇总在第三方 AI 编程工具、Agent 与聊天客户端中接入阿里云百炼模型的通用方法，覆盖 Token Plan（个人版/团队版）、Coding Plan 和按量计费三种方案。核心是三件事：选对协议、填对 Base URL、用配套的 API Key。各工具的图形界面配置、CLI 命令与配置文件写法差异较大，但连接参数完全一致，可参照 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 的通用配置表快速排查问题。

## 支持的工具

| 类别 | 工具 |
| --- | --- |
| IDE / 编辑器 | Qoder（桌面端 / IDE / CLI）、Trae、Grok Build（原 Cursor）、VS Code、ZCode、Cline |
| CLI / Agent | Claude Code、Codex、Qwen Code、OpenClaw、Hermes Agent、OpenCode、Kilo CLI、QwenPaw、DeepSeek Harness（DSH） |
| 聊天客户端 | 千问（千问Go）、Cherry Studio、Chatbox、WorkBuddy |

未列出的工具只要兼容 OpenAI 或 Anthropic 协议，均可按 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) 手动填写 Base URL 接入；完整清单见 [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)。

## 关键参数

### 协议与 Base URL

| 计费方案 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 按量计费 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

- `{WorkspaceId}` 需替换为真实 Workspace ID，示例均为华北2（北京）地域。
- Base URL 结尾**不要**追加 `/chat/completions`（VS Code 的 `models[].url` 字段例外，它要求完整端点地址）。
- 部分基于 `@ai-sdk/anthropic` 的工具（OpenCode、Kilo CLI）需在 Anthropic Base URL 后加 `/v1`，即 `.../apps/anthropic/v1`。

> **注意**：[接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 中按量计费的 Base URL 写作 `https://dashscope.aliyuncs.com/compatible-mode/v1`，而各工具文档统一使用带 Workspace ID 的 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/...`。新接入建议采用后者，并确认 API Key 与 Base URL 同地域。

### API Key

| 方案 | Key 特征 | 获取入口 |
| --- | --- | --- |
| Token Plan 个人版 | `sk-sp-` 开头 | 控制台 → 订阅 → Token Plan 个人版 |
| Token Plan 团队版 | `sk-sp-` 开头 | 控制台 → 组织成员管理，分配坐席后获取 |
| Coding Plan | Coding Plan 专属 Key | 控制台 → 订阅 → Coding Plan |
| 按量计费 | `sk-` 开头 | 控制台 → 模型 → API Key |

Token Plan API Key 仅在生成时完整显示一次，请及时保存。三种方案的 Key 与 Base URL **必须配套**，混用会走按量计费通道产生扣费，或返回 401/403。

### 模型 ID

- Token Plan / Coding Plan：填写对应套餐支持的文本生成模型；Token Plan 与部分 Agent 支持 `auto` 自动路由。
- 按量计费：如 `qwen3.8-max`、`qwen3.8-flash`。
- Coding Plan 常用 `qwen3.7-plus`。
- 模型名区分大小写，不带额外前后缀，会原样作为请求中的 `model` 参数发送。

以千问为例，可用模型包括 Qwen4-Max、Qwen3.8-Max、Qwen3.8-Flash、Qwen3.7-Max、Qwen3.7-Plus、Qwen3.6-Flash，详见 [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)。

## 使用方式

### 1. 内置 provider（推荐）

多数工具已预置百炼供应商，只需选择计费方案并粘贴 API Key：

| 工具 | 操作 |
| --- | --- |
| Qoder | 设置 → 模型 → 添加模型，供应商选「阿里云百炼 - 中国」 |
| Qwen Code | 运行 `qwen`，选 Alibaba ModelStudio → China (Beijing) |
| OpenCode / Kilo CLI | `/connect` 选 Alibaba Token Plan (China) 等，再 `/models` 选模型 |
| Hermes Agent | `hermes model` → Qwen → Alibaba Cloud (Token Plan, China) |
| OpenClaw | `openclaw plugins install @openclaw/qwen-provider`，再 `openclaw onboard --auth-choice qwen-token-plan-cn` |
| QwenPaw | `qwenpaw models config`，或 Console（`http://127.0.0.1:8088/`） |
| DeepSeek Harness | `dsh web`（`http://127.0.0.1:3080`），设置 → 模型，provider 为 `qwen-token-plan-individual-cn` / `qwen-token-plan-cn` |
| Trae / Grok Build / Cherry Studio / Chatbox / Cline / WorkBuddy / ZCode | 模型设置中添加自定义模型，填 Base URL + Key + 模型 ID |

### 2. 环境变量（Claude Code）

参见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)，Token Plan 示例：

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

环境变量仅对当前终端生效，需持久化时改用配置文件或 CC Switch。长输出被截断可设 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。

### 3. 配置文件（Codex 等）

Codex 编辑 `~/.codex/config.toml`（Windows：`C:\Users\<用户名>\.codex\config.toml`），Token Plan 示例见 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)：

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

其他工具的配置文件路径：

| 工具 | 路径 |
| --- | --- |
| Qwen Code | `~/.qwen/settings.json` |
| OpenClaw | `~/.openclaw/openclaw.json`（只更新 `models`/`agents`/`gateway` 对应字段） |
| Hermes Agent | `~/.hermes/config.yaml`（Windows：`%LOCALAPPDATA%\hermes\config.yaml`） |
| OpenCode | `~/.config/opencode/opencode.json` |
| Kilo CLI | `~/.config/kilo/config.json` |
| QwenPaw | `~/.qwenpaw.secret/providers/custom/<provider-id>.json` |
| DeepSeek Harness | `~/.dsh/profiles/web/cordis.patch.yml` |
| VS Code | `chatLanguageModels.json`（`vendor: customendpoint`、`apiType: chat-completions`） |

Codex 若要在模型间切换，还需新建 `~/.codex/model-catalog.local.json` 声明模型元数据，否则启动时提示 `Model metadata ... not found`（不影响调用）。

### 4. 验证

```bash
claude -p "你好"      # Claude Code
codex exec "你好"     # Codex
qwen -p "你好"        # Qwen Code
opencode run "你好"   # OpenCode
kilo run "你好"       # Kilo CLI
hermes chat -q "你好" # Hermes Agent
qwenpaw task -i "你好" # QwenPaw，返回 status: success
```

GUI 工具在模型选择器中选中新增模型并发送一条消息，收到回复即接入成功。

## 限制和注意事项

**使用范围限制**：Token Plan 个人版、团队版和 Coding Plan 仅限在 AI 编程工具及 OpenClaw 类型 Agent 中使用。以下场景**不支持**：

- 工作流/自动化平台（Dify、n8n、Coze 等）
- API 测试工具（Postman、Insomnia 等）
- 自定义应用程序（脚本、应用后端直接调 API）

超范围调用可能被判定为违规滥用，导致订阅暂停或 API Key 封禁。此类需求请使用按量计费。

**协议限制**：

- WorkBuddy 自定义模型仅支持 OpenAI 兼容的 Chat Completions，不支持 Responses API 与 Anthropic 协议。
- Codex 的 Coding Plan 走 Chat Completions（`wire_api = "chat"`），需安装 `@openai/codex@0.93.0` 或更早版本；Token Plan 与按量计费可用 `wire_api = "responses"`。
- 千问Go 仅支持 Token Plan，且千问 APP 需 7.1.2 及以上版本。

> **注意**：[通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) 声明套餐 Key 不可用于工作流平台与自定义应用，但文档同时提供了 Cherry Studio、Chatbox 等通用聊天客户端的接入步骤。使用前请确认自身场景属于允许范围，避免账号风险。

**上下文与输出长度**（以 qwen4-max 为例）：上下文 1M Token；非思考模式最大输出 131,072 Token，思考与最终回答合计最大 262,144 Token；默认 `reasoning_effort=high`、`thinking_budget=131072`。

> **注意**：不同工具对同一模型声明的输出上限不一致——[OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) 中 `auto` 为 393216、`qwen4-max` 为 262144、`qwen3.8-max` 为 131072，而 [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) 中 `auto` 的 `max_tokens` 为 65536。这些是客户端侧的保守声明值，实际能力以模型规格为准；输入与输出 Token 之和不得超过上下文长度。

**常见错误排查**：

| 现象 | 原因与处理 |
| --- | --- |
| 401 / 403 / 鉴权失败 | Key 与方案不匹配、Key 复制不完整或含空格、订阅过期；按量计费还需确认 Key 与 Base URL 同地域 |
| 模型不存在 | 模型 ID 与所选方案不匹配，或大小写/前后缀有误 |
| 404 / 端点不存在 | Base URL 误加了 `/chat/completions` |
| 模型未出现在选择器 | VS Code 保存 `chatLanguageModels.json` 后需重启；ZCode 需开启启用开关并保存 |
| RAM 子账号无权限 | 需授予模型调用权限，参见业务空间管理 |
| VS Code 无法 BYOK | 联系 Copilot Business / Enterprise 管理员确认 BYOK 策略 |

**其他**：

- Hermes Agent 的 provider 列表自 v2026.8.31 起包含百炼；列表中显示的模型可能多于套餐实际支持范围，以套餐支持列表为准。
- 按量计费购买节省计划或资源包后自动生效，接入方式不变，费用按抵扣顺序自动抵扣。
- Grok Build、Cline 可通过 `npm install -g bailian-cli`（需 Node.js 18+）注册 Skill，在对话中调用百炼能力。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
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
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)



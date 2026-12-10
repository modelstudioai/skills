# use chat client or development tool

本页汇总在各类聊天客户端与 AI 编程/智能体工具中接入阿里云百炼模型的方法，覆盖 Qoder、Claude Code、Codex、Qwen Code、OpenClaw、OpenCode、Trae、Cherry Studio、Chatbox、Cline、VS Code 等工具。核心是「协议 + Base URL + 对应计费方案的 API Key + 模型 ID」四要素配套，工具侧可通过内置 provider、自定义模型表单或配置文件三种方式完成配置。

## 支持的工具与接入形态

| 工具 | 形态 | 接入方式 | 参考文档 |
| --- | --- | --- | --- |
| Qoder | 桌面端 / IDE / CLI | 内置供应商「阿里云百炼 - 中国」，CLI 用 `/model` → Custom | [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) |
| Claude Code | CLI / CC Switch | 环境变量或配置文件，Anthropic 协议 | [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) |
| Codex | CLI | `config.toml` + 模型元数据 | [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) |
| Qwen Code | CLI / 桌面版 / IDE 插件 | 交互式选择 Alibaba ModelStudio，或 `settings.json` | [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) |
| OpenClaw | CLI | Qwen 插件 + `onboard`，或 `openclaw.json` | [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) |
| OpenCode / Kilo CLI | CLI | `/connect` + `/models`，或 JSON 配置 | [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)、[Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) |
| Hermes Agent | CLI / 桌面版 | `hermes model`，或 `config.yaml` | [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) |
| DeepSeek Harness (DSH) | Web UI | `dsh web` → 设置 → 模型 | [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) |
| QwenPaw | CLI / Console | `qwenpaw models config` 或 `http://127.0.0.1:8088/` | [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) |
| Trae / WorkBuddy / 千问 | IDE / 客户端 / APP | 设置 → 模型 → 添加模型 | [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)、[接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)、[千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) |
| Grok Build（原 Cursor）/ Cline / VS Code / ZCode / Cherry Studio / Chatbox | IDE / 插件 / 客户端 | 自定义模型（OpenAI Compatible 或 Anthropic） | [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) |

未列出的工具按 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) 手动填写协议与 Base URL。

## 关键参数

### Base URL 与 API Key 必须配套

三种计费方案的凭证与地址相互隔离，详见 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)。

| 计费方案 | API Key | OpenAI 兼容 Base URL | Anthropic 兼容 Base URL |
| --- | --- | --- | --- |
| Token Plan（个人版/团队版） | `sk-sp-` 开头，仅生成时完整显示一次 | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | Coding Plan 专属 Key | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 按量计费 | 百炼 API Key（`sk-` 开头） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

- 按量计费需将 `{WorkspaceId}` 替换为真实 Workspace ID，且 API Key 与 Base URL 必须同地域（示例均为华北2 北京）。
- Base URL 只填到上表所示层级，**不要追加 `/chat/completions`**（VS Code 的 `models[].url` 例外，需填完整 URL）。
- 混用会走按量计费通道产生扣费，或返回 401/403。

> **注意**：[接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 中按量计费给出的地址为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，而各工具文档（如 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)、[Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)）统一使用带 `{WorkspaceId}` 的 `maas.aliyuncs.com` 域名。新接入建议以工具文档中的 Workspace 域名为准。

> **注意**：Anthropic 协议地址在不同文档中写法不同：[接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 与 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 使用 `/apps/anthropic`，而 [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)、[Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) 的 `@ai-sdk/anthropic` 配置使用 `/apps/anthropic/v1`（SDK 自行拼接路径）。按工具文档给出的写法填写，不要自行增删 `/v1`。

### 模型 ID

- Token Plan：可填 `auto`（自动路由），或填写个人版/团队版支持列表中的文本生成模型，如 `qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`。
- 按量计费：例如 `qwen3.8-max`、`qwen3.8-flash`。
- Coding Plan：例如 `qwen3.7-plus`。
- 模型名区分大小写，不带额外前后缀，会原样作为请求中的 `model` 参数发送。

### 上下文与输出长度

以 `qwen4-max` 为例（见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)、[OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)）：

- 上下文长度 1M Token；非思考模式最大输出 131,072 Token，思考 + 最终回答合计最大 262,144 Token。
- 默认 `reasoning_effort=high`、`thinking_budget=131072`。
- Claude Code 建议 `CLAUDE_CODE_MAX_CONTEXT_TOKENS=983616`；长输出被截断时设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。
- 配置文件中 `auto` 的 `limit.output` / `maxTokens` 常写为 `393216`，`qwen3.8-max` 为 `131072`。

> **注意**：`auto` 在 OpenCode/OpenClaw 配置中的输出上限标为 393,216，而 `qwen4-max` 单模型标为 262,144，两者不一致。实际可用输出以路由到的具体模型规格为准，输入与输出 Token 之和不得超过模型上下文长度。

## 使用方式

### 方式一：内置 provider（推荐）

多数工具已预置百炼供应商与模型目录，只需选择计费方案并粘贴 API Key：

- Qoder：设置 → 模型 → 添加模型 → 供应商「阿里云百炼 - 中国」→ 校验并添加。
- OpenCode / Kilo CLI：`/connect` → `Alibaba Token Plan (China)` / `Alibaba (China)` / `Alibaba Coding Plan (China)`，再 `/models` 选模型。
- OpenClaw：`openclaw plugins install @openclaw/qwen-provider`，然后 `openclaw onboard --auth-choice qwen-token-plan-cn`。
- Hermes Agent：`hermes model` → `Qwen` → `Alibaba Cloud (Token Plan, China)`（provider 列表自 v2026.8.31 起包含百炼）。
- DSH：`dsh web` → 设置 → 模型，Token Plan 个人版 provider 为 `qwen-token-plan-individual-cn`，团队版为 `qwen-token-plan-cn`。

> **注意**：工具内置目录中的模型可能多于当前套餐实际支持范围（[Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) 明确说明），可用模型以套餐支持列表为准，否则会报「模型不存在」。

### 方式二：自定义模型表单

在工具中选择「自定义模型 / OpenAI Compatible」，填写 API 格式、Base URL、API Key、模型 ID。例如 [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)：API 格式选「兼容 OpenAI」，请求地址填 Token Plan 的 `compatible-mode/v1` 地址。[接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) 保存后可用「测试连接」验证连通性。

### 方式三：配置文件

| 工具 | 配置文件路径 |
| --- | --- |
| Codex | `~/.codex/config.toml`（Windows：`C:\Users\<用户名>\.codex\config.toml`），模型元数据 `~/.codex/model-catalog.local.json` |
| Qwen Code | `~/.qwen/settings.json`（Windows：`C:\Users\<用户名>\.qwen\settings.json`） |
| OpenCode | `~/.config/opencode/opencode.json` |
| Kilo CLI | `~/.config/kilo/config.json` |
| OpenClaw | `~/.openclaw/openclaw.json` |
| Hermes Agent | `~/.hermes/config.yaml`（Windows：`%LOCALAPPDATA%\hermes\config.yaml`） |
| DSH | `~/.dsh/profiles/web/cordis.patch.yml` |
| QwenPaw | `~/.qwenpaw.secret/providers/custom/<provider-id>.json` |
| VS Code | `chatLanguageModels.json` |

Claude Code（Token Plan，环境变量仅对当前终端生效）：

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

Codex（Token Plan，`~/.codex/config.toml`）：

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

Hermes Agent（Token Plan，OpenAI 兼容协议）：

```yaml
model:
  default: auto
  provider: custom
  base_url: https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
  api_key: YOUR_API_KEY
```

OpenClaw / DSH 等增量配置文件只更新 `models`、`agents`、`gateway` 等对应字段，**不要全量替换已有配置**。

### 验证

| 工具 | 验证命令 |
| --- | --- |
| Claude Code | `claude -p "你好"` |
| Codex | `codex exec "你好"` |
| Qwen Code | `qwen -p "你好"` |
| OpenCode / Kilo CLI | `opencode run "你好"` / `kilo run "你好"` |
| OpenClaw | `openclaw models list --provider qwen-token-plan`；`openclaw agent --model qwen-token-plan/qwen3.8-max --message "只回复 ok"` |
| Hermes Agent | `hermes chat -q "你好"` |
| QwenPaw | `qwenpaw task -i "你好"`（返回 `status: success`） |

GUI 类工具在模型选择器中选中新增模型并发送一条消息，收到回复即接入成功。

## 限制和注意事项

### 使用范围限制

据 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)，Token Plan 个人版/团队版与 Coding Plan **仅限在 AI 编程工具和 OpenClaw 类型 Agent 中使用**，不支持：

- 工作流/自动化平台：Dify、n8n、Coze 等；
- API 测试工具：Postman、Insomnia 等；
- 自定义应用程序：自动化脚本、应用后端直接调用 API。

超范围使用可能被视为违规或滥用，导致订阅暂停或 API Key 被封禁。

> **注意**：上述范围声明与文档集中同时提供 [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)、[Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)、[Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) 等通用聊天客户端接入指南存在口径差异。以官方明确列出的工具文档为可接入清单，未列出的客户端/平台不要自行套用套餐 Key。

### 协议与版本限制

- **Codex + Coding Plan**：Coding Plan 使用 Chat Completions API，需 `wire_api = "chat"`，并安装 Codex 0.93.0 或更早版本（`npm install -g @openai/codex@0.93.0`）；Token Plan/按量计费用 `wire_api = "responses"`。
- **WorkBuddy 自定义模型**：仅支持 OpenAI 兼容的 Chat Completions 协议，不支持 Responses API 与 Anthropic 协议。
- **千问 Go**：仅支持 Token Plan（个人版/团队版），不支持按量计费与 Coding Plan；手机 APP 需 7.1.2 及以上版本。
- **VS Code**：`apiType` 为 `chat-completions`、`vendor` 为 `customendpoint`，`models[].url` 需填完整 `/chat/completions` 地址；`apiKey` 使用向导生成的安全输入引用，不要写明文；保存后需重启 VS Code。组织策略可能限制 BYOK，需管理员开启 *Bring Your Own Language Model Key in VS Code*。
- **Codex 模型元数据**：不配置 `model-catalog.local.json` 时仍可调用 `config.toml` 中的模型，但启动会提示 `Model metadata ... not found`，且无法用 `codex -m` 或 `/model` 切换模型。

### 常见错误

| 现象 | 排查方向 |
| --- | --- |
| 401 / 403 / 鉴权失败 | API Key 与计费方案不匹配；Key 复制不完整或含空格；按量计费 Key 与 Base URL 不同地域；订阅过期 |
| 模型不存在 | 模型 ID 不属于所选方案的支持列表，或大小写/前后缀不一致 |
| 404 / 端点不存在 | Base URL 误加 `/chat/completions`（ZCode、WorkBuddy 等只填 Base URL） |
| 模型未出现在选择器 | 未保存或未启用模型条目；VS Code 需重启 |
| 长输出被截断 | 调整 `CLAUDE_CODE_MAX_OUTPUT_TOKENS` 等输出上限参数 |
| RAM 子账号无权限 | 需授予模型调用权限，参见业务空间/权限管理文档 |

错误码详情按方案查阅：Token Plan 常见问题、按量计费错误码、Coding Plan 常见问题（各工具文档「错误码」章节均给出入口）。

### 其他

- 按量计费购买节省计划或资源包后自动生效，接入方式不变，费用按抵扣顺序自动抵扣。
- Grok Build（原 Cursor）与 Cline 可通过安装百炼 CLI（`npm install -g bailian-cli`，需 Node.js 18+）注册 Skill，在对话中调用百炼能力；Skill 目录分别为 `~/.cursor/skills/bailian-cli/`、`~/.cline/skills/bailian-cli/`。
- 名称对照：DSH = DeepSeek Harness；Grok Build 原名 Cursor（Cursor / Cursor IDE / Cursor AI 均为旧称）。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)



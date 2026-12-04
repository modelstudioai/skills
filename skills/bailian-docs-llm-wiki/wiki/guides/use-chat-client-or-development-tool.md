# use chat client or development tool

本页汇总在第三方 AI 编程工具、Agent 与聊天客户端中接入阿里云百炼模型的通用方法，覆盖 Token Plan（个人版/团队版）、Coding Plan 和按量计费三种方案。核心是三件事配套：选对协议（OpenAI / Anthropic 兼容）、填对 Base URL、用对应方案的专属 API Key。各工具的图形界面、CLI 与配置文件写法差异较大，但底层参数一致，可先读本页再查具体工具文档。

## 支持的工具与接入形态

| 类别 | 工具 | 主要接入方式 |
| --- | --- | --- |
| IDE / 桌面端 | [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)、[Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)、Trae、ZCode、VS Code | 设置 → 模型 → 添加自定义模型 |
| CLI / Agent | Claude Code、Codex、Qwen Code、OpenClaw、Hermes Agent、OpenCode、Kilo CLI、DeepSeek Harness、QwenPaw | 环境变量、`/connect`、`onboard`、配置文件 |
| 聊天客户端 | Cherry Studio、Chatbox、WorkBuddy、千问（千问Go） | 自定义供应商 + OpenAI 兼容地址 |

完整清单见 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 与 [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)。未列出的工具按 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) 手动填写即可。

> **注意**：Cursor 已更名为 Grok Build，文档中的 "Cursor Settings" 对应新版 "Grok Build Settings"；旧教程里的名称仍可用，但界面路径以新版为准。

## 关键参数：协议、Base URL 与 API Key

三种计费方案的凭证与地址**相互隔离，必须配套使用**。

| 方案 | API Key 特征 | OpenAI 兼容 Base URL | Anthropic 兼容 Base URL |
| --- | --- | --- | --- |
| Token Plan | `sk-sp-` 开头 | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | Coding Plan 专属 Key | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| 按量计费 | 百炼 Key（`sk-` 开头） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

要点：

- Token Plan API Key 仅在生成时完整显示一次，需及时保存。
- 按量计费的 `{WorkspaceId}` 必须替换为真实 Workspace ID，且 API Key 与 Base URL 同地域（示例均为华北2 北京）。
- 多数工具只填 Base URL，**不要追加 `/chat/completions`**；VS Code 的 Custom Endpoint 例外，`models[].url` 需要完整路径。
- 部分基于 `@ai-sdk/anthropic` 的工具（OpenCode、Kilo CLI）Anthropic 地址写作 `.../apps/anthropic/v1`，由 SDK 拼接路径，与通用表格不冲突。

> **注意**：[接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 的通用配置表把 Coding Plan 的 Base URL 简写为 `https://coding.dashscope.aliyuncs.com/v1`，而 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 等工具实际使用 `.../apps/anthropic`。按协议选择地址，不要照抄单一表格。

> **注意**：买了 Token Plan 却填百炼 API Key（或其他方案的 Base URL），请求会走按量计费通道产生扣费，或返回 401/403。这是最常见的接入故障。

## 支持的模型与上下文参数

Token Plan 常用文本生成模型（以千问Go面板为例）：

| 模型 | 定位 |
| --- | --- |
| Qwen4-Max | 旗舰，复杂推理与编程 |
| Qwen3.8-Max | 复杂推理与编程 |
| Qwen3.8-Flash | 快速、低成本 |
| Qwen3.7-Max | 复杂推理 |
| Qwen3.7-Plus | 性能与成本均衡 |
| Qwen3.6-Flash | 快速、低成本 |

- `auto`：Token Plan 提供的自动路由模型标识，多数 CLI 默认使用它作为主模型与 subagent 模型。
- qwen4-max 上下文 1M Token；非思考模式最大输出 131,072 Token，思考 + 回答合计最大 262,144 Token；默认 `reasoning_effort=high`、`thinking_budget=131072`。
- 按量计费示例常用 `qwen3.8-max` / `qwen3.8-flash`；Coding Plan 示例常用 `qwen3.7-plus`。
- 工具内置目录中的模型可能多于套餐实际支持范围，**以套餐支持列表为准**；模型 ID 区分大小写，不带前后缀。

> **注意**：不同工具对同一模型声明的输出上限不一致（如 OpenCode 配置中 `auto` 为 393216、`qwen4-max` 为 262144、`qwen3.8-max` 为 131072）。这些是客户端侧的保守声明值，实际能力以模型规格为准；输入与输出 Token 之和不得超过上下文长度。

## 使用方式

### 1. 图形界面（自定义模型）

适用于 Trae、Cherry Studio、Chatbox、Cline、WorkBuddy、ZCode、Grok Build 等：进入模型设置 → 添加供应商/自定义模型 → 选择 OpenAI 兼容（或 Anthropic）→ 填 Base URL、API Key、模型 ID → 保存并测试连接。部分工具（Qoder、Qwen Code、OpenCode、Kilo CLI、QwenPaw、DeepSeek Harness）已内置百炼 provider，直接选 "Alibaba Cloud Model Studio / Alibaba Token Plan (China)" 并粘贴 Key 即可。

### 2. CLI 环境变量（Claude Code）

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

环境变量仅对当前终端生效，需持久化时改用配置文件。长输出被截断可设 `CLAUDE_CODE_MAX_OUTPUT_TOKENS=131072`。验证：`claude -p "你好"`。

### 3. 配置文件（Codex）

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

不配置 `model-catalog.local.json` 时仍可调用，但启动会提示 `Model metadata ... not found`，且无法用 `codex -m` / `/model` 切换模型。详见 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)。

> **注意**：Coding Plan 走 Chat Completions（`wire_api = "chat"`），Codex 新版默认 Responses API，需降级安装 `npm install -g @openai/codex@0.93.0`。Token Plan 与按量计费不受此限制。

### 4. 交互式命令

- OpenCode / Kilo CLI：`/connect` 选服务商 → `/models` 选模型 → `opencode run "你好"`。
- OpenClaw：`openclaw plugins install @openclaw/qwen-provider`，再 `openclaw onboard --auth-choice qwen-token-plan-cn`。
- Hermes Agent：`hermes model` 选 `Qwen > Alibaba Cloud (Token Plan, China)`；provider 列表自 v2026.8.31 起内置百炼，旧版本改配置文件。
- QwenPaw：`qwenpaw models config`，或访问 Console `http://127.0.0.1:8088/`。
- DeepSeek Harness：`dsh web`（默认 `http://127.0.0.1:3080`），Token Plan 用内置 provider（个人版 `qwen-token-plan-individual-cn`、团队版 `qwen-token-plan-cn`），按量计费与 Coding Plan 需用"自定义模型 API"。

### 5. 验证

统一做法是发一条最短消息确认链路：`claude -p "你好"`、`codex exec "你好"`、`qwen -p "你好"`、`hermes chat -q "你好"`、`kilo run "你好"`、`qwenpaw task -i "你好"`（返回 `status: success`）。GUI 工具在模型选择器中选中新增模型后发送消息即可。

## 限制与注意事项

**使用范围限制**：Token Plan 个人版、团队版和 Coding Plan 仅限在 AI 编程工具及 OpenClaw 类 Agent 中使用。以下场景不支持：

- 工作流/自动化平台（Dify、n8n、Coze 等）
- API 测试工具（Postman、Insomnia 等）
- 自定义应用程序、自动化脚本、应用后端直连 API

超范围调用可能被判定为违规滥用，导致订阅暂停或 API Key 封禁。详见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)。

**协议限制**：WorkBuddy 的自定义模型仅支持 OpenAI 兼容 Chat Completions，不支持 Responses API 与 Anthropic 协议；千问Go 仅支持 Token Plan，且 APP 需 7.1.2 及以上版本。

**常见错误排查**：

| 现象 | 排查方向 |
| --- | --- |
| 401 / 403 / 鉴权失败 | Key 与方案不匹配；Key 复制不全或含空格；按量计费 Key 与地域不一致；订阅过期 |
| 模型不存在 | 模型 ID 与方案支持列表不符，或大小写/前后缀错误 |
| 404 / 端点不存在 | Base URL 误加 `/chat/completions` |
| 模型不出现在选择器 | 未开启启用开关、未保存；VS Code 需重启 |
| RAM 子账号无权限 | 需授予业务空间内模型调用权限 |
| VS Code BYOK 被禁用 | 联系 Copilot Business/Enterprise 管理员放开策略 |

**其他**：按量计费购买节省计划或资源包后自动生效，接入方式不变，无需更换 Key 或地址。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)




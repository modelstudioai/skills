# use chat client or development tool

阿里云百炼支持通过主流 AI 编程客户端（如 Qoder、Claude Code、Qwen Code 等）和开发工具（如 CLI、VS Code、Cursor）接入模型服务。所有接入均基于 OpenAI Chat Completions 或 Anthropic Messages 兼容协议，需按所选计费方案（[Token](../concepts/token.md) Plan / 按量计费 / Coding Plan）配置对应 API Key 与 Base URL。配置后即可在对话、代码补全、Agent 执行等场景中调用百炼大模型。

## 支持的模型/功能

百炼模型在不同客户端中支持的模型 ID 和能力保持一致，但具体可用范围受计费方案约束：

- **[Token](../concepts/token.md) Plan**：支持 `qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash` 等全系列文本生成模型；部分客户端（如 [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)）还支持 `auto` 模型自动路由。  
- **按量计费**：支持 `qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max` 等主流模型，需通过 Workspace ID 构造 Base URL；[Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) 明确指出 provider 列表中的模型可能多于当前套餐支持的模型，实际可用模型以套餐文档为准。  
- **Coding Plan**：仅支持 `qwen3.7-plus` 及部分兼容模型（如 `qwen3.7-max`），且必须使用专用 API Key 和 `https://coding.dashscope.aliyuncs.com/v1` 地址；[Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) 特别注明 Coding Plan 需安装 `@openai/codex@0.93.0` 或更早版本。

> **注意**：[千问 (Qwen Office Assistant)](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) 明确声明“仅支持 [Token](../concepts/token.md) Plan（个人版和团队版），不支持按量计费或 Coding Plan”，与其他工具（如 Qoder、Claude Code）的多方案支持存在矛盾。该限制为千问 APP 特定约束，非平台通用规则。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `API Key` | 计费方案专属密钥，不可跨方案混用 | Token Plan：`tp-xxx`；按量计费：`sk-xxx`；Coding Plan：`cp-xxx` |
| `Base URL` | 协议入口地址，区分 OpenAI 兼容（`/compatible-mode/v1`）与 Anthropic 兼容（`/apps/anthropic`） | Token Plan OpenAI：`https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`；按量计费 Anthropic：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| `Model ID` | 请求中 `model` 字段值，须与套餐支持列表完全一致（区分大小写） | `qwen4-max`, `qwen3.8-flash`, `auto` |
| `Context Window` | 模型上下文长度上限（Token 数），`qwen4-max` 达 1M Token | `1000000`（见 [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) 配置示例） |
| `max_output_tokens` | 单次响应最大输出长度，受模型与协议限制 | `qwen4-max` 在思考模式下合计可达 262144 Token（见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 说明） |

## 使用方式

### 1. 客户端图形界面配置（推荐）
- **Qoder / Trae / WorkBuddy / Cherry Studio / Cursor / Chatbox / ZCode**：进入设置 → 模型 → 添加自定义模型，填写 Base URL、API Key、Model ID。
- **千问**：工作助理 → 添加模型 → 粘贴 Token Plan API Key → 选择模型（仅限 Token Plan）。
- **DeepSeek Harness**：设置 → 模型 → 添加模型提供商；Token Plan 使用内置 provider（如 `qwen-token-plan-cn`），按量计费/Coding Plan 使用自定义 API。

### 2. CLI 工具交互式配置
- **Qwen Code / OpenCode / Kilo CLI / QwenPaw / Cline**：运行命令（如 `qwen`, `/connect`）后按提示选择计费方案并输入 API Key。
- **Hermes Agent**：运行 `hermes model`，选择 `Qwen` > 对应 provider（如 `Alibaba Cloud (Token Plan, China)`）。
- **Claude Code**：需手动设置环境变量（如 `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`）。

### 3. 配置文件手动编辑
- **Codex**：编辑 `~/.codex/config.toml`，配置 `[model_providers.Token_Plan]` 等区块。
- **Qwen Code / OpenCode / Kilo CLI / QwenPaw / Hermes Agent**：分别写入 `~/.qwen/settings.json`、`~/.config/opencode/opencode.json`、`~/.config/kilo/config.json`、`~/.qwenpaw.secret/providers/custom/<id>.json`、`~/.hermes/config.yaml`。
- **通用原则**：所有配置文件均需替换 `YOUR_API_KEY`，按量计费需替换 `{WorkspaceId}` 为真实值。

## 限制和注意事项

- **方案隔离性**：Token Plan、按量计费、Coding Plan 的 API Key **完全不通用**，混用将导致 `401 Unauthorized` 错误（见 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)、[Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) 常见问题）。
- **地域一致性**：按量计费的 API Key 与 Base URL 必须同属华北2（北京）地域；Workspace ID 错误或 Key 地域不匹配是 `401` 主要原因（见 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)、[Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) 说明）。
- **协议兼容性**：WorkBuddy 明确要求“自定义模型仅支持 OpenAI 兼容的 Chat Completions 协议，不支持 Responses API 与 Anthropic 协议”；而 Claude Code、OpenClaw 等则明确支持 Anthropic 协议（`/apps/anthropic`）。客户端能力差异需按文档确认。
- **工具类型限制**：Token Plan 个人版/团队版及 Coding Plan **禁止用于工作流平台（Dify/n8n/Coze）、API 测试工具（Postman）或自定义应用后端调用**；违规使用可能导致订阅暂停或 API Key 封禁（见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)）。
- **模型名称校验**：`404 Model not found` 类错误通常因模型 ID 拼写错误或未在套餐支持列表中（见 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)、[Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) 常见问题）。

## 来源文档

- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)
- [Cursor](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)



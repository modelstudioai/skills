# use chat client or development tool

阿里云百炼支持通过主流 AI 编程客户端（如 Qoder、Qwen Code、Claude Code）及通用开发工具（如 VS Code、Cursor、Cherry Studio）接入模型服务。所有接入均基于 OpenAI Chat Completions 或 Anthropic Messages 兼容协议，需按计费方案（Token Plan / 按量计费 / Coding Plan）获取对应 API Key 并配置正确的 Base URL 与模型 ID。

## 支持的模型/功能

- **核心模型**：Qwen4-Max、Qwen3.8-Max、Qwen3.8-Flash、Qwen3.7-Max、Qwen3.7-Plus 等文本生成模型；部分工具（如 [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)、[QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)）还支持 `auto` 模型路由。
- **[多模态能力](../concepts/multimodal.md)**：Qwen4-Max 和 Qwen3.8-Max 支持图像输入（需客户端显式启用 vision 能力），上下文窗口最高达 1,000,000 tokens（见 [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) 文档）。
- **协议支持**：
  - OpenAI 兼容：`/compatible-mode/v1/chat/completions`（推荐用于 Token Plan、Coding Plan 及多数 CLI 工具）
  - Anthropic 兼容：`/apps/anthropic/v1/messages`（用于 Claude Code、OpenClaw 等强调 reasoning 的场景）
- **高级功能**：思考模式（reasoning）、可调 `thinking_effort`（如 `low`/`medium`/`high`）、自定义 `max_output_tokens`（最大输出 token 数上限）。

> **注意**：[千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) 工作助理明确不支持按量计费或 Coding Plan，仅限 Token Plan；而 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) 明确指出 Token Plan 个人版/团队版和 Coding Plan **不支持**工作流平台（Dify/n8n/Coze）、API 测试工具（Postman）及自定义后端应用——此类调用可能被封禁。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `base_url` | 协议入口地址，必须与计费方案严格匹配 | Token Plan: `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`<br>按量计费: `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`<br>Coding Plan: `https://coding.dashscope.aliyuncs.com/v1` |
| `api_key` | 方案专属密钥，**不可混用** | Token Plan API Key、百炼 API Key、Coding Plan API Key（三者互不通用） |
| `model` | 模型 ID，区分大小写且须完全匹配 | `qwen4-max`, `qwen3.8-flash`, `auto` |
| `max_output_tokens` | 输出长度限制（非全局默认，需客户端显式设置） | `131072`（qwen4-max 思考+最终回答合计上限为 262144） |
| `reasoning_effort` | 控制推理深度（仅 Anthropic 协议支持） | `high`, `medium`, `low` |

> **注意**：[Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 文档中明确指出 `qwen4-max` 的上下文长度为 1M Token，但非思考模式最大输出为 131,072 Token；而 [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) 配置示例中 `qwen4-max` 的 `limit.output` 设为 `262144` —— 此处存在矛盾，应以 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 的官方说明为准（即 262144 为思考+最终回答总和上限）。

## 使用方式

1. **获取凭证**：按所选方案访问控制台获取 API Key：
   - Token Plan 个人版：[创建或查看 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)
   - Token Plan 团队版：[分配坐席并获取 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/members/list)
   - 按量计费：[百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key?spm=5176.28197581.0.0.307f29a4lC7Vbh)
   - Coding Plan：[Coding Plan API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan)

2. **配置客户端**（三类典型路径）：
   - **图形界面**：在设置 → 模型 → 添加自定义模型中填写 `base_url`、`api_key`、`model`（如 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)、[Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)）。
   - **CLI 交互式**：运行工具命令（如 `qwen`、`hermes model`、`kilo`），按提示选择提供商、粘贴 Key、选择模型（如 [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)、[Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)）。
   - **配置文件**：编辑 `~/.config/tool/config.json` 或 `~/.tool/config.yaml`，写入 provider、base_url、env_key 等字段（如 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)、[Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)）。

3. **验证连接**：发送测试请求（如 `qwen -p "你好"`、`hermes chat -q "你好"`），确认返回有效响应。

## 限制和注意事项

- **地域强绑定**：按量计费的 `base_url` 中 `{WorkspaceId}` 必须与 API Key 所属地域一致（如华北2北京），否则返回 `401 Unauthorized`（见 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) 和 [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) 常见问题）。
- **模型可用性**：客户端显示的模型列表可能超出套餐实际支持范围（如 [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) 说明），务必核对对应方案的[支持模型文档](../../token-plan-personal/token-plan-personal-overview.md#tppo-h-models)。
- **协议兼容性**：[WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) 明确声明“仅支持 OpenAI 兼容的 Chat Completions 协议，不支持 Responses API 与 Anthropic 协议”，而 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 则强制要求 Anthropic 协议 —— 选择前需确认工具协议支持。
- **安全实践**：VS Code 等工具要求通过安全引用管理 `apiKey`（而非明文写入配置文件），详见 [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) 文档。

## 来源文档

- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)
- [Cursor](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)



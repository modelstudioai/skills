# use chat client or development tool

阿里云百炼支持通过主流 AI 编程客户端（如 Qoder、千问、Claude Code 等）和开发工具（如 CLI、VS Code、Cursor 等）接入，无需直接调用 HTTP API。所有接入均基于 OpenAI Chat Completions 或 Anthropic Messages 兼容协议，按计费方案（Token Plan / 按量计费 / Coding Plan）区分认证方式与端点地址。

## 支持的模型/功能

- **通用文本生成模型**：Qwen4-Max、Qwen3.8-Max、Qwen3.8-Flash、Qwen3.7-Max、Qwen3.7-Plus、Qwen3.6-Flash 等，具体支持范围依计费方案而异。例如，[千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) 仅支持 Token Plan 模型（如 `Qwen3.8-Max`），不支持按量计费或 Coding Plan；而 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 同时支持全部三种方案，并为不同模型预设了默认 `ANTHROPIC_DEFAULT_*_MODEL`。
- **多模态能力**：Qwen4-Max 和 Qwen3.8-Max 支持图像输入（`input: ["text", "image"]`），但需客户端显式启用（如 [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) 的 `modalities` 配置）。
- **思考模式（Reasoning）**：部分客户端（如 Claude Code、OpenCode）支持 `reasoning_effort` 参数控制推理深度；Qwen4-Max 在思考模式下最大输出可达 262,144 tokens，非思考模式为 131,072 tokens。
- **协议兼容性**：所有工具均支持 OpenAI 兼容协议（`/compatible-mode/v1` 或 `/v1`）；部分工具（如 Claude Code、OpenCode、ZCode）额外支持 Anthropic 协议（`/apps/anthropic`）。

> **注意**：[千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) 明确声明“仅支持 Token Plan”，而其他多数工具（如 Qwen Code、Codex、Trae）均支持全部三种计费方案。该限制是客户端侧策略，非平台能力缺失。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `API Key` | 计费方案专属密钥，**不可混用**。Token Plan、按量计费、Coding Plan 的 API Key 互不通用。 | `sk-xxx-tokenplan-personal`（Token Plan 个人版）<br>`sk-xxx-dashscope`（按量计费）<br>`sk-xxx-coding`（Coding Plan） |
| `Base URL` | 必须与 API Key 方案严格匹配：<br>- Token Plan：`https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`<br>- 按量计费：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`（需替换 `{WorkspaceId}`）<br>- Coding Plan：`https://coding.dashscope.aliyuncs.com/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| `Model ID` | 必须与所选方案支持的模型列表一致。错误填写（如在 Token Plan 中填 `qwen3.7-max`）将导致 `404 Model not found`。 | `auto`, `qwen4-max`, `qwen3.8-flash` |
| `Context Window` | 多数工具允许配置上下文长度，但实际生效受模型规格约束（如 Qwen4-Max 上下文为 1M tokens）。客户端配置超出模型上限将被服务端截断。 | `1000000`（Qwen4-Max） |

## 使用方式

1. **获取 API Key**：根据计费方案访问对应控制台页面：
   - Token Plan 个人版：[创建或查看 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)
   - Token Plan 团队版：[分配坐席并获取 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/members/list)
   - 按量计费：[百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)
   - Coding Plan：[Coding Plan API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan)

2. **配置客户端**：
   - **GUI 工具**（Qoder、千问、Trae、WorkBuddy 等）：进入设置 → 模型 → 添加自定义模型，填写 Base URL、API Key、Model ID。
   - **CLI 工具**（Qwen Code、Codex、Kilo CLI 等）：运行交互命令（如 `qwen`、`codex exec`）或编辑配置文件（如 `~/.codex/config.toml`）。
   - **IDE 插件**（VS Code、Cursor、Cherry Studio）：通过设置向导或手动编辑 `chatLanguageModels.json` / `settings.json`。

3. **验证连接**：发送测试消息（如 `"你好"`），确认收到模型响应。若失败，优先检查 API Key 与 Base URL 是否匹配、模型 ID 是否在套餐支持列表中。

## 限制和注意事项

- **工具类型限制**：Token Plan 个人版、团队版及 Coding Plan **仅限用于 AI 编程工具和 OpenClaw 类 Agent**，明确禁止用于工作流平台（Dify、Coze）、API 测试工具（Postman）或自定义应用后端调用。违规使用可能导致订阅暂停或 API Key 封禁 [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)。
- **地域一致性**：按量计费的 API Key 与 Base URL 必须同属一个地域（如华北2 北京）。使用北京地域的 Workspace ID 时，API Key 也必须从北京控制台获取，否则返回 `401 Unauthorized`。
- **协议路径规范**：Base URL **不得包含 `/chat/completions` 后缀**（如 ZCode、WorkBuddy 文档特别强调）。客户端会自动拼接该路径；手动添加将导致 `404`。
- **模型元数据缺失提示**：部分工具（如 Codex）在未配置 `model-catalog.local.json` 时会提示 `Model metadata ... not found`，但不影响基础调用。该提示可忽略，或按 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) 文档补充元数据以支持模型切换。
- **版本兼容性**：千问 APP 需升级至 7.1.2+ 才支持 Token Plan 功能；Coding Plan 在 Codex 中需安装 `@openai/codex@0.93.0` 或更早版本。

## 来源文档

- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)
- [Cursor](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)



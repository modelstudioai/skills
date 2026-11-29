# use chat client or development tool

阿里云百炼支持通过主流 AI 编程客户端与开发工具接入，无需直接调用 REST API。所有工具均基于 OpenAI Chat Completions 或 Anthropic Messages 协议兼容层工作，配置核心为三要素：API Key、Base URL 和模型 ID。本文档汇总各工具通用接入逻辑，并明确关键参数、限制与注意事项。

## 支持的模型/功能

百炼在第三方工具中支持的模型取决于所选计费方案：
- **Token Plan（个人版/团队版）**：支持 `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max` 等文本生成模型；部分工具（如 [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)）还支持图像输入（`input: ["text", "image"]`）。
- **按量计费**：支持 `qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max` 等，需使用 Workspace ID 构造 Base URL；[Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) 明确指出 provider 列表中的模型可能多于套餐实际支持范围，应以[官方模型列表](../../model-user-guide/get-started-with-models/models.md)为准。
- **Coding Plan**：仅支持 `qwen3.7-plus` 及少数指定模型，且要求使用 `https://coding.dashscope.aliyuncs.com/v1` 地址；[Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) 特别注明 Coding Plan 需安装 `@openai/codex@0.93.0` 或更早版本。

> **注意**：千问工作助理**仅支持 Token Plan**，明确不支持按量计费或 Coding Plan，详见 [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwen-office-assistant.md) 文档。

## 关键参数

所有接入均依赖以下三个核心参数，其值随计费方案严格对应：

| 参数 | Token Plan | 按量计费 | Coding Plan |
|------|------------|----------|-------------|
| **API Key** | 从 [Token Plan 控制台](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 获取（个人版/团队版独立入口） | 从 [百炼 API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 获取，需与 Workspace ID 同地域（如华北2北京） | 从 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取 |
| **Base URL (OpenAI)** | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`（`{WorkspaceId}` 必须替换） | `https://coding.dashscope.aliyuncs.com/v1` |
| **Base URL (Anthropic)** | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |
| **模型 ID** | `auto`, `qwen4-max`, `qwen3.8-max` 等（见 [Token Plan 支持的模型](../token-plan-personal/token-plan-personal-overview.md#tppo-h-models)） | `qwen3.8-max`, `qwen3.8-flash` 等（见 [OpenAI 兼容接口支持的模型](../../model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md#7f9c78ae99pwz)） | `qwen3.7-plus`（见 [Coding Plan 支持的模型](../../coding-plan-guide/coding-plan.md)） |

> **注意**：多个文档（如 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)、[ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)）强调 Base URL **不可追加 `/chat/completions`**，否则将导致 404 错误；而 [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) 的向导则要求填写完整 `url`（含路径），此为工具特例，非通用规则。

## 使用方式

接入流程高度统一，分为四步：
1. **获取凭证**：根据方案访问对应控制台链接获取 API Key；
2. **配置端点**：在工具设置中选择“自定义模型”或“OpenAI 兼容”，填入上述 Base URL 和 API Key；
3. **指定模型**：输入模型 ID（如 `qwen3.8-max`），确保与方案匹配；
4. **验证调用**：发送测试消息（如 `qwen -p "你好"` 或 Web UI 中输入“你好”），收到响应即成功。

CLI 工具（如 Qoder CLI、Kilo CLI、QwenPaw）普遍支持交互式 `/connect` 命令简化配置；桌面/IDE 工具（如 Trae、DeepSeek Harness）则提供图形化表单，按文档 [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) 所述，需在“自定义”分组中选择模型。

## 限制和注意事项

- **工具类型限制**：Token Plan 个人版、团队版及 Coding Plan **仅限 AI 编程工具与 OpenClaw 类 Agent**，明确禁止用于工作流平台（Dify、Coze）、API 测试工具（Postman）或自定义后端应用，违规可能导致订阅暂停或 Key 封禁（见 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)）。
- **协议与能力差异**：同一模型在不同协议下能力不同。例如，`qwen4-max` 在 Anthropic 协议下支持 `reasoning: true` 与更高输出上限（262,144 tokens），而在 OpenAI 协议下默认无思考模式（见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) 说明）。
- **地域与密钥强绑定**：按量计费的 API Key 与 Workspace ID 必须同属华北2（北京），跨地域使用将返回 401 Unauthorized（见 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) 和 [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) 常见问题）。
- **模型名大小写敏感**：`model` 参数必须与百炼官方模型名完全一致（如 `qwen3.8-max` 不可写作 `Qwen3.8-Max`），否则报错“模型不存在”（见 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) 说明）。

## 来源文档

- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)
- [Cursor](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwen-office-assistant.md)



# use chat client or development tool

本文档面向开发者，说明如何在主流 AI 编程客户端与开发工具中接入阿里云百炼服务。支持通过环境变量、配置文件或图形界面三种方式完成模型配置，核心依赖统一的 API Key 与兼容 OpenAI/Anthropic 协议的 Base URL。所有接入均需匹配计费方案（[Token](../concepts/token.md) Plan / 按量计费 / Coding Plan）对应的凭证与端点。

## 支持的模型/功能

百炼在第三方工具中支持以下三类计费方案的模型接入：

- **[Token](../concepts/token.md) Plan**：支持 `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus` 等文本生成模型；部分工具（如 Codex）还支持 `reasoning_level` 参数调节推理深度 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)。  
- **按量计费**：支持 `qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max` 等标准模型，需配合 Workspace ID 构造 Base URL；不支持 `auto` 模型 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)。  
- **Coding Plan**：仅支持 `qwen3.7-plus` 及其变体，且要求客户端使用 Chat Completions API（非 Responses API），部分工具（如 Codex）明确要求安装 v0.93.0 或更早版本 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)。

> **注意**：千问（Qwen Office Assistant）**仅支持 [Token](../concepts/token.md) Plan**，明确不支持按量计费或 Coding Plan [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwen-office-assistant.md)。此外，Token Plan 个人版、团队版及 Coding Plan **禁止用于工作流平台（Dify/n8n/Coze）、API 测试工具（Postman）或自定义后端应用**，违规使用可能导致订阅暂停 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)。

## 关键参数

所有接入方式均需正确设置以下三类参数，缺一不可：

| 参数类型 | 说明 | 示例值 |
|----------|------|--------|
| **API Key** | 方案专属密钥，**不可混用**：Token Plan、按量计费、Coding Plan 的 Key 互不通用 | `sk-xxx-tokenplan` / `sk-xxx-dashscope` / `sk-xxx-coding` |
| **Base URL** | 必须与 API Key 方案及地域严格匹配；OpenAI 协议用 `/compatible-mode/v1`，Anthropic 协议用 `/apps/anthropic` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`<br>`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic`<br>`https://coding.dashscope.aliyuncs.com/v1` |
| **Model ID** | 必须为百炼官方模型名（区分大小写，无额外前缀/后缀），且必须属于所选方案支持列表 | `qwen4-max`、`qwen3.8-flash`、`qwen3.7-plus` |

> **注意**：按量计费的 Base URL 中 `{WorkspaceId}` **必须替换为真实值**，且该 Workspace ID 所属地域（如华北2）必须与 API Key 创建地域一致；否则将返回 `401 Unauthorized` [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)。

## 使用方式

接入流程高度统一，分为三步：

1. **获取凭证**：按方案从控制台获取对应 API Key（[Token Plan 个人版](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal)、[按量计费](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)、[Coding Plan](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan)）；  
2. **配置端点**：在工具中填写 Base URL 与 Model ID（详见各工具文档）；  
3. **验证调用**：发送测试消息（如 `你好`），确认收到响应即成功。

常见配置入口：
- CLI 工具（如 `codex`、`qwen`、`kilo`）：运行 `/connect` 或 `onboard` 命令交互式配置；  
- GUI 工具（如 Qoder、Trae、Cherry Studio）：进入 **设置 → 模型 → 添加模型**，选择“自定义”或“Alibaba Cloud”提供商；  
- VS Code：执行 `Chat: Manage Language Models` → `Add Models` → `Custom Endpoint`；  
- 配置文件路径（供参考）：  
  - Codex：`~/.codex/config.toml`  
  - Qwen Code：`~/.qwen/settings.json`  
  - Hermes：`~/.hermes/config.yaml`  
  - Kilo CLI：`~/.config/kilo/config.json`

## 限制和注意事项

- **协议限制**：WorkBuddy 明确声明**仅支持 OpenAI Chat Completions 协议**，不支持 Responses API 与 Anthropic 协议 [WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)；  
- **地域强绑定**：按量计费的 API Key 与 Base URL 必须同属一个地域（如华北2），跨地域使用将导致 `401` 错误；  
- **模型可用性**：客户端显示的模型列表可能多于套餐实际支持范围，最终可用模型以各方案文档为准（如 [Token Plan 个人版模型列表](../../raw/token-plan-personal/token-plan-personal-overview.md#tppo-h-models)）；  
- **安全实践**：VS Code 等工具要求通过安全引用管理 API Key，**禁止在配置文件中明文存储**；  
- **错误排查**：`404 Not Found` 多因 Base URL 末尾误加 `/chat/completions`（ZCode 明确要求不追加）；`401 Unauthorized` 首先检查 Key/URL 方案一致性与地域匹配。

## 来源文档

- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)
- [Cursor](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwen-office-assistant.md)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)



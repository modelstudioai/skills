# use chat client or development tool

阿里云百炼支持通过主流 AI 编程客户端与开发工具接入，无需直接调用 REST API。开发者可基于 OpenAI 或 Anthropic 兼容协议，使用 Token Plan、按量计费或 Coding Plan 三种计费方案配置模型。所有工具均要求 API Key 与 Base URL 方案严格匹配，且仅限在允许的客户端类型中使用。

## 支持的模型/功能

百炼在第三方工具中支持以下核心能力：

- **协议兼容性**：全部工具均支持 OpenAI Chat Completions 协议；部分工具（如 Claude Code、OpenClaw、Qwen Code）额外支持 Anthropic Messages 协议。
- **模型覆盖**：
  - `auto`（自动路由）、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash` 等主流 Qwen 系列模型；
  - Token Plan 与 Coding Plan 的可用模型以对应套餐文档为准（见 [Token Plan 个人版支持的模型](../../token-plan-personal/token-plan-personal-overview.md#tppo-h-models) 和 [Coding Plan 支持的模型](../../coding-plan-guide/coding-plan.md)）；
  - 按量计费模型需从 [OpenAI 兼容接口支持的模型](../../model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md#7f9c78ae99pwz) 中选择。
- **高级功能**：部分工具（如 Claude Code、OpenClaw、Qoder CLI）支持 `reasoning_effort`、`thinking_budget`、图像输入等参数；`qwen4-max` 上下文长度达 1M tokens，非思考模式最大输出 131,072 tokens，思考+最终回答合计最大 262,144 tokens [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)。

> **注意**：文档 18（千问）明确说明“仅支持 Token Plan，不支持按量计费或 Coding Plan”，而其他多数工具（如 Qoder、Qwen Code、WorkBuddy）均支持全部三种方案。该限制为产品策略差异，非文档矛盾。

## 关键参数

配置时需准确设置以下关键参数，任一不匹配将导致 401 Unauthorized 或模型不存在错误：

- **API Key**：必须与所选计费方案完全对应，三者互不通用：
  - Token Plan：从 [Token Plan 个人版](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 或 [团队版](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/members/list) 获取；
  - 按量计费：从 [百炼 API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key?spm=5176.28197581.0.0.307f29a4lC7Vbh) 获取；
  - Coding Plan：从 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取。
- **Base URL**（必需）：
  - Token Plan（OpenAI）：`https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`  
  - Token Plan（Anthropic）：`https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic`
  - 按量计费（OpenAI）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`（`{WorkspaceId}` 必须替换为真实值，见 [Regions 文档](../../model-user-guide/get-started-with-models/regions.md#h2_migrate_domain)）
  - Coding Plan（OpenAI）：`https://coding.dashscope.aliyuncs.com/v1`
- **Model ID**：必须与百炼官方模型名**完全一致（区分大小写）**，例如 `qwen3.8-max`，不可添加前缀/后缀；自定义模型设置中若填写错误将报“模型不存在” [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)。
- **协议选择**：ZCode、Cursor、Cherry Studio 等明确要求 Base URL 不追加 `/chat/completions`；VS Code 则需填写完整 endpoint URL [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/vscode-tool-guide.md)。

## 使用方式

接入流程高度统一，分四步完成：

1. **获取凭证**：按计费方案访问对应控制台链接获取 API Key（全部 21 篇文档均强调此步骤，路径一致）；
2. **配置连接**：
   - GUI 工具（Qoder 桌面端、WorkBuddy、Cherry Studio）：进入设置 → 模型 → 添加自定义模型，填入 Base URL、API Key、Model ID；
   - CLI 工具（Qwen Code、Kilo CLI、OpenCode）：运行 `/connect` 或 `qwen` 命令，交互式选择方案并粘贴 Key；
   - 配置文件（Codex、Qwen Code、OpenClaw）：编辑 `~/.codex/config.toml`、`~/.qwen/settings.json` 或 `~/.openclaw/openclaw.json`，写入 provider、base_url、api_key 及 models 字段；
3. **验证连通**：发送测试请求（如 `qwen -p "你好"`、`kilo run "你好"`、或 GUI 中对话框发消息），收到响应即成功；
4. **启用高级功能**（可选）：如需思考模式，需在客户端显式开启 `enable_thinking` 或设置 `reasoning_effort=high`（Claude Code 文档详细说明了该参数对输出长度的影响）。

## 限制和注意事项

- **工具类型限制**：Token Plan、Coding Plan 仅限 AI 编程工具（如 Cursor、Qwen Code）及 OpenClaw 类 Agent 使用；**禁止用于工作流平台（Dify/n8n/Coze）、API 测试工具（Postman）或自定义应用后端**。违规调用可能导致订阅暂停或 API Key 封禁 [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)。
- **地域一致性**：按量计费的 API Key 与 Base URL 必须同属华北2（北京）地域；跨地域使用将返回 401 [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)。
- **模型元数据缺失**：Codex 等工具若未配置 `model-catalog.local.json`，启动时会提示 `Model metadata ... not found`，虽不影响基础调用，但无法通过 `/model` 切换模型 [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)。
- **版本兼容性**：Coding Plan 在 Codex 中需安装 `@openai/codex@0.93.0` 或更早版本；千问 APP 需升级至 7.1.2+ 才支持 Token Plan 模型 [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)。

## 来源文档

- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)
- [Cursor](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwen-office-assistant.md)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)



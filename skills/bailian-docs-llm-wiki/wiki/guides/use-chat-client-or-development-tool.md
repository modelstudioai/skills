# use chat client or development tool

本文档指导开发者将阿里云百炼模型接入主流 AI 编程助手、智能体及聊天客户端。通过配置特定的 Base URL 和 API Key，用户可在 Claude Code、Qoder、Codex 等工具中无缝使用 Token Plan、Coding Plan 或按量付费模式的模型服务。

## 支持的模型与功能

不同计费方案支持不同的模型集合，具体取决于订阅类型：

*   **Token Plan**：支持 Qwen4-Max、Qwen3.8-Max/Flash、Qwen3.7-Max/Plus 等旗舰及均衡型模型。部分工具（如千问 APP）仅支持 Token Plan，不支持其他模式 [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md)。
*   **Coding Plan**：主要支持 `qwen3.7-plus` 等针对代码场景优化的模型。
*   **按量付费**：支持百炼平台通用的文本生成模型，如 `qwen3.8-max`、`qwen3.8-flash` 等。

> **注意**：
> 不同文档中提到的模型版本可能存在迭代差异（例如部分旧文档提及 `qwen3.6-flash`，而新文档推荐 `qwen3.8-flash`）。请以控制台当前显示的可用模型列表为准。此外，Token Plan 个人版与团队版的可用模型范围可能略有不同，需参考各自套餐概览。

## 关键参数配置

接入的核心在于正确匹配 **API Key** 与 **Base URL**。三种计费方案的凭证完全隔离，混用会导致鉴权失败（401/403）或产生非预期的按量扣费。

### 通用 Base URL 对照表

| 协议 | Token Plan (专属) | Coding Plan (专属) | 按量付费 (百炼通用) |
| :--- | :--- | :--- | :--- |
| **OpenAI 兼容** | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://coding.dashscope.aliyuncs.com/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **Anthropic 兼容** | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

*注：按量付费的 `{WorkspaceId}` 需替换为真实的业务空间 ID，且 API Key 必须与地域一致 [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)。*

### API Key 获取方式

*   **Token Plan**：以 `sk-sp-` 开头。个人版在控制台“创建或查看 API Key”获取；团队版需管理员分配坐席后获取。
*   **Coding Plan**：在控制台 Coding Plan 页面获取专属 API Key。
*   **按量付费**：使用标准的百炼 API Key（通常以 `sk-` 开头），在模型设置页面获取。

## 使用方式

大多数现代 AI 开发工具支持通过环境变量或配置文件进行接入。以下是几种典型场景的配置示例：

### 1. CLI 工具与环境变量 (以 Claude Code 为例)

对于支持环境变量的 CLI 工具，可直接导出相关参数。Claude Code 同时支持 OpenAI 和 Anthropic 协议，此处展示 Anthropic 协议配置 [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)：

```bash
# Token Plan 配置示例
export ANTHROPIC_AUTH_TOKEN="YOUR_TOKEN_PLAN_API_KEY"
export ANTHROPIC_BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic"
export ANTHROPIC_MODEL="auto" # 或指定具体模型如 qwen4-max
```

### 2. 配置文件接入 (以 Codex 为例)

Codex 等工具通常读取本地配置文件（如 `~/.codex/config.toml`）。需注意区分 `wire_api` 类型（responses vs chat）[原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)：

```toml
[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```

### 3. IDE 插件与图形界面

*   **VS Code / Cursor / Trae**：通常在设置中选择“自定义模型”或“OpenAI 兼容”，填入上述 Base URL 和 API Key。部分工具（如 VS Code）可能需要填写完整的 `/chat/completions` 路径，而另一些（如 ZCode）则只需 Base URL [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md)。
*   **千问 APP**：进入“千问Go”，添加自定义模型，直接粘贴 Token Plan API Key 即可校验保存。

## 限制和注意事项

1.  **适用范围限制**：
    Token Plan 和 Coding Plan **仅限**用于 AI 编程工具和特定类型的 Agent（如 OpenClaw）。严禁将其 API Key 用于工作流自动化平台（Dify, n8n）、API 测试工具（Postman）或直接嵌入后端应用代码。违规使用可能导致账号封禁 [原文标题](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)。

2.  **上下文与输出长度**：
    不同模型对上下文窗口和最大输出 Token 数有不同限制。例如，`qwen4-max` 支持 1M 上下文，但默认思考模式下输出受限。若遇到长输出截断，需在工具配置中显式设置 `CLAUDE_CODE_MAX_OUTPUT_TOKENS` 等参数。

3.  **常见错误排查**：
    *   **401 Unauthorized**：检查 API Key 前缀是否与所选方案匹配（`sk-sp-` 对应 Token Plan），确认 Base URL 未混用。
    *   **Model Not Found**：确认模型 ID 拼写正确且属于当前套餐支持列表。部分工具需要手动添加模型元数据才能在下拉列表中显示。
    *   **地域不匹配**：按量付费时，确保 API Key 所属地域与 Base URL 中的地域（如 cn-beijing）一致。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)



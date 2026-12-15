# use chat client or development tool

本文档介绍如何将阿里云百炼 Token Plan 接入主流 AI 编程助手、IDE 插件及智能体工具。开发者需根据所选计费方案（Token Plan、Coding Plan 或按量付费）配置对应的 Base URL 和 API Key，以实现模型调用与功能集成。

## 支持的客户端与工具

百炼平台支持多种主流开发工具接入，具体包括：

*   **AI 编程助手/IDE**：Qoder, Claude Code, Codex, Qwen Code, OpenCode, Trae, DeepSeek Harness (DSH), Grok Build (原 Cursor), VS Code, ZCode, Cline, Kilo CLI。
*   **智能体/聊天客户端**：千问 (Qwen Office Assistant), Hermes Agent, OpenClaw, WorkBuddy, Cherry Studio, Chatbox, QwenPaw。

> **注意**：部分工具如“千问”仅支持 Token Plan，不支持按量计费或 Coding Plan；而“Grok Build”是 Cursor 的新名称，配置时需注意版本兼容性。详见 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 中的工具列表说明。

## 关键参数配置

不同计费方案的 API Key 与 Base URL 严格隔离，必须配套使用。混用会导致鉴权失败（401/403）或产生非预期的按量扣费。

### 1. Token Plan (个人版/团队版)
*   **API Key 前缀**：`sk-sp-`
*   **OpenAI 兼容协议 Base URL**：
    `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
*   **Anthropic 兼容协议 Base URL**：
    `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic`

### 2. Coding Plan
*   **API Key**：Coding Plan 专属 Key
*   **Base URL**：
    `https://coding.dashscope.aliyuncs.com/v1` (OpenAI 兼容)
    `https://coding.dashscope.aliyuncs.com/apps/anthropic` (Anthropic 兼容)

### 3. 按量付费 (Standard API Key)
*   **API Key 前缀**：`sk-`
*   **Base URL**：
    `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
    *注：需将 `{WorkspaceId}` 替换为真实的业务空间 ID。*

详细配置参考 [通用配置](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)。

## 常见工具接入方式示例

### Claude Code
通过环境变量配置 Anthropic 兼容接口。以 Token Plan 为例：

```bash
export ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"
export ANTHROPIC_BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic"
export ANTHROPIC_MODEL="auto"
# 可选：设置默认子模型映射
export ANTHROPIC_DEFAULT_HAIKU_MODEL="qwen3.6-flash"
export ANTHROPIC_DEFAULT_SONNET_MODEL="qwen3.8-flash"
export ANTHROPIC_DEFAULT_OPUS_MODEL="qwen4-max"
```
更多细节见 [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md)。

### Codex
通过修改 `~/.codex/config.toml` 配置文件接入。Token Plan 配置示例：

```toml
model_provider = "Token_Plan"
model = "auto"

[model_providers.Token_Plan]
name = "Token_Plan"
base_url = "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
env_key = "OPENAI_API_KEY"
wire_api = "responses"
```
注意：Coding Plan 需安装特定版本的 Codex (`@openai/codex@0.93.0`) 并使用 `wire_api = "chat"`。参见 [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md)。

### Qoder / IDE 插件
在 Qoder 桌面端或 IDE 中，进入 **设置 -> 模型**，选择供应商为 **阿里云百炼 - 中国**，填入对应方案的 API Key 并校验保存。CLI 模式下可通过 `/model` 命令添加自定义模型。

## 限制与注意事项

1.  **凭证隔离**：严禁混用不同计费模式的 API Key 和 Base URL。例如，使用 Token Plan 的 Key 配合按量付费的 Base URL 会报错或走错计费通道。
2.  **适用场景限制**：Token Plan 和 Coding Plan 仅限用于 AI 编程工具和特定类型的 Agent（如 OpenClaw）。**不支持**用于工作流自动化平台（Dify, n8n）、API 测试工具（Postman）或直接嵌入后端代码的高频调用场景。违规使用可能导致账号封禁。参考 [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md)。
3.  **地域一致性**：按量付费模式下，API Key 必须与 Base URL 中的地域（如华北2-北京）保持一致。
4.  **模型可用性**：不同套餐支持的模型列表不同。Token Plan 支持 Qwen4-Max, Qwen3.8-Max 等旗舰模型；Coding Plan 主要支持 qwen3.7-plus 等编码优化模型。请在控制台确认当前套餐支持的模型 ID。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/use-chat-client-or-development-tool)
- [Qoder](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qoder-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/qoder-agent)
- [千问](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-office-assistant.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-office-assistant)
- [Claude Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/claude-code.md) · [官网](https://help.aliyun.com/zh/model-studio/claude-code)
- [Qwen Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/qwen-code.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code)
- [Codex](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/codex.md) · [官网](https://help.aliyun.com/zh/model-studio/codex)
- [OpenCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/opencode.md) · [官网](https://help.aliyun.com/zh/model-studio/opencode)
- [Hermes Agent](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/hermes-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/hermes-agent)
- [OpenClaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md) · [官网](https://help.aliyun.com/zh/model-studio/openclaw)
- [Trae](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/trae-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/trae-tool-guide)
- [DeepSeek Harness](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/deepseek-harness.md) · [官网](https://help.aliyun.com/zh/model-studio/deepseek-harness)
- [接入 WorkBuddy](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/workbuddy.md) · [官网](https://help.aliyun.com/zh/model-studio/workbuddy)
- [Grok Build（原 Cursor）](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cursor.md) · [官网](https://help.aliyun.com/zh/model-studio/cursor)
- [Cherry Studio](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cherry-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/cherry-studio)
- [更多工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools-guide)
- [通用接入指南](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/more-tools.md) · [官网](https://help.aliyun.com/zh/model-studio/more-tools)
- [Cline](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/cline.md) · [官网](https://help.aliyun.com/zh/model-studio/cline)
- [Kilo CLI](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/kilo-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/kilo-cli)
- [QwenPaw](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/qwenpaw.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenpaw)
- [VS Code](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/vscode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/vscode-tool-guide)
- [ZCode](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/zcode-tool-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/zcode-tool-guide)
- [Chatbox](../../raw/token-plan-user-guide/use-chat-client-or-development-tool/more-tools-guide/chatbox.md) · [官网](https://help.aliyun.com/zh/model-studio/chatbox)



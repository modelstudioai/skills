# getting started

阿里云百炼 CLI 是面向 AI Agent 的命令行工具，支持在终端调度全模态 AI 能力（文本、图像、视频、语音、视觉理解等）并完成模型、应用、Agent、沙箱等资源的全生命周期管控。本文档为开发者提供清晰、可执行的入门路径，涵盖安装、鉴权、基础调用及关键约束。

## 支持的模型/功能

CLI 封装了阿里云百炼平台全部模态能力，分为四类核心能力域：  
- **模型调用**：文本对话（含 Omni 全模态）、图像生成与编辑、视频生成与编辑、语音合成（TTS）与识别（ASR）、视觉理解（文档/图像/视频解析）、ParseX 文档结构化抽取、批量推理、决策模型；  
- **模型训练与部署**：数据集管理、模型微调（文本/音频/图像/视频）、模型部署（含吞吐预留）、自定义模型导入；  
- **Agent 基础设施**：Managed Agent 会话管理、Flow Agent 工作流调用、RAG 知识库检索、长期 Memory、联网搜索、MCP/Skill 编排、Sandbox 沙箱实例；  
- **平台管理与工具**：用量与配额统计、监控日志告警、配置与 Profile 管理。  
所有能力均通过结构化 `bl <subcommand>` 命令暴露，兼容主流 Agent 框架（如 Claude Code、Qwen Code、OpenCode），详见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)。

## 关键参数

CLI 行为受以下关键参数与环境变量控制：  
- `--config <profile>`：指定配置 Profile（如 `token-plan`），用于隔离不同鉴权上下文；  
- `--output json`：强制结构化输出，便于 Agent 解析（如 `bl auth status --output json`）；  
- `DASHSCOPE_API_KEY`：模型调用类命令的默认 API Key 来源（不落盘，适合 CI）；  
- `BAILIAN_ACCESS_KEY_ID` / `BAILIAN_ACCESS_KEY_SECRET` / `BAILIAN_SECURITY_TOKEN`：OpenAPI 与控制台类命令的凭证链优先级最高来源；  
- `BAILIAN_BASE_URL`：覆盖默认接入地址（如切换国际站或私有化部署）。  
> **注意**：凭证解析严格按“命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量”整组匹配，**不跨来源拼接字段**（例如不能用环境变量提供 AK、用命令参数提供 SK）。

## 使用方式

共三步完成首次可用：  
1. **安装 CLI**：推荐二进制脚本（无需 Node.js）：  
   ```bash
   curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash  # macOS/Linux
   irm https://bailian.aliyun.com/cli/install.ps1 | iex         # Windows PowerShell
   ```  
   安装后验证：`bl --version`；后续更新：`bl update`。  
2. **鉴权配置**：根据场景选择：  
   - **推荐 OAuth**（覆盖控制台 + OpenAPI 管控）：`bl auth login --oauth`（支持 `--no-browser`）；  
   - **模型调用专用**：`bl auth login --api-key <key>`（普通）或 `bl auth login --config token-plan --api-key <key>`（Token Plan）；  
   - **OpenAPI 管控专用**：`bl auth login --open-api`（引导创建最小权限 RAM 用户）或 `bl auth login --open-api --access-key-id ... --access-key-secret ...`（已有 AK/SK）。  
   详细选项与校验见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。  
3. **下发首个需求**：安装与鉴权完成后，直接向 Agent 发送自然语言指令，例如：  
   ```text
   帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤
   ```  
   Agent 将自动调用 `bl image generate` 等子命令完成任务。更多示例见 [快速开始](../../raw/cli/getting-started/quickstart.md)。

## 限制和注意事项

- **Node.js 版本要求**：npm 安装方式**必须 ≥ 18.17.0**；Skills 工具若需 `npx skills@latest` 则要求 ≥ 22.20，旧环境请固定 `skills@1.5.18`；  
- **凭证共存与切换**：多种鉴权方式可共存，但需显式切换 Profile：`bl config use --name <profile>`；`bl auth status --output json` 可查看当前生效凭据；  
- **Token Plan 扣减逻辑**：仅当 `bl` 命令使用 `token-plan` Profile 下的 API Key 时才扣减 Token Plan 席位；若 `bl auth status` 显示 `default` Profile 生效，则调用不计费于 Token Plan；  
- **临时令牌安全**：OAuth 凭据以明文保存在 `~/.bailian/oauth/`，AK/SK 临时令牌（`bl auth generate-access-token`）有效期短，但生成过程仍需确保 AK/SK 不被泄露；  
- **命令兼容性**：`aliyun bl` 命令入口与 `bl` 功能完全一致，共享同一套鉴权状态，但帮助文档按 `aliyun bl` 上下文渲染；  
- > **注意**：文档 3 中建议使用 `bl auth login --console` 作为快速启动方式，但该方式**仅提供 1 天有效期的控制台登录态，且自动创建的模型 API Key 虽长期有效，但无法用于 Token Plan 席位管理等 OpenAPI 功能**；生产环境应优先采用 OAuth 或显式配置 `token-plan` Profile，避免因会话过期导致管控中断。

## 来源文档

- [安装与鉴权](../../raw/cli/getting-started/installation.md)
- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)
- [快速开始](../../raw/cli/getting-started/quickstart.md)



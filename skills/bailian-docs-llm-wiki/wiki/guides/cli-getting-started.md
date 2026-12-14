# cli getting started

阿里云百炼 CLI 是为 AI Agent 打造的命令行工具，旨在将全模态 AI 能力（如文本、图像、视频生成）及平台管控功能封装为结构化的终端命令。通过简单的安装与鉴权配置，开发者可让 Agent 在终端中直接调度模型推理、应用编排及资源管理，兼容 Claude Code、Qwen Code 等主流 Agent 框架。

## 核心功能与支持范围

CLI 的能力按产品线组织，主要涵盖以下四大类：

*   **模型调用**：支持文本对话与 Omni 全模态交互、图像/视频生成与编辑、语音合成与识别、视觉理解、文档解析（ParseX）、批量推理及决策模型。
*   **模型训练与部署**：提供数据集管理、多模态微调任务创建、模型部署及自定义模型导入功能。
*   **Agent 基础设施**：包括 Managed Agent 生命周期管理、Flow Agent 工作流调用、RAG 知识库检索、[长期记忆](../concepts/long-term-memory.md)、联网搜索、MCP/Skill 管理及沙箱实例控制。
*   **平台管理与工具**：涉及用量配额统计、监控日志告警以及配置 Profile 切换等运维操作。

详细的能力列表与命令映射请参考 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)。

## 安装与环境要求

### 前置条件
*   **网络访问**：需能访问 npm registry 或 `bailian.aliyun.com`。
*   **Node.js 环境**：若选择 npm 安装，需 Node.js ≥ 18.17.0；若使用二进制脚本安装，则无需本地 Node.js 环境。

### 安装方式
推荐根据本地环境选择以下任一方式安装：

1.  **npm 安装**（已有 Node.js 环境）：
    ```bash
    npm install -g bailian-cli
    ```
    > **注意**：即使本机已安装 pnpm 或 yarn，安装 `bailian-cli` 时仍必须使用 npm，不要改用其他包管理器。

2.  **二进制脚本安装**（无需 Node.js）：
    *   macOS / Linux:
        ```bash
        curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
        ```
    *   Windows (PowerShell):
        ```powershell
        irm https://bailian.aliyun.com/cli/install.ps1 | iex
        ```

安装成功后，PATH 中将新增 `bl`（短别名）和 `bailian`（全名）两个命令。可通过 `bl --version` 校验安装状态。具体步骤见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

### 安装 Skills
为了让 Agent 具备完整的能力调度，建议安装配套 Skills：
```bash
bl skill init
```
该命令会一键安装 registry 中全部 `bailian-*` Skills。若不可用，可使用 `npx skills@1.5.18 add modelstudioai/cli --skill '*' -g`（需 Git 且 Node.js ≥ 22.20，低版本请固定 `skills@1.5.18`）。

## 鉴权配置

CLI 支持多种鉴权方式，不同方式覆盖的命令类型有所不同。请根据使用场景选择：

| 鉴权方式 | 适用场景 | 覆盖命令类型 | 关键说明 |
| :--- | :--- | :--- | :--- |
| **阿里云 OAuth** | **推荐**。通用开发、控制台调试 | 控制台类、OpenAPI 管控类 | 一次授权多天有效，自动续期。需 CLI ≥ 2.16.0。执行 `bl auth login --oauth`。 |
| **API Key** | CI/CD、无浏览器环境、纯模型调用 | 仅模型调用类 | 分为普通 API Key 和 Token Plan Key。执行 `bl auth login --api-key <Key>` 或指定 `--config token-plan`。 |
| **OpenAPI (AK/SK)** | 需要席位管理等高级管控功能 | OpenAPI 管控类、部分控制台类 | 需 RAM 管理员权限引导创建子账号。执行 `bl auth login --open-api`。 |
| **控制台登录** | 临时调试、快速接入 | 控制台类、模型调用类 | 登录状态仅 1 天有效，会自动创建模型 API Key。执行 `bl auth login --console`。 |

> **注意**：OAuth 凭据以明文保存在本地配置目录，请勿共享或备份到不受保护的位置。汇报鉴权状态时请使用 `bl auth status --output json` 查看脱敏信息，切勿回显完整 API Key。

对于无法打开浏览器的 SSH 或容器环境，可在上述命令后追加 `--no-browser` 参数，手动完成授权流程。更多细节参见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

## 快速开始

完成安装与鉴权后，可通过以下三步验证 CLI 是否正常工作：

1.  **确认鉴权状态**：
    ```bash
    bl auth status --output json
    ```
2.  **下发自然语言需求**：
    直接向你的 AI Agent 发送指令，例如：“帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤”。
3.  **观察执行结果**：
    Agent 会自动读取 Skill 说明，选择合适的模型（如 `qwen-image-3.0`）并调用 `bl` 命令完成任务。

这种“让 Agent 阅读文档后自动装配”的范式是百炼 CLI 的核心设计理念。更多入门指引见 [快速开始](../../raw/cli/getting-started/quickstart.md)。

## 限制与注意事项

*   **计费模式**：CLI 工具本身免费开源，但调用模型及应用服务会产生实际费用，新用户享有免费额度。
*   **数据隐私**：使用时默认采集命令调用元数据（如命令名称、耗时、版本），用于优化产品。**不会采集** prompt、命令输出、API 输入输出内容或凭据。如需关闭，执行 `bl config set telemetry false`。
*   **Token Plan 生效问题**：若发现 CLI 调用未扣减 Token Plan，通常是因为当前生效的是普通 API Key Profile。需使用订阅 API Key 登录 `token-plan` Profile，并通过 `bl config use --name token-plan` 切换。
*   **卸载影响**：执行 `bl auth logout` 或卸载 CLI 仅清除本地凭证和配置，**不会**删除控制台上的 API Key 或订阅关系。如需保留配置，请在卸载前备份 `~/.bailian` 目录。

## 来源文档

- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)
- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)



# cli getting started

阿里云百炼 CLI 是为 AI Agent 打造的命令行工具，旨在将全模态 AI 能力（如文本、图像、视频生成）及平台管控功能封装为结构化工具调用。开发者可通过该工具在终端快速完成鉴权配置，并让兼容的 Agent 框架（如 Claude Code、Qwen Code 等）通过自然语言指令自动调度模型与资源。

## 核心功能与支持范围

CLI 命令按产品线组织，覆盖从模型调用到基础设施管理的完整链路：

*   **模型调用**：支持文本对话、Omni 全模态交互、图像/视频生成与编辑、语音合成识别、视觉理解、文档解析（ParseX）、批量推理及决策模型。
*   **训练与部署**：提供数据集管理、多模态微调任务创建、模型部署及自定义模型导入能力。
*   **Agent 基础设施**：涵盖 Managed Agent 生命周期管理、Flow Agent 工作流调用、RAG 知识库检索、长期记忆、联网搜索、MCP/Skill 编排及沙箱实例管理。
*   **平台管理**：支持用量统计、监控日志告警以及本地配置与 Profile 切换。

详细的能力列表与命令参考可查阅 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)。

## 安装与环境要求

安装前需确保网络可访问 npm registry 或 `bailian.aliyun.com`。若选择 npm 方式安装，要求 **Node.js ≥ 18.17.0**；若环境不满足或希望避免依赖 Node.js，推荐使用二进制脚本安装。

### 安装方式

1.  **npm 安装**（已有 Node.js 环境）：
    ```bash
    npm install -g bailian-cli
    ```
    > **注意**：即使本机已安装 pnpm 或 yarn，安装 `bailian-cli` 时仍必须使用 npm，不可改用其他包管理器。

2.  **二进制脚本安装**（无需 Node.js）：
    *   macOS / Linux:
        ```bash
        curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
        ```
    *   Windows (PowerShell):
        ```powershell
        irm https://bailian.aliyun.com/cli/install.ps1 | iex
        ```

安装成功后，PATH 中将新增 `bl`（短别名）和 `bailian`（全名）两个命令。可通过 `bl --version` 校验安装状态。具体安装步骤及常见问题排查见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

### 安装 Skills

为了让 Agent 具备完整的百炼能力调度，建议安装配套 Skills。首选内置的一键安装命令：
```bash
bl skill init
```
若该命令不可用，可使用 skills 工具安装（需 Git，且最新 skills 要求 Node.js ≥ 22.20，低版本请固定 `skills@1.5.18`）。

## 鉴权配置

CLI 支持多种鉴权方式，不同方式适用的命令类型和场景有所区别。推荐优先使用 OAuth，其次根据环境选择 API Key 或 AK/SK。

| 鉴权方式 | 适用场景 | 关键命令 | 说明 |
| :--- | :--- | :--- | :--- |
| **阿里云 OAuth** | 控制台类、OpenAPI 管控类 | `bl auth login --oauth` | 推荐方式。一次授权覆盖控制台与 OpenAPI，票据自动续期。无浏览器环境加 `--no-browser`。 |
| **API Key** | 模型调用类 | `bl auth login --api-key <Key>` | 适用于 CI/CD 或无法拉起浏览器的环境。普通 Key 与 Token Plan Key 需分别配置 Profile。 |
| **OpenAPI (AK/SK)** | OpenAPI 管控类 | `bl auth login --open-api` | 用于 Token Plan 席位管理等高级管控操作。需引导页创建 RAM 用户或手动填入 AccessKey。 |
| **控制台登录** | 控制台类、模型调用类 | `bl auth login --console` | 适合临时调试。登录状态仅 1 天有效，会自动创建普通模型 API Key。 |

> **注意**：OAuth 凭据以明文保存在配置目录的 `oauth/` 下，请勿共享或备份到不受保护的位置。汇报鉴权状态时请使用 `bl auth status --output json` 查看 masked 字段，切勿回显完整 API Key。

更多鉴权细节及环境变量配置方法请参考 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

## 快速开始

对于希望快速接入的用户，可以通过以下三步完成初始化：

1.  **安装 CLI**：可将安装指令直接发送给 Agent，让其阅读官方文档自动执行安装。
2.  **鉴权配置**：执行 `bl auth login --console` 完成控制台登录，或使用其他鉴权方式。部分管控命令（如 `token-plan list-seats`）可能需要额外配置 OpenAPI AK/SK。
3.  **下发需求**：直接向 Agent 发送自然语言指令，例如“帮我生成一套电商主图”，Agent 将自动选择合适的模型并调用 CLI 完成任务。

详细的接入范式与示例见 [快速开始](../../raw/cli/getting-started/quickstart.md)。

## 限制与注意事项

*   **计费说明**：CLI 工具本身免费开源，但调用模型及应用服务会产生实际费用，新用户享有免费额度。
*   **数据隐私**：使用时会自动采集命令调用信息（如命令名称、耗时、版本等）用于产品优化，但**不会采集** prompt、命令输出、API 输入输出内容或凭据。可通过 `bl config set telemetry false` 关闭采集。
*   **Profile 切换**：多种凭证可以共存。使用 `bl config use --name <profile>` 切换当前生效的配置（如从 default 切换到 token-plan）。
*   **卸载影响**：卸载 CLI 仅影响本地环境，不会删除控制台 API Key 或订阅。如需保留配置，请在卸载前备份 `~/.bailian` 目录。

## 来源文档

- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)
- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)



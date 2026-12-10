# cli getting started

阿里云百炼 CLI（`bl` / `bailian`）是面向 AI Agent 的命令行工具，把文本对话、图像/视频生成、语音、知识库检索等全模态能力封装为结构化工具调用，同时覆盖模型训推、应用编排、Agent、沙箱、用量与配额等平台管控运维。本文汇总安装、鉴权、Profile 切换与首次调用的最短路径，细节以 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) 和 [安装与鉴权](../../raw/cli/getting-started/installation.md) 为准。CLI 本身免费开源，按模型/应用实际调用计费。

## 1. 能力范围

命令按产品线组织（完整清单见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) 的能力参考）：

| 分类 | 覆盖内容 |
| --- | --- |
| 模型调用 | 文本对话与 Omni 全模态、图像生成与编辑、视频生成与编辑、TTS/ASR、视觉理解、ParseX 文档解析、批量推理、决策模型 |
| 模型训练与部署 | 数据集管理、微调（文本/音频/图像/视频）、部署与吞吐预留、从 OSS 导入自定义模型 |
| Agent 基础设施 | Managed Agent、Flow Agent、RAG、Memory、联网搜索、MCP & Skill、Sandbox |
| 平台管理与工具 | 用量与配额、监控/日志/告警、鉴权与 Profile 配置 |

兼容 Claude Code、Qwen Code、OpenCode、Grok Build、Codex 等主流 Agent 框架；每个 `bl` 命令都是结构化工具调用，便于 Agent 组合成任务流水线。

## 2. 安装

前置条件：可访问 npm registry 或 `bailian.aliyun.com`。npm 方式要求 **Node.js ≥ 18.17.0**；无 Node 环境直接用二进制脚本。

```bash
# npm（已有 Node.js）
npm install -g bailian-cli

# 二进制：macOS / Linux
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash

# 二进制：Windows PowerShell
irm https://bailian.aliyun.com/cli/install.ps1 | iex
```

校验与更新：

```bash
bl --version
which bl        # Windows: where bl
bl update
```

安装 Skills（让 Agent 具备完整调度能力），首选内置一键命令：

```bash
bl skill init                                   # 装齐全部 bailian-* Skills，含 bailian-protocol
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g   # 备选，需本机有 Git
```

已安装阿里云 CLI 时可用 `aliyun bl <子命令>` 调用同一套命令，宿主提供的 AccessKey 按阿里云环境变量处理，无需在 `bl` 配置中重复保存。

> **注意**：Skills 工具的 Node 版本要求与 CLI 不同——最新 `skills` 要求 Node.js ≥ 22.20，而 CLI 只要求 ≥ 18.17.0。Node 18 环境请固定 `skills@1.5.18`，或直接用 `bl skill init`。另外，安装 CLI 必须用 npm，不要改用 pnpm / yarn。

## 3. 鉴权

CLI 命令按所需凭证分四类：**模型调用类**（需模型 API Key）、**控制台类**（需控制台票）、**OpenAPI 管控类**（需 AK/SK 或 STS）、**免鉴权类**（版本/帮助）。多种凭证可共存。

| 方式 | 命令 | 覆盖范围 | 有效期 |
| --- | --- | --- | --- |
| OAuth（推荐，≥ 2.16.0） | `bl auth login --oauth` | 控制台类 + OpenAPI 管控类 | 多天有效，过期自动续期 |
| API Key（普通） | `bl auth login --api-key <key>` | 模型调用类 | 长期有效，手动轮转 |
| API Key（Token Plan） | `bl auth login --config token-plan --api-key <sk-sp-key>` | 模型调用类 | 长期有效 |
| OpenAPI AK/SK | `bl auth login --open-api [--access-key-id ... --access-key-secret ...]` | OpenAPI 管控类，并可自动换取控制台票 | AK/SK 长期有效 |
| 临时访问令牌 | `bl auth generate-access-token` | 由已有 OpenAPI 凭据派生 | 短期有效 |
| 控制台登录 | `bl auth login --console` | 控制台类 + 模型调用类（自动创建一个普通 API Key） | 登录态仅 1 天 |

无浏览器环境（SSH、容器、CI）统一加 `--no-browser`：OAuth 需把授权后地址栏中完整回调 URL（含 `code` 和 `state`）粘回同一会话，回调地址 `http://127.0.0.1:12345/oauth/callback` 不监听端口，浏览器提示连接失败属正常；控制台登录也可用 `--token-stdin` 导入令牌。

环境变量方式（不落盘，适合 CI）：

- 模型调用：`DASHSCOPE_API_KEY`，接入地址可用 `BAILIAN_BASE_URL` 覆盖。
- OpenAPI/控制台：`BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET`、可选 `BAILIAN_SECURITY_TOKEN`。AK/SK 按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」**整组**解析，不跨来源拼接字段。

校验与退出：

```bash
bl auth status --output json    # 脱敏输出，登录命令已做过可用性测试，无需重复调模型
bl auth logout                  # 清除本地凭证
bl auth logout --aliyun         # 仅撤销 OAuth 会话
```

> **注意**：[快速开始](../../raw/cli/getting-started/quickstart.md) 的第 2 步示例使用 `bl auth login --console`，但 [安装与鉴权](../../raw/cli/getting-started/installation.md) 明确推荐 OAuth。控制台登录状态只有 1 天有效且不覆盖 OpenAPI 管控类，仅适合临时调试；长期使用请用 `--oauth`。此外 OAuth **不会创建模型 API Key**，模型调用仍需单独配置 API Key。

## 4. 关键参数与配置命令

| 参数 / 命令 | 用途 |
| --- | --- |
| `--oauth` / `--api-key` / `--console` / `--open-api` | 选择鉴权方式 |
| `--no-browser` | 无浏览器环境打印链接，人工完成授权 |
| `--token-stdin` | 从标准输入导入控制台访问令牌 |
| `--config <profile>` | 登录到指定 Profile（如 `token-plan`，已内置默认 Base URL） |
| `--client-id` / `--authorization-url` | 覆盖内置 OAuth 应用与授权地址 |
| `--access-key-id` / `--access-key-secret` / `--security-token` | 直接指定 AK/SK 或 STS 临时凭证 |
| `--console-site international` | 国际站引导页 |
| `--output json` | 结构化输出，便于 Agent 解析 |
| `bl config list` / `bl config use --name <profile>` | 查看与切换当前生效 Profile |
| `bl config set telemetry false` / `bl config ui` | 关闭遥测采集 |

遥测仅采集命令名、成功与否、耗时、版本与运行环境、调用来源类型及不含业务内容的参数；不采集 prompt、命令输出、API 输入输出或凭据，也不用于模型训练。

## 5. 三步跑通第一个需求

按 [快速开始](../../raw/cli/getting-started/quickstart.md) 的接入范式，安装与调用都可以交给 Agent 自动完成：

```text
请阅读：https://bailian.aliyun.com/cli/install.md 并按照说明为我安装阿里云百炼 CLI
帮我执行 bl auth login --console 控制台登录
帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤
```

Agent 会自动选择模型（如 `qwen-image-3.0`）并组合 `bl` 命令完成生成。部分管控命令（如 `bl token-plan list-seats`）还需 `bl auth login --open-api` 配置 AK/SK。

## 6. 限制与注意事项

- **Token Plan 不生效**：多为当前生效凭据仍是 `default` Profile 的普通 API Key。用 `bl auth login --config token-plan --api-key <sk-sp-Key>` 登录，或 `bl config use --name token-plan` 切换，再用 `bl auth status --output json` 确认来源。
- **只配 Token Plan Key 无法使用全部功能**：`app list`、`usage free`、`workspace` 等控制台类命令需控制台登录；席位管理需 OpenAPI AK/SK。
- **凭据安全**：OAuth 凭据以明文保存在配置目录 `oauth/` 下；汇报状态只用 masked 字段，不要把真实 Key 写入仓库、日志或聊天记录。`--no-browser` 场景下终端无法隐藏回显时，回调 URL 可能显示在终端。
- **RAM 限制**：每个 RAM 用户最多 2 个 AccessKey，达上限需先在 RAM 控制台删除；AccessKey Secret 仅创建时显示，丢失需重建。AK/SK 引导页需要账号具备 RAM 管理员权限。
- **Skills 移除**：`bl skill remove --name all` 会导致相关 Agent 不可用；通过 `npx skills` 安装的 Skill 必须用该工具移除。
- **卸载**：`npm uninstall -g bailian-cli`，或删除二进制安装目录（`~/.local/bin/bl`、`~/.local/share/bailian-cli`；Windows 为 `%LOCALAPPDATA%\bailian-cli`）。卸载不影响控制台 API Key 与订阅；如需保留配置先备份 `~/.bailian`（Windows `%USERPROFILE%\.bailian`），该目录含凭据。

常见报错速查：`command not found` → 全局 bin 目录未入 PATH（`npm config get prefix`）；`engines` 报错 → Node 版本过低；`401` → 未登录或 Key 无效；`No OpenAPI AK/SK credentials found` → 执行 `bl auth login --open-api`；企业网络装不上 → 配置 npm 镜像/代理，或改用二进制脚本。

## 来源文档

- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)
- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)



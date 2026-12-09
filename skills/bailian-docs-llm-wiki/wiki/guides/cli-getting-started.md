# cli getting started

阿里云百炼 CLI（命令 `bl` / `bailian`）是面向 AI Agent 的命令行工具，把文本对话、图像/视频生成、语音合成识别、知识库检索、长期记忆等全模态能力封装为结构化工具调用，同时提供模型训推、应用编排、Agent、沙箱、MCP/Skill、账号用量等管控运维能力。它兼容 Claude Code、Qwen Code、OpenCode、Grok Build、Codex 等主流 Agent 框架，安装鉴权后用一句自然语言即可在终端完成任务。本文汇总安装、鉴权与首次调用的最小路径，细节以 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) 及其子页为准。

## 支持的能力范围

命令按产品线组织（完整清单见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) 的「能力参考」）：

| 分类 | 覆盖内容 |
| --- | --- |
| 模型调用 | 文本对话与 Omni 全模态、图像生成与编辑、视频生成/编辑、TTS 与 ASR、视觉理解、ParseX 文档解析、批量推理（CSV→JSONL、异步任务）、决策模型 |
| 模型训练与部署 | 数据集管理、按模态微调、模型部署与吞吐预留、从 OSS 导入自定义模型 |
| Agent 基础设施 | Managed Agent、Flow Agent（应用/工作流）、RAG、Memory、联网搜索、MCP & Skill、Sandbox |
| 平台管理与工具 | 用量与配额、监控/日志/告警、鉴权配置与 Profile |

CLI 本身免费开源，费用按各模型与应用服务的实际调用计费，新用户有免费额度；源码见 [GitHub 仓库](https://github.com/modelstudioai/cli)。

## 安装

前置条件：可访问 npm registry 或 `bailian.aliyun.com`；走 npm 安装需 **Node.js ≥ 18.17.0** 与 npm。

```bash
# 方式一：npm（已有 Node.js 环境）
npm install -g bailian-cli

# 方式二：二进制脚本（无需 Node.js）
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash          # macOS / Linux
irm https://bailian.aliyun.com/cli/install.ps1 | iex                 # Windows PowerShell
```

校验与更新：

```bash
bl --version
which bl        # Windows: where bl
bl update       # 检查并升级到最新版本
```

已安装阿里云 CLI 时可用 `aliyun bl <command>` 调用同一套命令，宿主提供的 AccessKey 按阿里云环境变量解析，无需在 `bl` 配置中重复保存。

安装 Skills（让 Agent 具备完整调度能力），首选内置一键命令：

```bash
bl skill init                                        # 装齐全部 bailian-* Skills，含 bailian-protocol
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g   # 备选，需本机有 Git
```

> **注意**：`bl skill init` 与 `npx skills` 两条路径的运行时要求不同——CLI 本体只要求 Node.js ≥ 18.17.0，而最新版 skills 要求 Node.js ≥ 22.20，Node 18 环境必须固定 `skills@1.5.18`。另外通过 `npx skills` 安装的 Skill 只能用该工具移除，`bl skill remove --name all` 仅清理 CLI 侧安装的 Skills。详见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

## 鉴权配置

CLI 命令按所需凭证分四类：**模型调用类**（需模型 API Key）、**控制台类**（需控制台票）、**OpenAPI 管控类**（需 AK/SK 或 STS）、**免鉴权类**（版本/帮助等本地命令）。多种凭证可共存。

| 方式 | 命令 | 覆盖范围 | 有效期 |
| --- | --- | --- | --- |
| OAuth（推荐，≥ 2.16.0） | `bl auth login --oauth` | 控制台类 + OpenAPI 管控类，**不含模型 API Key** | 多天有效，过期自动续期 |
| API Key（普通） | `bl auth login --api-key <key>` | 模型调用类 | 长期有效，手动轮转 |
| API Key（Token Plan） | `bl auth login --config token-plan --api-key <sk-sp-key>` | 模型调用类 | 长期有效 |
| OpenAPI AK/SK | `bl auth login --open-api [--access-key-id ... --access-key-secret ...]` | OpenAPI 管控类，并可自动换取控制台票 | AK/SK 长期有效 |
| 临时访问令牌 | `bl auth generate-access-token` | 基于已有 OpenAPI 凭据签发短期令牌 | 短期，过期重新生成 |
| 控制台登录 | `bl auth login --console` | 控制台类 + 模型调用类（自动创建一个普通 API Key） | 登录态仅 1 天 |

无浏览器环境（SSH、容器）统一加 `--no-browser`：OAuth 需把授权后地址栏中完整的回调 URL（含 `code`、`state`）粘回同一会话，回调地址 `http://127.0.0.1:12345/oauth/callback` 不监听端口，浏览器报连接失败属正常；控制台登录也可用 `--token-stdin` 导入令牌。这是交互式人工授权，不是设备码登录，不适用于无人值守 CI。

环境变量方式（不落盘，适合 CI）：

- 模型调用：`DASHSCOPE_API_KEY`，接入地址可用 `BAILIAN_BASE_URL` 覆盖。
- OpenAPI/控制台：`BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET`、可选 `BAILIAN_SECURITY_TOKEN`。AK/SK 按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」**整组**解析，不跨来源拼接字段。

校验与切换：

```bash
bl auth status --output json     # 脱敏输出当前各凭证来源
bl config list                   # 查看全部 Profile
bl config use --name token-plan  # 切换生效 Profile
bl auth logout                   # 清除本地凭证；OAuth 会话用 bl auth logout --aliyun
```

> **注意**：[快速开始](../../raw/cli/getting-started/quickstart.md) 的第 2 步示例使用 `bl auth login --console`，而 [安装与鉴权](../../raw/cli/getting-started/installation.md) 明确推荐 OAuth。两者并不等价：控制台登录态只有 1 天有效且不覆盖 OpenAPI 管控类，OAuth 则自动续期但同时覆盖控制台与 OpenAPI，却**不会创建模型 API Key**，模型调用仍需单独配置。长期使用建议 `--oauth` + API Key 组合，控制台登录仅用于临时调试。

## 首次调用

三步接入（详见 [快速开始](../../raw/cli/getting-started/quickstart.md)）：

1. **安装**：可直接把 `请阅读：https://bailian.aliyun.com/cli/install.md 并按照说明为我安装阿里云百炼 CLI` 发给 Agent 自动完成，或按上文手动安装。
2. **鉴权**：执行对应登录命令后，用 `bl auth status --output json` 确认状态。
3. **下发需求**：向 Agent 发送自然语言，例如 `帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤`，Agent 会自行选择模型（如 `qwen-image-3.0`）并组合 `bl` 命令完成生成。

核心范式是「Agent 阅读文档后自动装配」：每个 `bl` 命令都是结构化工具调用，便于 Agent 拼装成复杂任务流水线。

## 限制与注意事项

- **包管理器**：即使本机有 pnpm / yarn，安装 `bailian-cli` 仍必须用 npm；只有 pnpm 时改用二进制脚本。
- **PATH**：`bl: command not found` 时执行 `npm config get prefix`，把其下 `bin` 目录加入 PATH；二进制安装按脚本输出路径处理。
- **Token Plan 不扣减**：通常是当前生效凭据为 `default` Profile 的普通 API Key。需用订阅 Key 登录 `token-plan` Profile 或 `bl config use --name token-plan` 切换。
- **权限边界**：只配 Token Plan API Key 无法使用 `app list`、`usage free`、`workspace` 等控制台命令；`bl token-plan list-seats` 等席位管理还需 OpenAPI AK/SK。提示 `No OpenAPI AK/SK credentials found` 时执行 `bl auth login --open-api`。
- **AK/SK 约束**：引导页需 RAM 管理员权限，会创建 `BailianAdmin-CLI-user`；每个 RAM 用户最多 2 个 AccessKey，Secret 仅创建时可见，丢失需删除重建。国际站追加 `--console-site international`。
- **凭据安全**：OAuth 凭据以明文存于配置目录 `oauth/` 下；汇报鉴权状态只用 masked 字段，禁止回显完整 Key 或写入仓库/日志。
- **遥测**：默认采集命令名、成功与否、耗时、版本与环境等非业务信息，不采集 [prompt](prompt.md)、命令输出、API 输入输出与凭据。关闭：`bl config set telemetry false` 或 `bl config ui`。
- **卸载**：`npm uninstall -g bailian-cli`，或删除二进制文件与 `~/.local/share/bailian-cli`（Windows 为 `%LOCALAPPDATA%\bailian-cli`）。卸载不影响控制台 Key 与订阅；如需保留配置先备份 `~/.bailian`（Windows `%USERPROFILE%\.bailian`），该目录含凭据。

## 来源文档

- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)



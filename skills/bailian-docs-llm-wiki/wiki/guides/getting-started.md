# getting started

阿里云百炼 CLI（命令 `bl` / `bailian`）是面向 AI Agent 的命令行工具，把文本、图像、视频、语音等全模态模型能力，以及应用编排、Agent、沙箱、知识库、记忆等管控能力封装为结构化工具调用。开发者安装 CLI 与配套 Skills 并完成鉴权后，即可在 Claude Code、Qwen Code、OpenCode、Cursor、Codex 等 Agent 框架中用自然语言驱动百炼资源。本文汇总入门所需的能力范围、安装与鉴权方式、关键参数及常见限制，详细命令说明参见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)。

## 支持的能力范围

命令按产品线组织（完整清单见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) 的「能力参考」）：

| 分类 | 覆盖能力 |
| --- | --- |
| 模型调用 | 文本对话与 Omni 全模态、图像生成与编辑、视频生成与编辑、TTS/ASR、视觉理解、ParseX 文档解析、批量推理（CSV→JSONL、异步任务）、决策模型 |
| 模型训练与部署 | 数据集管理、按模态微调、模型部署与吞吐预留、从 OSS 导入自定义模型 |
| Agent 基础设施 | Managed Agent、Flow Agent（应用/工作流）、RAG、Memory、联网搜索、MCP & Skill、Sandbox |
| 平台管理与工具 | 用量与配额、监控/日志/告警、鉴权与 Profile 配置 |

模型由 Agent 依据任务自动选择（例如图像任务可能选用 `qwen-image-3.0`），无需在需求中硬编码模型名。

## 使用方式

### 1. 安装 CLI

```bash
# npm（需 Node.js ≥ 18.17.0）
npm install -g bailian-cli

# 二进制脚本，无需 Node.js
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash          # macOS / Linux
irm https://bailian.aliyun.com/cli/install.ps1 | iex                 # Windows PowerShell
```

安装后校验 `bl --version`、`which bl`（Windows 用 `where bl`），后续用 `bl update` 升级。已装阿里云 CLI 的机器可直接用 `aliyun bl ...` 调用同一套命令，其 AccessKey 按阿里云环境变量解析。

也可让 Agent 自动安装：把 `请阅读：https://bailian.aliyun.com/cli/install.md 并按照说明为我安装阿里云百炼 CLI` 发给 Agent，见 [快速开始](../../raw/cli/getting-started/quickstart.md)。

### 2. 安装 Skills

```bash
bl skill init                                   # 官方推荐，一次装齐全部 bailian-* Skills
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g   # 备选，需本机有 Git
```

### 3. 鉴权

命令按凭证分四类：**模型调用类**（需模型 API Key）、**控制台类**（需控制台票）、**OpenAPI 管控类**（需 AK/SK 或 STS）、**免鉴权类**（版本/帮助）。

```bash
bl auth login --oauth                                   # 推荐，需 CLI ≥ 2.16.0
bl auth login --oauth --no-browser                      # SSH / 容器等无浏览器环境
bl auth login --api-key <API_Key>                       # 模型调用
bl auth login --config token-plan --api-key <sk-sp-Key> # Token Plan 订阅 Key
bl auth login --console                                 # 控制台登录，自动创建模型 API Key
bl auth login --open-api                                # AK/SK 引导页（需 RAM 管理员权限）
bl auth login --open-api --access-key-id <id> --access-key-secret <secret>
bl auth generate-access-token                           # 生成短期访问令牌
bl auth status --output json                            # 校验（脱敏输出）
```

环境变量方式（不落盘，适合 CI）：模型调用用 `DASHSCOPE_API_KEY`（`BAILIAN_BASE_URL` 可覆盖接入地址）；OpenAPI/控制台用 `BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET`、可选 `BAILIAN_SECURITY_TOKEN`。AK/SK 按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」**整组**解析，不跨来源拼接字段。各方式差异与排错详见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

### 4. 下发需求

安装与鉴权完成后，直接向 Agent 描述任务即可，例如：

```text
帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤
```

每个 `bl` 命令都是结构化工具调用，Agent 可将其组合为多步流水线。

## 关键参数速查

| 参数 / 命令 | 作用 |
| --- | --- |
| `--oauth` / `--console` / `--api-key` / `--open-api` | 选择鉴权方式 |
| `--no-browser` | 无浏览器环境，打印链接后粘回完整回调 URL（含 `code`、`state`） |
| `--token-stdin` | 从标准输入导入控制台访问令牌 |
| `--config token-plan` | 登录到内置 Token Plan Profile（已含默认 Base URL） |
| `--client-id` / `--authorization-url` | 覆盖内置 OAuth 应用与授权地址 |
| `--console-site international` | 国际站 AK/SK 引导页 |
| `--security-token` | 配合 STS 临时凭证生成访问令牌 |
| `bl config list` / `bl config use --name <profile>` | 查看与切换 Profile |
| `bl config set telemetry false` | 关闭调用信息采集 |
| `bl auth logout` / `bl auth logout --aliyun` | 清除本地凭证 / 撤销 OAuth 会话 |

## 限制和注意事项

- **安装工具链**：安装 `bailian-cli` 必须用 npm，不要用 pnpm / yarn；只有 pnpm 的机器改用二进制脚本。`command not found` 通常是全局 bin 目录未加入 PATH（`npm config get prefix` 下的 `bin`）。
- **OAuth 不含模型 API Key**：OAuth 覆盖控制台类与 OpenAPI 管控类，模型调用仍需单独配置 API Key；OAuth 凭据以明文存放在配置目录 `oauth/` 下，勿共享或备份到不受保护位置。OAuth 无浏览器登录是交互式人工授权，**不适用于无人值守 CI**，CI 请用 API Key 或环境变量。
- **Token Plan**：只配置 Token Plan Key 时仅模型调用类可用，且必须生效在 `token-plan` Profile，否则不会扣减订阅额度；控制台类需 `--console` 登录，席位管理需 AK/SK。
- **RAM 限制**：每个 RAM 用户最多 2 个 AccessKey；AccessKey Secret 仅创建时可见，丢失需删除重建。
- **Skills 卸载**：`bl skill remove --name all` 会使相关 Agent 失去百炼能力；`npx skills` 安装的 Skill 需用该工具移除。
- **卸载与备份**：卸载只影响本地，不删除控制台 API Key 或订阅；如需保留配置，先备份 `~/.bailian`（Windows `%USERPROFILE%\.bailian`），该目录含凭据。
- **安全**：汇报鉴权状态只用 masked 字段，禁止回显完整 Key 或写入仓库、日志。
- **计费与遥测**：CLI 本身免费开源，按模型/应用实际调用计费；默认采集不含业务内容的命令元信息（不采集 prompt、输出与凭据），可用 `bl config set telemetry false` 关闭。

> **注意**：鉴权推荐方式在文档间不一致。[快速开始](../../raw/cli/getting-started/quickstart.md) 示例使用 `bl auth login --console`，而 [安装与鉴权](../../raw/cli/getting-started/installation.md) 明确推荐 OAuth（需 CLI ≥ 2.16.0）。控制台登录状态仅 1 天有效、过期需重登（其自动创建的模型 API Key 长期有效），OAuth 可多天有效并自动续期；长期开发建议按后者使用 OAuth，控制台登录仅作临时调试。

> **注意**：Node.js 版本要求存在差异。CLI 的 npm 安装要求 Node.js ≥ 18.17.0，但最新 `skills` 工具要求 Node.js ≥ 22.20；Node 18 环境需固定 `skills@1.5.18`，或优先使用内置的 `bl skill init`（快速开始页未提及该命令）。

## 来源文档

- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)
- [安装与鉴权](../../raw/cli/getting-started/installation.md)
- [快速开始](../../raw/cli/getting-started/quickstart.md)



# cli getting started

阿里云百炼 CLI（命令 `bl` / `bailian`）是面向 AI Agent 的命令行工具，把文本对话、图像/视频生成、语音、视觉理解、RAG、Memory 等能力封装为结构化工具调用，同时覆盖模型训推、应用编排、Agent、沙箱、用量配额等管控运维。本页汇总入门路径：安装 → 安装 Skills → 鉴权 → 向 Agent 下发第一个需求。完整流程见 [开始使用](../../raw/cli/getting-started.md) 及其子页。

## 能力范围

按产品线组织（详见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)）：

| 分类 | 主要能力 |
| --- | --- |
| 模型调用 | 文本对话与 Omni 全模态、图像生成与多图编辑、文生/图生/参考生视频与视频编辑、TTS/ASR、视觉理解（图像/文档/视频）、ParseX 文档解析、批量推理（CSV→JSONL、异步任务）、决策模型 |
| 训练与部署 | 数据集管理、按模态微调、模型部署与吞吐预留、从 OSS 导入自定义模型 |
| Agent 基础设施 | Managed Agent、Flow Agent（应用/工作流）、RAG、Memory、联网搜索、MCP & Skill、Sandbox |
| 平台管理 | 用量与配额、监控/日志/告警、鉴权与 Profile 配置 |

兼容 Claude Code、Qwen Code、OpenCode、Grok Build、Codex 等 Agent 框架。CLI 本身免费开源，按模型/应用实际调用计费。

## 安装

前置：可访问 npm registry 或 `bailian.aliyun.com`；npm 方式需 Node.js ≥ 18.17.0。

```bash
# npm（已有 Node.js；不要用 pnpm / yarn 安装 CLI）
npm install -g bailian-cli

# 二进制脚本（无需 Node.js）
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash          # macOS / Linux
irm https://bailian.aliyun.com/cli/install.ps1 | iex                 # Windows PowerShell

bl --version && which bl    # Windows: where bl
bl update                   # 后续升级
```

已装阿里云 CLI 时可用 `aliyun bl ...` 调用同一套命令，其 AccessKey 按阿里云环境变量解析，无需在 `bl` 中重复保存。

安装 Skills（让 Agent 具备完整调度能力）：

```bash
bl skill init                                              # 官方推荐，一次装齐 bailian-* Skills
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g      # 备选，需 Git
```

> **注意**：CLI 要求 Node.js ≥ 18.17.0，但最新版 `skills` 工具要求 Node.js ≥ 22.20；Node 18 环境必须固定 `skills@1.5.18`。优先用 `bl skill init` 可绕开该差异。

## 鉴权：按命令类型选凭据

CLI 命令分四类，凭据不可互相替代：

- **模型调用类**（对话、生图/生视频）→ 模型 API Key
- **控制台类**（`app list`、`usage free`、`workspace`）→ 控制台票据
- **OpenAPI 管控类**（如 `bl token-plan list-seats`）→ AK/SK 或 STS
- **免鉴权类**（`--version`、`--help`）→ 无需凭据

| 方式 | 命令 | 覆盖范围 / 有效期 |
| --- | --- | --- |
| OAuth（推荐，需 ≥ 2.16.0） | `bl auth login --oauth` | 控制台 + OpenAPI；自动续期，**不含模型 API Key** |
| API Key | `bl auth login --api-key <key>` | 模型调用；长期有效 |
| Token Plan Key | `bl auth login --config token-plan --api-key <sk-sp-key>` | 模型调用；内置 Base URL |
| OpenAPI AK/SK | `bl auth login --open-api`（引导页）<br>`bl auth login --open-api --access-key-id <id> --access-key-secret <secret>` | OpenAPI 管控；有 AK/SK 时可自动换取控制台票 |
| 临时令牌 | `bl auth generate-access-token` | 短期有效，适合 CI / Postman |
| 控制台登录 | `bl auth login --console` | 控制台 + 模型调用（自动建一个 API Key）；**登录态仅 1 天** |

环境变量方式（不落盘，适合 CI）：`DASHSCOPE_API_KEY`（可选 `BAILIAN_BASE_URL`）；OpenAPI 用 `BAILIAN_ACCESS_KEY_ID` / `BAILIAN_ACCESS_KEY_SECRET` / 可选 `BAILIAN_SECURITY_TOKEN`。AK/SK 按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」**整组**解析，不跨来源拼接。

> **注意**：[快速开始](../../raw/cli/getting-started/quickstart.md) 示例使用 `bl auth login --console`，而 [安装与鉴权](../../raw/cli/getting-started/installation.md) 明确推荐 OAuth。控制台登录态仅 1 天有效，长期开发请改用 `bl auth login --oauth` 并单独配置模型 API Key。

## 关键参数

| 参数 / 命令 | 说明 |
| --- | --- |
| `--no-browser` | SSH / 容器等无浏览器环境；OAuth 需把含 `code`、`state` 的完整回调 URL 粘回同一会话（回调 `http://127.0.0.1:12345/oauth/callback`，不监听端口，浏览器报连接失败属正常） |
| `--token-stdin` | 控制台登录时从标准输入导入令牌 |
| `--config <profile>` / `bl config use --name <profile>` | 指定 / 切换 Profile（如 `token-plan`） |
| `bl auth status --output json` | 查看各凭据来源（脱敏），登录已含可用性测试，无需再跑模型调用验证 |
| `bl config list` | 列出全部 Profile |
| `--console-site international` | 国际站 AK/SK 引导 |
| `bl auth logout` / `bl auth logout --aliyun` | 清除本地凭据 / 撤销 OAuth 会话 |
| `bl config set telemetry false` | 关闭命令调用信息采集（也可 `bl config ui`） |

## 使用方式

核心范式是「让 Agent 读文档后自动装配」，每个 `bl` 命令都是结构化工具调用，可被 Agent 组合成流水线：

```text
请阅读：https://bailian.aliyun.com/cli/install.md 并按照说明为我安装阿里云百炼 CLI
帮我执行 bl auth login --oauth 完成鉴权
帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤
```

Agent 会自行选择模型（如 `qwen-image-3.0`）并调用 CLI 完成生成。

## 限制与注意事项

- **凭据不通用**：只配 Token Plan API Key 无法使用控制台类与 OpenAPI 管控类命令；OAuth 不创建模型 API Key，模型调用需另配。
- **Token Plan 未扣减**：多因当前生效的是 `default` Profile 的普通 Key，用 `bl config use --name token-plan` 切换。
- **凭据安全**：OAuth 凭据以明文存于配置目录 `oauth/`；汇报状态只用 masked 字段，禁止回显完整 Key 或写入仓库/日志。
- **RAM 限制**：每个 RAM 用户最多 2 个 AccessKey；AccessKey Secret 仅创建时显示，丢失需删除重建。AK/SK 引导页需 RAM 管理员权限。
- **卸载**：`npm uninstall -g bailian-cli` 或删除二进制目录；仅影响本地，不删除控制台 Key/订阅。删除 `~/.bailian`（Windows `%USERPROFILE%\.bailian`）会一并清理配置与凭据，需先备份。
- **Skills 移除**：`bl skill remove --name all` 会使相关 Agent 失效；`npx skills` 装的 Skill 须用该工具移除。
- **遥测**：默认采集命令名、成功与否、耗时、版本与环境等非业务参数，不采集 [prompt](prompt.md)、命令输出、API 输入输出与凭据。
- **常见报错**：`command not found` → 把 `npm config get prefix` 下的 `bin` 加入 PATH；`engines` → 升级 Node.js；`401` → 重新登录对应 Key；`No OpenAPI AK/SK credentials found` → 执行 `bl auth login --open-api`。

源码与完整文档：https://github.com/modelstudioai/cli

## 来源文档

- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)



# cli getting started

阿里云百炼 CLI（命令 `bl` / `bailian`）是面向 AI Agent 的命令行工具，把百炼的全模态模型能力与平台管控能力封装为结构化工具调用，便于 Agent 组合成任务流水线。本文汇总从安装、鉴权到下发第一个需求的完整路径，并列出关键参数与常见限制。入门路径与文档索引见 [开始使用](../../raw/cli/getting-started.md)。

## 能力范围

CLI 命令按产品线组织（详见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)）：

| 分类 | 覆盖能力 |
| --- | --- |
| 模型调用 | 文本对话与 Omni 全模态、图像生成与编辑、视频生成/编辑、TTS 与 ASR、视觉理解、ParseX 文档解析、批量推理（CSV→JSONL、异步任务）、决策模型 |
| 模型训练与部署 | 数据集管理、按模态微调、模型部署与吞吐预留、从 OSS 导入自定义模型 |
| Agent 基础设施 | Managed Agent、Flow Agent（应用/工作流）、RAG 知识库检索、Memory 长期记忆、联网搜索、MCP & Skill、Sandbox |
| 平台管理与工具 | 用量与配额、监控/日志/告警、鉴权与 Profile 配置 |

兼容 Claude Code、Qwen Code、OpenCode、Grok Build、Codex 等主流 Agent 框架。CLI 本身免费开源，费用按实际调用的模型与应用服务计费。

## 安装

前置条件：可访问 npm registry 或 `bailian.aliyun.com`；走 npm 路线需 Node.js ≥ 18.17.0 与 npm。

```bash
# 方式一：npm（已有 Node.js）
npm install -g bailian-cli

# 方式二：二进制脚本（无需 Node.js）
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash          # macOS / Linux
irm https://bailian.aliyun.com/cli/install.ps1 | iex                 # Windows PowerShell

bl --version && which bl    # 校验；Windows 用 where bl
bl update                   # 后续升级
```

- 即使本机有 pnpm / yarn，也**必须用 npm** 安装 `bailian-cli`；只有 pnpm 时改用二进制脚本。
- `command not found`：把 `npm config get prefix` 下的 `bin` 目录（或脚本提示的路径）加入 PATH。
- 已装阿里云 CLI 时可用 `aliyun bl ...` 调用同一套命令，宿主 AccessKey 按阿里云环境变量解析，无需在 `bl` 中重复保存。

安装 Skills（让 Agent 具备完整调度能力）：

```bash
bl skill init                                   # 推荐，一次装齐全部 bailian-* Skills
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g   # 备选，需 Git
```

> **注意**：CLI 本体要求 Node.js ≥ 18.17.0，但最新版 `skills` 工具要求 Node.js ≥ 22.20。Node 18 环境必须固定 `skills@1.5.18`，或优先使用 `bl skill init`。完整安装说明见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

## 鉴权

CLI 命令按所需凭证分四类：**模型调用类**（需模型 API Key）、**控制台类**（需控制台票，如 `app list`、`usage free`、`workspace`）、**OpenAPI 管控类**（需 AK/SK 或 STS，如 Token Plan 席位管理）、**免鉴权类**（`--version`、帮助等）。

| 方式 | 命令 | 覆盖命令类型 | 有效期 |
| --- | --- | --- | --- |
| OAuth（推荐，需 ≥ 2.16.0） | `bl auth login --oauth` | 控制台类 + OpenAPI 管控类（**不含模型 API Key**） | 多天有效，自动续期 |
| API Key | `bl auth login --api-key <key>` | 模型调用类 | 长期有效，手动轮转 |
| Token Plan Key | `bl auth login --config token-plan --api-key <sk-sp-key>` | 模型调用类（走订阅额度） | 长期有效 |
| OpenAPI AK/SK | `bl auth login --open-api`（引导页）<br>`bl auth login --open-api --access-key-id <id> --access-key-secret <secret>` | OpenAPI 管控类，并可自动换取控制台票 | AK/SK 长期；临时令牌短期 |
| 控制台登录 | `bl auth login --console` | 控制台类 + 模型调用类（自动创建一个 API Key） | 登录态仅 1 天 |
| 环境变量 | `DASHSCOPE_API_KEY` / `BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET`、`BAILIAN_SECURITY_TOKEN` | 对应类型 | 随注入 |

关键参数：

- `--no-browser`：SSH / 容器等无浏览器环境，打印链接后把完整回调 URL（含 `code`、`state`）粘回同一会话；OAuth 回调地址 `http://127.0.0.1:12345/oauth/callback` 不监听端口，浏览器报连接失败属正常。
- `--token-stdin`：控制台登录时从标准输入导入访问令牌。
- `--client-id` / `--authorization-url`：覆盖内置 OAuth 应用配置。
- `--console-site international`：国际站 AK/SK 引导页。
- `BAILIAN_BASE_URL`：覆盖模型接入地址（`token-plan` Profile 已内置默认 Base URL）。

校验与切换：

```bash
bl auth status --output json     # 脱敏查看各凭证来源；登录命令已自带可用性测试
bl config list                   # 查看全部 Profile
bl config use --name token-plan  # 切换生效 Profile
bl auth logout                   # 清除本地凭证；OAuth 会话用 bl auth logout --aliyun
bl auth generate-access-token    # 由已保存 AK/SK 生成短期访问令牌
```

> **注意**：[快速开始](../../raw/cli/getting-started/quickstart.md) 示例使用 `bl auth login --console`，而 [安装与鉴权](../../raw/cli/getting-started/installation.md) 已改为推荐 OAuth（CLI ≥ 2.16.0）。控制台登录态仅 1 天有效且不覆盖 OpenAPI 管控类命令，长期使用请优先 OAuth；同时 OAuth **不会创建模型 API Key**，模型调用仍需单独配置 API Key 或环境变量。

## 使用方式

核心范式是「让 Agent 阅读文档后自动装配」：安装与能力调用都可用自然语言下发，由 Agent 读取 `install.md` 或 Skill 说明后执行命令。

```text
请阅读：https://bailian.aliyun.com/cli/install.md 并按照说明为我安装阿里云百炼 CLI
帮我执行 bl auth login --console 控制台登录
帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤
```

Agent 会自动选择模型（如 `qwen-image-3.0`）并组合 `bl` 命令完成生成。每个 `bl` 命令都是结构化工具调用，可串联为复杂流水线；具体命令与参数按产品线查阅能力参考文档。

## 限制与注意事项

- **凭证不可互相替代**：只配置 Token Plan API Key 时，控制台类命令需 `bl auth login --console`，席位管理类还需 `bl auth login --open-api`。
- **Token Plan 未扣减**：通常是当前生效凭据为 `default` Profile 的普通 API Key，需登录或切换到 `token-plan` Profile。
- **AK/SK 解析整组生效**：按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」顺序整组取值，不跨来源拼接字段。每个 RAM 用户最多 2 个 AccessKey；Secret 仅创建时可见。
- **凭据安全**：OAuth 凭据以明文存放在配置目录 `oauth/` 下；汇报状态只用 masked 字段，禁止回显完整 Key 或写入仓库、日志。
- **遥测**：默认采集命令名、成功与否、耗时、版本与运行环境等不含业务内容的信息，不采集 prompt、命令输出、API 输入输出与凭据。关闭：`bl config set telemetry false` 或 `bl config ui`。
- **破坏性操作**：`bl skill remove --name all` 会移除本地全部 CLI Skills（`npx skills` 安装的需用该工具移除）；卸载 CLI 只影响本地，删除 `~/.bailian`（Windows `%USERPROFILE%\.bailian`）会一并清理配置与凭据，卸载前按需备份。
- **交互式授权非 CI 方案**：`--no-browser` 仍是人工授权，不是设备码登录；无人值守场景请用 API Key 或环境变量注入。

## 常见故障速查

| 现象 | 处理 |
| --- | --- |
| `bl: command not found` | 全局 bin 目录加入 PATH |
| 安装报 `engines` | Node.js 升级到 ≥ 18.17.0，或改用二进制脚本 |
| 401 / 鉴权失败 | 按 Key 类型重新登录（普通 / Token Plan） |
| `No OpenAPI AK/SK credentials found` | 执行 `bl auth login --open-api` 或直接传入 AK/SK |
| 企业网络无法访问 npm | 配置 registry 镜像或代理，或改用二进制安装 |

## 来源文档

- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)
- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)



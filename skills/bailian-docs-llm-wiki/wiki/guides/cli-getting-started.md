# cli getting started

阿里云百炼 CLI（命令 `bl` / `bailian`）是面向 AI Agent 的命令行工具，把文本对话、图像/视频生成、语音、知识库检索等全模态能力封装为结构化工具调用，同时提供模型训推、应用编排、Agent、沙箱、账号用量等管控运维命令。本页汇总安装、鉴权、首次调用与常见限制，帮助开发者在终端或 Agent 框架中完成接入。CLI 本身免费开源，按实际模型与应用调用计费。

## 支持的能力范围

命令按产品线组织，完整清单见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)：

| 分类 | 主要能力 |
| --- | --- |
| 模型调用 | 文本对话与 Omni 全模态、图像生成与编辑、视频生成与编辑、TTS/ASR、视觉理解、ParseX 文档解析、批量推理、决策模型 |
| 模型训练与部署 | 数据集管理、多模态微调、模型部署与吞吐预留、从 OSS 导入自定义模型 |
| Agent 基础设施 | Managed Agent、Flow Agent、RAG、Memory、联网搜索、MCP & Skill、Sandbox |
| 平台管理与工具 | 用量与配额、监控日志告警、鉴权/配置/Profile 与通用工具 |

兼容 Claude Code、Qwen Code、OpenCode、Grok Build、Codex 等主流 Agent 框架；每个 `bl` 命令均为结构化工具调用，便于 Agent 组合成任务流水线。

## 安装

前置条件：可访问 npm registry 或 `bailian.aliyun.com`；走 npm 安装需 **Node.js ≥ 18.17.0** 与 npm。详细步骤见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

```bash
# 方式一：npm（已有 Node.js 环境）
npm install -g bailian-cli

# 方式二：二进制脚本（无需 Node.js），macOS / Linux
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
```

Windows PowerShell：`irm https://bailian.aliyun.com/cli/install.ps1 | iex`

校验与更新：

```bash
bl --version
which bl        # Windows: where bl
bl update       # 检查并升级到最新版本
```

安装后 PATH 中新增 `bl`（短别名）与 `bailian`（全名）。已装阿里云 CLI 时可用 `aliyun bl <子命令>` 调用同一套命令，宿主提供的 AccessKey 按阿里云环境变量处理，无需在 `bl` 配置中重复保存。

> **注意**：即使本机有 pnpm / yarn，也必须用 npm 安装 `bailian-cli`；只有 pnpm 时改用二进制脚本。提示 `command not found` 时，把 `npm config get prefix` 下的 `bin` 目录（或脚本输出路径）加入 PATH。

### 安装 Skills

```bash
bl skill init      # 官方推荐，一次装齐全部 bailian-* Skills（含 bailian-protocol）
```

`bl skill init` 不可用时改用 skills 工具（需本机 Git）：

```bash
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g
```

> **注意**：最新 skills 要求 Node.js ≥ 22.20，而 CLI 自身只要求 ≥ 18.17.0。Node.js 18 环境必须固定 `skills@1.5.18`，不要直接用 `npx skills`。`--skill '*'` 可替换为具体名称，`--list` 查看仓库内全部 Skill。`bl skill remove --name all` 会移除本地 CLI Skills 导致 Agent 失效；通过 `npx skills` 安装的 Skill 需用该工具移除。

## 鉴权配置

CLI 命令按所需凭证分四类：**模型调用类**（需模型 API Key）、**控制台类**（需控制台票）、**OpenAPI 管控类**（需 AK/SK 或 STS）、**免鉴权类**（版本/帮助等）。多种凭证可共存。

| 方式 | 命令 | 覆盖范围 | 有效期 |
| --- | --- | --- | --- |
| OAuth（推荐） | `bl auth login --oauth` | 控制台类 + OpenAPI 管控类，**不含模型 API Key** | 多天有效，过期自动续期 |
| API Key（普通） | `bl auth login --api-key <key>` | 模型调用类 | 长期有效，手动轮转 |
| API Key（Token Plan） | `bl auth login --config token-plan --api-key <sk-sp-key>` | 模型调用类（扣减订阅额度） | 长期有效 |
| OpenAPI AK/SK | `bl auth login --open-api [--access-key-id ... --access-key-secret ...]` | OpenAPI 管控类，并可自动换取控制台凭证 | AK/SK 长期有效 |
| 临时访问令牌 | `bl auth generate-access-token` | 由已有 OpenAPI 凭证派生，适合 Postman/CI | 短期有效 |
| 控制台登录 | `bl auth login --console` | 控制台类 + 模型调用类（自动创建一个普通 API Key） | 登录态仅 1 天 |

关键参数：

- `--no-browser`：SSH / 容器等无浏览器环境，打印链接后把完整回调 URL（含 `code`、`state`）粘回同一会话。OAuth 回调地址 `http://127.0.0.1:12345/oauth/callback` 不监听端口，浏览器报连接失败属正常。
- `--token-stdin`：控制台登录时从标准输入导入访问令牌。
- `--client-id` / `--authorization-url`：覆盖内置 OAuth 应用配置。
- `--security-token`：使用 STS 临时凭证时追加。
- `--console-site international`：国际站引导页。
- OAuth 要求 CLI **≥ 2.16.0**，低版本先 `bl update`。

环境变量方式（不落盘，适合 CI）：模型调用设 `DASHSCOPE_API_KEY`（接入地址可用 `BAILIAN_BASE_URL` 覆盖）；OpenAPI/控制台设 `BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET`、可选 `BAILIAN_SECURITY_TOKEN`。AK/SK 按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」**整组**解析，不跨来源拼接字段。

校验与切换：

```bash
bl auth status --output json     # 脱敏查看各凭证来源
bl config list                   # 查看全部 Profile
bl config use --name token-plan  # 切换当前生效 Profile
bl auth logout                   # 清除本地凭证；--aliyun 撤销 OAuth 会话
```

> **注意**：[快速开始](../../raw/cli/getting-started/quickstart.md) 以 `bl auth login --console` 作为默认鉴权入口，而 [安装与鉴权](../../raw/cli/getting-started/installation.md) 推荐 OAuth。两者不等价：控制台登录态仅 1 天有效且不覆盖 OpenAPI 管控类，OAuth 不创建模型 API Key。生产/长期使用建议 OAuth + 单独配置模型 API Key，控制台登录仅用于临时调试。

## 首次调用

核心范式是「让 Agent 阅读文档后自动装配」，三步即可跑通（见 [快速开始](../../raw/cli/getting-started/quickstart.md)）：

1. 把安装说明交给 Agent：`请阅读：https://bailian.aliyun.com/cli/install.md 并按照说明为我安装阿里云百炼 CLI`
2. 让 Agent 执行鉴权：`帮我执行 bl auth login --console 控制台登录`，随后 `bl auth status --output json` 确认。
3. 直接下发自然语言需求，例如 `帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤`，Agent 会自动选择模型（如 `qwen-image-3.0`）并组合 `bl` 命令完成生成。

部分管控命令（如 `bl token-plan list-seats`）需要 OpenAPI AK/SK，未配置时按 `bl auth status` 提示执行 `bl auth login --open-api`。

## 限制与注意事项

- **凭证不通用**：只配置 Token Plan API Key 无法使用 `app list`、`usage free`、`workspace` 等控制台命令，也不能做席位管理。
- **Token Plan 未扣减**：通常是当前生效凭据仍为 `default` Profile 的普通 API Key，需 `bl config use --name token-plan`。
- **AK/SK 配额**：每个 RAM 用户最多 2 个 AccessKey，超限需先在 RAM 控制台删除；Secret 仅创建时显示，丢失只能重建。引导页会创建 RAM 用户 `BailianAdmin-CLI-user`，要求账号具备 RAM 管理员权限。
- **凭据安全**：OAuth 凭据以明文存于配置目录 `oauth/` 下；汇报状态只用 masked 字段，禁止回显完整 Key 或写入仓库/日志。`--no-browser` 场景下回调 URL 可能显示在终端。
- **遥测**：默认采集命令名、成功与耗时、版本与运行环境等非业务信息，不采集 prompt、命令输出、API 输入输出与凭据。关闭：`bl config set telemetry false` 或 `bl config ui`。
- **卸载**：`npm uninstall -g bailian-cli`，或删除二进制（`~/.local/bin/bl`、`~/.local/bin/bailian`、`~/.local/share/bailian-cli`；Windows 为 `%LOCALAPPDATA%\bailian-cli`）。卸载不影响控制台 Key 与订阅；如需保留配置先备份 `~/.bailian`（Windows `%USERPROFILE%\.bailian`），该目录含凭据。
- **常见报错**：`engines` → Node.js 版本过低；`401` → 未登录或 Key 无效；`No OpenAPI AK/SK credentials found` → 执行 `bl auth login --open-api`；企业网络无法访问 npm → 配置镜像或代理。

## 来源文档

- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)
- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)




# cli getting started

阿里云百炼 CLI（命令 `bl` / `bailian`）是面向 AI Agent 的命令行工具，把百炼的全模态模型能力与平台管控能力封装为结构化工具调用，供 Claude Code、Qwen Code、OpenCode、Codex 等 Agent 框架直接调度。本页汇总安装、鉴权、首次调用的最短路径，以及各类凭证的能力边界与常见坑位。CLI 本身免费开源，费用按实际调用的模型/应用服务计费。

## 能力范围

命令按产品线组织（详见 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md)）：

| 分类 | 主要能力 |
| --- | --- |
| 模型调用 | 文本对话与 Omni 全模态、图像生成与编辑、视频生成/编辑、TTS 与 ASR、视觉理解、批量推理（CSV→JSONL、异步任务）、决策模型 |
| 训练与部署 | 数据集管理、按模态微调、模型部署与吞吐预留、从 OSS 导入自定义模型 |
| Agent 基础设施 | Managed Agent（生命周期/会话/状态）、Flow Agent（应用与工作流）、RAG 检索、Memory 长期记忆、联网搜索、MCP & Skill、Sandbox、ParseX 文档解析 |
| 平台管理 | 用量与配额、监控/日志/告警、鉴权与 Profile 配置 |

CLI 不绑定单一模型，Agent 会按任务自动选型（例如电商主图任务可能选用 `qwen-image-3.0`）。

## 安装

前置条件：可访问 npm registry 或 `bailian.aliyun.com`。npm 方式要求 **Node.js ≥ 18.17.0**；无 Node 环境用二进制脚本。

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

安装后 PATH 中新增 `bl`（短别名）与 `bailian`（全名）。已装阿里云 CLI 时可用 `aliyun bl ...` 调用同一套命令，此时宿主提供的 AccessKey 按阿里云环境变量解析，无需在 `bl` 配置中重复保存。

安装配套 Skills（让 Agent 具备完整调度能力）：

```bash
bl skill init                                   # 官方推荐，一次装齐全部 bailian-* Skills
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g   # 备选，需本机有 Git
```

> **注意**：CLI 只要求 Node.js ≥ 18.17.0，但最新版 `skills` 工具要求 Node.js ≥ 22.20。Node 18 环境必须固定 `skills@1.5.18`，否则安装失败。另外，即使本机有 pnpm / yarn，安装 `bailian-cli` 仍必须用 npm。

## 鉴权：关键参数与凭证边界

CLI 命令按所需凭证分四类：**模型调用类**（需模型 API Key）、**控制台类**（需控制台票，如 `app list`、`usage free`、`workspace`）、**OpenAPI 管控类**（需 AK/SK 或 STS，如 Token Plan 席位管理）、**免鉴权类**（`--version`、帮助等）。

| 方式 | 命令 | 覆盖范围 | 有效期 |
| --- | --- | --- | --- |
| OAuth（推荐，需 ≥ 2.16.0） | `bl auth login --oauth` | 控制台类 + OpenAPI 管控类，**不含模型 API Key** | 多天有效，过期自动续期 |
| API Key | `bl auth login --api-key <key>` | 模型调用类 | 长期有效，手动轮转 |
| Token Plan Key | `bl auth login --config token-plan --api-key <sk-sp-key>` | 模型调用类（走订阅额度） | 长期有效 |
| OpenAPI AK/SK | `bl auth login --open-api [--access-key-id ... --access-key-secret ...]` | OpenAPI 管控类；有效 AK/SK 可自动换取控制台票 | AK/SK 长期；临时令牌短期 |
| 控制台登录 | `bl auth login --console` | 控制台类 + 模型调用类（自动创建一个普通 API Key） | 登录态仅 1 天 |

常用参数：

- `--no-browser`：SSH / 容器等无浏览器环境，打印链接后把完整回调 URL（含 `code`、`state`）粘回同一会话。OAuth 回调地址为 `http://127.0.0.1:12345/oauth/callback`，不监听本地端口，浏览器报连接失败属正常。
- `--token-stdin`：控制台登录时从标准输入导入访问令牌。
- `--client-id` / `--authorization-url`：覆盖内置 OAuth 应用与授权地址（一般不需要）。
- `--security-token`：配合 STS 临时凭证生成访问令牌（`bl auth generate-access-token`）。
- `--console-site international`：国际站 AK/SK 引导页。
- `--output json`：结构化输出，便于 Agent 解析。

环境变量方式（不落盘，适合 CI）：

- 模型调用：`DASHSCOPE_API_KEY`，接入地址可用 `BAILIAN_BASE_URL` 覆盖。
- OpenAPI/控制台：`BAILIAN_ACCESS_KEY_ID`、`BAILIAN_ACCESS_KEY_SECRET`、可选 `BAILIAN_SECURITY_TOKEN`。AK/SK 按「命令参数 → 百炼环境变量 → 百炼配置 → 阿里云环境变量」**整组**解析，不跨来源拼接字段。

校验与切换：

```bash
bl auth status --output json     # 脱敏查看各凭证来源
bl config list                   # 列出 Profile
bl config use --name token-plan  # 切换生效 Profile
bl auth logout                   # 清除本地凭证；--aliyun 仅撤销 OAuth 会话
```

登录命令本身会先测试凭证可用性再保存，无需再跑一次模型调用做验证。

> **注意**：[快速开始](../../raw/cli/getting-started/quickstart.md) 引导用 `bl auth login --console`，而 [安装与鉴权](../../raw/cli/getting-started/installation.md) 明确推荐 OAuth。两者不冲突但侧重不同：控制台登录会自动创建模型 API Key、一步即可跑通模型调用，但登录态仅 1 天；OAuth 更持久且不创建 API Key，模型调用仍需单独配置 Key。长期开发建议 OAuth + API Key 组合。

## 使用方式

核心范式是「让 Agent 阅读文档后自动装配」，而非人工敲命令。三步接入：

1. 让 Agent 自行安装：

   ```text
   请阅读：https://bailian.aliyun.com/cli/install.md 并按照说明为我安装阿里云百炼 CLI
   ```

2. 让 Agent 完成鉴权（示例用控制台登录，也可换成 OAuth/API Key）：

   ```text
   帮我执行 bl auth login --console 控制台登录
   ```

3. 直接下发业务需求，Agent 自动选型并组合 `bl` 命令：

   ```text
   帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤
   ```

每个 `bl` 命令都是结构化工具调用，可被 Agent 串联成流水线。完整命令与能力清单见 [开始使用](../../raw/cli/getting-started.md) 所指向的能力参考章节。

## 限制与注意事项

- **凭证不通用**：只配 Token Plan API Key 无法使用控制台类与 OpenAPI 管控类命令；`bl token-plan list-seats` 等需先 `bl auth login --open-api`。
- **Token Plan 未扣减**：通常是当前生效的是 `default` Profile 的普通 Key。用 `bl config use --name token-plan` 切换，并用 `bl auth status --output json` 确认来源。
- **AK/SK 配额**：每个 RAM 用户最多 2 个 AccessKey；引导页需账号具备 RAM 管理员权限，会创建 `BailianAdmin-CLI-user`。AccessKey Secret 仅创建时可见。
- **凭据安全**：OAuth 凭据以明文存放在配置目录 `oauth/` 下；汇报鉴权状态只用 masked 字段，禁止回显完整 Key 或写入仓库/日志。
- **无浏览器 OAuth 是人工交互授权**，不是设备码登录，也不适用于无人值守 CI；CI 请用 API Key 或环境变量注入。SSH 用 `ssh -t user@host 'bl auth login --oauth --no-browser'`，容器用 `docker exec -it`。
- **遥测**：默认采集命令名、成功与否、耗时、版本与运行环境、调用来源类型及不含业务内容的参数；不采集 prompt、命令输出、API 输入输出与凭据，也不用于模型训练。关闭：`bl config set telemetry false` 或 `bl config ui`。
- **卸载**：`npm uninstall -g bailian-cli`，或删除二进制目录（`~/.local/bin/{bl,bailian}`、`~/.local/share/bailian-cli`；Windows 为 `%LOCALAPPDATA%\bailian-cli`）。卸载不影响控制台 Key 与订阅；如需保留配置先备份 `~/.bailian`（Windows `%USERPROFILE%\.bailian`）。`bl skill remove --name all` 会移除本地 CLI Skills，导致 Agent 失去调度能力；`npx skills` 装的 Skill 需用该工具移除。

### 常见故障速查

| 现象 | 处理 |
| --- | --- |
| `bl: command not found` | `npm config get prefix`，把其下 `bin` 加入 PATH；二进制安装按脚本提示路径加入 |
| 安装报 `engines` | Node.js 升级到 ≥ 18.17.0，或改用二进制脚本 |
| 401 / 鉴权失败 | 按 Key 类型重新登录（普通 Key 或 `--config token-plan`） |
| `No OpenAPI AK/SK credentials found` | `bl auth login --open-api`，或直接用 `--access-key-id/--access-key-secret` 保存 |
| 企业网无法访问 npm | 配置 registry 镜像或代理；或改用二进制安装 |

## 来源文档

- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)



# cli getting started

阿里云百炼 CLI 是面向 AI Agent 的命令行工具，将文本对话、图像/视频生成、语音合成识别等全模态能力封装为结构化工具调用，同时提供模型训推、Agent、沙箱等平台管控运维能力。安装配置后，向 Agent 下发自然语言需求即可在终端完成对应任务，兼容 Claude Code、Qwen Code、OpenCode 等主流 Agent 框架。CLI 本身免费开源，按实际模型调用计费。

## 支持的能力与功能

根据 [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) 的能力参考，CLI 命令按产品线组织为四大类：

| 类别 | 核心能力 |
|------|----------|
| **模型调用** | 文本对话与全模态交互、图像生成与编辑、视频生成与编辑、语音合成与识别（TTS/ASR）、视觉理解、文档解析（ParseX）、批量推理、决策模型 |
| **模型训练与部署** | 数据集管理、模型微调（文本/音频/图像/视频）、模型部署与吞吐预留、自定义模型导入（OSS） |
| **Agent 基础设施** | Managed Agent 生命周期管理、Flow Agent 工作流调用、RAG 知识库检索、长期记忆（Memory）、联网搜索、MCP & Skill 编排、沙箱管理 |
| **平台管理与工具** | 用量与配额统计、监控日志告警、鉴权配置与 Profile 管理 |

## 安装

### 前置条件

- npm 安装方式：**Node.js ≥ 18.17.0** + npm
- 二进制脚本安装：无需 Node.js

### 安装方式

**npm（已有 Node.js 环境）：**

```bash
npm install -g bailian-cli
```

> **注意**：即使本机已安装 pnpm / yarn，仍必须使用 npm 安装 `bailian-cli`，不要改用其他包管理器。

**二进制脚本（macOS / Linux）：**

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
```

**Windows（PowerShell）：**

```powershell
irm https://bailian.aliyun.com/cli/install.ps1 | iex
```

安装成功后 PATH 中新增 `bl`（短别名）和 `bailian`（全名）两个命令。校验：

```bash
bl --version
which bl   # Windows 用 where bl
```

后续可通过 `bl update` 更新到最新版本。详细安装说明见 [安装与鉴权](../../raw/cli/getting-started/installation.md)。

### 安装 Skills

CLI 安装完成后，需安装配套 Skills 让 Agent 具备完整能力调度：

```bash
bl skill init
```

该命令一次装齐全部 `bailian-*` Skills。若不可用，可改用 skills 工具（需 Git；Node.js 18 环境固定 `skills@1.5.18`）：

```bash
npx skills@1.5.18 add modelstudioai/cli --skill '*' -g
```

## 鉴权配置

安装后必须完成鉴权才能调用 API。CLI 命令按所需凭证分为四类：

| 命令类型 | 所需凭证 | 示例 |
|----------|----------|------|
| 模型调用类 | 模型 API Key | 对话、生图、生视频 |
| 控制台类 | 控制台登录票据 | `app list`、`usage free` |
| OpenAPI 管控类 | AK/SK 或 STS | Token Plan 席位管理 |
| 免鉴权类 | 无 | `--version`、`--help` |

### 主要鉴权方式

**OAuth（推荐）** — 一次授权覆盖控制台与 OpenAPI 管控，票据过期自动续期：

```bash
bl auth login --oauth
```

无法打开浏览器时加 `--no-browser`，将回调 URL 粘回 CLI 会话。

> **注意**：OAuth 不会创建模型 API Key，模型调用仍需另行配置 API Key。这与 [快速开始](../../raw/cli/getting-started/quickstart.md) 中推荐的控制台登录方式不同——控制台登录会自动创建一个普通模型 API Key，但登录状态仅 1 天有效。

**API Key** — 适合 CI 等无浏览器环境：

```bash
# 普通 API Key
bl auth login --api-key <你的_API_Key>

# Token Plan
bl auth login --config token-plan --api-key <你的_API_Key>
```

**控制台登录** — 同时打通控制台能力和模型调用：

```bash
bl auth login --console
```

**环境变量注入**（不落盘）：

- 模型调用：设置 `DASHSCOPE_API_KEY`
- OpenAPI：设置 `BAILIAN_ACCESS_KEY_ID` + `BAILIAN_ACCESS_KEY_SECRET`

### 校验与切换

```bash
bl auth status --output json    # 查看当前凭据状态（脱敏输出）
bl config list                  # 查看全部 Profile
bl config use --name <profile>  # 切换 Profile
```

## 快速开始（3 步接入）

根据 [快速开始](../../raw/cli/getting-started/quickstart.md)，核心接入范式是"让 Agent 阅读文档后自动装配"：

1. **安装 CLI** — 向 Agent 发送：`请阅读：https://bailian.aliyun.com/cli/install.md 并按照说明为我安装阿里云百炼 CLI`
2. **鉴权配置** — 向 Agent 发送：`帮我执行 bl auth login --console 控制台登录`
3. **下发需求** — 直接用自然语言描述任务，例如：`帮我生成一套电商主图，6 张图，产品是纯黑色夏日男装 T 恤`

Agent 会自动选择合适模型并调用 CLI 完成任务。每个 `bl` 命令都被设计为结构化工具调用，便于 Agent 组合成复杂任务流水线。

## 关键参数与命令速查

| 命令 | 用途 |
|------|------|
| `bl --version` | 查看版本 |
| `bl update` | 更新 CLI |
| `bl skill init` | 一键安装全部 Skills |
| `bl auth login --oauth` | OAuth 登录 |
| `bl auth login --api-key <key>` | API Key 登录 |
| `bl auth login --console` | 控制台登录 |
| `bl auth login --open-api` | OpenAPI AK/SK 配置引导 |
| `bl auth status --output json` | 查看鉴权状态 |
| `bl auth logout` | 退出登录 |
| `bl config use --name <profile>` | 切换 Profile |
| `bl config set telemetry false` | 关闭遥测采集 |

## 限制与注意事项

- **Node.js 版本要求**：npm 安装需 ≥ 18.17.0；最新 skills 工具要求 ≥ 22.20，低版本需固定 `skills@1.5.18`。
- **OAuth 最低版本**：CLI ≥ 2.16.0 才支持 OAuth 登录。
- **Token Plan 与普通 Key 隔离**：Token Plan 需使用订阅 API Key 登录到 `token-plan` Profile，否则不会扣减 Token Plan 额度。仅配置 Token Plan Key 无法使用控制台类和 OpenAPI 管控类命令。
- **AK/SK 数量限制**：每个 RAM 用户最多 2 个 AccessKey，达上限需先删除再创建。
- **遥测数据**：CLI 默认采集命令名称、耗时、版本等非业务信息用于产品优化，不采集 [prompt](prompt.md)、输出内容或凭据。可通过 `bl config set telemetry false` 关闭。
- **安全提醒**：切勿在日志、仓库或聊天记录中暴露完整 API Key；OAuth 凭据以明文保存在 `~/.bailian/oauth/` 下，需妥善保管。
- **卸载注意**：卸载前如需保留配置，先备份 `~/.bailian`（Windows 为 `%USERPROFILE%\.bailian`）。

## 来源文档

- [阿里云百炼 CLI](../../raw/cli/getting-started/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/overview)
- [安装与鉴权](../../raw/cli/getting-started/installation.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/installation)
- [开始使用](../../raw/cli/getting-started.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/getting-started)
- [快速开始](../../raw/cli/getting-started/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/cli/quickstart)



# 沙箱执行环境

沙箱执行环境是百炼平台为 AI 智能体提供的隔离运行容器，用于安全地执行代码、操作浏览器和处理文件。每个沙箱实例拥有独立的计算资源、文件系统与网络策略，生命周期由平台托管，开发者通过 API 或 SDK 按需创建和释放。

## 平台中的三种沙箱体系

百炼在不同产品层提供了三套沙箱机制，面向不同集成场景：

### Harness Agent Sandbox（E2B 兼容）

面向需要直接操控沙箱的开发者，兼容 E2B SDK/API 协议。通过控制台创建**模版（Template）**定义运行环境，再基于模版启动**实例（Sandbox）**。

提供三类基础镜像：

| 镜像 | 标识 | 能力 | 典型场景 |
|------|------|------|----------|
| 代码解释器 | `code-interpreter-v1` | Python / Node.js 执行 | 数据分析、脚本运行 |
| 浏览器 | `browser` | CDP 接入，3000 端口 | 网页自动化、截图、E2E 测试 |
| 全能型 | `all-in-one` | 浏览器 + Code Interpreter | 浏览器产物需立即做数据处理的连续任务 |

另有 **Harness 模版**，内置完整 Agent 运行时（DeepSeek Harness / OpenClaw / Codex / Hermes Agent），预装终端、浏览器、文件管理、VNC、VSCode Server 等工具，支持多平台消息接入与 Cron 调度。

### Managed Agents Environment

Managed Agents 体系中，Environment 作为独立资源定义沙箱配置，可被多个 Session 复用。Agent 的内置工具（`bash`、`write`、`read`、`edit`、`glob`、`grep` 等）在 Environment 提供的沙箱内执行。

- 类型固定为 `cloud`（云端容器），创建后不可修改。
- 通过 `config.packages` 按包管理器（`apt` / `pip` / `npm`）声明预装依赖。
- 网络策略当前仅支持 `unrestricted`（放行全部出站）。
- 依赖安装完成前环境不可被 Session 绑定。
- 纯 LLM 分类类 Agent（无工具调用）可不绑定 Environment；需要 bash / 文件读写则必须挂载。

### OpenAI 兼容 Agents Environment

[OpenAI 兼容接口](openai-compatible-interface.md)下的托管运行环境，类型固定为 `openai_hosted`，支持更丰富的初始化配置：

- 预装包按 `npm` / `python` / `system` 分组。
- 网络策略支持 `enabled`、`disabled`、`restricted`（白名单域名）。
- 可挂载初始文件（落盘到 `/workspace/`）、Skill（最多 32 项）、Vault（最多 10 个）。
- 支持 `setup_commands` 按顺序执行初始化命令。
- 可通过 Environment Template 冻结配置快照并复用。
- 创建后异步准备，状态流转 `pending` → `ready` → `connected`，只有 `ready` 才能被 Session 引用。

## 关键参数与配置

### Harness Sandbox 接入参数

| 参数 | 说明 |
|------|------|
| `api_url` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| `headers.Authorization` | `Bearer <百炼 API Key>`，实际业务鉴权 |
| `api_key` | E2B SDK 占位参数，格式 `e2b_` + 十六进制字符，推荐 `e2b_${ALIYUN_UID}`，不参与百炼鉴权 |
| `template` | 模版的 `templateCode` |
| `timeoutMs` | 实例超时，浏览器类建议 300s–900s |

SDK 版本约束：

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"
```

### 模版配置（Harness Sandbox）

- **资源规格**：`cpuCount` 与 `memoryMB` 必须同时传递且大于 0，匹配平台支持的组合。
- **文件挂载**：`mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头，最多 5 个文件。路径不在该目录下时接口静默接受但实例中不会出现文件。
- **网络配置**：`allowOut`（白名单）/ `denyOut`（黑名单）。
- **环境变量**：键值对注入。
- **生命周期**：`autoPauseTime`（空闲自动暂停）与 `maxRunningTimeout`（最大存活时间）二选一，范围 300–604800 秒（最长 7 天）。

### Managed Agents Environment 创建参数

```json
{
  "name": "data-sandbox",
  "config": {
    "type": "cloud",
    "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy"]},
    "networking": {"type": "unrestricted"}
  }
}
```

- `scope` 默认 `organization`，工作空间全部成员可见与复用。
- 支持归档（软删除，可恢复）与硬删除。
- 更新采用部分更新语义。

### OpenAI 兼容 Environment 创建参数

| 字段 | 说明 |
|------|------|
| `environment.type` | 固定 `openai_hosted` |
| `environment.packages` | 按 `npm` / `python` / `system` 分组 |
| `environment.network.access` | `enabled` / `disabled` / `restricted` |
| `environment.network.allowed_domains` | `restricted` 时必须非空，只接受主机名 |
| `environment.files` | 初始文件，路径须在 `/workspace/` 内 |
| `environment.skills` | 最多 32 项，含 `skill_id` 和可选 `version` |
| `environment.env` | 环境变量，变量名不能是 `PATH` |
| `environment.setup_commands` | 初始化命令，`cwd` 默认 `/workspace` |
| `environment.vault_ids` | 挂载 Vault，最多 10 个 |

## 文件与沙箱的关系

三套体系均支持将文件挂载到沙箱供工具读写：

- **Harness Sandbox**：通过模版 `mntConfig` 或 API 上传挂载文件，落盘到 `/home/user/workspace/uploads/`。
- **Managed Agents**：通过 Files API 上传文件（需审核至 `available`），挂载到 Session 时服务端做内部拷贝，副本仅对应会话可见。工作空间总容量 100 GB，文件保留期 30 天。
- **OpenAI 兼容**：源文件经 `POST /agents/file` 上传并审核（`checking` → `processed`），创建 Environment 时通过 `files` 字段写入 `/workspace/`。

## 生命周期管理

### Harness Sandbox 实例操作

```text
创建模版 → 轮询构建状态至 ready → 创建实例(running)
→ connect / pause / resume → DELETE 释放
```

支持暂停（pause）与恢复（resume），暂停期间不计算运行时间。

### Managed Agents / OpenAI 兼容 Environment

环境创建后经历依赖安装或异步准备阶段，就绪后方可被 Session 绑定。Session 创建时快照 Agent 配置，后续编辑 Agent 不影响已有会话。

## CLI 入口

百炼 CLI 提供 `bl sandbox` 子命令管理 Harness Sandbox，`bl managed-agent` 管理 Managed Agents 的 Environment 与 Session。任意命令追加 `--help` 查看完整参数。

## 注意事项

- Harness Sandbox 当前仅支持 `cn-beijing` 地域，`workspace_id` 必须与 API Key、模版所属工作空间一致。
- OpenAI 兼容 Environment 中 `desktop.enabled=true` 和非空 `plugins` 当前会被拒绝（400）。
- 挂载 `unrestricted` Credential 时，必须将网络设为 `restricted` 并配置合法域名白名单。
- Managed Agents 的文件直传上限文档间存在矛盾（10 MB vs 50 MB），建议按更严格限制设计。

## 关联主题页

- [agent development sandbox](../guides/agent-development-sandbox.md)
- [sandbox api](../api/sandbox-api.md)
- [managed agents api environment api](../api/managed-agents-api-environment-api.md)
- [openai compatible agents api openai compatible agents api environment](../api/openai-compatible-agents-api-openai-compatible-agents-api-environment.md)
- [managed agents api files api](../api/managed-agents-api-files-api.md)
- [managed agents api skills api](../api/managed-agents-api-skills-api.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [agent development tongyi deepsearch](../guides/agent-development-tongyi-deepsearch.md)
- [cli capabilities](../guides/cli-capabilities.md)



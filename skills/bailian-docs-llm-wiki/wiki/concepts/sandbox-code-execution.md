# 沙箱与代码执行环境

沙箱是百炼平台为 AI 智能体提供的云端隔离运行环境，让 Agent 在受控容器中执行代码、操作浏览器、读写文件，而不触及宿主系统或其他租户的资源。平台通过「模版/环境定义 → 实例」的两级模型管理沙箱：先声明镜像、依赖、网络策略等配置，再按需派生独立实例，实现配置复用与资源隔离。

## 核心模型

不同接入体系对沙箱的抽象略有差异，但共享同一套设计思路：

| 概念 | 所属体系 | 说明 |
| --- | --- | --- |
| 模版（Template） | Harness Sandbox | 运行环境配置，含基础镜像或 Harness 类型、资源规格、文件挂载、网络策略、环境变量与生命周期，通过 `templateCode` 引用 |
| 实例（Sandbox） | Harness Sandbox | 基于模版启动的一次运行，拥有独立计算资源、文件系统与网络隔离，通过 `sandboxID` 引用 |
| Environment | Managed Agents / OpenAI 兼容 API | 云端托管的沙箱容器模板，声明预装包与网络策略，可被多个会话复用 |
| Session | Managed Agents | Agent 绑定 Environment 的一次运行实例，创建时快照 Agent 配置 |

**实例生命周期**：创建 → 暂停（保留文件系统与内存状态）→ 恢复（从暂停点继续）→ 释放（回收资源）。基础模版实例的空闲超时与最大存活时间二选一，最长保持 7 天；Harness 模版实例最长运行 7 天，到期未手动暂停或恢复则自动释放。

## 在不同场景中的使用

### 1. Harness Sandbox：直接操作沙箱

面向需要在 Agent 链路中集成沙箱能力的开发者，兼容 E2B SDK/API 协议。可通过控制台、E2B SDK、DashScope SDK 或 REST API 创建模版与实例，在沙箱中运行代码、操作浏览器、读写文件。

支持的基础镜像：

| 镜像标识 | 说明 | 适用场景 |
| --- | --- | --- |
| `code-interpreter-v1` | 轻量代码执行，支持 Python / Node.js | 代码执行、数据分析、脚本运行 |
| `browser` | 浏览器环境，3000 端口提供 browser 服务 | 网页自动化、截图、UI 测试 |
| `all-in-one` | 集成多运行时，3000 端口 browser + 5000 端口 Code Interpreter/envd | 浏览器产物需立即交给代码处理的连续任务 |

此外提供 Harness 全托管模版（API 中对应 `MANAGED`），内置 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 等运行时，预置终端、浏览器、文件、Python RPC 工具集及 Cron 调度器与多平台消息能力。

### 2. Managed Agents：会话绑定的托管沙箱

Managed Agents 负责会话状态持久化、独立沙箱环境和工具执行编排。Environment 作为沙箱容器模板独立于 Agent 管理，Session 创建时绑定 `environment_id`。Agent 的内置工具（`bash`、`write`/`read`/`edit`、`glob`/`grep` 等）均在沙箱内执行。

- 挂载 Git 仓库时必须同时设置 `sandbox.enable_snapshot=true` 和 `snapshot_persistent_seconds`（86400～2592000 秒）。
- 文件通过 Files API 上传后挂载到会话，服务端内部拷贝生成带 `scope: {"type": "session"}` 的新副本；删除原始文件不影响已挂载的沙箱副本。

### 3. OpenAI 兼容 Agents API：异步准备的托管环境

Environment 为 Session 提供容器、依赖包、环境变量、网络策略、初始文件和 Skill，`type` 固定为 `openai_hosted`。集成顺序为「上传文件 → 创建环境 → 等待 ready → 创建 Session」。

创建返回 `201` 仅表示环境已登记并开始异步准备，此时 `status` 通常为 `pending`，必须轮询到 `ready` 后再创建引用该环境的 Session。状态取值：`pending`、`ready`、`connected`、`disconnected`、`suspended`、`expired`、`failed`。注意 `connected` 不保证后续每条命令都成功。

### 4. Skill 与 Token Plan：沙箱内的能力扩展

Skill（技能包）以 ZIP 形式上传并挂载到智能体，在沙箱内提供可复用的处理能力；只有 `active` 状态的 Skill 可挂载，且必须指定具体版本号。Token Plan 的 Agent 工具（Claude Code、Codex、OpenCode 等）则通过 Slash Command、Skill 或 Agent 调用图像/视频/语音等原生接口，在文本协议之外扩展执行能力。

## 关键参数与配置

### 鉴权与接入地址

数据面通过 E2B SDK 接入，管控面统一使用 HTTP Header 携带百炼 API Key：

```text
Authorization: Bearer <your-api-key>
```

API 基地址按工作空间与地域拼装（当前仅支持 `cn-beijing`）：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```

> **注意**：不同模块的 BASE_URL 后缀不一致——实例/模板类接口带 `/sandbox`，模板文件接口为 `/api/v1/agentstudio`，托管 Agent 相关接口使用 `/agent-runtime`。拼接请求时按接口所属模块选择前缀，不要统一套用。

E2B SDK 的 `api_key` 仅为满足协议格式校验（推荐 `e2b_${ALIYUN_UID}`），百炼侧不用它做业务鉴权，真实鉴权走 `Authorization` 头。托管 Agent 的模型调用 Key 独立于平台 API Key。

### SDK 版本约束

E2B SDK 必须固定验证版本，更高版本创建实例时返回 405：

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"
```

Node.js：`npm install e2b@2.31.0`；AIO 场景另需 `@e2b/code-interpreter@2.6.1`。DashScope SDK（管控面）：Java `>= 3.0.0`（JDK 8+）、Python `>= 2.1.5`（Python 3.9+）。

### 环境与模版配置

| 配置项 | 说明与约束 |
| --- | --- |
| 预装依赖 | 按包管理器分组：Managed Agents 用 `apt`/`pip`/`npm`；OpenAI 兼容 API 用 `npm`/`python`/`system`。安装需预热，完成前环境不可被会话绑定 |
| 网络策略 | Harness 支持白名单/黑名单；Managed Agents 目前仅 `unrestricted`；OpenAI 兼容 API 支持 `enabled`/`disabled`/`restricted`，`restricted` 时 `allowed_domains` 必须非空且只接受主机名 |
| 环境变量 | 键值对注入；OpenAI 兼容 API 中变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不能为 `PATH`，不能以保留前缀开头 |
| 文件挂载 | Harness 初始化到 `/home/user/workspace/uploads/`，最多 5 个文件；OpenAI 兼容 API 用 `file_id` + `/workspace/` 内绝对路径 |
| 密钥库引用 | 仅保存引用，实例启动时生效，可跨模版复用 |
| 生命周期 | 空闲超时与最大存活时间二选一，最长 7 天 |

### 模版类型区分（Harness Sandbox）

由 `imageType` 区分（与 `templateType` 的 `CUSTOM`/`OFFICIAL` 不是同一概念）：

- `BASE`：基础模板，不允许传 `harnessType`、`modelConfig`、`agentInfraConfig`。
- `MANAGED`：全托管模板，必须传 `harnessType`；传入 `modelConfig` 或 `agentInfraConfig`（即使 `{}`）时必须显式声明 `imageType: "MANAGED"`。

> **注意**：`harnessType` 在创建模版接口列出 `dsh`、`openclaw`、`codex`、`hermes` 四种取值，但一键启动 Agent 与实例查询接口只承认 `deepseek-harness` 和 `openclaw`。两套字段命名与可选范围不同，跨接口传值时需做映射，实际可用范围以 `GET /template-config` 返回为准。

## 使用限制速查

- **地域**：当前仅 `cn-beijing`。
- **文件**：单文件直传上限 50 MB，工作空间总容量 100 GB，保存时效 30 天；直传与会话沙箱拷贝的文件 `downloadable` 均为 `false`。
- **Skill 包**：ZIP ≤ 50 MB，解压后累计 ≤ 100 MB，根目录须含带 `name`/`description

## 关联主题页

- [agent development sandbox](../guides/agent-development-sandbox.md)
- [sandbox api](../api/sandbox-api.md)
- [managed agents api environment api](../api/managed-agents-api-environment-api.md)
- [openai compatible agents api openai compatible agents api environment](../api/openai-compatible-agents-api-openai-compatible-agents-api-environment.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [managed agents api files api](../api/managed-agents-api-files-api.md)
- [skill api overview](../api/skill-api-overview.md)
- [token plan best practice](../guides/token-plan-best-practice.md)



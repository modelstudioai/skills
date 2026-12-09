# 沙箱执行环境

沙箱执行环境是百炼为 AI 智能体提供的云端隔离运行时，在独立计算资源中执行代码、操作浏览器和读写文件，与宿主及其他租户网络隔离。平台提供两套形态：面向通用代码执行的 Harness Sandbox（兼容 E2B 协议），以及作为 Managed Agents / OpenAI 兼容 Agents API 中 Environment 资源的托管运行环境。

## 核心模型

无论哪套形态，沙箱都遵循「配置模板 → 启动实例」的两层结构：

| 概念 | Harness Sandbox | Managed Agents / OpenAI 兼容 |
| --- | --- | --- |
| 环境配置 | 模版（Template），`templateCode` 引用 | Environment，`env_<ULID>` 引用；另有可复用的 environment template |
| 运行实例 | 实例（Sandbox），`sandboxID` 引用 | Session 绑定 Environment 后拉起容器 |
| 复用方式 | 一个模版启动多个实例 | 一个 Environment 被多个会话复用 |

Environment 独立于 Agent 管理。纯 LLM 分类型 Agent（无工具调用）可以不绑定 Environment；只有需要 `bash`、文件读写等工具时才需要沙箱。

## 场景一：Harness Sandbox（E2B 兼容）

适用于自行编排 Agent 逻辑、只需要一个安全执行环境的场景，也承载高代码应用的 Python 全代码 Agent 部署。

基础镜像三类：`code-interpreter-v1`（Python/Node.js）、`browser`、`all-in-one`。Harness 模版则内置 DeepSeek Harness、OpenClaw、Codex、Hermes 四种托管 Agent 运行时，预装终端、浏览器、文件、Python RPC、VNC、VSCode Server 及 Cron 调度。

管控面基地址按工作空间拼装，当前仅支持 `cn-beijing`：

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox
```

鉴权走 HTTP Header `Authorization: Bearer <百炼 API Key>`。E2B SDK 必填的 `api_key` 只是协议占位，不参与业务鉴权，推荐填 `e2b_${ALIYUN_UID}`。API Key 与模版必须属于同一工作空间。

```python
from e2b import Sandbox

sbx = Sandbox.create(
    api_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox",
    api_key=f"e2b_{ALIYUN_UID}",
    template="<templateCode>",
)
```

SDK 版本必须固定，更高版本创建实例会返回 405：

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"   # run_code
pip install "dashscope==2.1.5"              # 管控面
```

Node.js 侧 AIO 示例使用 `@e2b/code-interpreter@2.6.1`。

首次使用需完成 SLR 服务授权（角色 `AliyunServiceRoleForSFMSandbox`）。

## 场景二：Managed Agents 的 Environment

Managed Agents 由服务端维护会话状态与沙箱环境，Environment 定义工具调用的执行容器与预装依赖。通过 `/environments` 系列接口管理生命周期（创建、获取、列出、更新、归档、删除）。

```json
{
  "type": "cloud",
  "packages": {
    "apt": ["ffmpeg"],
    "pip": ["pandas", "numpy"],
    "npm": ["lodash"]
  },
  "networking": {"type": "unrestricted"}
}
```

- `config.type` 目前仅 `cloud`，创建后不可修改。
- `config.packages` 按包管理器分组；安装需要预热时间，完成前环境不可被会话绑定。
- `config.networking` 目前仅支持 `{"type": "unrestricted"}`，放行全部出站访问。
- 更新为部分更新语义，但 `config.packages` 和 `metadata` 传入即整体替换，未列出的包会被移除。
- 已绑定的运行中会话使用绑定时的快照，不受更新影响；新会话使用更新后的配置。
- 归档是软删除，已绑定会话继续可用；删除是硬删除，不可恢复。

## 场景三：OpenAI 兼容 Agents API 的 Environment

同一套沙箱能力的 OpenAI 协议入口，请求需带 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `OpenAI-Beta: agents=v1`。相比 Managed Agents 版本，配置面更细：

| 字段 | 说明 |
| --- | --- |
| `type` | 固定 `openai_hosted` |
| `environment_template_id` | 引用当前工作空间的模板 |
| `packages` | 按 `npm` / `python` / `system` 分组 |
| `env` | 变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不能为 `PATH` 或保留前缀 |
| `network.access` | `enabled` / `disabled` / `restricted` |
| `network.allowed_domains` | `restricted` 时必须非空，只接受主机名，不含协议、端口、通配符 |
| `files[]` | `file_id` + `/workspace/` 内绝对路径 |
| `setup_commands[]` | 按顺序执行，`cwd` 默认 `/workspace` |
| `skills[]` | `skill_reference` + `skill_id`，最多 32 项，省略 `version` 时冻结 `latest` |
| `vault_ids` | 挂载 Vault，最多 10 个 |
| `desktop.enabled` | 当前仅接受 `false` |

文件写入是两步流程：先 `POST /agents/file` 上传源文件，再 `POST /agents/environments/{id}/files` 写入环境路径。

环境状态机：`pending`、`ready`、`connected`、`disconnected`、`suspended`、`expired`、`failed`。创建返回 `201` 只代表已登记并开始异步准备，此时通常仍是 `pending`，直接创建 Session 可能失败——务必轮询到 `ready` 再绑定。支持 `Idempotency-Key`：同键同正文返回已有资源，同键不同正文返回 `409`。

## 关键参数与约定

**资源规格**：Harness Sandbox 创建模版时 `cpuCount` 与 `memoryMB` 必须同时传且匹配平台规格组合，可用组合通过 `GET /template-config` 查询。控制台对应基础款 / 进阶款 / 旗舰款三档。

**文件挂载**：Harness Sandbox 初始化目录为 `/home/user/workspace/uploads/`，最多 5 个文件。`mntConfig.mountPath` 必须以该目录开头，否则接口接受配置但文件不会出现；`originFileId` 必须是 `source=sandbox_template` 且 `status=available` 的文件。OpenAI 兼容侧的路径约束则是 `/workspace/` 内绝对路径。

**生命周期**：空闲超时与最大存活时间二选一，最长保持 7 天。

**端口约定**：

| 镜像 | 端口 | 服务 |
| --- | --- | --- |
| browser / all-in-one | 3000 | browser 服务，CDP 端点 `wss://<host>/ws/automation`，健康检查 `/health` |
| all-in-one | 5000 | Code Interpreter / envd |

**CLI**：`bl sandbox` 提供沙箱管理命令，追加 `--help` 查看完整参数。

## 计费口径

两套形态的沙箱计费口径不同，不可互相套用估算：

- **Harness Sandbox**：按秒计量。会话运行费基础款 0.156、进阶款 0.312、旗舰款 0.624 元/小时；数据保留费 0.0021 元/GiB·小时（暂停数据与独立 Snapshot）。每个运行中沙箱默认含 15 GiB 系统盘，不另收费。
- **Managed Agents 沙箱持久化**：0.003 元/个/小时，按快照实际存在时长计费，未开启不收费。会话运行时费 0.5 元/小时另计，仅「运行中」状态计费。

Managed Agents 再次运行会话时从上一快照恢复，旧快照直到新快照生成成功才释放，因此存在新旧快照重叠计费的时段。

## 易错点

- `imageType`（`BASE` / `MANAGED`）与 `templateType`（`CUSTOM` / `OFFICIAL`）不是同一概念。BASE 模版不允许传 `harnessType`、`modelConfig`、`agentInfraConfig`；MANAGED 必须传 `harnessType`，由服务端选镜像。
- Harness 命名有两套且不可混用：创建模版的 `harnessType` 取 `dsh` / `openclaw` / `codex` / `hermes`，托管 Agent 的 `harness_type`

## 关联主题页

- [sandbox api](../api/sandbox-api.md)
- [agent development sandbox](../guides/agent-development-sandbox.md)
- [agent development managed agents](../guides/agent-development-managed-agents.md)
- [managed agents api environment api](../api/managed-agents-api-environment-api.md)
- [openai compatible agents api openai compatible agents api environment](../api/openai-compatible-agents-api-openai-compatible-agents-api-environment.md)
- [agent billing](../guides/agent-billing.md)
- [cli capabilities](../guides/cli-capabilities.md)



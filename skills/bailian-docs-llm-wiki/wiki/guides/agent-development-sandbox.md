# agent development sandbox

Harness Sandbox 是阿里云百炼为 AI 智能体提供的云端隔离运行环境，每个实例拥有独立的计算资源、文件系统与网络，可在其中执行代码、运行命令、操作浏览器和读写文件。它兼容 [E2B](https://e2b.dev/docs) SDK/API 协议，同时提供 DashScope SDK（Java/Python）用于模版、实例与托管 Agent 的管控面操作。本文汇总镜像与运行时选型、关键参数、接入方式以及生产落地时的限制。

## 核心概念

| 概念 | 说明 |
| --- | --- |
| 模版（Template） | 运行环境配置：基础镜像或 Harness 类型、资源规格、文件挂载、网络策略、环境变量、生命周期。创建后以 `templateCode`（API 中为 `templateId`）引用 |
| 实例（Sandbox） | 基于模版启动的一次运行，环境与网络相互隔离，以 `sandboxID` / `sandbox_id` 引用 |
| 基础镜像（Image） | 代码解释器、浏览器、全能型三种，用于创建**基础模版** |
| Harness 模版 | 基于 Harness 镜像的全托管模版（API 中为 `MANAGED` 模版，需指定 `harnessType`），不使用上述三类基础镜像 |

实例生命周期为：创建 → 暂停（保留文件系统与内存状态）→ 恢复（从暂停点继续）→ 释放。详见 [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md)。

## 支持的镜像与运行时

### 基础镜像

| 镜像标识 | 能力 | 典型场景 |
| --- | --- | --- |
| `code-interpreter-v1` | 轻量代码执行，Python / Node.js | 数据分析、脚本运行、报表生成 |
| `browser` | 浏览器执行环境，3000 端口提供 browser 服务 | 网页自动化、截图、UI 巡检、轻量 E2E |
| `all-in-one` | 多运行时集成，3000 端口 browser + 5000 端口 Code Interpreter/envd | 浏览器产物需立即交给代码处理的连续任务 |

### Harness 类型（全托管 Agent 运行时）

| 类型 | 定位 |
| --- | --- |
| DeepSeek Harness | 通用智能体，面向办公与编程，支持对话式创建插件 |
| OpenClaw | 可自托管、常驻运行的个人助理，支持聊天软件接任务与周期性事务 |
| Codex | OpenAI 开源编程智能体，理解项目代码、改文件、执行命令 |
| Hermes Agent | Nous Research 开源个人智能体，跨会话记忆与技能积累 |

Harness 模版预置技能学习闭环、内置工具（终端 / 浏览器 / 文件 / Python RPC）、多平台消息（Telegram、Discord、Slack、WhatsApp、Signal）、Cron 定时自动化，以及 Shell、Browser、File、VNC、VSCode Server 等预装工具。配置项见 [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md)。

> **注意**：控制台可创建 4 种 Harness 类型，但 SDK 侧能力覆盖更窄——[托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md) 当前仅支持 DeepSeek Harness 与 OpenClaw，`openWebUi` 的 `image` 也只接受 `DEEPSEEK_HARNESS` 和 `OPENCLAW`，传入其他枚举会抛参数异常。Codex / Hermes Agent 需通过控制台或 REST API 使用。

## 关键参数

### E2B SDK 鉴权与接入

| 参数 | 值 / 说明 |
| --- | --- |
| `api_url` / `apiUrl` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| `headers.Authorization` / `apiHeaders` | `Bearer <百炼 API Key>`，**真实鉴权在此** |
| `api_key` / `apiKey` | E2B SDK 必填占位参数，只需满足 `e2b_` + 十六进制字符格式，推荐 `e2b_${ALIYUN_UID}`（阿里云 UID 为纯数字，天然满足） |
| `template` | 模版的 `templateCode` |
| `timeoutMs` | 实例超时；浏览器类任务建议 300000 起，AIO 建议 900000 |
| `secure` | 浏览器示例中设为 `true` |
| `envs` / `cwd` | 注入环境变量 / 指定命令工作目录 |

`workspace_id` 在控制台右上角查看，API Key 与模版必须属于同一工作空间。参数细节见 [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md)。

### 模版配置

| 配置项 | 约束 |
| --- | --- |
| 资源配置 | 基础款 / 进阶款 / 旗舰款；SDK 中对应 `cpuCount`、`memoryMB` |
| 文件挂载 | 初始化到 `/home/user/workspace/uploads/`，最多 5 个文件；API 的 `mntConfig.mountPath` **必须**以该目录开头 |
| 网络配置 | 访问白名单 / 黑名单规则 |
| 环境变量 | 键值对注入 |
| 密钥库引用 | 仅保存引用，实例启动时生效，多模版可复用（Harness 模版） |
| 生命周期控制 | 空闲超时（秒）与最大存活时间（秒）**二选一**，最长 7 天 |
| 模型 / API Key | Harness 模版必填，Harness 调用模型使用；Agent Infra（MCP）另需百炼 API Key |

> **注意**：`mntConfig.mountPath` 不在 `/home/user/workspace/uploads/` 下时，接口仍会接受配置，但实例中不会出现文件——这是静默失败，务必校验路径前缀。

> **注意**：关于空闲状态存在表述差异。[概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) 描述“暂停保留文件系统与内存状态、恢复从暂停点继续”，而 [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) 明确“空闲超时后自动休眠，**不恢复状态**”。因此不要依赖空闲超时实现断点续跑，需要保留内存状态时请显式调用 `pause()` / `connect()`。

### DashScope SDK 客户端

| 参数 | 说明 |
| --- | --- |
| `baseUrl` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（不含 sandbox 路径） |
| `apiKey` | 百炼 API Key，建议从 `DASHSCOPE_API_KEY` 读取 |
| `requestTimeout` / `pollInterval` | Java 端请求超时与轮询间隔（如 30s / 350ms） |
| 版本要求 | Java SDK ≥ 3.0.0（JDK 8+）、Python SDK ≥ 2.1.5（Python 3.9+） |

## 使用方式

### 1. 控制台首次接入

四步完成：服务授权 → 创建模版 → 获取 API Key → 首次调用。首次创建模版时弹出授权对话框，需勾选《数据访问授权协议》授权服务关联角色 `AliyunServiceRoleForSFMSandbox`（策略 `AliyunServiceRolePolicyForSFMSandbox`）。完整流程见 [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md)。

### 2. E2B SDK：数据面操作

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"   # 需要 run_code 时
```

```python
from e2b import Sandbox

sbx = Sandbox.create(
    api_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox",
    api_key=f"e2b_{ALIYUN_UID}",
    headers={"Authorization": f"Bearer {BAILIAN_API_KEY}"},
    template="你的模版 code",
)

print(sbx.commands.run("python --version").stdout)
sbx.files.make_dir("/home/user/workspace/e2b")
sbx.files.write("/home/user/workspace/hello.md", "hello bailian")
print(sbx.files.read("/home/user/workspace/hello.md"))
print(sbx.run_code("print(1 + 1)").text)   # 需 e2b-code-interpreter

sbx.pause()                                # 保留文件系统与内存
sbx = Sandbox.connect(sandbox_id=sbx.sandbox_id, api_url=..., api_key=..., headers=...)
sbx.kill()                                 # 释放
```

| 能力 | SDK 方法 | 底层请求 |
| --- | --- | --- |
| 创建 / 连接 / 信息 | `Sandbox.create` / `Sandbox.connect` / `sbx.get_info()` | 管控面 |
| 暂停 / 释放 | `sbx.pause()` / `sbx.kill()` | 管控面 |
| 执行命令 | `sbx.commands.run(...)` | `POST /process.Process/Start` |
| 读 / 写文件 | `sbx.files.read/write(path)` | `GET/POST /files?path=...` |
| 运行代码 | `sbx.run_code(...)` | `POST :49999/execute` |

数据面由 SDK 使用连接实例返回的 domain 与 token 直连沙箱运行时；**模版管理没有稳定的 SDK 对象方法**，需通过 raw HTTP 调用管控面接口。

### 3. DashScope SDK：管控面与托管 Agent

`client.templates()` / `client.sandboxes()` / `client.agents()`（Python 为属性）分别返回业务客户端。典型流程：创建模版 → `awaitReady()` / `wait_ready()` 等待构建 → 创建实例（`timeout` 为实例生命周期）→ `release()`。参见 [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

托管 Agent 通过 `client.agents().launch(...)` 自动创建或复用模版、分配实例并等待默认会话就绪：

```java
ModelConfig model = ModelConfig.builder()
        .baseUrl("https://dashscope.aliyuncs.com/compatible-mode/v1")
        .modelId("qwen3.7-plus")
        .apiKey(System.getenv("DASHSCOPE_API_KEY"))
        .build();

AgentHandle agent = client.agents().launch(
        LaunchRequest.deepSeek().modelConfig(model)
                .runtimeBudget(Duration.ofMinutes(30)).build(),
        Duration.ofMinutes(10));

TurnResult result = agent.defaultSession()
        .submit("你好", Duration.ofSeconds(120))
        .awaitResult(Duration.ofMinutes(3));
agent.release().awaitInfo(Duration.ofMinutes(3));
```

区分两类时间参数：`runtimeBudget` 是远端实例运行预算，`launch()` / `awaitResult()` 的 `Duration` 是本地等待时间，`submit()` 的 `Duration` 是轮次执行期限。`launchAsync()` + `op.await()` 支持异步启动；`subscribe(afterSequence, listener)` 按序号续读事件，`lastSequence()` 供下次续读，关闭订阅不会取消轮次。模型配置独立于平台配置，**不复用** `BailianSandboxClient` 的 API Key；仅启动 Agent 时可省略 `modelConfig`。

### 4. Harness 原生 Web UI

`openWebUi` / `open_web_ui` 在本机启动 Node.js 预览代理，返回 `SandboxWebUi` 句柄，`previewUrl()` 给出形如 `http://127.0.0.1:<port>/__preview/<entry>` 的一次性本机入口。关键 Options：

- `sandboxId`：复用已有普通 Sandbox，此时所有模型字段必须为空；
- `readyTemplateId`：用已就绪模版新建实例，不改写模版；
- `imageUrl`：仅新建模版时可用，与上两者互斥；
- `modelBaseUrl` / `modelId`（默认 `qwen3.7-plus`）/ `modelApiKey`：自动新建模版时同步保存；
- `openClawModelApi`：默认 `openai-completions`，也支持 `anthropic-messages`；
- `autoPairOpenClaw`：默认 `true`，自动审批首次设备配对。

`close()` 的清理语义按资源来源区分：本次新建的模版+实例全部清理；复用模版新建的实例只释放实例；复用已有 Sandbox 则保留远端实例。详见 [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md)。

> **注意**：Web UI 是 SDK 本地能力，不是平台 REST API；其页面会话由 Harness 自身管理，与托管 Agent 的 Session/Turn 是两条独立链路。运行机器需安装支持 `--use-system-ca` 的 Node.js（如 22+）并加入 `PATH`。

### 5. 场景化最佳实践

| 任务形态 | 选择 | 要点 |
| --- | --- | --- |
| 数据分析 / 脚本执行 | [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) | 固定脚本入口（如 `python3 analyze.py`）、JSON 摘要输出、依赖固化到模版 |
| 纯网页自动化 | [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) | `getHost(3000)` → 轮询 `/health` → `wss://<host>/ws/automation` 接 Puppeteer / Playwright / BrowserUse |
| 浏览器 + 代码 + 文件连续任务 | [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) | 同一沙箱内截图/下载后立即用 `runCode` 清洗与导出 |

浏览器类通用流程：创建模版 → 创建实例并设置足够超时 → 获取 3000 端口 host → 轮询 `/health` 至 200 → CDP 连接 → 执行交互与截图 → 产物写入任务目录 → 业务侧读取后 `kill()`。业务侧只需 `puppeteer-core` / `playwright-core`，Chromium 运行在沙箱内。

## 限制与注意事项

**SDK 版本必须固定**

```bash
pip install "e2b==2.31.0" "e2b-code-interpreter==2.8.1"
npm install e2b@2.31.0
```

更高版本的 E2B SDK（Python 与 Node.js 均含）创建实例时返回 **405**。

> **注意**：Code Interpreter 扩展包版本号按语言不同：Python 为 `e2b-code-interpreter==2.8.1`，Node.js 为 `@e2b/code-interpreter@2.6.1`（见 AIO 示例）。不要跨语言套用版本号。

**生命周期与资源**

- 基础模版实例由空闲超时或最大存活时间控制，最长保持 7 天；Harness 模版实例最长运行 7 天，到期自动释放。
- 模版存在运行中或已暂停的实例时无法删除，需先释放实例。
- 每次编辑模版后版本递增；实例继承创建时的模版配置。
- 任务结束务必 `kill()` / `release()`，并清理临时凭证与中间文件；DashScope 客户端 `close()` 只释放本地资源，远端实例与模版需单独释放/删除。

**安全**

- 沙箱公网 URL 应视为访问凭证：未设置应用层鉴权时，持有 URL 的人可完全控制沙箱内浏览器（含登录态与 Cookie）。禁止公开分享、写入日志或前端代码。
- Web UI 预览入口仅在运行 SDK 的机器上有效，端口与临时路径每次生成，无固定值。
- 实例上已存在托管 Agent Gateway 时会拒绝开启预览；`openWebUi` 不接管未经本预览管理的 OpenClaw Gateway。

**工程建议**

- 输入文件限制大小、类型与路径；输出优先 JSON 摘要，图表/报告写入 `/tmp` 后下载。
- 统一封装 `stdout`、`stderr`、退出码与结果文件，避免上层 Agent 解析非结构化日志；对外结果与排障日志分离。
- 分析代码版本化，`pandas`、`openpyxl` 等常用依赖固化进模版。
- 多租户场景每次分析使用独立沙箱，降低数据串扰风险。

## 相关能力：高代码应用

控制台同一分区（**Harness Sandbox > 高代码**）下的**高代码应用**与 Sandbox 相互独立：它基于 AgentScope 与 AgentScope-Runtime，以完整 Python 项目部署为公网可访问的云上 API 服务，支持 Serverless Function 与 K8s 两种部署方式。开发约束（见 [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md)）：

- 入口文件必须为 `main.py`，必须提供 `GET /health`，否则判定启动失败；对话接口默认 `/process`。
- 本地 Python ≥ 3.10，`pip install "agentscope-runtime[deployment]==1.0.0"`，用 `runtime-fc-deploy --whl-path ... --telemetry enable` 上传部署，`--update <APP_ID>` 更新。
- 工具通过 MCP 接入：控制台添加工具仅用于展示与管理，实际调用需在代码中用 `fastmcp.Client` + `StreamableHttpTransport` 实现，详见 [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md)。
- `requirements.txt` 用 `==` 固定全部依赖版本，避免上游更新导致构建失败。

> **注意**：Python 版本要求按场景区分——DashScope Sandbox SDK 要求 Python ≥ 3.9，而高代码应用开发要求 Python ≥ 3.10。两者是独立产品链路，不要混用环境约束。

## 来源文档

- [Harness Sandbox](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [操作指南](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-how-to)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-instance-management)
- [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-managed-agent)
- [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-web-ui)
- [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-dashscope-sdk)
- [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)



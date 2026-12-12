# agent development sandbox

Harness Sandbox 是阿里云百炼为 AI 智能体提供的云端隔离运行环境，每个实例拥有独立的计算资源、文件系统与网络，可在其中执行代码、运行命令、操作浏览器和读写文件。它兼容 [E2B](https://e2b.dev/docs) SDK/API 协议，业务侧只需把接入地址指向百炼、用百炼 API Key 鉴权即可复用现有 E2B 代码。整体分为「模版（Template）→ 实例（Sandbox）」两层，管控面用 DashScope SDK 或 REST API，数据面用 E2B SDK。

## 核心概念

| 概念 | 说明 |
| --- | --- |
| 模版（Template） | 运行环境配置：基础镜像或 Harness 类型、资源规格、文件挂载、网络策略、环境变量、生命周期。创建后以 `templateCode` 引用 |
| 实例（Sandbox） | 基于模版启动的一次运行，独立环境与网络隔离，以 `sandboxID` 引用 |
| 基础模版 | 由代码解释器 / 浏览器 / 全能型三类基础镜像创建 |
| Harness 模版 | 全托管模版，内置 Agent 运行时（API 中对应 `MANAGED` 模版，需指定 `harnessType`） |

实例生命周期：**创建 → 暂停（保留文件系统与内存状态）→ 恢复（从暂停点继续）→ 释放**。详见 [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md)。

## 支持的镜像与运行时

### 基础镜像

| 镜像标识 | 说明 | 暴露端口 | 典型场景 |
| --- | --- | --- | --- |
| `code-interpreter-v1` | 轻量代码执行，Python / Node.js | Code Interpreter | 数据分析、脚本运行、报表生成 |
| `browser` | 浏览器执行环境，CDP 可连 Puppeteer / Playwright / BrowserUse | 3000（browser） | 网页自动化、截图、UI 巡检、轻量 E2E |
| `all-in-one` | 多运行时集成 | 3000（browser）、5000（Code Interpreter/envd） | 浏览器产物需立即交给代码处理的连续任务 |

### Harness 类型（全托管）

| 类型 | 定位 |
| --- | --- |
| DeepSeek Harness | 通用智能体，面向办公与编程，支持对话式创建插件 |
| OpenClaw | 可自托管常驻的个人助理，支持聊天软件接单、定时事务 |
| Codex | 编程智能体，理解项目代码、改文件、执行命令 |
| Hermes Agent | 跨会话记忆与技能积累的个人智能体 |

Harness 模版预置技能学习闭环、终端/浏览器/文件/Python RPC 工具集、多平台消息（Telegram、Discord、Slack、WhatsApp、Signal）、Cron 定时调度，以及 Shell、Browser、File、VNC、VSCode Server 等预装工具。创建时需指定**模型**与**模型 API Key**，可选通过 Agent Infra 以 MCP 连接内外部服务。配置项见 [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md)。

> **注意**：控制台模版支持 4 种 Harness 类型，但 DashScope SDK 的托管 Agent（`LaunchRequest.deepSeek()` / `openClaw()`）与原生 Web UI（`OfficialImage.DEEPSEEK_HARNESS` / `OPENCLAW`）当前**仅支持 DeepSeek Harness 和 OpenClaw**，Codex / Hermes Agent 需通过控制台或模版 API 使用。

## 关键参数

### 鉴权与接入

| 参数 | 值 / 说明 |
| --- | --- |
| `api_url` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`（E2B SDK 用） |
| DashScope `base_url` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（不带 sandbox 路径） |
| `Authorization` header | `Bearer <百炼 API Key>`，**真实鉴权在此** |
| `api_key` | E2B SDK 必填占位参数，只需满足 `e2b_` + 十六进制格式，推荐 `e2b_${ALIYUN_UID}`；百炼侧不用它做业务鉴权 |
| `template` | 控制台创建模版后记录的 `templateCode` |
| `timeout` / `timeoutMs` | 实例生命周期预算 |

`workspace_id` 在控制台右上角查看，API Key 与模版必须属于同一工作空间；`ALIYUN_UID` 为阿里云账号 ID（纯数字）。

### 模版高级配置

- **文件挂载**：初始化到 `/home/user/workspace/uploads/`，最多 5 个文件。API 创建时 `mntConfig.mountPath` 必须以该目录开头，否则接口接受配置但实例中不会出现文件。
- **网络配置**：访问白名单 / 黑名单规则。
- **密钥库引用**：仅保存引用，实例启动时生效，多模版可复用（Harness 模版支持）。
- **环境变量**：键值对注入。
- **生命周期控制**：空闲超时（秒）与最大存活时间（秒）**二选一**，最长 7 天。

### SDK 版本（必须固定）

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"   # 需要 run_code 时
```

```bash
npm install e2b@2.31.0
# Node.js AIO 场景：@e2b/code-interpreter@2.6.1
```

> **注意**：更高版本的 E2B SDK（Python 与 Node.js 均含）创建实例时返回 **405**，务必固定上述验证版本。管控面 DashScope SDK 则要求 Java ≥ 3.0.0、Python ≥ 2.1.5。

## 使用方式

### 1. 控制台快速开始

1. **服务授权**：首次创建模版时弹出授权对话框，勾选《数据访问授权协议》确认 SLR `AliyunServiceRoleForSFMSandbox`（策略 `AliyunServiceRolePolicyForSFMSandbox`），一次性完成。
2. **创建模版**：Harness Sandbox > 我的模版 > 创建模板，选择基础模板或 Harness 模板，配置镜像、名称、资源配置（基础款/进阶款/旗舰款），记录 `templateCode`。
3. **获取 API Key**：页面左下角 API-KEY，格式 `sk-...`。
4. **发起调用**：见下方示例。完整步骤见 [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md)。

### 2. E2B SDK：实例生命周期与数据面

```python
from e2b import Sandbox

ALIYUN_UID = "your aliyunUid"
BAILIAN_API_KEY = "sk-..."
BASE_URL = "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox"

sbx = Sandbox.create(
    api_url=BASE_URL,
    api_key=f"e2b_{ALIYUN_UID}",
    headers={"Authorization": f"Bearer {BAILIAN_API_KEY}"},
    template="你的模版 code",
)

print(sbx.commands.run("python --version").stdout)
sbx.files.make_dir("/home/user/workspace/e2b")
sbx.files.write("/home/user/workspace/hello.md", "hello bailian")
print(sbx.files.read("/home/user/workspace/hello.md"))

sbx.pause()                                   # 暂停，保留文件系统与内存
sbx = Sandbox.connect(sandbox_id=sbx.sandbox_id, api_url=BASE_URL,
                      api_key=f"e2b_{ALIYUN_UID}",
                      headers={"Authorization": f"Bearer {BAILIAN_API_KEY}"})
sbx.kill()                                    # 释放
```

| 能力 | 方法 | 底层请求 |
| --- | --- | --- |
| 创建 / 连接 / 信息 | `Sandbox.create()` / `Sandbox.connect()` / `sbx.get_info()` | 管控面 |
| 暂停 / 释放 | `sbx.pause()` / `sbx.kill()` | 管控面 |
| 执行命令 | `sbx.commands.run(...)` | `POST /process.Process/Start` |
| 读 / 写文件 | `sbx.files.read/write(path)` | `GET/POST /files?path=...` |
| 运行代码 | `sbx.run_code(...)` | `POST :49999/execute` |

数据面由 SDK 使用连接实例返回的 domain 与 token 直连沙箱运行时。更多见 [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md)。

### 3. DashScope SDK：管控面

Java `BailianSandboxClient` / Python `SandboxClient`，通过 `templates`、`sandboxes`、`agents` 三个子客户端管理模版、实例与托管 Agent：

```python
from dashscope.applications.agentstudio.sandbox import (
    OfficialImage, SandboxClient, SandboxCreateRequest, TemplateCreateRequest,
)

client = SandboxClient(base_url=base_url, api_key=api_key)
template = client.templates.create(TemplateCreateRequest(
    name="my-template", cpuCount=1, memoryMB=2048,
    image=OfficialImage.CODE_INTERPRETER,
))
build_id = template.build_id or client.templates.get(template.id).build_id
client.templates.wait_ready(template.id, build_id, timeout=300)

sandbox = client.sandboxes.create(SandboxCreateRequest(templateID=template.id, timeout=900))
sandbox.release()
client.close()
```

`wait_ready()` / `awaitReady()` 按轮询间隔检查构建状态，失败或超时抛异常；`close()` 只释放本地资源，远端实例与模版需显式释放/删除。

> **注意**：[实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) 中「模版管理没有稳定的 SDK 对象方法，需通过 raw HTTP 调用管控面接口」的说法针对 E2B SDK；[使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) 已提供 DashScope 的 `templates` 客户端，优先使用后者，raw HTTP 仅作为兜底。

### 4. 托管 Agent（Harness）

DashScope Java SDK 可自动创建或复用模版、分配实例并等待 Harness 与默认会话就绪：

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

- `runtimeBudget` 是远端实例运行预算，`launch()` 的 `Duration` 是本地等待时间；`submit()` 的 `Duration` 是轮次执行期限，`awaitResult()` 的 `Duration` 是本地等待时间。
- 模型配置独立于平台配置，**不复用** `BailianSandboxClient` 的 API Key；仅启动 Agent 可省略 `modelConfig`。
- 异步：`launchAsync()` → `op.await()`；事件流 `subscribe(afterSequence, listener)`，用 `lastSequence()` 续读，关闭订阅不会取消轮次。

### 5. Harness 原生 Web UI

`client.sandboxes().openWebUi(OfficialImage.DEEPSEEK_HARNESS)` / `open_web_ui(...)` 在本机启动 Node.js 预览代理，返回 `SandboxWebUi`，`previewUrl()` 给出形如 `http://127.0.0.1:<port>/__preview/<entry>` 的一次性本机入口。

- 前提：本机安装支持 `--use-system-ca` 的 Node.js（如 22+）并加入 `PATH`，浏览器支持 WebSocket。
- 资源策略：不传 `sandboxId`/`readyTemplateId` 则自动建个人模板+实例；传 `readyTemplateId` 用已有就绪模板建新实例；传 `sandboxId` 复用实例且模型字段必须为空。
- `close()`：本次新建的模板与实例一并删除；复用模板新建的实例只释放实例；复用已有 Sandbox 则保留远端实例。
- 该页面会话由 Harness 自身管理，与托管 Agent 的 Session/Turn 是两条独立链路；这是 SDK 本地能力，不是平台 REST API。

## 最佳实践选型

| 任务形态 | 推荐镜像 | 要点 |
| --- | --- | --- |
| 纯数据分析 / 脚本执行 | `code-interpreter-v1` | 固定脚本入口（如 `python3 analyze.py`）、结构化 JSON 输出、依赖固化到模版 |
| 纯网页自动化 | `browser` | `getHost(3000)` → 轮询 `/health` 返回 200 → `wss://<host>/ws/automation` 接 CDP |
| 浏览器 + 代码 + 文件连续任务 | `all-in-one` | 同一沙箱内串起截图/下载与 Python 清洗，超时需覆盖冷启动+页面加载+计算 |

生产链路建议：限制输入文件大小/类型/路径；统一封装 `stdout`、`stderr`、退出码与结果文件；分析代码版本化；`pandas`、`openpyxl` 等常用依赖固化进模版；对外结果与排障日志分离。交互式 `run_code` 更适合模型逐步生成/修正代码的场景。参考 [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) 与 [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md)。

BrowserUse 接入示例依赖 `browser-use==0.13.10`，模型走百炼 OpenAI 兼容接口，默认 `qwen3-vl-plus`；Web UI 与托管 Agent 的默认模型 ID 为 `qwen3.7-plus`（最多 128 字符，首字符为字母或数字）。

## 限制与注意事项

- **地域**：接入地址固定为 `cn-beijing`，`workspace_id` 需替换为实际工作空间 ID。
- **存活上限 7 天**：基础模版实例由空闲超时或最大存活时间控制；Harness 模版实例最长运行 7 天，期间未手动暂停/恢复则到期自动释放。
- **模版删除**：存在运行中或已暂停实例时无法删除模版，需先释放实例。每次编辑模版后版本递增。
- **SDK 版本锁死**：E2B SDK 高于验证版本创建实例返回 405。
- **公网 URL 即凭证**：未设置应用层鉴权时，持有沙箱公网 URL 的人可完全控制沙箱内浏览器（含登录态与 Cookie）。禁止公开分享、写入日志或前端代码。
- **Web UI 冲突**：实例上已有托管 Agent Gateway 时会拒绝预览；`openWebUi` 不接管未经本预览管理的 OpenClaw Gateway；本机代理启动失败抛 `SandboxApiException`。
- **计费**：实例按资源规格（基础款/进阶款/旗舰款）与运行时长计费，体验后务必 `kill()`/`release()`。

> **注意**：Python 版本要求按场景区分——DashScope SDK 要求 Python ≥ 3.9，而高代码应用（AgentScope-Runtime）要求 Python ≥ 3.10，不要混用同一环境约束。

## 相关能力：高代码应用

控制台同一分区（**Harness Sandbox > 高代码**）下的**高代码应用**与 Sandbox 相互独立：它基于 AgentScope / AgentScope-Runtime，以完整 Python 项目部署为云上 API 服务，支持 Serverless Function 与 K8s 两种部署方式。开发约束：入口必须为 `main.py`，必须提供 `GET /health`，对话接口默认 `/process`；依赖用 `==` 固定版本；通过 `runtime-fc-deploy --whl-path ... --telemetry enable` 上传部署并开启观测。工具侧通过 MCP 接入知识库、MCP 服务、应用组件与数据连接器——控制台添加仅用于展示管理，实际调用需在代码中用 `fastmcp.Client` 实现。详见 [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) 与 [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md)。

## 来源文档

- [Harness Sandbox](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [操作指南](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-how-to)
- [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-dashscope-sdk)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-instance-management)
- [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-managed-agent)
- [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-web-ui)
- [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)



# agent development sandbox

Harness Sandbox 是阿里云百炼提供的云端安全沙箱，为 AI 智能体提供隔离的代码执行、浏览器操作与文件处理环境，兼容 E2B SDK/API 协议接入。开发者可通过控制台、E2B SDK、DashScope SDK 或 REST API 创建模版与实例，在沙箱中运行代码、操作浏览器、读写文件，也可启动 DeepSeek Harness、OpenClaw 等托管 Agent。本文汇总核心概念、关键参数、接入方式与使用限制，面向需要在 Agent 链路中集成沙箱能力的开发者。

## 核心概念与架构

沙箱的运行围绕「模版 → 实例」两级模型展开，详见 [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md)。

| 概念 | 说明 |
| --- | --- |
| 模版（Template） | 沙箱的运行环境配置，包含基础镜像或 Harness 类型、资源规格、文件挂载、网络策略、环境变量与生命周期。创建后通过 `templateCode` 引用，可派生多个实例。 |
| Harness 模版 | 基于 Harness 镜像的全托管模版，内置 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 等运行时。API 中对应 MANAGED 模版，创建时需指定 `harnessType`。 |
| 实例（Sandbox） | 基于模版启动的一次运行实例，拥有独立计算资源、文件系统与网络隔离，通过 `sandboxID` 引用。 |
| 基础镜像（Image） | 预置运行时的镜像，当前提供代码解释器、浏览器、全能型三种。 |

**实例生命周期**：创建 → 暂停（保留文件系统与内存状态）→ 恢复（从暂停点继续）→ 释放（回收资源）。

> **注意**：基础模版实例的空闲超时与最大存活时间**二选一**，最长保持 7 天；Harness 模版实例最长运行 7 天，到期未手动暂停或恢复则自动释放。两类模版的生命周期语义略有差异，配置时以所选模版类型为准。

## 支持的镜像与运行时

### 基础镜像（用于基础模版）

| 镜像标识 | 说明 | 适用场景 |
| --- | --- | --- |
| `code-interpreter-v1` | 轻量代码执行环境，支持 Python / Node.js | 代码执行、数据分析、脚本运行 |
| `browser` | 浏览器执行环境，3000 端口提供 browser 服务 | 网页自动化、截图、UI 测试 |
| `all-in-one` | 集成多种运行时，3000 端口 browser + 5000 端口 Code Interpreter/envd | 浏览器产物需立即交给代码处理的连续任务 |

### Harness 运行时（用于 Harness 模版）

| Harness 类型 | 定位 |
| --- | --- |
| DeepSeek Harness | 通用智能体，面向办公与编程任务，可通过对话创建插件 |
| OpenClaw | 可自托管、常驻运行的个人助理，支持从聊天软件接收任务、周期性事务 |
| Codex | OpenAI 开源编程智能体，理解项目代码、修改文件并执行命令 |
| Hermes Agent | Nous Research 开源个人智能体，具备跨会话记忆与技能积累 |

Harness 模版预置终端、浏览器、文件、Python RPC 等工具集，以及 Shell、Browser、File、VNC、VSCode Server 等预装工具，并内置 Cron 调度器与多平台消息（Telegram、Discord、Slack、WhatsApp、Signal）能力。

## 关键参数

### 鉴权与接入地址

数据面通过 E2B SDK 接入，鉴权参数见 [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md)：

| 参数 | 说明 |
| --- | --- |
| `api_url` | 接入地址，形如 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| `Authorization` | `Bearer <阿里云百炼 API Key>`，用于真实业务鉴权 |
| `api_key` | E2B SDK 必填占位参数，仅需满足 `e2b_` 后跟十六进制字符格式，推荐 `e2b_${ALIYUN_UID}` |
| `template` | 模版 code，即控制台的 `templateCode` |

> **注意**：`api_key` 与 `Authorization` 职责不同——阿里云百炼侧**不使用** `api_key` 做业务鉴权，真实鉴权走 `Authorization` 头中的百炼 API Key。`api_key` 仅为满足 E2B SDK 的格式校验（阿里云 UID 为纯数字，天然满足）。此外，托管 Agent 的模型调用 Key 独立于平台 API Key，不复用 `BailianSandboxClient` 的凭证。

### SDK 版本约束

> **注意**：E2B SDK 必须固定验证版本，**更高版本创建实例时返回 405**。Python 与 Node.js 均受此限制。

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"   # run_code 等 Code Interpreter 能力
```

- Node.js：`npm install e2b@2.31.0`；AIO 场景另需 `@e2b/code-interpreter@2.6.1`。
- DashScope SDK（管控面）：Java `dashscope-sdk-java >= 3.0.0`（JDK 8+）、Python `dashscope >= 2.1.5`（Python 3.9+）。

### 模版高级配置

| 配置项 | 约束 |
| --- | --- |
| 文件挂载 | 初始化到 `/home/user/workspace/uploads/`，最多 5 个文件 |
| 网络配置 | 访问白名单 / 黑名单规则 |
| 密钥库引用 | 仅保存引用，实例启动时生效，可跨模版复用 |
| 环境变量 | 键值对注入 |
| 生命周期控制 | 空闲超时与最大存活时间二选一，最长 7 天 |

> **注意**：通过 API 创建模版时，`mntConfig.mountPath` **必须**以 `/home/user/workspace/uploads/` 开头。路径不在该目录下时接口仍接受配置，但实例中不会出现文件——这是一个静默失败点，务必核对路径前缀。

## 使用方式

### 1. 控制台快速开始

首次使用需完成服务关联角色（SLR）授权（角色 `AliyunServiceRoleForSFMSandbox`），随后创建模版、生成 API Key（格式 `sk-...`）并发起调用。完整流程见 [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md)。API Key 与模版须属于同一工作空间。

### 2. E2B SDK（数据面）

创建实例、执行命令、运行代码、读写文件与生命周期管理：

```python
from e2b import Sandbox

sbx = Sandbox.create(
    api_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox",
    api_key=f"e2b_{ALIYUN_UID}",
    headers={"Authorization": f"Bearer {BAILIAN_API_KEY}"},
    template="你的模版 code",
)

result = sbx.commands.run("python --version")
sbx.files.write("/home/user/workspace/hello.md", "hello bailian")
print(sbx.files.read("/home/user/workspace/hello.md"))

sbx.pause()                       # 暂停，保留状态
sbx = Sandbox.connect(sandbox_id=sbx.sandbox_id, ...)  # 恢复
sbx.kill()                        # 释放
```

主要能力映射：

| 能力 | SDK 方法 |
| --- | --- |
| 创建 / 连接 / 暂停 / 释放 | `Sandbox.create` / `Sandbox.connect` / `sbx.pause()` / `sbx.kill()` |
| 执行命令 | `sbx.commands.run(...)` |
| 读写文件 / 建目录 | `sbx.files.read/write/make_dir(...)` |
| 运行代码 | `sbx.run_code(...)`（需 `e2b-code-interpreter`） |

> **注意**：模版管理没有稳定的 E2B SDK 对象方法，需通过 raw HTTP 调用管控面接口，或使用 DashScope SDK。实例生命周期与数据面操作用上述 SDK 方法即可。

### 3. DashScope SDK（管控面 + 托管 Agent）

DashScope SDK 负责模版、实例管理与托管 Agent 启动，数据面操作仍走 E2B SDK。托管 Agent 示例（Java）见 [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md)：

```java
LaunchRequest request = LaunchRequest.deepSeek()   // 换成 openClaw() 启动 OpenClaw
        .modelConfig(model)
        .runtimeBudget(Duration.ofMinutes(30))     // 远端实例运行预算
        .build();
AgentHandle agent = client.agents().launch(request, Duration.ofMinutes(10)); // 本地等待
SessionHandle session = agent.defaultSession();
TurnResult result = session.submit("你好", Duration.ofSeconds(120))
        .awaitResult(Duration.ofMinutes(3));
agent.release().awaitInfo(Duration.ofMinutes(3));
```

区分两类时间参数：`runtimeBudget` / `submit` 的 Duration 是**远端执行期限**，`launch` / `awaitResult` 的 Duration 是**本地等待时间**。支持 `launchAsync()` 异步启动与 `subscribe(afterSequence, listener)` 事件续读。

### 4. 原生 Web UI

通过 DashScope SDK 在本机启动 Node.js 代理，打开 DeepSeek Harness 或 OpenClaw 的原生页面（`openWebUi` / `open_web_ui`）。这是 SDK 本地能力，非平台 REST API，需本机安装支持 `--use-system-ca` 的 Node.js（如 22+）。`image` 仅支持 `DEEPSEEK_HARNESS` 和 `OPENCLAW`。使用完毕调用 `close()` 清理本次预览持有的资源。

## 最佳实践

- **Code Interpreter**：把模型生成的分析逻辑放进隔离沙箱，固定脚本入口（如 `python3 analyze.py`）、结构化 JSON 输出、依赖固化到模版，返回可解释、可下载、可审计的结果。生产链路优先固定脚本入口而非交互式 `run_code`。
- **Browser Use**：基于 `browser` 镜像，通过 `sandbox.getHost(3000)` 获取 host，轮询 `/health` 就绪后经 `wss://<host>/ws/automation` 连接 Puppeteer / Playwright / BrowserUse。
- **AIO**：基于 `all-in-one` 镜像，在同一沙箱中完成「浏览器采集 → 代码清洗 → 结果导出」的连续任务。仅当浏览器产物需立即交给代码处理时才选 AIO，否则优先 Browser Use。

## 限制与注意事项

- **SDK 版本**：E2B SDK 高于验证版本创建实例返回 405，务必锁版本。
- **生命周期上限**：所有实例最长 7 天，到期自动释放；不再使用的实例应及时 `kill()` 避免费用累积。
- **模版删除**：存在运行中或已暂停实例的模版无法删除，需先释放实例。
- **文件挂载路径**：API 创建时 `mountPath` 必须以 `/home/user/workspace/uploads/` 开头，否则静默不生效。
- **公网 URL 即凭证**：沙箱公网 URL 未设应用层鉴权时，持有者可完全控制沙箱内浏览器（含登录态与 Cookie）。**请勿公开分享，也不要写入日志或前端代码。**
- **Web UI 冲突**：实例上已有托管 Agent Gateway 时会拒绝预览；`openWebUi` 不接管未经本预览管理的 OpenClaw Gateway。

> **注意**：Harness Sandbox 与「高代码应用」同属一个控制台分区（左侧导航 **Harness Sandbox > 高代码**），但两者相互独立。高代码应用基于 AgentScope / AgentScope-Runtime，以 Python 全代码构建 Agent 并部署为云上 API 服务（Serverless Function 或 K8s），入口文件必须为 `main.py` 且需提供 `GET /health` 接口，与沙箱的模版/实例模型不是同一套体系，集成时勿混淆。

## 来源文档

- [Harness Sandbox](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-dashscope-sdk)
- [操作指南](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-how-to)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-instance-management)
- [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-managed-agent)
- [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-web-ui)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)



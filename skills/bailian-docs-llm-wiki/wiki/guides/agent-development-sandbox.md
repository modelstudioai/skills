# agent development sandbox

Harness Agent 是阿里云百炼提供的云端安全沙箱，为 AI 智能体提供隔离的代码执行、浏览器操作与文件处理环境，兼容 E2B SDK/API 协议接入。开发者通过控制台创建模版（Template），再基于模版启动实例（Sandbox），每个实例拥有独立的计算资源、文件系统与网络。同一控制台分区下还提供高代码应用，用于以 Python 全代码方式构建并部署 Agent 服务，两者相互独立。

## 核心概念与支持的运行环境

| 概念 | 说明 |
| --- | --- |
| 模版（Template） | 沙箱的运行环境配置，含镜像/Harness 类型、资源规格、文件挂载、网络策略、环境变量与生命周期，创建后通过 `templateCode` 引用 |
| Harness 模版 | 基于 Harness 镜像的全托管模版，内置 Agent 运行时，仅支持控制台创建 |
| 实例（Sandbox） | 基于模版启动的一次运行实例，通过 `sandboxID` 引用 |
| 基础镜像（Image） | 预置运行时的镜像，当前提供三类 |

### 基础镜像

| 镜像 | 镜像标识 | 能力 | 适用场景 |
| --- | --- | --- | --- |
| 代码解释器 | `code-interpreter-v1` | Python / Node.js 轻量代码执行 | 数据分析、脚本运行、结构化结果生成 |
| 浏览器 | `browser` | 3000 端口 browser 服务，CDP 接入 | 网页自动化、截图、UI/E2E 测试 |
| 全能型 | `all-in-one` | 3000 端口 browser + 5000 端口 Code Interpreter/envd | 浏览器产物需立即交给代码处理的连续任务 |

选型原则：只做网页访问/点击/截图/下载用 [使用 Browser Use Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-browser-use.md)；浏览器产物需要在同一会话中做数据清洗、汇总、报告生成时用 [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-aio.md)；纯脚本与数据处理用 [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md)。

### Harness 运行时

Harness 模版不使用上述三类基础镜像，运行时由所选 Harness 类型决定：

| Harness 类型 | 定位 |
| --- | --- |
| DeepSeek Harness | DeepSeek 开源通用智能体，面向办公与编程，支持对话式创建插件 |
| OpenClaw | 可自托管、常驻运行的个人助理，从聊天软件接收任务，支持周期性事务 |
| Codex | OpenAI 开源编程智能体，理解项目代码、改文件、执行命令 |
| Hermes Agent | Nous Research 开源个人智能体，具备跨会话记忆与技能积累 |

Harness 模版预置技能学习闭环、内置工具集（终端、浏览器、文件、Python RPC）、多平台消息（Telegram、Discord、Slack、WhatsApp、Signal）、Cron 定时调度，以及 Shell / Browser / File / VNC / VSCode Server 等预装工具。详见 [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-templates.md)。

## 关键参数

### 鉴权与接入参数

| 参数 | 说明 |
| --- | --- |
| `api_url` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| `headers.Authorization` | `Bearer <阿里云百炼 API Key>`，真实业务鉴权走这里 |
| `api_key` | E2B SDK 必填占位参数，只需满足 `e2b_` + 十六进制字符格式，推荐 `e2b_${ALIYUN_UID}` |
| `template` | 控制台创建模版后得到的 `templateCode` |
| `timeoutMs` / `timeout` | 实例超时，浏览器类任务建议留足冷启动时间（示例中 300s ~ 900s） |
| `secure` | 浏览器/AIO 示例中设为 `true` |

> **注意**：`api_key` 不参与百炼侧鉴权，不要误以为填了它就能调用；同时 `workspace_id` 必须与 API Key、模版所属工作空间一致，否则无法创建实例。

### 模版配置字段

- 基础模版：模版名称、资源配置（基础款 / 进阶款 / 旗舰款）。
- Harness 模版：额外必选模型与调用模型的 API Key，可选 Agent Infra（通过 MCP 连接内部或第三方服务，需百炼 API Key）。
- 高级配置（两类通用）：
  - **文件挂载**：本地文件初始化到 `/home/user/workspace/uploads/`，最多 5 个文件。
  - **网络配置**：访问白名单 / 黑名单规则。
  - **环境变量**：键值对注入。
  - **密钥库引用**（Harness）：只保存引用，实例启动时生效，多模版可复用。
  - **生命周期控制**：空闲超时与最大存活时间二选一，最长保持 7 天。

> **注意**：通过 API 创建模版时 `mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头。路径不在该目录下时接口仍会接受配置，但实例中不会出现文件——这是静默失败，排查挂载问题时优先检查路径前缀。

### SDK 版本约束

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"   # 需要 run_code 时
```

```bash
npm install e2b@2.31.0
npm install @e2b/code-interpreter@2.6.1     # AIO 示例验证版本
```

更高版本的 SDK（Python 与 Node.js 均含）创建实例时返回 **405**，务必固定版本。BrowserUse 接入示例另需 `browser-use==0.13.10`。

## 使用方式

### 首次接入四步

1. **服务授权**：首次创建模版时确认 SLR，角色 `AliyunServiceRoleForSFMSandbox`，策略 `AliyunServiceRolePolicyForSFMSandbox`，勾选数据访问授权协议后一次性完成。
2. **创建模版**：控制台 Harness Agent > 我的模版，选择基础模板或 Harness 模板，记录 `templateCode`。
3. **获取 API Key**：格式 `sk-...`，需属于目标工作空间。
4. **发起调用**：安装 E2B SDK，指向百炼接入地址创建实例。

完整流程见 [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md)。

### 实例生命周期与数据面操作

```python
from e2b import Sandbox

sbx = Sandbox.create(
    api_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox",
    api_key=f"e2b_{ALIYUN_UID}",
    headers={"Authorization": f"Bearer {BAILIAN_API_KEY}"},
    template="你的模版 code",
)

result = sbx.commands.run("python --version")
sbx.files.make_dir("/home/user/workspace/e2b")
sbx.files.write("/home/user/workspace/hello.md", "hello bailian")
print(sbx.files.read("/home/user/workspace/hello.md"))

sandbox_id = sbx.sandbox_id
sbx.pause()                       # 保留文件系统与内存状态
sbx = Sandbox.connect(sandbox_id=sandbox_id, api_url=..., api_key=..., headers=...)
sbx.kill()                        # 释放资源
```

| 能力 | SDK 方法 | 底层请求 |
| --- | --- | --- |
| 创建 / 连接 / 暂停 / 释放 | `Sandbox.create` / `Sandbox.connect` / `sbx.pause()` / `sbx.kill()` | 管控面 |
| 获取实例信息 | `sbx.get_info()` | 管控面 |
| 执行命令 | `sbx.commands.run(...)` | `POST /process.Process/Start` |
| 读写文件 | `sbx.files.write/read(path)` | `POST/GET /files?path=...` |
| 运行代码 | `sbx.run_code(...)` | `POST :49999/execute` |

数据面操作推荐走 SDK，SDK 会用连接实例返回的 domain 与 token 直连沙箱运行时。模版管理没有稳定的 SDK 对象方法，需通过 raw HTTP 调用管控面接口。详见 [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-sdk.md)。

### 浏览器接入要点

1. `sandbox.getHost(3000)` 取公网 host。
2. 轮询 `https://<host>/health` 直到返回 200（示例超时 60s，每 2s 重试）。
3. 通过 `wss://<host>/ws/automation` 连接 Puppeteer Core / Playwright Core / BrowserUse，业务侧无需安装完整浏览器。
4. 产物写入固定任务目录（如 `/tmp/browser-task`、`/tmp/aio-task/<task-id>`），读取后销毁沙箱。

实时观察浏览器可用镜像内置 noVNC：`https://<sandbox-host>/static/vnc.html?path=/ws/livestream&autoconnect=true`。`path` 不能省略且必须以 `/` 开头，写成相对路径会解析到 `/static/ws/livestream` 导致连接失败；根路径 `/vnc.html` 返回 404。WebSocket 可直连 `wss://<sandbox-host>/ws/livestream`（别名 `/ws/liveview`）。

BrowserUse 场景中模型调用走百炼 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md) `https://dashscope.aliyuncs.com/compatible-mode/v1`，默认模型 `qwen3-vl-plus`，用 `max_steps` 限制步数。

### 生产链路建议

- 固定脚本入口（如 `python3 analyze.py`）优于交互式 `run_code`：脚本版本、输入目录、超时、输出格式都更容易固化；`run_code` 更适合模型逐步生成与修正代码。
- 输出统一为 JSON 摘要，图表/报告写入 `/tmp` 后再下载；对 `stdout`、`stderr`、退出码和结果文件做统一封装。
- 常用依赖（`pandas`、`openpyxl`、绘图库、业务 SDK）固化到模版。
- 限制输入文件大小/类型/路径、下载文件类型与总大小、最大页面数、命令超时与沙箱生命周期。

## 高代码应用（同分区独立功能）

基于 AgentScope 与 AgentScope-Runtime，以 Python 全代码构建模块化 Agent 并部署为云上 API 服务，与沙箱相互独立。

- **部署方式**：Serverless Function（无状态、快速拉起、成本低）或 K8s（有状态长程任务，需开通 ACK 并授权）。
- **开发规范**：Python ≥ 3.10；入口文件必须为 `main.py`；必须提供 `GET /health`，否则判定启动失败；对话接口默认 `/process`。
- **上传部署**：`pip install "agentscope-runtime[deployment]==1.0.0"`，配置 `ALIBABA_CLOUD_ACCESS_KEY_ID/SECRET`、可选 `MODELSTUDIO_WORKSPACE_ID`，执行 `runtime-fc-deploy --deploy-name ... --whl-path ... --telemetry enable`；更新用 `--update <APP_ID>`。代码包仅支持 `.whl`。
- **观测**：`@trace(trace_type=TraceType.LLM, ...)` 装饰器自动上报日志与耗时，需配合 `--telemetry enable`。
- **工具接入**：知识库、MCP 服务、应用组件、数据连接器四类。控制台添加仅用于展示与管理，实际调用需在代码中用 `fastmcp.Client` + `StreamableHttpTransport` 连接 `https://dashscope.aliyuncs.com/api/v1/mcps/{mcpCode}/mcp`，鉴权用 `DASHSCOPE_API_KEY`。添加工具后需重新部署才生效。
- **依赖管理**：`requirements.txt` 用 `==` 固定全部版本，避免上游更新导致构建失败。
- **网关**：生产环境建议开启云原生 API 网关并配置 Token 鉴权，应用部署地域需与网关地域相同，并打开测试域名的"禁止公网访问"。

详见 [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md)、[API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) 与 [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md)。

## 限制与注意事项

**安全**

- 沙箱公网 URL 等同于访问凭证：未设置应用层鉴权时，持有 URL 的人可完全控制沙箱内浏览器（含已登录态与 Cookie）。不要公开分享，不要写入日志或前端代码。
- 网页内容与下载文件都可能携带 prompt injection，不要让 Agent 未经校验地执行网页中的指令，也不要把网页文本当作系统指令或高权限工具指令。
- 浏览器账号、Cookie、模型 Key、业务凭证通过运行时注入，不写入模版镜像；对外结果与排障日志分开处理，避免返回完整堆栈或敏感数据。

**功能限制**

- Harness 模版暂不支持通过 API 创建，只能在控制台创建；API 仅可管理基础模版。
- 文件挂载最多 5 个文件，且路径必须在 `/home/user/workspace/uploads/` 下。
- 实例最长保持 7 天；空闲超时与最大存活时间二选一。
- 模版存在运行中或已暂停的实例时无法删除，需先释放实例。
- SDK 版本高于验证版本会返回 405。

> **注意**：关于空闲超时的行为，[概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) 描述为"暂停实例，保留文件系统与内存状态，可从暂停点恢复"，而 [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-templates.md) 对空闲超时的说明是"无请求超时后自动休眠，**不恢复状态**，最长保持 7 天后释放"。二者对自动休眠后能否恢复状态的表述不一致。依赖状态续跑的场景请显式调用 `sbx.pause()` / `Sandbox.connect()` 并实测验证，不要假定空闲自动休眠一定能恢复内存状态。

> **注意**：`e2b-code-interpreter` 的版本在不同文档中不一致——Python 侧示例为 `2.8.1`，Node.js 侧 `@e2b/code-interpreter` 为 `2.6.1`。两者是不同语言包，按所用语言分别固定版本，不要交叉套用。

**计费**

沙箱按资源规格（基础款/进阶款/旗舰款）计费，实例创建后即产生费用，体验完请及时 `kill()` 或依赖生命周期配置回收。高代码应用部署后即开始计费，函数、网关、存储、模型调用均会产生费用。

## 来源文档

- [Harness Agent](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-sdk)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [使用 Browser Use Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-browser-use.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)



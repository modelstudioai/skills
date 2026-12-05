# agent development sandbox

Harness Agent 是阿里云百炼提供的云端安全沙箱，为 AI 智能体提供隔离的代码执行、浏览器操作与文件处理环境，兼容 E2B SDK/API 协议接入。开发者通过控制台创建模版（Template），再基于模版启动实例（Sandbox），每个实例拥有独立的计算资源、文件系统与网络。同一控制台分区下还提供**高代码应用**，用于以 Python 全代码方式构建并部署 Agent 服务，两者相互独立。

## 核心概念与能力

| 概念 | 说明 |
| --- | --- |
| 模版（Template） | 运行环境配置：基础镜像或 Harness 类型、资源规格、文件挂载、网络策略、环境变量、生命周期。创建后通过 `templateCode` 引用 |
| Harness 模版 | 基于 Harness 镜像的全托管模版，内置 Agent 运行时，**仅支持控制台创建** |
| 实例（Sandbox） | 基于模版启动的一次运行实例，通过 `sandboxID` 引用 |
| 基础镜像 | 预置运行时镜像，当前三类 |

### 基础镜像

| 镜像标识 | 说明 | 适用场景 |
| --- | --- | --- |
| `code-interpreter-v1` | 轻量代码执行环境，Python / Node.js | 代码执行、数据分析、脚本运行 |
| `browser` | 浏览器执行环境，3000 端口提供 browser 服务 | 网页自动化、截图、UI 测试 |
| `all-in-one` | 集成多种运行时，3000 端口 browser + 5000 端口 Code Interpreter/envd | 浏览器产物需立即交给代码处理的连续任务 |

选型原则见 [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-aio.md)：只做网页访问、点击、截图、下载时用 Browser Use；只有浏览器产物需要在同一会话中继续做数据清洗、分析、报告生成时才选 AIO。

### Harness 类型

| 类型 | 定位 |
| --- | --- |
| DeepSeek Harness | 通用智能体，面向办公与编程，支持对话式创建插件 |
| OpenClaw | 可自托管、常驻运行的个人助理，支持聊天软件接收任务与周期性事务 |
| Codex | OpenAI 开源编程智能体，理解项目代码、改文件、执行命令 |
| Hermes Agent | Nous Research 开源个人智能体，跨会话记忆与技能积累 |

Harness 模版预置技能学习闭环、内置工具集（终端、浏览器、文件、Python RPC）、多平台消息（Telegram / Discord / Slack / WhatsApp / Signal）、Cron 定时调度，以及 Shell、Browser、File、VNC、VSCode Server 等预装工具。详见 [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-templates.md)。

## 关键参数

### 鉴权与接入

| 参数 | 说明 |
| --- | --- |
| `api_url` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| `headers.Authorization` | `Bearer <阿里云百炼 API Key>`，真实鉴权走这里 |
| `api_key` | E2B SDK 必填占位参数，只需满足 `e2b_` + 十六进制字符格式，推荐 `e2b_${ALIYUN_UID}` |
| `template` | 控制台创建的 `templateCode` |

> **注意**：`api_key` 不参与百炼侧业务鉴权，不要误以为填了它就能调用；漏传 `Authorization` header 会鉴权失败。API Key 与模版必须属于 URL 中的同一个工作空间。

### SDK 版本（必须固定）

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"   # 需要 run_code 时
```

Node.js 侧：`npm install e2b@2.31.0`，AIO 示例另需 `@e2b/code-interpreter@2.6.1`。**更高版本的 SDK（Python 与 Node.js 均含）创建实例时返回 405**，安装时务必固定版本。

### 模版配置字段

- **资源配置**：基础款 / 进阶款 / 旗舰款。
- **文件挂载**：本地文件初始化到 `/home/user/workspace/uploads/`，最多 5 个文件。
- **网络配置**：访问白名单与黑名单规则。
- **密钥库引用**：只保存引用，实例启动时生效，多模版可复用（Harness 模版）。
- **环境变量**：键值对注入。
- **生命周期控制**：空闲超时与最大存活时间**二选一**，最长保持 7 天。空闲超时到期自动休眠且不恢复状态；最大存活时间为首次创建或恢复后最长运行时长。

> **注意**：通过 API 创建模版时 `mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头。路径不在该目录下时接口仍会接受配置，但实例中不会出现文件——这是一个静默失败点。

## 使用方式

### 快速开始四步

1. **完成服务授权**：首次使用需确认 SLR（角色 `AliyunServiceRoleForSFMSandbox`，策略 `AliyunServiceRolePolicyForSFMSandbox`）与《数据访问授权协议》，一次性授权。
2. **创建模版**：控制台 Harness Agent > 我的模版，选择基础模板或 Harness 模板，记录 `templateCode`。
3. **获取 API Key**：格式 `sk-...`。
4. **发起首次调用**。

完整流程见 [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md)。

### 实例生命周期与数据面

```python
from e2b import Sandbox

sbx = Sandbox.create(
    api_url=BASE_URL,
    api_key=f"e2b_{ALIYUN_UID}",
    headers={"Authorization": f"Bearer {BAILIAN_API_KEY}"},
    template="你的模版 code",
)

result = sbx.commands.run("python --version")
sbx.files.write("/home/user/workspace/hello.md", "hello bailian")
print(sbx.files.read("/home/user/workspace/hello.md"))

sbx.pause()                       # 保留文件系统与内存状态
sbx = Sandbox.connect(sandbox_id=sbx.sandbox_id, ...)  # 从暂停点恢复
sbx.kill()                        # 释放资源
```

| 能力 | SDK 方法 |
| --- | --- |
| 创建 / 连接 / 信息 | `Sandbox.create()` / `Sandbox.connect()` / `sbx.get_info()` |
| 暂停 / 释放 | `sbx.pause()` / `sbx.kill()` |
| 执行命令 | `sbx.commands.run(...)` |
| 目录 / 读写文件 | `sbx.files.make_dir()` / `write()` / `read()` |
| 运行代码 | `sbx.run_code(...)`（需 `e2b-code-interpreter`） |

数据面操作推荐走 SDK，SDK 会用连接实例返回的 domain 与 token 直连沙箱运行时。**模版管理没有稳定的 SDK 对象方法**，需通过 raw HTTP 调用管控面接口。方法清单与底层请求映射见 [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-sdk.md)。

### 浏览器接入（CDP）

1. `sandbox.getHost(3000)` 取公网 host；
2. 轮询 `https://<host>/health` 直到返回 200（冷启动需要时间）；
3. 连接 `wss://<host>/ws/automation`，对接 Puppeteer / Playwright / BrowserUse；
4. 产物写入沙箱任务目录，业务侧读回后销毁沙箱。

BrowserUse 可用百炼 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)驱动，`base_url` 为 `https://dashscope.aliyuncs.com/compatible-mode/v1`，默认模型 `qwen3-vl-plus`，建议用 `max_steps` 限制步数。实时观察浏览器可用 noVNC：`https://<host>/static/vnc.html?path=/ws/livestream&autoconnect=true`，`path` 不可省略且必须以 `/` 开头（相对路径会解析到 `/static/ws/livestream` 而连接失败，根路径 `/vnc.html` 为 404）。

### 生产链路建议

[使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) 给出的模式是：写入输入数据与脚本 → 固定入口执行（如 `python3 analyze.py`）→ 输出 JSON 摘要与文件产物 → 读取结果并销毁沙箱。相比交互式 `run_code`，固定脚本入口的版本、输入目录、超时和输出格式更易固化，适合生产；`run_code` 更适合模型逐步生成与修正代码的场景。常用依赖（pandas、openpyxl、绘图库等）建议固化进模版。

## 限制与注意事项

- **SDK 版本上限**：超过验证版本创建实例返回 405。
- **Harness 模版不支持 API 创建**，只能控制台创建；基础模版可通过 API 管理。
- **实例最长存活 7 天**，空闲超时与最大存活时间二选一。
- **模版删除受限**：仍有运行中或已暂停实例时无法删除，需先释放实例。
- **文件挂载上限 5 个**，且路径必须在 `/home/user/workspace/uploads/` 下。
- **公网 URL 即凭证**：未设置应用层鉴权时，持有沙箱公网 URL 的人可完全控制沙箱内浏览器（含登录态与 Cookie）。不要公开分享、写入日志或前端代码。
- **Prompt injection**：网页内容与下载文件都可能携带注入指令，不要让 Agent 未经校验地执行网页中的指令。
- **凭证注入**：浏览器账号、Cookie、模型 Key、业务 Token 通过运行时注入，不写入模版镜像。
- **资源约束**：限制输入文件大小/类型/路径、下载文件类型与总输出大小、最大页面数、命令超时与任务生命周期。
- **输出封装**：统一封装 stdout / stderr / 退出码 / 结果文件，避免上层 Agent 直接解析非结构化日志；对外结果与排障日志分离，防止堆栈或敏感数据外泄。

## 相关：高代码应用

高代码应用位于同一控制台分区（Harness Agent > 高代码），基于 AgentScope 与 AgentScope-Runtime，把 Python 项目部署为公网可访问的云上 API 服务，支持 Serverless Function 与 K8s 两种部署方式。开发约束：Python ≥ 3.10，入口文件必须为 `main.py`，必须提供 `GET /health`（否则判定启动失败），对话接口默认 `/process`。上传部署使用 `runtime-fc-deploy --whl-path ...`，加 `--telemetry enable` 开启观测。工具通过 MCP 协议接入（知识库、MCP 服务、应用组件、数据连接器），控制台添加仅用于展示与管理，实际调用逻辑需在代码中用 `fastmcp.Client` 实现。详见 [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) 与 [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md)。

> **注意**：Harness Agent 与高代码应用虽在同一导航分区，但是两套独立产品——前者提供沙箱运行环境（E2B 协议），后者提供 Agent 服务部署（AgentScope 协议），鉴权与计费口径不同，不要混用文档中的接入地址。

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



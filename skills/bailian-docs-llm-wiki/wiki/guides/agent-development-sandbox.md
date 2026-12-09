# agent development sandbox

Harness Agent 是阿里云百炼提供的云端安全沙箱，为 AI 智能体提供隔离的代码执行、浏览器操作与文件处理环境，兼容 E2B SDK/API 协议接入。开发者通过「模版 → 实例」两级模型管理运行环境：模版固化镜像、资源规格与生命周期，实例基于模版启动并拥有独立的计算资源、文件系统与网络。本页汇总沙箱的镜像类型、关键参数、SDK/控制台使用方式及上线注意事项。

## 核心概念与支持的运行时

根据 [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md)，沙箱体系包含四个核心对象：

| 概念 | 说明 |
| --- | --- |
| 模版（Template） | 运行环境配置（镜像/Harness 类型、资源规格、文件挂载、网络策略、环境变量、生命周期），创建后以 `templateCode` 引用 |
| Harness 模版 | 基于 Harness 镜像的全托管模版，内置 Agent 运行时，**仅支持控制台创建** |
| 实例（Sandbox） | 基于模版启动的一次运行实例，以 `sandboxID` 引用，独立运行环境与网络隔离 |
| 基础镜像（Image） | 预置运行时的镜像，当前三类 |

### 基础镜像（用于基础模版）

| 镜像 | 镜像标识 | 能力 | 适用场景 |
| --- | --- | --- | --- |
| 代码解释器 | `code-interpreter-v1` | Python / Node.js 轻量执行 | 数据分析、脚本运行、结构化结果生成 |
| 浏览器 | `browser` | 3000 端口 browser 服务，CDP 接入 Puppeteer / Playwright / BrowserUse | 网页自动化、截图、UI 测试 |
| 全能型 | `all-in-one` | 3000 端口 browser + 5000 端口 Code Interpreter/envd | 浏览器产物需立即交给代码处理的连续任务 |

选型原则：纯网页任务用浏览器镜像；只有浏览器产物需要在同一会话中继续做数据清洗、分析或报告生成时，才选全能型（见 [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-aio.md)）。

### Harness 类型（用于全托管模版）

| 类型 | 定位 |
| --- | --- |
| DeepSeek Harness | 通用智能体，面向办公与编程，支持对话式创建插件 |
| OpenClaw | 可自托管、常驻运行的个人助理，支持聊天软件接任务与周期事务 |
| Codex | OpenAI 开源编程智能体，理解项目代码、改文件、执行命令 |
| Hermes Agent | Nous Research 开源个人智能体，跨会话记忆与技能积累 |

Harness 模版预置技能学习闭环、终端/浏览器/文件/Python RPC 工具集、多平台消息（Telegram、Discord、Slack、WhatsApp、Signal）、Cron 定时调度，以及 Shell、Browser、File、VNC、VSCode Server 等预装工具。创建时需额外指定**模型**与调用模型的 **API Key**，可选通过 MCP 接入 Agent Infra。

## 关键参数

### 鉴权与接入参数

| 参数 | 值 / 格式 | 说明 |
| --- | --- | --- |
| `api_url` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` | 百炼沙箱接入地址，`workspace_id` 在控制台右上角查看，API Key 与模版须属于该工作空间 |
| `headers.Authorization` | `Bearer <百炼 API Key>`（`sk-...`） | **真实鉴权凭证** |
| `api_key` | `e2b_${ALIYUN_UID}` | E2B SDK 必填占位参数，只需满足 `e2b_` + 十六进制字符格式；阿里云 UID 为纯数字天然满足。百炼侧不用它做业务鉴权 |
| `template` | `templateCode` | 控制台创建模版后记录 |

### SDK 版本（必须固定）

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"   # 需要 run_code 时
```

```bash
npm install e2b@2.31.0
# AIO 示例另需 @e2b/code-interpreter@2.6.1
```

> **注意**：更高版本的 E2B SDK（Python 与 Node.js 均含）创建实例时返回 **405**，安装时必须固定上述验证版本，不要使用 `>=` 范围约束。

### 模版高级配置

| 配置项 | 约束 |
| --- | --- |
| 资源配置 | 基础款 / 进阶款 / 旗舰款三档 |
| 文件挂载 | 初始化到 `/home/user/workspace/uploads/`，最多 5 个文件 |
| 网络配置 | 访问白名单 / 黑名单规则 |
| 密钥库引用 | 只保存引用，实例启动时生效，多模版可复用（Harness 模版） |
| 环境变量 | 键值对注入 |
| 生命周期控制 | 空闲超时与最大存活时间**二选一**，最长保持 7 天 |

> **注意**：通过 API 创建模版时，`mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头。路径不在该目录下时接口仍会接受配置，但实例中不会出现文件——这是一个静默失败点，务必校验路径前缀。

## 使用方式

### 首次接入流程

按 [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) 完成四步：

1. **服务授权**：首次创建模版时确认 SLR（角色 `AliyunServiceRoleForSFMSandbox`，策略 `AliyunServiceRolePolicyForSFMSandbox`）并勾选数据访问授权协议，一次性完成。
2. **创建模版**：控制台 Harness Agent > 我的模版，选择基础模板或 Harness 模板，记录 `templateCode`。
3. **获取 API Key**：创建或复制百炼 API Key（`sk-...`）。
4. **发起调用**：安装 SDK，创建实例并执行命令 / 读写文件。

### 最小可用示例（Python）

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

result = sbx.commands.run("python --version")
print(result.stdout)

sbx.files.write("/home/user/workspace/hello.md", "hello bailian")
print(sbx.files.read("/home/user/workspace/hello.md"))
```

### 实例生命周期与数据面能力

[实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-sdk.md) 给出的完整方法映射：

| 能力 | SDK 方法 |
| --- | --- |
| 创建 / 连接实例 | `Sandbox.create(template=...)` / `Sandbox.connect(sandbox_id=...)` |
| 获取信息 | `sbx.get_info()` |
| 暂停（保留文件系统与内存状态） | `sbx.pause()` |
| 释放 | `sbx.kill()` |
| 执行命令 | `sbx.commands.run(...)` |
| 目录 / 读写文件 | `sbx.files.make_dir(path)` / `write(path, content)` / `read(path)` |
| 运行代码 | `sbx.run_code(...)`（需 `e2b-code-interpreter`） |

生命周期语义：**创建 → 暂停 → 恢复（从暂停点继续）→ 释放**。数据面操作推荐走 SDK，SDK 会用连接实例返回的 domain 与 token 直连沙箱运行时；模版管理没有稳定的 SDK 对象方法，需通过 raw HTTP 调用管控面 REST API（兼容 E2B 协议）。

### 浏览器类任务接入要点

- 通过 `sandbox.getHost(3000)`（Node.js）/ `sandbox.get_host(3000)`（Python）取得公网 host。
- 先轮询 `https://<host>/health` 至返回 200，再经 `wss://<host>/ws/automation` 建立 CDP 连接。
- BrowserUse 场景可用百炼 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)驱动模型（`base_url=https://dashscope.aliyuncs.com/compatible-mode/v1`，默认模型 `qwen3-vl-plus`），并用 `max_steps` 限制步数。
- 实时观察浏览器使用内置 noVNC：`https://<host>/static/vnc.html?path=/ws/livestream&autoconnect=true`。`path` 不可省略且必须以 `/` 开头，相对路径会解析到 `/static/ws/livestream` 导致连接失败；根路径 `/vnc.html` 为 404。WebSocket 别名 `/ws/liveview` 等价于 `/ws/livestream`。

### Code Interpreter 生产链路建议

参考 [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md)：生产链路优先「写入数据与脚本 → 固定入口执行（如 `python3 analyze.py`）→ 输出 JSON 摘要 → 读取结果并销毁沙箱」，而非交互式 `run_code`；后者更适合模型逐步生成与修正代码的场景。常用依赖（pandas、openpyxl、绘图库等）固化到模版，统一封装 stdout/stderr/退出码，避免上层 Agent 解析非结构化日志。

## 相关产品：高代码应用

与 Harness Agent 同属控制台一个分区（左侧导航 **Harness Agent > 高代码**）的 [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) 是**相互独立**的能力：基于 AgentScope 与 AgentScope-Runtime，以 Python 全代码构建 Agent 并部署为云上 API 服务，支持 Serverless Function 与 K8s 两种部署方式。开发硬性规范（见 [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md)）：

- Python ≥ 3.10，入口文件必须为 `main.py`，必须提供 `GET /health`（否则判定启动失败），对话接口默认 `/process`。
- 上传部署使用 `agentscope-runtime==1.0.0` 与 `runtime-fc-deploy` 命令，代码包为 `.whl` 格式；开启观测需 `--telemetry enable` 配合 `@trace` 装饰器。
- 工具通过 MCP 协议接入（知识库、MCP 服务、应用组件、数据连接器四类），控制台添加仅做展示与管理，实际调用需在代码中用 `fastmcp.Client` 实现。

## 限制与注意事项

- **Harness 模版不支持 API 创建**，只能在控制台创建；API 仅能管理基础模版。
- **模版删除前置条件**：存在运行中或已暂停实例时无法删除模版，需先释放全部实例。
- **实例最长存活 7 天**，空闲超时与最大存活时间二选一配置。
- **公网 URL 即凭证**：未设置应用层鉴权时，持有沙箱公网 URL 的人可完全控制沙箱内浏览器（含登录态与 Cookie）。禁止公开分享、写入日志或前端代码。
- **Prompt injection 风险**：网页内容与下载文件可能携带注入指令，不要让 Agent 未经校验地执行网页中的指令或将其作为高权限工具指令。
- **凭证注入方式**：浏览器账号、Cookie、模型 Key、业务凭证通过运行时注入，不写入模版镜像。
- **资源边界**：限制输入文件大小/类型/路径、下载文件总大小、最大页面数、命令超时与任务生命周期；输出与排障日志分离，避免把完整堆栈或敏感数据直接返回。
- **计费**：实例按资源档位计费，体验后及时 `kill()` 释放；高代码应用部署后即开始计费（函数、网关、存储、模型调用均产生费用）。

> **注意**：关于暂停后的状态恢复，文档表述存在不一致——[概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) 与 SDK 文档称暂停「保留文件系统与内存状态」、恢复「从暂停点继续运行」，而模版管理文档对空闲超时的描述为「自动休眠，**不恢复状态**」。手动 `pause()` 与空闲超时触发的自动休眠行为可能不同，涉及状态续跑的业务请以实际验证为准。

## 来源文档

- [Harness Agent](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-sdk)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [使用 Browser Use Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-browser-use.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)



# agent development sandbox

Harness Sandbox 是阿里云百炼提供的云端安全沙箱，为 AI 智能体提供隔离的代码执行、浏览器操作与文件处理环境，兼容 E2B SDK/API 协议接入。开发者可通过控制台或 SDK 创建模版与实例，在独立计算资源中运行代码、操作浏览器和读写文件；同分区下的高代码应用则支持以 Python 全代码方式构建 Agent 并部署为云上 API 服务。

## 核心概念与支持的运行时

根据[概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md)，沙箱体系包含以下核心概念：

| 概念 | 说明 |
| --- | --- |
| 模版（Template） | 运行环境配置（镜像/Harness 类型、资源规格、文件挂载、网络策略、环境变量、生命周期），通过 `templateCode` 引用 |
| 实例（Sandbox） | 基于模版启动的运行实例，拥有独立运行环境与网络隔离，通过 `sandboxID` 引用 |
| 基础镜像 | 代码解释器（`code-interpreter-v1`，Python/Node.js）、浏览器（`browser`）、全能型（`all-in-one`）三种 |
| Harness 模版 | 全托管模版，内置 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 等运行时 |

**Harness 类型**（详见[模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md)）：

- **DeepSeek Harness**：通用智能体，面向办公与编程任务，支持对话式创建插件
- **OpenClaw**：可自托管的常驻个人助理，支持从聊天软件接收任务、周期性事务
- **Codex**：OpenAI 开源编程智能体，理解项目代码、修改文件、执行命令
- **Hermes Agent**：具备跨会话记忆与技能积累能力的个人智能体

Harness 模版预置技能学习闭环、内置工具（终端/浏览器/文件/Python RPC）、多平台消息（Telegram、Discord、Slack 等）、Cron 定时调度及 Shell/Browser/File/VNC/VSCode Server 等预装工具。

> **注意**：[托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md)中 DashScope SDK 的托管 Agent 启动当前仅支持 DeepSeek Harness 和 OpenClaw，而控制台 Harness 模版支持全部四种类型；Web UI 预览也仅支持 `DEEPSEEK_HARNESS` 和 `OPENCLAW` 两种枚举。

## 关键参数

### 鉴权与接入（E2B SDK）

| 参数 | 说明 |
| --- | --- |
| `api_url` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| `Authorization` header | `Bearer <阿里云百炼 API Key>`，真实鉴权凭证 |
| `api_key` | E2B SDK 必填占位参数，满足 `e2b_` + 十六进制格式即可，推荐 `e2b_${ALIYUN_UID}`，不参与业务鉴权 |
| `template` | 控制台创建的 `templateCode` |

API Key 与模版必须属于同一工作空间（`workspace_id`）。

### SDK 版本要求

```bash
pip install "e2b==2.31.0"
pip install "e2b-code-interpreter==2.8.1"   # run_code 能力
pip install "dashscope==2.1.5"              # 管控面（Java: dashscope-sdk-java 3.0.0+）
```

> **注意**：E2B SDK（Python 与 Node.js）**更高版本创建实例时返回 405**，必须固定上述验证版本。Node.js 侧 AIO 示例使用 `@e2b/code-interpreter@2.6.1`。

### 模版高级配置

- **文件挂载**：初始化到 `/home/user/workspace/uploads/`，最多 5 个文件；API 创建时 `mntConfig.mountPath` 必须以该目录开头，否则接口接受配置但文件不会出现
- **网络配置**：白名单/黑名单规则
- **密钥库引用**：仅保存引用，实例启动时生效（Harness 模版）
- **环境变量**：键值对注入
- **生命周期控制**：空闲超时与最大存活时间二选一，最长保持 7 天

### 端口约定

| 镜像 | 端口 | 服务 |
| --- | --- | --- |
| browser / all-in-one | 3000 | browser 服务，CDP 端点 `wss://<host>/ws/automation`，健康检查 `/health` |
| all-in-one | 5000 | Code Interpreter/envd 服务 |

## 使用方式

### 快速开始（控制台 + E2B SDK）

按[快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md)完成四步：

1. **服务授权**：首次使用需确认 SLR（角色 `AliyunServiceRoleForSFMSandbox`）与数据访问协议
2. **创建模版**：选择镜像、资源配置（基础款/进阶款/旗舰款），记录 `templateCode`
3. **获取 API Key**：格式 `sk-...`
4. **发起调用**：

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
```

### 实例生命周期与数据面操作

参见[实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md)：

| 能力 | SDK 方法 |
| --- | --- |
| 创建 / 连接 | `Sandbox.create(template=...)` / `Sandbox.connect(sandbox_id=...)` |
| 暂停（保留文件系统与内存状态） | `sbx.pause()` |
| 释放 | `sbx.kill()` |
| 执行命令 | `sbx.commands.run(...)` |
| 读写文件 / 建目录 | `sbx.files.read/write/make_dir(...)` |
| 运行代码 | `sbx.run_code(...)`（需 e2b-code-interpreter） |

### DashScope SDK（管控面）

DashScope SDK（Java/Python）负责模版、实例和托管 Agent 的管控面操作；数据面操作仍用 E2B SDK。典型流程：`client.templates.create(...)` → `wait_ready()` → `client.sandboxes.create(...)` → `sandbox.release()`。托管 Agent 通过 `client.agents().launch(LaunchRequest.deepSeek()...)` 启动，支持异步启动与事件订阅（`subscribe(afterSequence, listener)` 续读）。模型配置独立于平台 API Key。

### 最佳实践场景

- **Code Interpreter**（[使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md)）：数据分析类 Agent，固定脚本入口（如 `python3 analyze.py`）、JSON 结构化输出、依赖固化到模版、结果读取后销毁沙箱
- **Browser Use**：基于 `browser` 镜像，通过 CDP 连接 Puppeteer/Playwright/BrowserUse，先轮询 `/health` 再连接
- **AIO**：基于 `all-in-one` 镜像，浏览器产物在同一沙箱内交给 Python/Node.js 继续处理；仅需网页操作时优先用 Browser Use

### 高代码应用

与 Sandbox 同控制台分区但相互独立。基于 AgentScope/AgentScope-Runtime，将 Python 项目（`.whl` 包）部署为公网 API 服务，支持 Serverless Function 与 K8s 两种部署方式。开发规范：入口文件必须为 `main.py`，必须提供 `GET /health`，对话接口默认 `/process`，Python ≥ 3.10。通过 `runtime-fc-deploy` 命令上传部署，MCP 工具需在代码中用 `fastmcp.Client` 实际接入（控制台添加仅用于展示管理）。

## 限制和注意事项

- **实例存活上限 7 天**：基础模版由生命周期配置控制；Harness 模版实例最长运行 7 天，到期自动释放
- **删除模版前提**：存在运行中或已暂停实例时无法删除，需先释放实例
- **SDK 版本锁定**：E2B SDK 高于验证版本会返回 405（见上文）
- **安全警告**：沙箱公网 URL 应视为访问凭证——未设置应用层鉴权时，持有 URL 者可完全控制沙箱内浏览器（含登录态与 Cookie），勿公开分享或写入日志/前端代码
- **Web UI 预览**：是 SDK 本地能力（需 Node.js 22+ 支持 `--use-system-ca`），非平台 REST API；入口仅在运行 SDK 的机器有效；实例上已有托管 Agent Gateway 时会拒绝预览；使用完毕须调用 `close()` 清理资源
- **生产建议**：输入文件限制大小/类型/路径；输出优先 JSON 摘要；对 stdout/stderr/退出码统一封装；分析代码版本化；常用依赖（pandas、openpyxl 等）固化到模版；对外结果与排障日志分离
- **计费**：实例按资源规格计费；高代码应用部署后即产生函数、网关、存储、模型调用费用

## 来源文档

- [Harness Sandbox](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [操作指南](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-how-to)
- [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-dashscope-sdk)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-managed-agent)
- [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-web-ui)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-instance-management)



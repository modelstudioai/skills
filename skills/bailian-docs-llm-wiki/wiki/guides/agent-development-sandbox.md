# agent development sandbox

Harness Sandbox 是阿里云百炼提供的云端隔离沙箱，为 Agent 提供代码执行、浏览器操作与文件读写环境，兼容 E2B SDK/API 协议。开发流程为：先创建**模版**（定义镜像、资源、网络与生命周期），再基于模版创建**实例**，通过 E2B SDK 执行数据面操作、通过 DashScope SDK 或 REST API 执行管控面操作。此外还提供内置 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 运行时的全托管 Harness 模版。

## 核心概念与能力

| 概念 | 说明 |
| --- | --- |
| 模版（Template） | 运行环境配置：镜像/Harness 类型、资源规格、文件挂载、网络策略、环境变量、生命周期。创建后以 `templateCode` 引用 |
| 实例（Sandbox） | 基于模版启动的一次运行，独立计算资源、文件系统与网络，以 `sandboxID` 引用 |
| 基础镜像 | `code-interpreter-v1`、`browser`、`all-in-one` 三选一 |
| Harness 模版 | 全托管模版，API 中对应 `MANAGED` 类型，创建时指定 `harnessType` |

基础镜像与适用场景（详见 [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md)）：

| 镜像 | 能力 | 场景 |
| --- | --- | --- |
| `code-interpreter-v1` | Python / Node.js 轻量执行环境 | 数据分析、脚本运行、报表生成 |
| `browser` | 3000 端口 browser 服务，CDP 接入 | 网页自动化、截图、UI 测试 |
| `all-in-one` | 3000 端口 browser + 5000 端口 Code Interpreter/envd | 浏览器产物需在同会话内继续用代码处理 |

Harness 类型：DeepSeek Harness（通用办公/编程智能体）、OpenClaw（常驻个人助理，支持聊天软件接入）、Codex（编程智能体）、Hermes Agent（跨会话记忆与技能积累）。Harness 模版预置终端/浏览器/文件/Python RPC 工具、Cron 定时调度、多平台消息（Telegram、Discord、Slack 等）、VNC 与 VSCode Server。

实例生命周期：创建 → 暂停（保留文件系统与内存）→ 恢复（从暂停点继续）→ 释放。

## 关键参数

E2B SDK 接入参数（见 [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md)）：

| 参数 | 说明 |
| --- | --- |
| `api_url` | `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox` |
| `headers.Authorization` | `Bearer <百炼 API Key>`，真实鉴权凭证 |
| `api_key` | E2B SDK 必填占位参数，需满足 `e2b_` + 十六进制字符，推荐 `e2b_${ALIYUN_UID}`；平台侧不用它鉴权 |
| `template` | 控制台创建模版得到的 `templateCode` |
| `timeoutMs` / `timeout` | 实例生命周期上限 |

DashScope SDK 管控面参数：`base_url` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（不带 sandbox 路径），`api_key` 为百炼 API Key；模版创建用 `cpuCount`、`memoryMB`、`image`（如 `OfficialImage.CODE_INTERPRETER`），创建后需 `awaitReady()` / `wait_ready()` 等待构建完成。

模版高级配置：

- **文件挂载**：初始化到 `/home/user/workspace/uploads/`，最多 5 个文件；API 创建时 `mntConfig.mountPath` 必须以该目录开头。
- **网络配置**：访问白名单 / 黑名单规则。
- **环境变量**：键值对注入；Harness 模版另支持密钥库引用（只存引用，实例启动时生效）。
- **生命周期控制**：空闲超时与最大存活时间**二选一**，最长 7 天。

## 使用方式

### 1. 控制台准备（一次性）

按 [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) 完成四步：

1. **服务授权**：首次创建模版时确认 SLR，角色 `AliyunServiceRoleForSFMSandbox`、策略 `AliyunServiceRolePolicyForSFMSandbox`，勾选《数据访问授权协议》。
2. **创建模版**：Harness Sandbox > 我的模版 > 创建基础模板 / 创建 Harness 模板，选择镜像、资源规格（基础款/进阶款/旗舰款），记录 `templateCode`。
3. **获取 API Key**：格式 `sk-...`，须与模版属于同一工作空间。
4. **首次调用**：安装 SDK 并创建实例。

### 2. 数据面：E2B SDK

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
sbx.files.write("/home/user/workspace/hello.md", "hello bailian")
print(sbx.files.read("/home/user/workspace/hello.md"))
sbx.pause()                       # 暂停，保留状态
sbx = Sandbox.connect(sandbox_id=sbx.sandbox_id, ...)  # 恢复
sbx.kill()                        # 释放
```

常用能力：`Sandbox.create` / `get_info` / `connect` / `pause` / `kill`；`commands.run`、`files.make_dir/write/read`、`run_code`（需 `e2b-code-interpreter`）。SDK 使用连接返回的 domain 与 token 直连沙箱运行时。

### 3. 管控面：DashScope SDK

Java `dashscope-sdk-java >= 3.0.0`（JDK 8+）、Python `dashscope >= 2.1.5`（Python 3.9+），提供模版、实例与托管 Agent 管理，详见 [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)。

```python
client = SandboxClient(base_url=base_url, api_key=api_key)
template = client.templates.create(TemplateCreateRequest(
    name="my-template", cpuCount=1, memoryMB=2048,
    image=OfficialImage.CODE_INTERPRETER))
client.templates.wait_ready(template.id, template.build_id, timeout=300)
sandbox = client.sandboxes.create(SandboxCreateRequest(templateID=template.id, timeout=900))
sandbox.release()
client.close()
```

`client.templates` / `client.sandboxes` / `client.agents` 分别对应三类业务客户端；`close()` 只释放本地资源，远端实例与模版需显式释放/删除。

> **注意**：[实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) 称"模版管理没有稳定的 SDK 对象方法，需通过 raw HTTP 调用管控面接口"，而 [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) 已提供 `client.templates.create/get/wait_ready`。前者描述针对 E2B SDK，模版管理请优先使用 DashScope SDK 或 REST API。

### 4. 托管 Agent（Harness）

DashScope Java SDK 可自动创建/复用模版、分配实例并等待 Harness 与默认会话就绪，见 [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md)：

```java
LaunchRequest request = LaunchRequest.deepSeek()   // 或 openClaw()
        .modelConfig(model)                        // baseUrl / modelId / apiKey
        .runtimeBudget(Duration.ofMinutes(30))     // 远端实例运行预算
        .build();
AgentHandle agent = client.agents().launch(request, Duration.ofMinutes(10)); // 本地等待
TurnResult r = agent.defaultSession().submit("你好", Duration.ofSeconds(120))
                    .awaitResult(Duration.ofMinutes(3));
agent.release().awaitInfo(Duration.ofMinutes(3));
```

- `launchAsync()` + `op.await()` 异步启动；`subscribe(afterSequence, listener)` 按序号续读事件，`lastSequence()` 供下次订阅；关闭订阅不取消轮次。
- 模型配置独立于平台配置，**不复用** `BailianSandboxClient` 的 API Key；仅启动 Agent 可省略 `modelConfig`。

> **注意**：模版侧支持 4 种 Harness 类型（含 Codex、Hermes Agent），但托管 Agent SDK 当前仅支持 DeepSeek Harness 与 OpenClaw。

### 5. Harness 原生 Web UI

`client.sandboxes().openWebUi(image)` / `open_web_ui(image)` 在本机启动 Node.js 预览代理，返回 `SandboxWebUi`，`previewUrl()` 给出形如 `http://127.0.0.1:<port>/__preview/<entry>` 的一次性本机入口。要点（见 [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md)）：

- `image` 仅支持 `DEEPSEEK_HARNESS`、`OPENCLAW`；本机需 Node.js 22+（支持 `--use-system-ca`）并加入 `PATH`。
- 资源策略：不传 `sandboxId`/`readyTemplateId` 则自动建模版+实例；传 `readyTemplateId` 复用模版建新实例；传 `sandboxId` 复用实例且模型字段必须为空。
- `close()` 按上述归属清理：本次新建的模版与实例一并删除，复用的模版/实例保留。
- 该链路与托管 Agent 的 Session/Turn 相互独立；实例上已有托管 Agent Gateway 时会拒绝预览。

### 6. 场景选型与最佳实践

| 任务特征 | 推荐镜像 | 参考 |
| --- | --- | --- |
| 仅运行脚本、处理文件、产出结构化结果 | `code-interpreter-v1` | [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) |
| 仅网页访问、点击、截图、下载 | `browser` | [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) |
| 浏览器产物需立即交给 Python/Node 处理 | `all-in-one` | [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) |

浏览器类通用流程：创建实例 → `sandbox.getHost(3000)` → 轮询 `https://<host>/health` 至 200 → 通过 `wss://<host>/ws/automation` 连接 Puppeteer / Playwright / BrowserUse → 产物写入沙箱目录 → 业务侧读取后 `kill()`。业务侧只需 `puppeteer-core` / `playwright-core`，浏览器运行在沙箱内。

Code Interpreter 生产链路建议：固定脚本入口（如 `python3 analyze.py`）而非纯 `run_code`；输出 JSON 摘要 + 文件产物；对 `stdout`/`stderr`/退出码统一封装；分析代码版本化；`pandas`、`openpyxl` 等常用依赖固化到模版。

## 限制与注意事项

- **SDK 版本必须锁定**：`e2b==2.31.0`（Python 与 Node.js 同）、`e2b-code-interpreter==2.8.1`、Node `@e2b/code-interpreter==2.6.1`。更高版本创建实例返回 **405**。
- **生命周期上限 7 天**：基础模版由空闲超时或最大存活时间控制（二选一）；Harness 模版实例最长运行 7 天，到期未手动暂停/恢复则自动释放。

> **注意**：[模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) 中"空闲超时"描述为"超时后自动休眠，**不恢复状态**"，与概述中"暂停保留文件系统与内存状态、恢复从暂停点继续"的语义不同。依赖内存状态的场景请显式调用 `pause()` / `connect()`，不要依赖空闲超时。

- **文件挂载路径**：`mntConfig.mountPath` 不在 `/home/user/workspace/uploads/` 下时，接口仍接受配置，但实例中不会出现文件（静默失败）。
- **模版删除**：存在运行中或已暂停实例时无法删除，需先释放实例；每次编辑模版版本递增。
- **公网 URL 即凭证**：未设置应用层鉴权时，持有沙箱公网 URL 者可完全控制沙箱内浏览器（含登录态与 Cookie）。禁止公开分享、写入日志或前端代码；浏览器示例建议 `secure: true`。
- **Web UI 入口只在本机有效**，端口与临时路径由本次预览生成，无固定值，不是平台 REST API。
- **工作空间一致性**：API Key、模版、`workspace_id` 必须属于同一工作空间；DashScope 与 E2B 的 base URL 路径不同，勿混用。
- **计费**：实例按资源规格与运行时长计费，体验后及时 `kill()`/`release()`。

## 相关能力：高代码应用

控制台同一分区（Harness Sandbox > 高代码）下的**高代码应用**与 Sandbox 相互独立：基于 AgentScope / AgentScope-Runtime，用完整 Python 项目部署为公网 API 服务，支持 Serverless Function 与 K8s 两种部署方式。开发约束（见 [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md)）：

- Python ≥ 3.10，入口文件必须为 `main.py`，必须提供 `GET /health`，对话接口默认 `/process`。
- 上传 `.whl` 包：`runtime-fc-deploy --deploy-name <name> --whl-path <whl> --telemetry enable`；更新用 `--update <APP_ID>`。鉴权用阿里云 AK/SK，`MODELSTUDIO_WORKSPACE_ID` 可选。
- 工具通过 MCP 接入（知识库、MCP 服务、应用组件、数据连接器）；控制台添加仅做展示与环境变量注入，实际调用需在代码中用 `fastmcp.Client` 实现，详见 [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md)。`requirements.txt` 建议用 `==` 固定全部依赖版本。

## 来源文档

- [Harness Sandbox](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-dashscope-sdk)
- [操作指南](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-how-to)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-instance-management)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-managed-agent)
- [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-web-ui)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)



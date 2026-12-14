# agent development sandbox

Harness Sandbox 是阿里云百炼提供的云端安全沙箱，为 AI 智能体提供隔离的代码执行、浏览器操作与文件处理环境。它兼容 E2B SDK/API 协议，支持通过控制台或 API 快速创建模版并启动实例，适用于数据分析、网页自动化及多语言综合任务等场景。

## 核心概念与基础镜像

Harness Sandbox 的运行基于“模版（Template）”和“实例（Sandbox）”两个核心概念。模版定义运行环境配置（如镜像、资源规格、网络策略），实例则是基于模版启动的一次独立运行环境。根据功能需求，平台提供三类基础镜像：

| 镜像类型 | 说明 | 适用场景 |
| :--- | :--- | :--- |
| **代码解释器** (`code-interpreter-v1`) | 轻量级环境，支持 Python / Node.js | 代码执行、数据分析、脚本运行 |
| **浏览器** (`browser`) | 集成浏览器运行时，支持 UI 操作 | 网页自动化、截图、UI 测试 |
| **全能型** (`all-in-one`) | 集成多种运行时 | 需要多语言或综合能力的复杂任务 |

此外，平台还支持 **Harness 模版**，内置 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 等全托管运行时，适合构建具备自主规划能力的智能体。详细的基础镜像选择与模版创建流程可参考 [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md)。

## 关键参数与接入方式

### 鉴权与连接参数
使用 E2B SDK 接入时，需配置以下关键参数：
*   **`api_url`**: 阿里云百炼沙箱接入地址，格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`。
*   **`Authorization`**: HTTP Header，值为 `Bearer <阿里云百炼 API Key>`，用于真实业务鉴权。
*   **`api_key`**: E2B SDK 必填参数，仅用于满足 SDK 格式校验，推荐填写 `e2b_${ALIYUN_UID}`。**注意**：阿里云百炼侧不使用此字段进行业务鉴权，实际鉴权依赖上述 `Authorization` Header。
*   **`template`**: 模版的唯一标识 `templateCode`。

> **注意**：SDK 版本兼容性至关重要。目前验证通过的版本为 `e2b==2.31.0` 和 `e2b-code-interpreter==2.8.1`。更高版本的 SDK 在创建实例时可能返回 405 错误，建议在安装时固定版本号。具体版本要求见 [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md)。

### 生命周期管理
实例支持创建、暂停、恢复和释放四种状态。
*   **空闲超时与最大存活时间**：基础模版实例最长保持 7 天；Harness 模版实例最长运行 7 天，若期间未手动暂停或恢复，到期将自动释放。
*   **资源回收**：不再使用时务必调用 `sbx.kill()` 释放资源，避免产生额外费用。

## 使用方式

### 1. 快速开始（控制台 + E2B SDK）
开发者可通过控制台完成服务授权、创建模版并获取 API Key，随后使用 Python 或 Node.js SDK 发起首次调用。典型流程包括创建实例、执行命令、读写文件。示例代码如下：

```python
from e2b import Sandbox

sbx = Sandbox.create(
    api_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox",
    api_key=f"e2b_{ALIYUN_UID}",
    headers={"Authorization": f"Bearer {BAILIAN_API_KEY}"},
    template="你的模版 code",
)
result = sbx.commands.run("python --version")
print(result.stdout)
```

更多步骤详情参见 [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md)。

### 2. 最佳实践场景
*   **Code Interpreter Sandbox**：面向数据分析类 Agent。建议将模型生成的分析逻辑放入隔离沙箱执行，固定脚本入口，输出结构化 JSON 结果，便于审计和下载。
*   **Browser Use Sandbox**：面向网页自动化。基于 `browser` 镜像，通过 CDP 协议连接 Puppeteer 或 Playwright，实现动态页面抓取、表单填写和截图归档。
*   **AIO Sandbox**：面向“浏览器+代码+文件”连续任务。基于 `all-in-one` 镜像，在同一环境中完成网页交互后，立即使用 Code Interpreter 对产物进行清洗和分析。

### 3. 高代码应用部署
对于需要长期运行的复杂 Agent，可使用“高代码应用”功能。该功能基于 AgentScope 框架，允许开发者以 Python 全代码方式构建模块化 Agent，并部署为 Serverless Function 或 K8s 服务。它与 Harness Sandbox 相互独立，但同属一个控制台分区。详见 [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md)。

## 限制与注意事项

1.  **安全风险**：沙箱公网 URL 应视为访问凭证。在未设置应用层鉴权的情况下，持有 URL 的人可完全控制沙箱内的浏览器（包括已登录态和 Cookie）。严禁公开分享沙箱 URL 或将其写入日志/前端代码。
2.  **文件挂载路径**：通过 API 创建模版时，`mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头。若路径不符，接口虽接受配置，但实例中不会出现文件。
3.  **模版删除限制**：若模版下仍存在运行中或已暂停的实例，将无法直接删除模版，需先释放所有关联实例。
4.  **SDK 能力边界**：DashScope SDK 主要用于管控面（模版管理、实例创建、托管 Agent 启动），而数据面操作（执行命令、读写文件、运行代码）推荐使用 E2B SDK。

## 来源文档

- [Harness Sandbox](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-dashscope-sdk)
- [操作指南](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-how-to)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-instance-management)
- [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-managed-agent)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)
- [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-web-ui)



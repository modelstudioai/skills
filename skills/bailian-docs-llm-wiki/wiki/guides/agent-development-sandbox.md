# agent development sandbox

Harness Sandbox 是阿里云百炼提供的云端安全沙箱，为 AI 智能体提供隔离的代码执行、浏览器操作与文件处理环境。它兼容 E2B SDK/API 协议，支持通过控制台或 DashScope SDK 快速创建模版并启动实例，适用于数据分析、网页自动化及复杂 Agent 任务场景。

## 核心概念与基础镜像

Harness Sandbox 的运行基于“模版（Template）”和“实例（Sandbox）”两个核心概念。模版定义运行环境配置（如镜像、资源规格、网络策略），实例则是基于模版启动的一次性隔离运行环境。

根据 [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md)，当前主要提供三类基础镜像用于创建基础模版：

| 镜像类型 | 说明 | 适用场景 |
| :--- | :--- | :--- |
| **代码解释器** (`code-interpreter-v1`) | 轻量级环境，支持 Python / Node.js | 代码执行、数据分析、脚本运行 |
| **浏览器** (`browser`) | 集成浏览器运行时 | 网页自动化、截图、UI 测试 |
| **全能型** (`all-in-one`) | 集成多种运行时 | 需要多语言或综合能力的复杂任务 |

此外，平台还支持 **Harness 模版**，内置 DeepSeek Harness、OpenClaw、Codex、Hermes Agent 等全托管运行时，无需用户自行配置底层环境即可直接调用高级 Agent 能力。

## 关键参数与接入方式

### 鉴权与连接参数
使用 E2B SDK 或 API 接入时，需配置以下关键参数：
*   **api_url**: 阿里云百炼沙箱接入地址，格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox`。
*   **Authorization**: 使用 `Bearer <阿里云百炼 API Key>` 进行真实鉴权。
*   **api_key**: E2B SDK 必填字段，仅用于满足 SDK 格式校验，推荐填写 `e2b_${ALIYUN_UID}`（阿里云 UID）。
*   **template**: 控制台创建的模版 Code。

> **注意**：
> 不同文档对 SDK 版本有严格限制。在 [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) 中明确指出，Python 端建议固定安装 `e2b==2.31.0` 和 `e2b-code-interpreter==2.8.1`。更高版本的 SDK 在创建实例时可能会返回 405 错误。Node.js 端同样建议固定 `e2b@2.31.0`。

### 生命周期管理
实例支持创建、暂停、恢复和释放四种状态。
*   **空闲超时**：可配置无请求后的自动休眠时间。
*   **最大存活时间**：实例最长保持 7 天。对于 Harness 模版，若 7 天内未手动暂停或恢复，到期将自动释放。

## 使用方式

### 1. 快速开始（控制台 + E2B SDK）
适合大多数开发者快速验证功能。流程包括：完成服务授权 -> 创建模版 -> 获取 API Key -> 使用 E2B SDK 创建实例并执行命令。

示例代码片段（Python）：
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
sbx.kill() # 释放资源
```

### 2. 管控面操作（DashScope SDK）
若需通过 Java 或 Python 的 DashScope SDK 管理模版、实例及启动托管 Agent，需使用 `BailianSandboxClient` (Java) 或 `SandboxClient` (Python)。
*   **Java**: 需 JDK 8+，依赖 `dashscope-sdk-java:3.0.0+`。
*   **Python**: 需 Python 3.9+，依赖 `dashscope:2.1.5+`。

详见 [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md)，该文档提供了创建模版、等待构建就绪及启动实例的完整代码示例。

### 3. 高代码应用部署
对于需要长期运行、模块化构建的复杂 Agent，可使用“高代码应用”功能。基于 AgentScope 框架，通过上传 `.whl` 包或选择预置模板，将 Python 项目部署为 Serverless Function 或 K8s 服务。此方式独立于 Harness Sandbox 的临时实例模式，更适合生产环境的 API 服务化部署。参考 [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md)。

## 最佳实践与注意事项

### 场景选型
*   **纯代码分析/数据处理**：推荐使用 **Code Interpreter Sandbox**。将模型生成的逻辑放入隔离沙箱执行，固定脚本入口，输出结构化 JSON 结果。参见 [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md)。
*   **网页自动化/采集**：推荐使用 **Browser Use Sandbox**。基于 `browser` 镜像，通过 CDP 连接 Puppeteer/Playwright/BrowserUse。注意沙箱公网 URL 应视为访问凭证，严禁公开分享。参见 [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md)。
*   **混合任务（浏览+计算）**：推荐使用 **AIO Sandbox**。基于 `all-in-one` 镜像，在同一环境中完成网页交互、文件下载及后续的数据清洗与分析。

### 安全与限制
1.  **文件挂载路径**：通过 API 创建模版时，`mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头，否则文件不会出现在实例中。
2.  **网络策略**：建议在高级配置中设置严格的白名单/黑名单，防止沙箱内代码访问非预期外部资源。
3.  **资源回收**：务必在业务结束后调用 `kill()` 或 `release()` 释放实例，避免产生不必要的计费资源占用。
4.  **SDK 兼容性**：再次强调，E2B SDK 版本过高会导致创建失败，请严格遵循文档推荐的版本号。

## 来源文档

- [Harness Sandbox](../../raw/application-user-guide/agent-development/sandbox.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox)
- [开始使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-start-using)
- [概述](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-introduction)
- [使用 SDK](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-dashscope-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-dashscope-sdk)
- [快速开始](../../raw/application-user-guide/agent-development/sandbox/sandbox-start-using/sandbox-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-quick-start)
- [操作指南](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-how-to)
- [模版管理](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-templates.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-templates)
- [托管 Agent（Harness）](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-managed-agent.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-managed-agent)
- [实例管理与使用](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-instance-management.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-instance-management)
- [Harness 原生 Web UI](../../raw/application-user-guide/agent-development/sandbox/sandbox-how-to/sandbox-web-ui.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-web-ui)
- [使用 Browser Use Sandbox](../../raw/_short/sandbox-best-practice-browser-use-d8eb15165c532e03.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-browser-use)
- [使用 Code Interpreter Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-code-interpreter)
- [使用 AIO Sandbox](../../raw/application-user-guide/agent-development/sandbox/sandbox-best-practice-code-interpreter/sandbox-best-practice-aio.md) · [官网](https://help.aliyun.com/zh/model-studio/sandbox-best-practice-aio)
- [高代码应用](../../raw/application-user-guide/agent-development/sandbox/rich-code-application.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application)
- [工具接入](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-application-mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-application-mcp)
- [API 开发指南](../../raw/application-user-guide/agent-development/sandbox/rich-code-application/rich-code-app-develop-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/rich-code-app-develop-guide)



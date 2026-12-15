# 沙箱环境与隔离执行

沙箱环境是百炼平台为 AI 智能体提供的云端隔离执行容器，用于安全地运行代码、操作浏览器及处理文件。它通过独立的计算资源、预装依赖和网络策略，确保 Agent 的工具调用在受控且可复用的环境中执行，避免对宿主系统或用户数据造成干扰。

## 应用场景与模式

在百炼平台中，“沙箱”概念主要体现为两种互补的实现模式，开发者需根据业务需求选择：

### 1. Managed Agents Environment（托管环境）
适用于 **Managed Agents API** 和 **OpenAI Compatible Agents API**。这是一种声明式的配置对象，侧重于定义 Agent 会话的运行时上下文。
*   **核心用途**：为特定 Agent 或 Session 绑定固定的依赖包、网络权限和初始文件。
*   **生命周期**：独立于单次会话存在，支持跨会话复用。更新环境配置仅影响新创建的会话，正在运行的会话使用快照机制保持隔离。
*   **典型场景**：数据分析 Agent（预装 Pandas/Numpy）、受限网络访问的代码生成器。

### 2. Harness Sandbox（实例化沙箱）
适用于需要直接控制底层计算资源的场景，兼容 **E2B SDK/API** 协议。这是一种命令式的基础设施管理，侧重于创建具体的虚拟机/容器实例。
*   **核心用途**：启动一个临时的、有状态的隔离容器，支持交互式命令执行、文件上传下载及长时任务。
*   **生命周期**：基于“模版（Template）”创建“实例（Sandbox）”。实例具有明确的状态流转（Running, Paused, Released），最长存活时间为 7 天。
*   **典型场景**：网页自动化测试（Browser Use）、复杂多步代码调试、高代码应用部署。

## 关键参数与配置

无论采用哪种模式，配置沙箱环境时需重点关注以下维度：

| 配置维度 | Managed Environment (API) | Harness Sandbox (Instance) | 说明 |
| :--- | :--- | :--- | :--- |
| **类型/镜像** | `type`: `cloud` / `openai_hosted` | `templateID`: 指向具体镜像 | 决定基础操作系统和预置工具链。 |
| **依赖管理** | `packages`: `{pip: [], npm: []}` | 由模版定义 | 预装软件包。注意安装可能需要预热时间。 |
| **网络策略** | `networking`: `unrestricted` / `restricted` | `allow_internet_access`, `network` | 控制出站访问。部分接口支持域名白名单 (`allowed_domains`)。 |
| **作用域** | `scope`: `organization` | N/A (实例级) | 决定环境在工作空间内的可见性和复用范围。 |
| **文件挂载** | `files`: 引用 File ID | `mntConfig`: 引用上传的文件 | 将外部资产注入沙箱内部路径（如 `/workspace/`）。 |
| **环境变量** | `env`: Key-Value 映射 | `envVars`: Key-Value 映射 | 注入运行时配置，需注意保留字段限制。 |

> **注意**：不同 API 版本对网络策略的支持程度不同。早期 Managed Environment 可能仅支持 `unrestricted`，而 [OpenAI 兼容接口](openai-compatible-interface.md)及新版 Harness API 已支持更细粒度的 `restricted` 白名单控制。请以实际调用的 API 文档为准。

## 开发者接入指南

### 1. 鉴权与 Endpoint
所有沙箱相关 API 均需使用阿里云百炼 API Key 进行 Bearer Token 鉴权。
*   **Endpoint 格式**：`https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox`
*   **地域限制**：当前主要支持 `cn-beijing`。
*   **SDK 兼容性**：若使用 E2B SDK，建议固定版本（Python `e2b==2.31.0`），以避免协议不兼容导致的 405 错误。

### 2. 标准工作流

#### 模式 A：使用 Managed Environment (推荐用于 Agent 编排)
1.  **创建环境**：调用 `POST /environments`，指定名称、依赖包和网络策略。
2.  **等待就绪**：轮询 `GET /environments/{id}`，直到状态变为 `ready`。
3.  **绑定会话**：在创建 Agent Session 时引用该 `environment_id`。
4.  **执行与清理**：会话结束后，可选择归档或删除环境以释放配额。

#### 模式 B：使用 Harness Sandbox (推荐用于精细控制)
1.  **准备模版**：通过控制台或 API 创建模版，指定镜像类型（如 `code-interpreter-v1`）和资源规格。
2.  **构建检查**：轮询模版构建状态，确保 `status` 为 `ready`。
3.  **启动实例**：调用 `POST /sandboxes`，传入 `templateID` 和超时时间。
4.  **交互执行**：获取返回的 `domain` 和 `token`，通过 SDK 连接实例执行命令或传输文件。
5.  **资源释放**：任务完成后显式调用 `kill()` 或等待自动超时释放。

### 3. 最佳实践

*   **预热感知**：创建或更新包含大量依赖的环境后，务必预留预热时间。在依赖安装完成前绑定会话可能导致工具调用失败。
*   **不可变字段**：环境的 `type` 一旦创建不可修改。若需变更基础架构，请创建新环境并迁移会话。
*   **快照机制**：理解“配置更新不影响运行中会话”的特性。若需强制刷新环境配置，必须重启会话。
*   **安全边界**：
    *   严禁在前端硬编码 API Key。
    *   对于敏感数据，优先使用 `restricted` 网络策略并配置域名白名单。
    *   定期审计已归档但未删除的环境，防止配置泄露。
*   **文件管理**：沙箱内文件通常位于 `/workspace/` 目录下。上传大文件（>50MB）或使用不支持的格式（如 `.csv`, `.sh`）可能会受到限制，请提前查阅具体接口的文件约束。

## 关联主题页

- [managed agents api environment api](../api/managed-agents-api-environment-api.md)
- [agent development sandbox](../guides/agent-development-sandbox.md)
- [sandbox api](../api/sandbox-api.md)
- [openai compatible agents api openai compatible agents api environment](../api/openai-compatible-agents-api-openai-compatible-agents-api-environment.md)



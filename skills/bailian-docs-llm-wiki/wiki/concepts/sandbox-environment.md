# 沙箱执行环境

沙箱执行环境是阿里云百炼平台为 AI 智能体（Agent）提供的云端隔离计算容器，支持代码解释器、浏览器自动化及多语言运行时。它通过标准化的模版与实例机制，确保 Agent 在执行工具调用或复杂任务时拥有安全、可控且可复用的运行上下文。

## 核心概念与架构

在百炼平台中，沙箱执行环境主要基于“模版（Template/Environment）”和“实例（Sandbox/Session）”两层抽象构建：

*   **模版/环境定义**：描述运行时的静态配置，包括基础镜像类型、预装依赖包、网络策略及文件挂载规则。
*   **实例/会话运行**：基于模版启动的动态计算单元，负责实际执行代码、处理文件或操作浏览器。实例具有明确的生命周期状态（如 `running`, `paused`, `ready`）。

### 适用场景
1.  **数据分析与代码执行**：使用轻量级代码解释器镜像，运行 Python/Node.js 脚本进行数据处理。
2.  **网页自动化**：集成浏览器运行时，支持 Puppeteer/Playwright 等框架进行 UI 测试、截图或动态抓取。
3.  **全托管 Agent 任务**：针对 DeepSeek Harness、OpenClaw 等特定运行时，提供一键部署的自主规划能力。
4.  **高代码应用部署**：结合 AgentScope 框架，将模块化 Agent 部署为 Serverless Function 或 K8s 服务。

## 关键参数与配置

开发者可通过 REST API 或兼容 E2B 协议的 SDK 管理沙箱环境。以下是不同接入方式下的核心配置项：

### 1. 鉴权与连接信息
所有请求需携带有效的 API Key。若使用 E2B SDK，需注意字段映射差异：
*   **Endpoint**: `https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio/sandbox` (当前仅支持 `cn-beijing`)。
*   **Authorization Header**: `Bearer <your-api-key>` (真实业务鉴权依据)。
*   **SDK `api_key` 字段**: 建议填写 `e2b_${ALIYUN_UID}` (仅用于满足 SDK 格式校验，不用于业务鉴权)。

### 2. 实例创建参数 (`POST /sandboxes`)
*   `templateID`: 必填，指定已构建完成的模版 ID。
*   `timeout`: 实例生命周期（秒），范围 `[300, 604800]`。
*   `network`: 网络策略配置，支持出口白名单 (`allowOut`)、黑名单 (`denyOut`) 及 Host 覆盖。
*   `lifecycle`: 定义超时行为（如自动暂停 `pause`）及恢复策略。
*   `envVars`: 实例级环境变量注入。

### 3. 环境与依赖配置 (Managed Agents / OpenAI Compatible)
对于托管 Agent 环境，重点在于依赖预装和网络控制：
*   **依赖包 (`packages`)**: 支持按包管理器分组预装，如 `apt` (系统库), `pip` (Python), `npm` (Node.js)。
    *   *注意*: 更新 `config.packages` 采用整体替换语义，未传入的包管理器配置将被移除。
*   **网络策略 (`networking`)**:
    *   Managed Agents API: 目前仅支持 `unrestricted`。
    *   OpenAI Compatible API: 支持 `enabled`, `disabled`, 或 `restricted` (需配合 `allowed_domains`)。
*   **作用域 (`scope`)**: 默认为 `organization`，允许工作空间内成员复用同一环境配置。

### 4. 文件挂载限制
*   **路径要求**: 通过 API 创建模版时，`mntConfig.mountPath` 必须以 `/home/user/workspace/uploads/` 开头。
*   **大小限制**: 单文件最大 50 MB，工作空间总容量上限 100 GB。
*   **状态要求**: 只有状态为 `available` 或 `processed` 的文件才能被写入环境或挂载到模版。

## 使用方式示例

### Python SDK (E2B 兼容模式)
```python
from e2b import Sandbox

# 初始化并创建实例
sbx = Sandbox.create(
    api_url="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/sandbox",
    api_key=f"e2b_{ALIYUN_UID}",
    headers={"Authorization": f"Bearer {BAILIAN_API_KEY}"},
    template="your-template-code",
    timeout=3600
)

# 执行命令
result = sbx.commands.run("python --version")
print(result.stdout)

# 务必释放资源以避免计费
sbx.kill()
```

### REST API (创建托管环境)
```bash
curl -X POST "$BASE_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "config": {
      "type": "cloud",
      "networking": {"type": "unrestricted"},
      "packages": {
        "pip": ["pandas", "numpy"],
        "apt": ["ffmpeg"]
      }
    },
    "scope": "organization"
  }'
```

## 限制与注意事项

1.  **安全风险**：沙箱公网 URL 等同于访问凭证。严禁在未设置应用层鉴权的情况下公开分享沙箱 URL，否则持有者可直接控制沙箱内的浏览器会话（含 Cookie 和登录态）。
2.  **SDK 版本兼容性**：使用 E2B SDK 时，请固定版本为 `e2b==2.31.0` 和 `e2b-code-interpreter==2.8.1`。更高版本可能在创建实例时返回 405 错误。
3.  **异步准备延迟**：创建 Environment 或上传文件后，资源并非立即可用。需轮询状态直至变为 `ready` 或 `processed` 后方可绑定会话或挂载。
4.  **资源回收**：不再使用的实例必须显式调用 `kill()` 或释放接口，否则可能产生额外费用。Harness 模版实例最长运行 7 天，到期自动释放。
5.  **不可变配置**：Environment 的 `config.type` 一旦创建不可修改；尝试修改将导致报错。

## 关联主题页

- [sandbox api](../api/sandbox-api.md)
- [agent development sandbox](../guides/agent-development-sandbox.md)
- [managed agents api environment api](../api/managed-agents-api-environment-api.md)
- [openai compatible agents api openai compatible agents api environment](../api/openai-compatible-agents-api-openai-compatible-agents-api-environment.md)



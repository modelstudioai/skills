# preparations

在调用阿里云百炼模型服务前，开发者需完成 API Key 的获取与配置、SDK 的安装以及 Base URL 的正确设置。本文档汇总了接入百炼平台的核心准备工作，涵盖鉴权机制、多语言 SDK 支持及地域化接入规范，旨在帮助开发者快速构建稳定、安全的模型调用环境。

## 1. 获取与配置 API Key

API Key 是调用百炼服务的核心凭证。每个地域拥有独立的 API Key 和接入域名，**严禁跨地域混用**。

### 创建与管理
*   **入口**：前往目标地域（如华北2-北京）的控制台 [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)。
*   **权限归属**：默认归属于主账号或指定的 RAM 用户。若需精细化控制，可绑定特定业务空间。
*   **安全提示**：新版 API Key 仅在创建成功时完整显示一次，请务必立即复制保存。关闭对话框后仅显示脱敏值，无法再次查看明文。

> **注意**：关于 API Key 的生命周期存在版本差异。2026年3月25日前由 RAM 用户创建的 API Key 与 RAM 用户绑定，删除 RAM 用户会导致 API Key 同步删除且不可恢复；而 2026年3月25日及之后创建的 API Key 不与 RAM 用户级联，删除 RAM 用户后 API Key 依然有效。请根据创建时间评估风险。详见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

### 环境变量配置
为避免硬编码密钥，建议将 API Key 配置为环境变量 `DASHSCOPE_API_KEY`。不同操作系统配置方式略有差异，Linux/macOS 推荐写入 `~/.bashrc` 或 `~/.zshrc`，Windows 可通过系统属性或 PowerShell 设置。

```bash
# Linux/macOS 临时配置示例
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'
```

## 2. 安装 SDK

百炼支持通过官方 DashScope SDK 或 OpenAI 兼容 SDK 进行调用。

### Python SDK
*   **要求**：Python >= 3.9。
*   **DashScope SDK**：推荐安装 2.0 及以上版本以使用最新特性。
    ```bash
    pip install -U "dashscope>=2.0.1"
    ```
*   **OpenAI SDK**：适用于希望保持代码兼容性的场景。
    ```bash
    pip install -U openai
    ```

> **注意**：DashScope Python SDK 1.x 已进入冻结维护阶段，不再新增功能。新项目请直接使用 2.0 版本。存量 1.x 项目如需迁移，请参考接口对照表，主要变化包括客户端构造方式从全局变量改为 `Client` 实例，以及响应结构的扁平化处理。详见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

### Java / Node.js / Go SDK
*   **Java**：支持 Maven/Gradle 引入 `dashscope-sdk-java` 或 `openai-java`。
*   **Node.js**：通过 npm/yarn 安装 `openai` 包。
*   **Go**：需 Go 1.22+，通过 `go get github.com/openai/openai-go/v3` 安装。

详细安装步骤及依赖配置请参见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。

## 3. Base URL 与地域接入

Base URL 必须与同一计费方案及地域的 API Key 配套使用，否则将导致 401 鉴权失败。

### 域名类型选择
| 域名类型 | 适用场景 | 特点 |
| :--- | :--- | :--- |
| **Dashscope 域名** | 通用开发/测试 | 原有中心化共享域名，支持跨业务空间 API Key 调用。 |
| **业务空间专属域名** | **生产环境推荐** | 格式 `{WorkspaceId}.{Region}.maas.aliyuncs.com`，提供更高吞吐、更低时延及流量隔离。仅限所属业务空间的 API Key 调用。 |
| **试用域名** | 临时测试 | 格式 `trial.{Region}.maas.aliyuncs.com`，限流值较小，适合快速验证。 |

### 常见协议路径
*   **OpenAI 兼容模式**：路径通常为 `/compatible-mode/v1`。
*   **Anthropic 兼容模式**：路径通常为 `/apps/anthropic`。
*   **DashScope 原生 API**：路径通常为 `/api/v1`。

各地域具体的 Base URL 列表及 Token Plan/Coding Plan 的特殊域名要求，请查阅 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

## 4. 错误处理与调试

调用失败时，应首先检查 HTTP 状态码及返回的错误信息。

*   **401 InvalidApiKey**：检查 API Key 是否有效，以及 Key、地域、Base URL 三者是否匹配。
*   **403 AccessDenied**：确认服务开通状态、账户余额（欠费会导致拒绝访问）及接口调用的同步/异步权限。
*   **429 Throttling**：触发限流或额度耗尽。需降低请求频率、并发数或申请配额提升。
*   **Request ID**：建议在日志中记录每次请求的 `Request ID`（UUID 格式），以便在联系技术支持或查询模型监控日志时快速定位问题。

更多错误码详解及排障流程，请参考 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

## 5. 高级工具：DashScope SDK Expert

对于 Python 开发者，DashScope SDK 内置了智能助手 CLI（SDK Expert），可用于自动生成代码、诊断报错及查询文档。

*   **安装**：`pip install -U "dashscope[acli]"`
*   **启动**：终端执行 `dashscope` 进入交互式会话。
*   **能力**：支持自然语言提问生成可运行代码、自动修复 Bug（如参数错误、URL 无效等）、解释代码逻辑。

> **注意**：SDK Expert 需要联网并消耗 Token 进行推理，且会读取本地代码文件用于诊断，请注意敏感数据保护。详见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)



# preparations

在开始调用阿里云百炼模型服务前，开发者需完成 API Key 的获取与配置、SDK 的安装以及 Base URL 的正确设置。本文档汇总了接入前的核心准备工作，涵盖鉴权机制、多语言 SDK 支持及地域化域名配置，确保您能安全、高效地集成模型能力。

## 1. 获取与配置 API Key

API Key 是调用百炼服务的身份凭证。每个地域拥有独立的 API Key 和接入域名，**严禁跨地域混用**。

### 创建与管理
*   **入口**：前往目标地域（如华北2-北京）的控制台 API Key 页面。
*   **权限归属**：默认归属主账号或 RAM 用户。若需精细化控制，可绑定特定业务空间。
*   **安全提示**：新版 API Key 仅在创建成功时完整显示一次，请务必立即复制保存。若丢失，只能重置或重新创建。
*   **时效性**：长期有效的 API Key 无过期时间；如需临时授权，可生成最长 1800 秒的[临时 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

> **注意**：2026年3月25日前由 RAM 用户创建的 API Key 与 RAM 用户绑定，删除 RAM 用户会导致 API Key 同步删除且不可恢复。此后创建的 API Key 不再级联删除。

### 环境变量配置
建议将 API Key 配置为环境变量 `DASHSCOPE_API_KEY`，避免硬编码在代码中。

*   **Linux/macOS**:
    ```bash
    export DASHSCOPE_API_KEY='<YOUR_API_KEY>'
    # 永久生效请追加至 ~/.bashrc 或 ~/.zshrc
    ```
*   **Windows (CMD)**:
    ```cmd
    setx DASHSCOPE_API_KEY "<YOUR_API_KEY>"
    ```

详细的环境变量配置步骤及 systemd 服务集成方案，请参考 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

## 2. 安装 SDK

百炼支持官方 DashScope SDK 和 OpenAI 兼容 SDK。新项目强烈建议使用 DashScope Python SDK 2.0+ 版本。

### Python
要求 Python >= 3.9。
```bash
# 安装/升级 DashScope SDK (推荐)
pip install -U "dashscope>=2.0.1"

# 或使用 OpenAI SDK
pip install -U openai
```

### Java / Node.js / Go
*   **Java**: 添加 Maven/Gradle 依赖 `com.alibaba:dashscope-sdk-java` 或 `com.openai:openai-java`。
*   **Node.js**: `npm install --save openai`。
*   **Go**: `go get github.com/openai/openai-go/v3` (需 Go 1.22+)。

更多安装细节及版本兼容性说明，请参见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。

> **注意**：DashScope Python SDK 1.x 已进入冻结维护期，仅修复缺陷不新增功能。存量项目迁移至 2.0 时需注意接口命名变化（如 `Generation.call` 变为 `client.chat.completions.create`）及错误处理机制的改变（2.0 默认抛出异常而非返回状态码）。具体迁移对照表见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

## 3. Base URL 配置

Base URL 必须与 API Key 所属的地域及计费方案匹配，否则会导致 401 鉴权失败。

### 按量付费模式
根据场景选择以下三类域名之一：

| 类型 | 适用场景 | 示例 (华北2-北京) |
| :--- | :--- | :--- |
| **Dashscope 域名** | 原有中心化共享域名，支持跨业务空间 Key | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| **业务空间专属域名** | **生产环境推荐**，高吞吐、低时延、流量隔离 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| **试用域名** | 临时测试，限流较小 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |

*注：[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)路径通常为 `/compatible-mode/v1`，DashScope 原生接口路径为 `/api/v1`。*

各地域完整的域名列表及 Anthropic 兼容接口地址，请查阅 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

### Token Plan / Coding Plan
此类订阅计划仅限 Claude Code、Codex 等 AI 工具交互式使用，**不能用于后端服务**。需使用对应的专属 API Key 和特定域名（如 `token-plan.cn-beijing.maas.aliyuncs.com`）。

## 4. 常见限制与排障

### 关键参数限制
*   **API Key 数量**：单账号单地域最多 50 个。
*   **自定义权限**：单个 Key 最多关联 30 个模型，IP 白名单最多 50 条。
*   **上下文长度**：输入 Token 数不得超过模型最大序列长度（`context_length_exceeded`），图片请求需注意尺寸和文件大小限制。

### 错误码速查
遇到调用失败时，可根据 HTTP 状态码快速定位问题：
*   **401 InvalidApiKey**: 检查 Key 有效性及地域/Base URL 是否匹配。
*   **403 AccessDenied**: 检查权限、服务开通状态或欠费情况。
*   **429 Throttling**: 触发限流，需降低并发或申请配额。
*   **400 InvalidParameter**: 检查请求格式、参数取值范围（如 `max_tokens` > 0）。

详细的错误码含义及解决方案，请参考 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

### 调试工具
对于复杂的 SDK 集成问题，可使用内置的 **DashScope SDK Expert** CLI 工具。它支持自然语言提问、代码诊断和自动修复建议，能显著降低排障成本。使用前需安装 `dashscope[acli]` 并配置好环境变量。

## 来源文档

- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)



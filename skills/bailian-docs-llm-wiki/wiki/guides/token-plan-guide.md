# token plan guide

Token Plan 是阿里云百炼推出的 AI 模型订阅服务，采用 Credits 统一计量体系，支持在兼容的编程与智能体工具中交互式使用。本指南涵盖套餐接入、额度计费规则、权限管理及常见故障排查，帮助开发者高效管理模型调用成本与服务稳定性。

## 支持的模型与功能

Token Plan 分为个人版和团队版，两者支持的模型系列略有差异：
*   **个人版**：支持千问、万相、DeepSeek、智谱 AI、HappyHorse 等模型。
*   **团队版**：除上述模型外，还额外支持月之暗面、MiniMax 等模型。

所有模型均通过统一的 API Key（`sk-sp-` 开头）进行调用。部分高级能力如图像生成、视频生成、语音合成等，需通过工具的扩展机制（Skill、Slash Command 或 Agent）接入，而非直接通过文本协议调用 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

> **注意**：Token Plan 仅限在编程工具和智能体工具中**交互式使用**。严禁用于自动化脚本、自定义应用程序后端或非交互式批量调用场景，违规可能导致订阅暂停或 API Key 封禁 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。

## 关键参数与计费规则

### Credits 消耗逻辑
Credits 不等于 Token，单次请求的消耗由输入 Token、缓存 Token 和输出 Token 共同决定，且不同模型单价不同。主要影响因素包括：
1.  **上下文长度**：历史消息越长，输入 Token 越多。
2.  **思考模式**：开启 `enable_thinking` 或设置较高的 `reasoning_effort` 会增加输出 Token 消耗。
3.  **工具调用**：内置工具、MCP 工具及子任务调用均计入 Credits；但通过 `sk-` 调用的 Harness 权益工具不占用 Credits。
4.  **缓存命中**：利用缓存可降低输入 Token 单价。

### 抵扣顺序与重置
1.  **优先抵扣**：当前订阅月的套餐额度（团队版为坐席月度额度）。
2.  **次级抵扣**：套餐用尽后，自动抵扣用量包（个人版）或共享用量包（团队版，优先抵扣最近到期的包）。
3.  **阻断机制**：可用额度全部用尽后，调用将被阻断（返回 `429 insufficient_quota`），**不会**自动转为按量计费。
4.  **重置规则**：额度按订阅月自动重置，未用完的额度**不结转**至下一周期 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

### 升级计算
升级套餐或坐席时，已用 Credits 不清零。新增额度按剩余时间折算：
$$ \text{新增额度} = \lceil \frac{\text{剩余秒数}}{2,592,000} \times (\text{新档月额度} - \text{旧档月额度}) \rceil $$
*注：分母固定为 30 天总秒数，实际补差金额以支付页面为准。*

## 使用方式

### 快速接入
推荐使用阿里云百炼 CLI (`bl`) 完成配置。以 Claude Code 为例：

```bash
# 安装 CLI
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash

# 配置 Agent
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

其他支持的工具（Codex, Qwen Code, OpenClaw, Hermes Agent 等）命令结构类似，仅需替换 `--agent` 参数 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

### API Key 规范
*   **Token Plan 专属 Key**：以 `sk-sp-` 开头，必须配合 Token Plan Base URL 使用。
*   **通用 Key**：以 `sk-` 开头，仅用于抵扣个人版附赠的 Harness 权益，**不能**用于抵扣模型调用额度。
*   **隔离性**：个人版与团队版的 API Key 不可混用，系统会根据 Key 前缀自动识别套餐类型。

## 限制与注意事项

### 并发与限流
*   **个人版**：并发能力受档位限制（Lite: 1-2, Essential: 2-3, Standard: 3-4, Pro: 6-8 个 Agent）。高峰期可能排队。
*   **团队版**：基于多租户隔离，高峰期间通常不排队，但仍存在动态调整的并发上限。
*   **限流阈值**：TPM/RPM 根据整体负载动态调整，不支持人工提升。遇到 `429 Requests rate limit exceeded` 时应降低请求频率或精简上下文。

### 数据隐私
*   **个人版**：模型输入及生成内容将用于服务改进与模型优化。
*   **团队版**：**不会**使用对话数据训练模型 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。

### 常见问题排查
| 现象 | 原因 | 解决方案 |
| :--- | :--- | :--- |
| `429 insufficient_quota` | 额度用尽 | 等待重置、升级套餐或购买用量包 |
| `401 InvalidApiKey` | Key 错误或过期 | 确认使用 `sk-sp-` 开头的 Key 且无空格 |
| `404 model_not_found` | 模型 ID 错误 | 检查模型名称大小写及是否在支持列表中 |
| 用量显示为 0 | 误用通用 Key | 确保使用 Token Plan 专属 API Key 和 Base URL |

若发现第三方工具（如 Claude Code）显示的 Token 用量低于控制台，通常是因为控制台统计包含了系统提示词、工具定义 Schema 及隐藏推理内容，而第三方工具仅显示可见的输入输出 Token [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)



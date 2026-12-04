# use chat client or development tool

Token Plan 支持接入主流 AI 编程和智能体工具，通过配置通用的 Base URL 和专属 API Key 即可使用。本文介绍支持的工具列表、通用配置方法以及不同计费模式之间的隔离规则，帮助开发者快速完成接入并避免常见的鉴权和计费问题。

## 支持的工具

根据 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)，目前支持以下工具：

| 类别 | 工具 |
| --- | --- |
| AI 编程工具 | Qoder、Claude Code、Codex、Qwen Code、OpenCode、Trae、DeepSeek Harness |
| 智能体 / 助手 | 千问（办公助手）、OpenClaw、Hermes Agent、WorkBuddy |
| 其他 | 更多工具（参见原文"更多工具"指引） |

各工具的详细接入步骤见原始文档中对应的子页面。

## 关键参数

### Base URL

当工具支持手动填写 Base URL 时，按协议选择：

| 协议 | Base URL |
| --- | --- |
| OpenAI 兼容 | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Anthropic 兼容 | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

例如 Claude Code 等基于 Anthropic 协议的工具应使用 Anthropic 兼容地址，其余大多数工具使用 OpenAI 兼容地址。

### API Key

- Token Plan 专属 API Key 以 `sk-sp-` 开头。
- API Key **仅在生成时完整显示一次**，请立即妥善保存；遗失后需重新生成。

## 使用方式

通用接入流程如下：

1. 在 Token Plan 控制台生成专属 API Key（`sk-sp-` 开头），并保存。
2. 打开目标工具的配置界面，找到模型服务 / API 设置项。
3. 按工具使用的协议填入上表中对应的 Base URL。
4. 填入 Token Plan API Key，保存配置。
5. 发起一次测试请求，确认调用走 Token Plan 通道且无鉴权错误。

若工具不在上述列表中，只要支持自定义 OpenAI 兼容或 Anthropic 兼容端点，通常也可按同样方式接入。具体工具的配置细节请参考 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md) 中的各工具子文档。

## 限制和注意事项

### 计费模式相互隔离

> **注意**：Token Plan、Coding Plan 和按量付费的 API Key 与 Base URL **相互隔离，必须配套使用**，不可混搭：
>
> | 计费模式 | API Key | Base URL |
> | --- | --- | --- |
> | Token Plan | `sk-sp-` 开头 | `https://token-plan.cn-beijing.maas.aliyuncs.com/...`（见上表） |
> | Coding Plan | Coding Plan API Key | `https://coding.dashscope.aliyuncs.com/v1` |
> | 按量付费 | 百炼 API Key（`sk-` 开头） | `https://dashscope.aliyuncs.com/compatible-mode/v1` |

### 常见错误

- **意外扣费**：购买了 Token Plan 但配置了百炼 API Key 或其他计费模式的 Base URL，调用会走按量计费通道产生扣费。
- **鉴权失败**：API Key 与 Base URL 不匹配时，返回 `401` / `403` 错误。排查时优先核对 Key 前缀（`sk-sp-` vs `sk-`）与 Base URL 域名是否属于同一计费模式。

### 其他提示

- API Key 只在生成时显示一次，建议在生成后立即写入工具的密钥管理或环境变量，避免明文散落在多处配置中。
- 切换计费模式时，需同时更换 API Key 和 Base URL 两项配置，只改其一必然导致上述错误。更多隔离规则说明见 [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)。

## 来源文档

- [接入AI工具](../../raw/token-plan-user-guide/use-chat-client-or-development-tool.md)



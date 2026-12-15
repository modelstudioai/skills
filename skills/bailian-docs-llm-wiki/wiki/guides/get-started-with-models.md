# get started with models

阿里云百炼平台提供涵盖文本、视觉、语音及全模态的丰富模型服务，支持通过 OpenAI 和 Anthropic 兼容接口快速接入。开发者可根据业务场景选择旗舰模型（如 qwen4-max）或高性价比模型，并需关注地域部署范围、限流策略及 API Key 配置以确保稳定调用。

## 支持的模型与功能

百炼平台集成了千问及第三方主流大模型，覆盖多种模态能力：

*   **文本生成**：包括 `qwen4-max`（复杂推理）、`qwen3.7-plus`（均衡性能）、`qwen3.8-flash`（低成本）以及 DeepSeek、Kimi、GLM 等第三方模型。
*   **多模态理解**：支持图像和视频内容的分析，如 `qwen4-max` 和 `qwen3.8-omni-flash` 具备视觉理解能力。
*   **视觉生成**：提供图像生成（`qwen-image-3.0-pro`）、视频生成（`happywan`）及 3D 模型生成（`Tripo`系列）。
*   **语音交互**：涵盖实时/非实时语音识别（ASR）、语音合成（TTS）、音频理解及端到端语音对话（Speech-to-Speech）。
*   **决策模型**：面向高频业务判断的结构化决策模型，支持分类、评分及置信度返回。

详细模型列表及能力对比请参见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)。

> **注意**：部分模型在不同地域的支持情况存在差异，例如批量推理仅在北京和新加坡地域支持，而模型调优目前主要限于北京和新加坡地域。具体功能可用性请参考 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)。

## 关键参数与默认配置

以旗舰模型 `qwen4-max` 为例，其核心参数配置如下：

| 参数 | 说明 | 默认值 (思考模式) | 默认值 (非思考模式) |
| :--- | :--- | :--- | :--- |
| `temperature` | 控制随机性 | 1.0 | 0.7 |
| `top_p` | 核采样概率 | 0.95 | 0.8 |
| `enable_thinking` | 是否开启深度思考 | true | false |
| `reasoning_effort` | 思考强度 (`low`, `high`, `xhigh`) | high | - |
| `thinking_budget` | 思维链最大 Token 数 | 131,072 | - |
| `max_tokens` | 最大输出长度 | 262,144 | 131,072 |

*   **上下文长度**：`qwen4-max` 支持高达 1,000,000 Tokens 的上下文窗口。
*   **输入限制**：最大输入长度为 991,808 Tokens（非思考模式）或 983,616 Tokens（思考模式）。

更多参数细节及不同模型的规格，请查阅 [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md)。

## 使用方式

百炼提供三种主要的 API 兼容接口，开发者可直接使用现有 SDK 进行迁移或开发：

1.  **OpenAI Compatible Mode**：
    *   Base URL: `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`
    *   支持 `/chat/completions` 和 `/responses` 端点。
2.  **Anthropic Compatible Mode**：
    *   Base URL: `https://{WorkspaceId}.{region}.maas.aliyuncs.com/apps/anthropic`
    *   支持 `/v1/messages` 端点。
3.  **DashScope Native API**：
    *   针对特定高级功能（如异步任务、文件上传）的原生接口。

**快速开始示例 (Python/OpenAI SDK):**

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

response = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你好"}]
)
print(response.choices[0].message.content)
```

获取 API Key 及完整的代码示例，请参考 [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md)。

## 限制与注意事项

### 1. 地域与域名选择
*   **推荐域名**：生产环境强烈建议使用**业务空间专属域名** (`{WorkspaceId}.{region}.maas.aliyuncs.com`)，以获得更高的并发承载能力和网络隔离性。
*   **存量域名**：`dashscope.aliyuncs.com` 自 2026年9月30日起不再支持新特性，建议尽快迁移。
*   **试用域名**：仅限功能验证，不支持 SLA 保障，且 RPM 固定为 1000。

### 2. 限流策略
百炼采用动态与静态相结合的限流机制，按主账号维度合并计算所有子账号、业务空间和 API Key 的用量：

*   **同步动态限流**：适用于主流文本模型（如 `qwen4-max`）。TPM 限额随月消费档位调整（等级1 ≤¥10万: 500万 TPM; 等级3 >¥100万: 2000万 TPM）。达到限额后请求不会立即拒绝，而是进入软限流状态。
*   **异步动态限流**：适用于视频生成模型（如 `happywan`）。基于并发额度限制，超出额度的任务将进入排队等待（PENDING 状态）。
*   **静态限流**：其余模型采用固定的 RPM/TPM 限制，超出时直接返回 429 错误。

详细限流规则及分档标准见 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)。

### 3. 常见错误处理
*   **401 InvalidApiKey**：检查 API Key 有效性及是否与所选地域/Base URL 匹配。
*   **429 Throttling**：触发限流。对于动态限流模型，可稍后重试；对于静态限流，需降低请求频率。
*   **400 InvalidParameter**：常见于 `enable_thinking` 在非流式模式下被设为 true，或 `max_tokens` 超过模型上限。

遇到报错时，建议记录 Response Header 中的 `Request ID`，以便通过控制台日志或技术支持进行排查。更多信息参见 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md)。

## 来源文档

- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)



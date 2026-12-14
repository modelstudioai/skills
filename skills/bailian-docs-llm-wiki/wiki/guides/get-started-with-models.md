# get started with models

阿里云百炼平台提供千问及第三方模型服务，覆盖文本、图像、音频、视频及 3D 等多种模态。开发者可通过 OpenAI/Anthropic 兼容接口或 DashScope 原生协议快速调用模型，并需根据业务需求选择合适地域与服务部署范围以平衡延迟与合规性。

## 支持的模型与功能

百炼平台集成了丰富的模型生态，主要分类如下：

*   **文本生成**：包括旗舰模型 `qwen4-max`（支持复杂推理与编程）、均衡型 `qwen3.7-plus`、低成本 `qwen3.8-flash`，以及 DeepSeek、Kimi、GLM 等第三方模型。
*   **视觉理解与生成**：支持图片/视频分析（如 `qwen4-max`、`qwen3.8-omni-flash`）及图像/视频生成（如 `qwen-image-3.0-pro`、`happywan`）。
*   **语音处理**：涵盖实时与非实时语音识别（ASR）、语音合成（TTS）、音频理解及端到端语音对话（Speech-to-Speech）。
*   **其他模态**：提供 3D 模型生成（Tripo 系列）及世界模型（HappyOyster 系列，支持探索、导演与角色演绎）。

详细模型列表及能力对比请参见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)。

> **注意**：部分模型（如 `qwen4-max-preview`）已下线，原请求将自动路由至正式版并按标准价格计费。此外，不同地域支持的模型列表可能存在差异，请以控制台实际展示为准。

## 关键参数配置

在调用模型时，合理设置参数对控制成本、提升响应质量至关重要。以 `qwen4-max` 为例，其核心参数默认值及限制如下：

| 参数 | 说明 | 默认值/限制 |
| :--- | :--- | :--- |
| `model` | 模型 ID | 必填，如 `qwen4-max` |
| `temperature` | 采样温度 | 思考模式 1.0 / 非思考模式 0.7；范围 [0.0, 2.0) |
| `top_p` | 核采样概率 | 思考模式 0.95 / 非思考模式 0.8；范围 (0.0, 1.0] |
| `max_tokens` | 最大输出 Token 数 | 需小于模型最大输出长度（如 qwen4-max 为 131,072 或 262,144） |
| `enable_thinking` | 是否开启深度思考 | 默认 true；若设为 false 则不支持流式增量输出特定场景 |
| `reasoning_effort` | 思考强度 | 可选 `low`, `high`, `xhigh`；默认 `high` |

更多参数细节及不同模型的上下文长度限制，请参考 [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md)。

## 使用方式

百炼支持多种 API 协议，开发者可根据现有代码库选择最便捷的接入方式。所有调用均需通过环境变量 `DASHSCOPE_API_KEY` 进行鉴权。

### 1. OpenAI 兼容接口
适用于已使用 OpenAI SDK 的项目，只需修改 `base_url` 和 `api_key`。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
response = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你是谁？"}]
)
print(response.choices[0].message.content)
```

### 2. Anthropic 兼容接口
适用于迁移自 Claude 的应用，支持 Messages API 格式。

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic/v1/messages" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "max_tokens": 1024,
    "messages": [{"role": "user", "content": "你是谁？"}]
  }'
```

### 3. DashScope 原生接口
支持更丰富的功能特性（如异步任务、特定多模态输入），需遵循 DashScope 的请求体结构。

关于各接口的完整代码示例及 SDK 安装指南，请查阅 [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md)。

## 限制与注意事项

### 限流策略
百炼采用分级限流机制，具体规则取决于模型类型：
*   **同步动态限流**：主流文本/视觉模型（如 `qwen4-max`）的 TPM（每分钟 Token 数）限额随账号月消费档位动态调整。达到限额后请求不会立即被拒，但在资源紧张时可能返回 429 错误。
*   **异步动态限流**：视频生成等异步模型按并发额度限制，超出额度的任务进入排队状态。
*   **静态限流**：其余模型有固定的 RPM/TPM 上限，超出即拒绝，通常一分钟内恢复。

限流按主账号维度计算，RAM 子账号、业务空间和 API Key 的调用量合并统计。详细档位表见 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)。

### 地域与域名选择
*   **推荐域名**：生产环境建议使用**业务空间专属域名** (`{WorkspaceId}.{region}.maas.aliyuncs.com`)，具备更高并发承载能力和网络隔离性。
*   **存量域名**：DashScope 域名 (`dashscope.aliyuncs.com`) 自 2026 年 9 月 30 日起不再支持新特性，建议尽快迁移。
*   **数据合规**：地域决定数据存储位置，服务部署范围决定推理执行位置。无特殊合规需求可选择全球部署以获得更大资源池。

各地域接入信息及功能支持矩阵请参见 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)。

### 常见错误排查
调用失败时，请优先检查 HTTP 状态码：
*   **401 InvalidApiKey**：API Key 无效或与地域/Base URL 不匹配。
*   **429 Throttling**：触发限流或额度耗尽，需降低频率或申请提额。
*   **400 InvalidParameter**：参数格式错误，如 `enable_thinking` 在非流式模式下未设为 false，或 `max_tokens` 超出模型上限。

完整的错误码对照表及解决方案请查阅 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md)。

## 来源文档

- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)



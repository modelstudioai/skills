# get started with models

百炼平台提供文本、视觉、语音、全模态及向量模型的统一 API 服务，兼容 OpenAI 和 Anthropic 协议，开发者可通过标准 SDK 快速接入。本文汇总模型选型、接入配置、关键参数与限流规则，帮助你完成首次调用并投入生产。

## 支持的模型与能力

百炼覆盖以下模态（详见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)）：

| 类别 | 代表模型 | 典型场景 |
|------|----------|----------|
| 文本生成 | qwen4-max、qwen3.7-plus、qwen3.8-flash、deepseek-v4-pro-0813、kimi-k3.1-pro、glm-5.4 | 对话、推理、编程、Agent |
| 视觉理解 | qwen4-max、qwen3.7-plus、qwen3.8-omni-flash | 图片/视频分析 |
| 图像与视频生成 | qwen-image-3.0-pro、wan2.7-image-pro、happywan | 文生图、文生视频 |
| 语音识别 | qwen-audio-3.1-asr-flash 系列 | 实时/离线转写 |
| 语音合成 | qwen-audio-3.1-tts-plus/flash | TTS |
| 语音转语音 | qwen-audio-3.1-live、qwen3.8-omni-flash-realtime | 端到端语音对话 |
| 决策模型 | decision-model | 分类、评分、是非判断 |

旗舰模型 **qwen4-max** 支持文本+图像+视频输入、深度思考、联网搜索、工具调用、结构化输出，上下文窗口达 100 万 Token（详见 [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md)）。

> **注意**：qwen4-max-preview 已下线，原模型 ID 请求自动路由至 qwen4-max 并按正式价格计费，预览期折扣不再适用。

## 接入方式

### 获取 API Key

前往对应地域的控制台创建 API Key。各地域 Key 独立，不能跨地域混用。

### 选择接入域名

推荐使用**业务空间专属域名**（详见 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)）：

| 域名类型 | 格式 | 超时 | SLA |
|----------|------|------|-----|
| 业务空间专属（推荐） | `{WorkspaceId}.{region}.maas.aliyuncs.com` | 3600s | 99.9% |
| DashScope（存量兼容） | `dashscope.aliyuncs.com` | 600s | 99.9% |
| 试用 | `trial.{region}.maas.aliyuncs.com` | 600s | 无 |

> **注意**：DashScope 域名自 2026 年 9 月 30 日起不再支持新特性，建议尽快迁移至业务空间专属域名。迁移只需替换 Base URL 中的域名部分，无需修改业务逻辑。

### 支持的协议与接口

- **OpenAI Chat Completions** — `/compatible-mode/v1/chat/completions`
- **OpenAI Responses** — `/compatible-mode/v1/responses`
- **Anthropic Messages** — `/apps/anthropic/v1/messages`
- **DashScope 原生** — `/api/v1/services/aigc/text-generation/generation`

### 快速调用示例（Python，Chat Completions）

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

将 `{WorkspaceId}` 替换为实际业务空间 ID，环境变量 `DASHSCOPE_API_KEY` 设置为你的 API Key。

## 关键参数（以 qwen4-max 为例）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `enable_thinking` | true | 开启深度思考；非流式调用时必须设为 false |
| `reasoning_effort` | high | 思考强度：low / high / xhigh |
| `thinking_budget` | 131072 | 最大思维链 Token 数 |
| `temperature` | 思考 1.0 / 非思考 0.7 | 采样温度，范围 [0, 2) |
| `top_p` | 思考 0.95 / 非思考 0.8 | 核采样，范围 (0, 1] |
| `max_tokens` | 思考 262144 / 非思考 131072 | 最大输出 Token |

上下文限制：最大输入 991,808 Token（思考模式 983,616），总上下文 1,000,000 Token。

## 限流规则

限流按**主账号维度**合并计算（含所有 RAM 子账号、业务空间和 API Key），不同模型额度独立（详见 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)）。

| 限流形态 | 适用模型 | 机制 |
|----------|----------|------|
| 同步动态限流（软限流） | qwen4-max、qwen3.8-flash、deepseek-v4-pro 等主流模型 | TPM 随月消费档位按月调整；资源充裕时可超出限流值 |
| 异步动态限流 | happywan、happywan-prime | 并发额度按月消费分档 + Prime 版每日浮动；超额任务排队 |
| 静态限流 | 其余模型 | 固定 RPM/TPM，超出即拒绝，通常一分钟内恢复 |

**同步动态限流档位示例（华北2-北京，qwen4-max）**：

- 月消费 ≤¥10万：500万 TPM
- ¥10万~¥100万：1000万 TPM
- \>¥100万：2000万 TPM

档位每月 15 日生效，可在控制台「模型限额」页查看当前值。如需提额可联系商务经理。

## 地域与服务部署范围

当前支持 6 个地域：华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港。

- **地域**决定接入点和数据存储位置
- **服务部署范围**决定推理执行位置（如全球、欧盟、美国等）
- 批量推理、模型调优、应用开发仅部分地域支持

## 常见错误与排障

| HTTP 状态码 | 常见原因 | 处理 |
|-------------|----------|------|
| 401 | API Key 无效或与地域不匹配 | 检查 Key、地域、Base URL 三者一致 |
| 429 | 触发限流或免费额度耗尽 | 降低频率/并发，指数退避重试 |
| 400 | 参数越界或格式错误 | 对照错误消息修正参数 |
| 404 | 模型名错误或该地域不可用 | 确认模型 ID 和地域可用性 |

调用失败时记录响应中的 **Request ID**（UUID 格式），便于排查或提交工单。详细错误码参见 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md)。

## 来源文档

- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)



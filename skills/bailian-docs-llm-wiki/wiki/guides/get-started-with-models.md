# get started with models

百炼平台提供文本、视觉、语音、全模态及向量模型的 API 服务，支持 OpenAI、Anthropic 兼容接口和 DashScope 原生协议调用。开发者通过获取 API Key、选择模型和接入域名，即可快速集成模型推理能力。本文汇总模型选型、接入方式、关键参数、限流规则与常见错误处理，帮助开发者完成首次调用并理解生产环境注意事项。

## 支持的模型与功能

百炼覆盖以下模态和能力（详见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)）：

| 类别 | 代表模型 | 能力说明 |
|------|----------|----------|
| **文本生成** | qwen4-max、qwen3.7-plus、qwen3.8-flash、deepseek-v4-pro-0813、kimi-k3.1-pro、glm-5.4 等 | 复杂推理、编程、对话 |
| **视觉理解** | qwen4-max、qwen3.7-plus、qwen3.8-omni-flash | 图片和视频内容分析 |
| **图像/视频生成** | qwen-image-3.0-pro、wan2.7-image-pro、happywan/happywan-prime | 文生图、图生图、视频生成 |
| **语音识别** | qwen-audio-3.1-asr-flash 系列 | 实时与非实时语音转文字 |
| **语音合成** | qwen-audio-3.1-tts-plus/flash | 有声阅读、播报 |
| **语音转语音** | qwen-audio-3.1-live、qwen3.8-omni-flash-realtime | 端到端语音对话 |
| **决策模型** | decision-model | 结构化分类、评分，返回概率分布 |
| **3D 生成** | Tripo/Tripo-H3.1 | 文生 3D / 图生 3D |

### 旗舰模型 qwen4-max

[qwen4-max](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) 是当前推荐的旗舰多模态模型，核心规格：

- **输入模态**：文本、图像、视频；**输出模态**：文本
- **上下文长度**：1,000,000 Token
- **最大输出**：非思考模式 131,072 Token；思考模式 262,144 Token
- **支持能力**：深度思考、Function Calling、联网搜索、结构化输出（JSON Schema）、显式/隐式缓存、批量推理（仅北京）
- **不支持**：模型调优、模型部署

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 的请求自动路由至 `qwen4-max`，按标准价格计费，预览期折扣不再适用。

## 接入方式

### 1. 获取 API Key

在百炼控制台对应地域的 [API Key 管理页](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key) 创建密钥，设置环境变量 `DASHSCOPE_API_KEY`。

### 2. 选择地域与接入域名

根据 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)，百炼支持华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港六个地域。**各地域的 API Key、模型列表和接入域名不能跨地域混用。**

推荐使用**业务空间专属域名**：

| 对比项 | 业务空间专属域名（推荐） | DashScope 域名 | 试用域名 |
|--------|--------------------------|----------------|----------|
| 格式 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | `dashscope.aliyuncs.com` | `trial.{region}.maas.aliyuncs.com` |
| 请求超时 | 3600 秒 | 600 秒 | 600 秒 |
| SLA | 99.9% | 99.9% | 无 |
| 协议 | HTTP/SSE/WebSocket/WebRTC/AOQ | HTTP/SSE/WebSocket | HTTP/SSE |

> **注意**：DashScope 域名自 2026 年 9 月 30 日起不再支持新特性，建议尽快迁移至业务空间专属域名。迁移只需替换 Base URL 中的域名部分，无需修改业务逻辑。

### 3. 发起调用

百炼兼容三种主流协议，以 Python 为例：

**OpenAI Chat Completions：**
```python
from openai import OpenAI
import os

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

**OpenAI Responses：**
```python
response = client.responses.create(model="qwen4-max", input="你好")
print(response.output_text)
```

**Anthropic Messages：**
```python
from anthropic import Anthropic

client = Anthropic(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic",
)
response = client.messages.create(
    model="qwen4-max", max_tokens=1024,
    messages=[{"role": "user", "content": "你好"}]
)
```

同时提供 curl、JavaScript/TypeScript、Java、Go、C#、Ruby 等语言示例，详见 [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md)。

## 关键参数

以 qwen4-max 为例，常用参数及默认值：

| 参数 | 默认值 | 取值范围 | 说明 |
|------|--------|----------|------|
| `temperature` | 思考模式 1.0 / 非思考 0.7 | [0.0, 2.0) | 采样温度 |
| `top_p` | 思考模式 0.95 / 非思考 0.8 | (0.0, 1.0] | 核采样 |
| `enable_thinking` | true | true/false | 是否启用深度思考 |
| `reasoning_effort` | high | low/high/xhigh | 思考强度 |
| `thinking_budget` | 131072 | 正整数，≤262144 | 思维链最大 Token 数 |
| `max_tokens` / `max_completion_tokens` | 思考 262144 / 非思考 131072 | [1, 模型上限] | 最大输出 Token |
| `presence_penalty` | 思考 0.0 / 非思考 1.5 | [-2.0, 2.0] | 话题多样性惩罚 |

> **注意**：思考模式下必须使用流式输出（`stream=true`），且 `incremental_output` 须设为 `true`，否则返回 400 错误。非流式调用需将 `enable_thinking` 设为 `false`。

## 限流规则

根据 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)，百炼采用三种限流形态：

| 限流形态 | 适用模型 | 机制 |
|----------|----------|------|
| **同步动态限流（软限流）** | qwen4-max、qwen3.8-flash、deepseek-v4-pro 等主流生成模型 | TPM 随月消费档位按月调整；资源充裕时可超出限流值 |
| **异步动态限流** | happywan、happywan-prime（视频生成） | 并发额度按月消费分档；超额任务排队而非拒绝 |
| **静态限流** | 其余模型 | 固定 RPM/TPM，超限返回 429，通常一分钟内恢复 |

**核心规则：**
- 限流按**主账号**维度合并计算（含所有 RAM 子账号、业务空间和 API Key）
- 不同模型限流额度相互独立
- 同步动态限流分三档：月消费 ≤¥10万 / ¥10万~¥100万 / >¥100万，每月 15 日生效
- 以 qwen4-max 北京地域为例：等级1 TPM 500万，等级2 TPM 1000万，等级3 TPM 2000万

> **注意**：同步动态限流为软限流，实际可用 TPM 可能高于标称值。当平台资源不足时返回 `Throttling.ResourceExhausted`（未超限被拒）或 `Throttling.ServiceOverloaded`（超限低优先级被拒），两者均不计费，稍后重试即可。

## 错误处理

常见错误码速查（完整列表见 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md)）：

| HTTP 状态码 | 典型错误码 | 处理方式 |
|-------------|-----------|----------|
| 401 | InvalidApiKey | 检查 API Key 有效性及地域匹配 |
| 403 | AccessDenied / Arrearage | 检查权限、服务开通状态或账户余额 |
| 404 | ModelNotFound | 确认模型名正确且在该地域可用 |
| 429 | Throttling.* | 降低频率/并发，指数退避重试 |
| 400 | InvalidParameter | 检查参数范围和请求格式 |
| 5xx | InternalError | 稍后重试 |

**重试建议**：逐步延长间隔（指数退避），设置最大重试次数和总耗时上限。异步任务超时后先查询执行状态再决定是否重新提交，避免重复创建资源。

## 地域功能差异

并非所有功能在所有地域可用：

- **批量推理**：仅华北2（北京）和新加坡支持
- **模型调优**：仅华北2（北京）和新加坡（SFT）支持
- **应用开发**：仅华北2（北京）支持
- **模型监控（高级）/ 告警**：仅北京、新加坡、美国支持

> **注意**：新加坡全球部署模式不支持批量推理、传输安全和模型调优。qwen4-max 在新加坡国际部署范围下不支持批量推理，但北京地域支持。选择地域时需结合功能需求综合考量。

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)



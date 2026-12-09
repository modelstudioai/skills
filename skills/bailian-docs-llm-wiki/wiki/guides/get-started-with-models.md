# get started with models

百炼提供千问系列及第三方模型的统一 API 服务，覆盖文本生成、视觉理解、图像/视频生成、语音识别与合成等模态。开发者通过 OpenAI 兼容、Anthropic 兼容或 DashScope 原生协议即可调用，无需自建推理基础设施。本文汇总模型选型、接入配置、关键参数与限流规则，帮助你完成第一次调用并投入生产。

## 支持的模型与能力

根据 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)，平台按模态和任务类型组织模型：

| 类别 | 代表模型 | 典型场景 |
|------|----------|----------|
| 文本生成 | qwen4-max、qwen3.7-plus、qwen3.8-flash、deepseek-v4-pro-0813、kimi-k3.1-pro、glm-5.4 | 对话、编程、推理、Agent |
| 视觉理解 | qwen4-max、qwen3.7-plus、qwen3.8-omni-flash | 图片/视频分析、OCR |
| 决策模型 | decision-model | 分类、是非判断、评分（返回概率分布） |
| 图像生成 | qwen-image-3.0-pro、wan2.7-image-pro | 文生图、图片编辑 |
| 视频生成 | happywan、happywan-prime | 文/图生视频 |
| 3D 生成 | Tripo-H3.1、Tripo-P1.0 | 三维资产构建 |
| 语音识别 | qwen-audio-3.1-asr-flash 系列 | 实时/非实时 ASR |
| 语音合成 | qwen-audio-3.1-tts-plus/flash | TTS、有声阅读 |
| 语音转语音 | qwen-audio-3.1-live、qwen3.8-omni-flash-realtime | 端到端语音对话 |
| 世界模型 | happyoyster-1.0-adventure/directing/acting | 实时交互世界探索 |

**旗舰模型 qwen4-max** 是当前推荐的多模态旗舰，支持文本+图像+视频输入、深度思考、联网搜索、Function Calling、结构化输出（JSON Schema）、显式/隐式缓存，上下文窗口达 **1,000,000 Token**。详见 [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md)。

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 的请求自动路由至 `qwen4-max`，预览期限时折扣不再适用。

## 接入方式

### 获取 API Key

在百炼控制台对应地域的 **API Key 管理** 页面创建密钥，设置为环境变量 `DASHSCOPE_API_KEY`。各地域 API Key 独立，不能跨地域混用。

### 选择接入域名

根据 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)，平台提供三种域名：

| 域名类型 | 格式 | 超时 | SLA | 适用场景 |
|----------|------|------|-----|----------|
| **业务空间专属（推荐）** | `{WorkspaceId}.{region}.maas.aliyuncs.com` | 3600s | 99.9% | 生产环境 |
| DashScope（存量） | `dashscope.aliyuncs.com` | 600s | 99.9% | 兼容旧代码 |
| 试用 | `trial.{region}.maas.aliyuncs.com` | 600s | 无 | 快速验证 |

> **注意**：DashScope 域名自 2026 年 9 月 30 日起不再支持新特性，建议尽快迁移至业务空间专属域名。迁移只需替换 Base URL 中的域名部分，无需修改业务逻辑。

### 支持的协议

- **OpenAI Chat Completions** — `/compatible-mode/v1/chat/completions`
- **OpenAI Responses** — `/compatible-mode/v1/responses`
- **Anthropic Messages** — `/apps/anthropic/v1/messages`
- **DashScope 原生** — `/api/v1/services/aigc/...`

### 最小调用示例（Python，Chat Completions）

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

将 `{WorkspaceId}` 替换为实际业务空间 ID（如 `llm-xxx`），可在控制台 API Key 创建弹窗或业务空间管理页获取。

## 关键参数

以 qwen4-max 为例，核心可调参数如下：

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `model` | 模型 ID | 必填，如 `qwen4-max` |
| `enable_thinking` | 是否开启深度思考 | `true` |
| `reasoning_effort` | 思考强度：`low` / `high` / `xhigh` | `high` |
| `thinking_budget` | 最大思维链 Token 数 | 131072 |
| `max_tokens` / `max_completion_tokens` | 最大输出 Token | 思考模式 262144；非思考 131072 |
| `temperature` | 采样温度 [0, 2) | 思考 1.0；非思考 0.7 |
| `top_p` | 核采样 (0, 1] | 思考 0.95；非思考 0.8 |
| `stream` | 是否流式输出 | `false`（思考模式必须为 `true`） |
| `incremental_output` | 增量流式（DashScope 协议） | 思考模式下必须为 `true` |

**上下文限制**：最大输入 991,808 Token（思考模式 983,616），最大输出 131,072 Token（思考模式 262,144），总上下文 1,000,000 Token。

> **注意**：开启思考模式（`enable_thinking=true`）时，必须使用流式输出且设置 `incremental_output=true`（DashScope 协议），否则返回 400 错误。非流式调用需将 `enable_thinking` 设为 `false`。

## 地域与部署范围

当前支持 6 个地域：华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港。

- **地域**决定接入点和数据存储位置。
- **服务部署范围**决定推理执行位置（如"全球"资源池更大，"国际/欧盟/美国"满足数据合规）。
- 批量推理、模型调优、应用开发等高级功能仅部分地域支持（北京最完整）。

## 限流规则

根据 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)，限流按**主账号维度**合并计算（含所有 RAM 子账号、业务空间和 API Key）。

### 三种限流形态

| 形态 | 适用模型 | 机制 |
|------|----------|------|
| 同步动态限流（软限流） | qwen4-max、qwen3.8-flash、deepseek-v4-pro 等主流模型 | TPM 按月消费档位调整，资源充裕时可超出标称值 |
| 异步动态限流 | happywan、happywan-prime | 并发额度按月消费分档，超额任务排队（PENDING） |
| 静态限流 | 其余模型 | 固定 RPM/TPM，超出即拒绝，通常 1 分钟内恢复 |

### 同步动态限流档位（华北2 北京，qwen4-max 示例）

| 月消费 ≤¥10万 | ¥10万~¥100万 | >¥100万 |
|---------------|-------------|---------|
| 500万 TPM | 1000万 TPM | 2000万 TPM |

档位每月 15 日生效，按上一自然月消费测算。可在控制台 **模型限额** 页面查看当前额度。如需提额，联系商务经理。

### 触发限流时的处理

- 收到 HTTP 429 时，降低请求频率或并发，采用指数退避重试。
- 区分错误码：`Throttling.ResourceExhausted`（平台资源不足，未超限流值）vs `Throttling.ServiceOverloaded`（超出限流值）。
- 被拒请求未交付、不计费，稍后重试即可。

## 常见错误与排障

| HTTP 状态码 | 常见原因 | 处理 |
|-------------|----------|------|
| 401 | API Key 无效或与地域/Base URL 不匹配 | 检查 Key 和域名对应关系 |
| 403 | 权限不足、服务未开通或欠费 | 检查 RAM 权限和账户余额 |
| 404 | 模型名错误或该地域不可用 | 核对模型 ID 和地域可用列表 |
| 400 | 参数越界、思考模式未用流式、消息格式错误 | 对照错误消息修正参数 |
| 429 | 触发限流或免费额度耗尽 | 降频/退避重试或充值 |
| 5xx | 服务端临时故障 | 等待后重试 |

调用失败时记录响应中的 **Request ID**（UUID 格式），便于提交工单排查。也可在控制台 **模型监控 → 日志** 页签查询历史调用记录。

## 注意事项

1. **思考模式约束**：`enable_thinking=true` 时强制流式 + 增量输出，`thinking_budget` 不得超过模型最大思维链长度。
2. **域名迁移**：生产环境务必使用业务空间专属域名，获得 3600s 超时和更高并发保障。
3. **地域隔离**：API Key、模型列表、限流额度均按地域独立，不可跨地域混用。
4. **免费额度**：新用户开通后 90 天内有效（qwen4-max 为 100 万 Token），过期或用尽后按量计费。
5. **Batch API**：qwen3.8-max 等模型通过 Batch API 调用时不受限流限制，且享受半价优惠，适合离线大批量任务。

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)



# get started with models

百炼模型服务提供文本、视觉、语音、全模态及向量模型的 API，支持 OpenAI、Anthropic 与 DashScope 三种协议接入。本页汇总开发者首次调用所需的信息：可选模型与能力、关键参数取值范围、调用方式与 Base URL、以及地域/限流/错误处理等约束。完整入口索引见 [开始使用](../../raw/model-user-guide/get-started-with-models.md)。

## 1. 支持的模型与能力

按模态与任务类型选择模型（详见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)）：

| 类别 | 典型模型 | 说明 |
| --- | --- | --- |
| 文本生成 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`kimi-k3.1-pro`、`glm-5.4`、`MiniMax/MiniMax-M4` | 复杂推理/编程选 max，均衡选 plus，低成本低延迟选 flash |
| 视觉理解 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-omni-flash` | 图片/视频输入，文本输出 |
| 结构化决策 | `decision-model` | 一次前向完成分类、是非判断与评分，返回概率分布与置信度 |
| 图像/视频生成 | `qwen-image-3.0-pro`、`wan2.7-image-pro`、`happywan`、`happywan-prime` | 异步任务，按并发限流 |
| 3D / 世界模型 | `Tripo/Tripo-H3.1`、`happyoyster-1.0-*` | 部分能力为邀测 |
| 语音 | `qwen-audio-3.1-asr-flash*`（识别）、`qwen-audio-3.1-tts-*`（合成）、`qwen-audio-3.1-understanding`、`qwen-audio-3.1-realtime-*` | 区分实时（streaming/realtime）与非实时（filetrans） |

以旗舰模型 `qwen4-max` 为例（[qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md)）：

- 输入模态：文本、图像、视频；输出模态：文本。
- 支持：流式输出、深度思考、Function Calling 与并行工具调用、联网搜索、前缀补全、结构化输出（JSON Object / JSON Schema）、显式与隐式缓存、思维链摘要与加密。
- 不支持：模型调优、模型部署。批量推理仅华北2（北京）支持。
- 协议：OpenAI Chat Completions / Responses、Anthropic Messages、DashScope 均支持。

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 的请求自动路由至 `qwen4-max` 并按 `qwen4-max` 标准价格计费，预览期限时折扣不再适用。另外，模型市场中同一模型可能同时存在带厂商前缀与不带前缀的两个 ID（如 `kimi/kimi-k3.1-pro` 与 `kimi-k3.1-pro`、`glm-5.4` 与 `ZHIPU/GLM-5.4`），调用时以控制台模型详情页展示的 ID 为准。

## 2. 使用方式

### 2.1 准备

1. 确定地域与服务部署范围（见第 4 节），在对应地域控制台创建 API Key。
2. 将 Key 写入环境变量 `DASHSCOPE_API_KEY`，不要硬编码。
3. 使用该地域的 Base URL；推荐业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com`。

### 2.2 三种协议的路径

| 协议 | Base URL | 端点 |
| --- | --- | --- |
| OpenAI Chat Completions | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `/chat/completions` |
| OpenAI Responses | 同上 | `/responses` |
| Anthropic Messages | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` | `/v1/messages` |
| DashScope 原生 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1` | 按模型接口而定 |

### 2.3 最小示例

curl（OpenAI 兼容）：

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "messages": [{"role": "user", "content": "你是谁？"}]
  }'
```

Python（OpenAI SDK）：

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你是谁？"}],
)
print(resp.choices[0].message.content)
```

Anthropic SDK 需额外传 `max_tokens`（示例为 1024），`base_url` 使用 `/apps/anthropic`。更多语言（Java、Go、C#、Ruby、TypeScript）示例见 [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md)。

> **注意**：`qwen4-max` 的 `enable_thinking` 默认为 `true`，而 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) 明确非流式调用思考模式会返回 `InvalidParameter`。因此直接照抄上面的非流式示例调用思考型模型时，需显式设置 `enable_thinking=false`，或改用流式输出（DashScope 协议下还需 `incremental_output=true`）。

## 3. 关键参数

### 3.1 通用取值范围（超出即返回 400 InvalidParameter）

| 参数 | 合法范围 |
| --- | --- |
| `temperature` | `[0.0, 2.0)` |
| `top_p` | `(0.0, 1.0]` |
| `top_k` | `>= 0` |
| `repetition_penalty` | `> 0.0` |
| `presence_penalty` | `[-2.0, 2.0]` |
| `n` | `[1, 4]` |
| `seed`（DashScope） | `[0, 9223372036854775807]` |
| `max_tokens` | `[1, 模型最大输出 Token]` |
| `thinking_budget` | `[1, 模型最大思维链长度]` |
| 输入长度 | `[1, 模型最大输入 Token]`，含历史消息 |

### 3.2 思考与输出控制

- `enable_thinking`：是否开启深度思考；非流式调用必须为 `false`。
- `incremental_output`：思考模式下必须为 `true`（仅支持增量流式）。
- `enable_search`：仅部分模型支持联网搜索，不支持的模型传 `true` 会报错。
- 思考强度按协议映射（`qwen4-max` 可选 `low`/`high`/`xhigh`，默认 `high`）：

| 协议 | 参数 | 兼容映射 |
| --- | --- | --- |
| Chat Completions / DashScope | `reasoning_effort` | `minimal→low`、`medium→high`、`max→xhigh` |
| Responses | `reasoning.effort` | 同上 |
| Anthropic Messages | `output_config.effort` | `medium→high`、`max→xhigh` |

### 3.3 qwen4-max 上下文与默认值

| 项 | 值 |
| --- | --- |
| 上下文长度 | 1,000,000 |
| 最大输入 / 思考模式最大输入 | 991,808 / 983,616 |
| 最大输出 / 思考模式最大输出 | 131,072 / 262,144 |
| 最大思维链长度 | 262,144 |
| `temperature` / `top_p` | 思考 1.0 / 0.95；非思考 0.7 / 0.8 |
| `presence_penalty` | 思考 0.0；非思考 1.5 |
| `reasoning_effort` / `thinking_budget` | `high` / 131072 |
| `max_completion_tokens` | 思考 262144；非思考 131072 |

工具调用消息序列要求：带 `tool_calls` 的 assistant 消息必须原样回传，且每个 `tool_call_id` 有且仅有一条对应的 `tool` 消息，之后才能追加新的 user 消息。

## 4. 地域、域名与部署范围

依据 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)：地域决定接入点与数据存储位置，服务部署范围决定推理执行位置，接入域名决定并发上限与超时等保障。

| 地域 | 地域 ID | 业务空间专属域名 | DashScope 域名 |
| --- | --- | --- | --- |
| 华北2（北京） | `cn-beijing` | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` | `dashscope.aliyuncs.com` |
| 新加坡 | `ap-southeast-1` | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` | `dashscope-intl.aliyuncs.com` |
| 美国（弗吉尼亚） | `us-east-1` | `{WorkspaceId}.us-east-1.maas.aliyuncs.com` | `dashscope-us.aliyuncs.com` |
| 德国（法兰克福） | `eu-central-1` | `{WorkspaceId}.eu-central-1.maas.aliyuncs.com` | 不支持 |
| 日本（东京） | `ap-northeast-1` | `{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com` | 不支持 |
| 中国香港 | `cn-hongkong` | `{WorkspaceId}.cn-hongkong.maas.aliyuncs.com` | `cn-hongkong.dashscope.aliyuncs.com` |

域名类型差异：

| 对比项 | 业务空间专属（推荐） | DashScope | 试用域名 |
| --- | --- | --- | --- |
| 鉴权范围 | 仅当前业务空间 | 所有业务空间 | 所有业务空间 |
| 请求超时 | 3600 秒 | 600 秒 | 600 秒 |
| 协议 | HTTP/SSE/WebSocket/WebRTC/AOQ | HTTP/SSE/WebSocket | HTTP/SSE |
| SLA | 99.9% | 99.9% | 无 |

迁移只需替换 Base URL 中的域名，无需改业务逻辑：`/compatible-mode/v1`、`/api/v1`、`/apps/anthropic` 路径保持不变。

功能差异要点：批量推理、模型告警、高级监控、模型调优仅部分地域可用；应用开发仅华北2（北京）支持；新加坡调优仅支持 SFT。

> **注意**：地域功能表标注新加坡"批量推理：支持"，但同页说明与 `qwen4-max` 能力表均指出新加坡（含全球部署）不支持批量推理，实际以模型能力表与控制台为准。此外，DashScope 域名自 2026 年 9 月 30 日起不再支持新特性；美国（弗吉尼亚）带 `-us` 后缀的模型需按升级公告尽快切换。各地域的 API Key、域名与模型列表不能跨地域混用。

## 5. 限流

限流按**主账号**维度合并计算（RAM 子账号、业务空间、API Key 共享额度），不同模型额度独立。三种形态（见 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)）：

- **同步动态限流（软限流）**：主流生成模型（`qwen4-max`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`kimi-k3` 等），TPM 随上月百炼消费档位按月调整。资源充裕时实际吞吐可超过标称值。
- **异步动态限流**：`happywan`、`happywan-prime`、`happywan-prime-us` 按并发额度限流；超额任务进入 `PENDING` 排队，Prime 版另有每日更新的浮动并发。
- **静态限流**：其余模型/地域固定 RPM、TPM，且可能按秒级 RPS=RPM/60、TPS=TPM/60 执行，短时爆发即使未超分钟额度也会被拒。

消费分档示例（华北2 北京，`qwen4-max`）：

| 月消费 | ≤¥10 万 | ¥10 万~¥100 万 | >¥100 万 |
| --- | --- | --- | --- |
| TPM | 500 万 | 1000 万 | 2000 万 |

档位按自然月账单测算，每月 10 日通知、15 日生效至次月 15 日，只升不降。控制台"模型限额"页可查看当前 TPM/并发额度，额度不足可联系商务经理提额。

> **注意**：同一模型在不同部署范围下限流形态可能不同——`qwen4-max` 在新加坡"国际"部署为动态限流，而"全球"部署为静态限流（RPM 30,000 / TPM 5,000,000）。异步动态限流于 2026 年 12 月 8—15 日灰度发布，文档中的并发数值为规划值，上线后以控制台展示为准。

## 6. 错误处理与注意事项

常见 HTTP 状态与排查方向：

| 状态 | 典型错误码 | 处理 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | 检查 Key 有效性，以及 Key、地域、Base URL 是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 检查权限、服务开通状态、账户欠费 |
| 404 | `ModelNotFound` / `NotFound` | 检查模型名、该地域是否提供该模型、请求路径与调用方式 |
| 429 | `Throttling.RateQuota`、`Throttling.AllocationQuota`、`Throttling.ResourceExhausted`、`Throttling.ServiceOverloaded` | 降频/降并发；平台侧资源型 429 未交付不计费，稍后重试 |
| 400 | `InvalidParameter` | 按第 3 节校验参数与消息结构 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |

重试与排障建议：

- 指数退避重试，设置最大重试次数与总耗时上限；参数/鉴权/额度类错误必须先修正再重试。
- 异步任务提交超时或连接中断时，先用已返回的任务 ID 查询状态，避免重复创建。
- 记录响应 Header/Body 中的 Request ID（UUID）；未记录时可在"模型监控—日志"查询，但需先开通推理日志，且仅部分地域/模型支持、存在分钟级延迟、开通前的调用不可追溯。
- 长对话客户端会累积历史消息，容易触发 `Range of input length should be [1, xxx]`，需截断历史或新建会话。
- 纯文本模型的 `messages.content` 必须是字符串，不能传数组；DashScope HTTP 协议下 `messages` 需置于 `input` 对象内。

## 来源文档

- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)


